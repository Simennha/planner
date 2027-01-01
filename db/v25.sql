-- Klar for flere brukere: OneDrive-lenker i stedet for filer, innlogginger som utløper, passord ved viktige endringer, romsligere grenser på delt nett og daglig rydding

-- Nøkkelen ligger i Vault, så en kopi av databasen ikke er nok til å lese kalenderlenker eller regne tilbake IP-adresser
do $$ begin if not exists (select 1 from vault.decrypted_secrets where name = 'gp_nokkel') then perform vault.create_secret(encode(extensions.gen_random_bytes(32), 'hex'), 'gp_nokkel', 'Gruppeplan'); end if; end $$;
create function gp.nokkel() returns text language sql stable security definer set search_path = '' as $$ select decrypted_secret from vault.decrypted_secrets where name = 'gp_nokkel' $$;
create function gp.skjul(t text) returns text language sql stable set search_path = '' as $$ select encode(extensions.hmac(coalesce(t, 'ukjent'), gp.nokkel(), 'sha256'), 'hex') $$;
create or replace function gp.ip() returns text language sql stable set search_path = '' as $$ select gp.skjul(coalesce(h->>'cf-connecting-ip', split_part(h->>'x-forwarded-for', ',', 1))) from (select coalesce(nullif(current_setting('request.headers', true), ''), '{}')::json as h) x $$;
delete from gp.attempts;

-- Filer lagres ikke lenger. En oppgave har lenker til OneDrive
drop function public.gp_fil_ny(text, text, text, text, bigint), public.gp_fil_klar(text, text, uuid, bigint), public.gp_fil_hent(text, text, uuid), public.gp_fil_rydd();
alter table gp.filer drop column storrelse, drop column klar, add column lenke text not null;
create function gp.onedrive(l text) returns boolean language sql immutable set search_path = '' as $$ select length(l) <= 2000 and l ~ '^https://(([a-z0-9-]+\.)+sharepoint\.com|onedrive\.live\.com|1drv\.ms)/[^[:space:]<>"''\\]+$' $$;
create function public.gp_fil_ny(token text, kode text, oppgave text, navn text, lenke text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); n text := gp.navn(gp_fil_ny.navn, 120); begin
  if not coalesce(gp.onedrive(gp_fil_ny.lenke), false) then raise exception 'ugyldig_onedrive'; end if;
  if not exists (select 1 from gp.tasks x where x.plan = p.id and x.id = gp_fil_ny.oppgave) then raise exception 'oppgave_slettet'; end if;
  if (select count(*) from gp.filer q where q.plan = p.id) >= 300 then raise exception 'for_mange_filer'; end if;
  if gp.count_attempts('fil', u.id::text, '1 day') >= 100 then raise exception 'for_mange'; end if; insert into gp.attempts (kind, who) values ('fil', u.id::text);
  insert into gp.filer (plan, oppgave, usr, hvem, navn, lenke) values (p.id, gp_fil_ny.oppgave, u.id, u.name, n, gp_fil_ny.lenke);
  perform gp.loggfor(p.id, u.id, 'la ved «' || n || '»'); perform gp.endret(p.id); return '{"ok":true}'; end $$;

-- Innlogginger utløper etter 90 dager uten bruk
alter table gp.tokens add column brukt date not null default current_date;
alter table gp.users add column sist date not null default current_date, add column admin boolean not null default false;
create function gp.i_bruk(token text) returns void language sql set search_path = '' as $$
  update gp.tokens set brukt = current_date where token_hash = extensions.digest(coalesce(token, ''), 'sha256') and brukt < current_date;
  update gp.users u set sist = current_date from gp.tokens t where t.usr = u.id and t.token_hash = extensions.digest(coalesce(token, ''), 'sha256') and u.sist < current_date $$;

-- Kalenderlenkene er hemmelige og lagres kryptert
alter table gp.kalendere add column lukket bytea, add column merke text;
update gp.kalendere set lukket = extensions.pgp_sym_encrypt(lenke, gp.nokkel()), merke = gp.skjul(lenke);
alter table gp.kalendere drop column lenke, alter column lukket set not null, alter column merke set not null, add unique (usr, merke);
create or replace function public.gp_kal_start(token text, lenke text, id uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); q gp.kalendere; begin
  if lenke is not null then
    if length(lenke) > 1000 or lenke !~ '^https://' then raise exception 'ugyldig_kalender'; end if;
    if (select count(*) from gp.kalendere x where x.usr = u.id) >= 5 and not exists (select 1 from gp.kalendere x where x.usr = u.id and x.merke = gp.skjul(gp_kal_start.lenke)) then raise exception 'for_mange_kalendere'; end if;
    if gp.count_attempts('kal', u.id::text, '1 hour') >= 20 then raise exception 'for_mange'; end if; insert into gp.attempts (kind, who) values ('kal', u.id::text);
    return jsonb_build_object('lenke', lenke, 'usr', u.id);
  end if;
  update gp.kalendere x set provd = now() where x.usr = u.id and x.id = gp_kal_start.id and (x.provd is null or x.provd < now() - interval '10 minutes') returning x.* into q;
  if q.id is null then return '{}'; end if; return jsonb_build_object('lenke', extensions.pgp_sym_decrypt(q.lukket, gp.nokkel()), 'usr', u.id); end $$;
create or replace function public.gp_kal_lagre(usr uuid, lenke text, navn text, opptatt jsonb, frister jsonb, feil text) returns void language sql security definer set search_path = '' as $$
  insert into gp.kalendere as k (usr, lukket, merke, navn, hentet, provd, opptatt, frister) select usr, extensions.pgp_sym_encrypt(lenke, gp.nokkel()), gp.skjul(lenke), left(navn, 80), now(), now(), opptatt, frister where feil is null
    on conflict (usr, merke) do update set navn = excluded.navn, hentet = now(), provd = now(), feil = null, opptatt = excluded.opptatt, frister = excluded.frister;
  update gp.kalendere k set feil = gp_kal_lagre.feil, provd = now() where gp_kal_lagre.feil is not null and k.usr = gp_kal_lagre.usr and k.merke = gp.skjul(gp_kal_lagre.lenke) $$;

-- Passordet må skrives på nytt før passord eller e-post byttes og før brukeren slettes. Gjester har ikke passord
create function gp.passordfeil(u gp.users, p text) returns jsonb language plpgsql set search_path = '' as $$
begin
  if u.gjest then return null; end if;
  if gp.count_attempts('pw', u.id::text, '1 hour') >= 10 then return '{"feil":"for_mange"}'; end if;
  if extensions.crypt(coalesce(p, ''), u.pass_hash) = u.pass_hash then return null; end if;
  insert into gp.attempts (kind, who) values ('pw', u.id::text); return '{"feil":"feil_passord"}'; end $$;
create or replace function gp.brukerpassord(p text) returns text language plpgsql set search_path = '' as $$
declare l text := lower(regexp_replace(coalesce(p, ''), '\s', '', 'g')); begin
  if length(coalesce(p, '')) < 8 or octet_length(p) > 72 then raise exception 'svakt_brukerpassord'; end if;
  if l ~ '^(.)\1*$' or l ~ '^(passord|password|qwerty|qwertyuiop|asdfghjkl|sommer|vinter|trondheim|gruppeplan|ntnu|student|iloveyou|velkommen|welcome|admin|test|norge|rosenborg|fotball)[0-9!.]*$' or l ~ '^(passw0rd|p@ssw0rd|abcd|abcdefg|abc)[0-9!.]*$' or position(l in '01234567890123456789') > 0 or position(l in '98765432109876543210') > 0 or l in ('1q2w3e4r', '1q2w3e4r5t', '1qaz2wsx', 'qwer1234', 'asdf1234', '11223344', '12341234', '12344321') then raise exception 'vanlig_passord'; end if;
  return extensions.crypt(p, extensions.gen_salt('bf', 10)); end $$;
drop function public.gp_bytt_brukerpassord(text, text), public.gp_bytt_epost(text, text), public.gp_slett_bruker(text), public.gp_logg_ut(text);
create function public.gp_bytt_brukerpassord(token text, passord text, gammelt text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); f jsonb := gp.passordfeil(u, gammelt); begin
  if f is not null then return f; end if;
  update gp.users set pass_hash = gp.brukerpassord(passord) where id = u.id;
  delete from gp.tokens t where t.usr = u.id and t.token_hash <> extensions.digest(token, 'sha256');
  return '{"ok":true}'; end $$;
create function public.gp_bytt_epost(token text, epost text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); e text := gp.epost(epost); f jsonb; begin
  if e = u.email then return jsonb_build_object('email', e, 'bekreftet', u.bekreftet); end if;
  f := gp.passordfeil(u, passord); if f is not null then return f; end if;
  if gp.count_attempts('bytt_epost', u.id::text, '1 day') >= 10 then return '{"feil":"for_mange"}'; end if;
  insert into gp.attempts (kind, who) values ('bytt_epost', u.id::text);
  begin update gp.users set email = e, bekreftet = false where id = u.id;
  exception when unique_violation then return '{"feil":"opptatt"}'; end;
  delete from gp.koder where usr = u.id;
  return jsonb_build_object('email', e, 'bekreftet', false); end $$;
create function public.gp_logg_ut(token text, alle boolean default false) returns jsonb language plpgsql security definer set search_path = '' as $$
declare h bytea := extensions.digest(coalesce(token, ''), 'sha256'); begin
  if alle then delete from gp.tokens t where t.usr = (select q.usr from gp.tokens q where q.token_hash = h); else delete from gp.tokens t where t.token_hash = h; end if; return '{"ok":true}'; end $$;
-- Navnet blir borte fra gruppene. Oppgavene blir stående, fordi de andre trenger dem
create function public.gp_slett_bruker(token text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); f jsonb := gp.passordfeil(u, passord); r uuid[]; x uuid; begin
  if f is not null then return f; end if;
  select array_agg(plan) into r from gp.members where usr = u.id;
  update gp.people q set name = 'Tidligere medlem' from gp.members m where m.usr = u.id and q.plan = m.plan and q.id = m.person;
  update gp.logg set hvem = 'Tidligere medlem' where usr = u.id; update gp.filer set hvem = 'Tidligere medlem' where usr = u.id;
  delete from gp.users where id = u.id;
  foreach x in array coalesce(r, '{}') loop if exists (select 1 from gp.members where plan = x) then perform gp.sikre_eier(x); perform gp.endret(x); else delete from gp.plans where id = x; end if; end loop; return '{"ok":true}'; end $$;

-- Alt som er lagret om brukeren, samlet i ett svar
create function public.gp_mine_data(token text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); begin
  return jsonb_build_object('bruker', to_jsonb(u) - 'pass_hash' - 'kalender',
    'studie', coalesce((select jsonb_agg(jsonb_build_object('type', s.slag, 'id', s.id) || s.data order by s.slag, s.id) from gp.studie s where s.usr = u.id), '[]'),
    'innboks', coalesce((select jsonb_agg(to_jsonb(i) - 'usr') from gp.innboks i where i.usr = u.id), '[]'),
    'kalendere', coalesce((select jsonb_agg(jsonb_build_object('navn', k.navn, 'hentet', k.hentet, 'opptatt', k.opptatt, 'frister', k.frister)) from gp.kalendere k where k.usr = u.id), '[]'),
    'varsler', coalesce((select jsonb_agg(to_jsonb(v) - 'usr' - 'plan') from gp.varsler v where v.usr = u.id), '[]'),
    'motetider', coalesce((select jsonb_agg(jsonb_build_object('avtale', f.title, 'tider', s.tider)) from gp.finn_svar s join gp.finn f on f.id = s.finn where s.usr = u.id), '[]'),
    'meldinger', coalesce((select jsonb_agg(jsonb_build_object('at', q.at, 'slag', q.slag, 'tekst', q.tekst)) from gp.meldinger q where q.usr = u.id), '[]'),
    'prosjekter', coalesce((select jsonb_agg(jsonb_build_object('tittel', p.title, 'start', p.start, 'slutt', p."end", 'personer', gp.personer(p.id),
      'oppgaver', coalesce((select jsonb_agg(jsonb_build_object('id', t.id) || t.data) from gp.tasks t where t.plan = p.id), '[]'),
      'moter', coalesce((select jsonb_agg(jsonb_build_object('id', t.id) || t.data) from gp.meetings t where t.plan = p.id), '[]'),
      'mine_kommentarer', coalesce((select jsonb_agg(jsonb_build_object('at', k.at, 'tekst', k.tekst)) from gp.kommentarer k where k.plan = p.id and k.usr = u.id), '[]'),
      'mine_lenker', coalesce((select jsonb_agg(jsonb_build_object('navn', k.navn, 'lenke', k.lenke)) from gp.filer k where k.plan = p.id and k.usr = u.id), '[]')))
      from gp.members m join gp.plans p on p.id = m.plan where m.usr = u.id), '[]')); end $$;

-- Meldinger til den som driver siden. Leses i Supabase
create table gp.meldinger (id bigint generated always as identity primary key, at timestamptz not null default now(), usr uuid references gp.users on delete set null, slag text not null check (slag in ('feil', 'forslag', 'innhold', 'personvern')), tekst text not null, svar text not null default '', side text not null default '');
alter table gp.meldinger enable row level security; create index on gp.meldinger (usr);
create function public.gp_melding(token text, slag text, tekst text, svar text, side text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare w text := gp.ip(); t text := btrim(coalesce(tekst, '')); i uuid; begin
  if slag not in ('feil', 'forslag', 'innhold', 'personvern') or length(t) not between 3 and 4000 then raise exception 'ugyldig'; end if;
  if gp.count_attempts('melding', w, '1 hour') >= 30 or (select count(*) from gp.meldinger q where q.at > now() - interval '1 day') >= 500 then return '{"feil":"for_mange"}'; end if;
  insert into gp.attempts (kind, who) values ('melding', w); select q.usr into i from gp.tokens q where q.token_hash = extensions.digest(coalesce(token, ''), 'sha256');
  insert into gp.meldinger (usr, slag, tekst, svar, side) values (i, slag, t, left(coalesce(svar, ''), 200), left(coalesce(side, ''), 60)); return '{"ok":true}'; end $$;

-- Endringer i funksjoner som ellers er like. Mange studenter kan dele IP-adresse på campus, så grensene per adresse er romslige, mens de per konto står
do $do$ declare r record; s text; n text; begin
  for r in select * from (values
    ('gp.auth(text)', $a$sha256');$a$, $b$sha256') and t.brukt > current_date - 90;$b$),
    ('public.gp_hjem(text)', ' STABLE', ' VOLATILE'), ('public.gp_hjem(text)', $a$begin$a$, $b$begin perform gp.i_bruk(token);$b$),
    ('public.gp_hjem(text)', $a$'name', u.name,$a$, $b$'name', u.name, 'admin', u.admin,$b$),
    ('public.gp_hent(text,text)', ' STABLE', ' VOLATILE'), ('public.gp_hent(text,text)', $a$begin$a$, $b$begin perform gp.i_bruk(token);$b$),
    ('public.gp_hent(text,text)', $a$'str', q.storrelse$a$, $b$'lenke', q.lenke$b$), ('public.gp_hent(text,text)', ' and q.klar', ''),
    ('public.gp_logg_inn(text,text)', $a$w, '1 hour') >= 60$a$, $b$w, '1 hour') >= 1000$b$),
    ('public.gp_ny_bruker(text,text,text)', '>= 200', '>= 1000'),
    ('public.gp_intern_kode(text,text,text,text)', $a$md5(coalesce(ip, 'ukjent'))$a$, 'gp.skjul(ip)'), ('public.gp_intern_kode(text,text,text,text)', '>= 20 ', '>= 500 '), ('public.gp_intern_kode(text,text,text,text)', 'md5(hvem)', 'gp.skjul(hvem)'),
    ('public.gp_nytt_passord(text,text,text)', '>= 30 ', '>= 500 '), ('public.gp_gjest_inn(text,text,text)', '>= 60 ', '>= 1000 '), ('public.gp_finn_gjest(text,text)', '>= 60 ', '>= 1000 '),
    ('gp.finn_lenke(text)', '>= 60 ', '>= 500 '), ('public.gp_bli_med(text,text,text)', $a$w, '1 hour') >= 60$a$, $b$w, '1 hour') >= 500$b$)) v(f, a, b) loop
    s := pg_get_functiondef(r.f::regprocedure); n := case when r.a = 'begin' then regexp_replace(s, '\mbegin\M', r.b) else replace(s, r.a, r.b) end;
    if n = s then raise exception 'fant ikke % i %', r.a, r.f; end if; execute n; end loop; end $do$;

-- Statistikk: bare antall, én linje per døgn. Ingen sporing av enkeltpersoner
create table gp.statistikk (dag date primary key, tall jsonb not null); alter table gp.statistikk enable row level security;
create function gp.tell() returns jsonb language sql stable set search_path = '' as $$ select jsonb_build_object(
  'brukere', (select count(*) from gp.users where not gjest), 'gjester', (select count(*) from gp.users where gjest),
  'dag', (select count(*) from gp.users where not gjest and sist >= current_date), 'uke', (select count(*) from gp.users where not gjest and sist > current_date - 7), 'mnd', (select count(*) from gp.users where not gjest and sist > current_date - 30),
  'nye', (select count(*) from gp.users where not gjest and created >= current_date),
  'grupper', (select count(*) from gp.plans where not solo and slettet is null), 'alene', (select count(*) from gp.plans where solo and slettet is null), 'iBruk', (select count(distinct l.plan) from gp.logg l where l.at > now() - interval '7 days'),
  'fag', (select count(*) from gp.studie where slag = 'fag'), 'notater', (select count(*) from gp.studie where slag = 'notat'), 'kort', (select count(*) from gp.studie where slag = 'kort'), 'trar', (select count(*) from gp.studie where slag = 'tre'), 'kalendere', (select count(distinct usr) from gp.kalendere)) $$;
create function gp.lagre_statistikk() returns void language sql set search_path = '' as $$ insert into gp.statistikk values (current_date, gp.tell()) on conflict (dag) do update set tall = excluded.tall $$;
create function public.gp_statistikk(token text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); begin if not u.admin then raise exception 'ingen_tilgang'; end if;
  return jsonb_build_object('dager', coalesce((select jsonb_agg(jsonb_build_object('d', s.dag) || s.tall order by s.dag) from gp.statistikk s where s.dag < current_date and s.dag > current_date - 400), '[]') || jsonb_build_array(jsonb_build_object('d', current_date) || gp.tell()),
    'meldinger', coalesce((select jsonb_agg(jsonb_build_object('id', m.id, 'at', m.at, 'slag', m.slag, 'tekst', m.tekst, 'svar', m.svar) order by m.id desc) from (select * from gp.meldinger order by id desc limit 100) m), '[]'),
    'feil', (select count(*) from gp.feil where at > now() - interval '7 days')); end $$;

-- Ryddes hver natt, uansett om noen bruker siden
create function gp.rydd() returns void language sql security definer set search_path = '' as $$
  delete from gp.attempts where at < now() - interval '2 days';
  delete from gp.koder where utloper < now();
  delete from gp.tokens where brukt < current_date - 90;
  delete from gp.feil where at < now() - interval '30 days';
  delete from gp.plans where slettet < now() - interval '30 days';
  delete from gp.logg where at < now() - interval '60 days';
  delete from gp.meldinger where at < now() - interval '1 year';
  delete from gp.filer q where q.plan is null or (q.at < now() - interval '31 days' and not exists (select 1 from gp.tasks t where t.plan = q.plan and t.id = q.oppgave) and not exists (select 1 from gp.papirkurv t where t.plan = q.plan and t.oppgave = q.oppgave)) $$;
do $$ begin if exists (select 1 from pg_available_extensions where name = 'pg_cron') then create extension if not exists pg_cron; perform cron.schedule('gp-rydd', '17 2 * * *', 'select gp.rydd()'); perform cron.schedule('gp-statistikk', '55 23 * * *', 'select gp.lagre_statistikk()'); end if; end $$;

revoke all on all functions in schema gp from public, anon, authenticated;
revoke all on function public.gp_fil_ny(text, text, text, text, text), public.gp_fil_slett(text, text, uuid), public.gp_bytt_brukerpassord(text, text, text), public.gp_bytt_epost(text, text, text), public.gp_logg_ut(text, boolean), public.gp_slett_bruker(text, text), public.gp_mine_data(text), public.gp_statistikk(text), public.gp_melding(text, text, text, text, text) from public, anon, authenticated;
grant execute on function public.gp_fil_ny(text, text, text, text, text), public.gp_fil_slett(text, text, uuid), public.gp_bytt_brukerpassord(text, text, text), public.gp_bytt_epost(text, text, text), public.gp_logg_ut(text, boolean), public.gp_slett_bruker(text, text), public.gp_mine_data(text), public.gp_statistikk(text), public.gp_melding(text, text, text, text, text) to anon;
notify pgrst, 'reload schema';
