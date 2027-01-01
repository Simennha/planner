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

-- Prosjekter slettes aldri med en gang. Forlater den siste med bruker prosjektet, ligger det i papirkurven i 30 dager
alter table gp.plans add column slettet_av uuid references gp.users on delete set null, add column slettet_person text;
create or replace function gp.sikre_eier(p uuid) returns void language plpgsql set search_path = '' as $$
begin
  if not exists (select 1 from gp.members m join gp.users x on x.id = m.usr where m.plan = p and not x.gjest) then update gp.plans set slettet = coalesce(slettet, now()) where id = p; return; end if;
  update gp.members set eier = true where plan = p and not exists (select 1 from gp.members where plan = p and eier)
    and usr = (select m.usr from gp.members m join gp.users x on x.id = m.usr where m.plan = p and not x.gjest order by m.joined, m.usr limit 1); end $$;
create or replace function public.gp_forlat(token text, kode text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); k text; begin
  perform 1 from gp.plans where id = p.id for update;
  perform gp.loggfor(p.id, u.id, 'forlot prosjektet');
  delete from gp.members m where m.plan = p.id and m.usr = u.id returning m.person into k;
  perform gp.sikre_eier(p.id); update gp.plans set slettet_av = u.id, slettet_person = k where id = p.id and slettet is not null and not u.gjest;
  perform gp.endret(p.id); return '{"ok":true}'; end $$;
create or replace function public.gp_gjenopprett_prosjekt(token text, kode text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); p gp.plans; begin
  select * into p from gp.plans x where x.code = upper(kode) and x.slettet is not null for update;
  if p.id is null or not (gp.er_eier(p.id, u.id) or coalesce(p.slettet_av = u.id, false) or (exists (select 1 from gp.members m where m.plan = p.id and m.usr = u.id) and not exists (select 1 from gp.members m where m.plan = p.id and m.eier))) then raise exception 'ingen_tilgang'; end if;
  insert into gp.members (plan, usr, person, eier, sett) select p.id, u.id, case when exists (select 1 from gp.people x where x.plan = p.id and x.id = p.slettet_person) and not exists (select 1 from gp.members m where m.plan = p.id and m.person = p.slettet_person) then p.slettet_person end, true, coalesce((select max(id) from gp.logg where plan = p.id), 0)
    on conflict (plan, usr) do update set eier = true;
  update gp.plans set slettet = null, slettet_av = null, slettet_person = null where id = p.id;
  perform gp.loggfor(p.id, u.id, 'hentet tilbake prosjektet'); perform gp.endret(p.id); return jsonb_build_object('code', upper(kode)); end $$;

-- Papirkurven tar også møter. Bare lederen og den som laget møtet, kan slette det
alter table gp.papirkurv add column slag text not null default 'tasks' check (slag in ('tasks', 'meetings'));
create or replace function public.gp_gjenopprett_oppgave(token text, kode text, id bigint) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); q gp.papirkurv; w text; begin
  delete from gp.papirkurv x where x.plan = p.id and x.id = gp_gjenopprett_oppgave.id returning * into q; if q.id is null then raise exception 'oppgave_slettet'; end if;
  if q.slag = 'meetings' then insert into gp.meetings values (p.id, q.oppgave, q.data) on conflict do nothing;
  else
    w := q.data->>'who'; if not exists (select 1 from gp.people x where x.plan = p.id and x.id = w) then select x.id into w from gp.people x where x.plan = p.id order by x.pos limit 1; end if;
    insert into gp.tasks values (p.id, q.oppgave, q.data || jsonb_build_object('who', w, 'deps', coalesce((select jsonb_agg(a) from jsonb_array_elements_text(q.data->'deps') a where not gp.nar(p.id, a, q.oppgave)), '[]'))) on conflict do nothing;
  end if;
  perform gp.loggfor(p.id, u.id, 'hentet tilbake «' || (q.data->>'title') || '»'); perform gp.endret(p.id); return '{"ok":true}'; end $$;

-- Den lederen fjerner, kommer ikke inn igjen med det gamle passordet
create table gp.sperret (plan uuid not null references gp.plans on delete cascade, usr uuid not null references gp.users on delete cascade, at timestamptz not null default now(), primary key (plan, usr));
alter table gp.sperret enable row level security; create index on gp.sperret (usr);
create or replace function public.gp_medlem(token text, kode text, bruker uuid, handling text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  if not gp.er_eier(p.id, u.id) then raise exception 'bare_eier'; end if;
  if handling = 'fjern' and bruker <> u.id then
    insert into gp.sperret (plan, usr) select p.id, m.usr from gp.members m join gp.users x on x.id = m.usr where m.plan = p.id and m.usr = bruker and not x.gjest on conflict do nothing;
    delete from gp.members where plan = p.id and usr = bruker; update gp.plans set gjest_lenke = null where id = p.id;
  elsif handling = 'slipp_inn' then delete from gp.sperret where plan = p.id and usr = bruker;
  elsif handling = 'eier' and exists (select 1 from gp.users where id = bruker and gjest) then raise exception 'bare_bruker';
  elsif handling in ('eier', 'ikke_eier') then update gp.members set eier = (handling = 'eier') where plan = p.id and usr = bruker;
  else raise exception 'ugyldig'; end if;
  if not exists (select 1 from gp.members where plan = p.id and eier) then raise exception 'siste_eier'; end if;
  perform gp.endret(p.id); return '{"ok":true}'; end $$;

-- Nye prosjektpassord må ha åtte tegn. De gamle virker fortsatt
create or replace function gp.passord(p text) returns text language plpgsql set search_path = '' as $$
begin if length(coalesce(p, '')) < 8 or length(p) > 200 then raise exception 'svakt_passord'; end if; return extensions.crypt(p, extensions.gen_salt('bf', 9)); end $$;

-- Venter a på b, direkte eller gjennom andre?
create function gp.nar(p uuid, a text, b text) returns boolean language sql stable set search_path = '' as $$
  with recursive r(id) as (select a union select d from r join gp.tasks t on t.plan = p and t.id = r.id cross join jsonb_array_elements_text(t.data->'deps') d) select exists (select 1 from r where r.id = b) $$;

-- Gjøremål har egen id, så to med samme navn kan krysses av hver for seg
create function gp.med_id(s jsonb) returns jsonb language sql volatile set search_path = '' as $$
  select coalesce(jsonb_agg(x.v || jsonb_build_object('id', case when coalesce(x.v->>'id', '') <> '' and not exists (select 1 from jsonb_array_elements(s) with ordinality y(v, i) where y.i < x.i and y.v->>'id' = x.v->>'id') then left(x.v->>'id', 20) else substr(md5(random()::text || x.i), 1, 8) end) order by x.i), '[]') from jsonb_array_elements(s) with ordinality x(v, i) $$;
update gp.tasks set data = jsonb_set(data, '{sjekk}', gp.med_id(data->'sjekk')) where jsonb_typeof(data->'sjekk') = 'array' and data->'sjekk' <> '[]';
update gp.papirkurv set data = jsonb_set(data, '{sjekk}', gp.med_id(data->'sjekk')) where jsonb_typeof(data->'sjekk') = 'array' and data->'sjekk' <> '[]';
create or replace function public.gp_kryss(token text, kode text, oppgave text, gjoremal text, ok boolean, dato text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare p gp.plans := gp.plan(token, kode); d jsonb; s jsonb; n bigint; begin
  select data into d from gp.tasks where plan = p.id and id = oppgave for update; if d is null then raise exception 'oppgave_slettet'; end if;
  if gjoremal is null then d := d || jsonb_build_object('done', ok, 'gjort', case when ok then dato else '' end);
  else
    -- Gamle faner sender teksten. Da krysses bare det første som ikke står slik fra før
    select x.i into n from jsonb_array_elements(d->'sjekk') with ordinality x(v, i) where x.v->>'id' = gjoremal or (x.v->>'t' = gjoremal and (x.v->>'ok')::boolean <> ok) order by (x.v->>'id' = gjoremal) desc, x.i limit 1;
    select coalesce(jsonb_agg(case when x.i = n then x.v || jsonb_build_object('ok', ok) else x.v end order by x.i), '[]') into s from jsonb_array_elements(d->'sjekk') with ordinality x(v, i);
    d := d || jsonb_build_object('sjekk', s);
    if ok and n is not null and not exists (select 1 from jsonb_array_elements(s) x where not (x->>'ok')::boolean) then d := d || jsonb_build_object('done', true, 'gjort', dato);
    elsif not ok and n is not null and (d->>'done')::boolean then d := d || '{"done":false,"gjort":""}'; end if;
  end if;
  return public.gp_lagre(token, kode, jsonb_build_array(jsonb_build_object('c', 'tasks', 'id', oppgave, 'data', d))); end $$;

-- To som endrer samme oppgave: bare feltene du selv endret, lagres. o er databasen, b det du startet fra, d det du sendte
create function gp.flett_sjekk(o jsonb, b jsonb, d jsonb) returns jsonb language sql immutable set search_path = '' as $$
  select coalesce(jsonb_agg(v order by g, i), '[]') from (
    select 0 g, x.i, case when b0.v = x.v and o0.v is not null then o0.v else x.v end v, b0.v is not null and o0.v is null and b0.v = x.v borte
      from jsonb_array_elements(d) with ordinality x(v, i) left join lateral (select y v from jsonb_array_elements(b) y where y->>'id' = x.v->>'id' limit 1) b0 on true left join lateral (select y v from jsonb_array_elements(o) y where y->>'id' = x.v->>'id' limit 1) o0 on true
    union all select 1, x.i, x.v, false from jsonb_array_elements(o) with ordinality x(v, i) where not exists (select 1 from jsonb_array_elements(b || d) y where y->>'id' = x.v->>'id')) q where not borte $$;
create function gp.flett_oppgave(o jsonb, b jsonb, d jsonb) returns jsonb language plpgsql immutable set search_path = '' as $$
declare r jsonb := o; k text; kr text[] := '{}'; begin
  for k in select jsonb_object_keys(d || b) loop
    if k in ('id', 'av', 'home', 'gjort') or d->k is not distinct from b->k then continue; end if;
    if k = 'sjekk' and jsonb_typeof(o->k) = 'array' and jsonb_typeof(b->k) = 'array' and jsonb_typeof(d->k) = 'array' then r := r || jsonb_build_object(k, gp.flett_sjekk(o->k, b->k, d->k)); continue; end if;
    if o->k is distinct from b->k and o->k is distinct from d->k then kr := kr || k; end if;
    if d ? k then r := r || jsonb_build_object(k, d->k); else r := r - k; end if; end loop;
  if d->'done' is distinct from b->'done' then r := r || jsonb_build_object('gjort', d->'gjort'); end if;
  if d->'who' is distinct from b->'who' and d ? 'home' then r := r || jsonb_build_object('home', d->'home'); end if;
  return jsonb_build_object('r', r, 'krasj', to_jsonb(kr)); end $$;

-- Endringer i funksjoner som ellers er like. Mange studenter kan dele IP-adresse på campus, så grensene per adresse er romslige, mens de per konto står
do $do$ declare r record; s text; n text; begin
  for r in select * from (values
    ('gp.auth(text)', $a$sha256');$a$, $b$sha256') and t.brukt > current_date - 90;$b$),
    ('public.gp_hjem(text)', ' STABLE', ' VOLATILE'), ('public.gp_hjem(text)', $a$begin$a$, $b$begin perform gp.i_bruk(token);$b$),
    ('public.gp_hjem(text)', $a$'name', u.name,$a$, $b$'name', u.name, 'admin', u.admin,$b$),
    ('public.gp_hjem(text)', $a$from gp.members m join gp.plans p on p.id = m.plan where m.usr = u.id and m.eier and p.slettet > now() - interval '30 days'$a$, $b$from gp.plans p where p.slettet > now() - interval '30 days' and (p.slettet_av = u.id or exists (select 1 from gp.members m where m.plan = p.id and m.usr = u.id and (m.eier or not exists (select 1 from gp.members z where z.plan = p.id and z.eier))))$b$),
    ('public.gp_gjest_se(text)', $a$'gjort', t.data->'gjort')$a$, $b$'gjort', t.data->'gjort', 'deps', t.data->'deps')$b$),
    ('public.gp_innboks(text,jsonb)', $a$'u', left(d->>'u', 200)$a$, $b$'u', left(d->>'u', 200), 'k', case when d->>'k' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$' and gp.dato(d->>'d') <> '' then d->'k' end, 'h', case when d->'h' = 'true' and d->>'k' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$' then true end$b$),
    ('public.gp_hent(text,text)', ' STABLE', ' VOLATILE'), ('public.gp_hent(text,text)', $a$begin$a$, $b$begin perform gp.i_bruk(token);$b$),
    ('public.gp_hent(text,text)', $a$'str', q.storrelse$a$, $b$'lenke', q.lenke$b$), ('public.gp_hent(text,text)', ' and q.klar', ''),
    ('public.gp_logg_inn(text,text)', $a$w, '1 hour') >= 60$a$, $b$w, '1 hour') >= 1000$b$),
    ('public.gp_ny_bruker(text,text,text)', '>= 200', '>= 1000'),
    ('public.gp_intern_kode(text,text,text,text)', $a$md5(coalesce(ip, 'ukjent'))$a$, 'gp.skjul(ip)'), ('public.gp_intern_kode(text,text,text,text)', '>= 20 ', '>= 500 '), ('public.gp_intern_kode(text,text,text,text)', 'md5(hvem)', 'gp.skjul(hvem)'),
    ('gp.oppgave(jsonb)', ' IMMUTABLE', ' VOLATILE'), ('gp.oppgave(jsonb)', $a$jsonb_build_object('t', gp.navn(x.v->>'t', 120), 'ok', coalesce((x.v->>'ok')::boolean, false)) order by x.i) from jsonb_array_elements(coalesce(d->'sjekk', '[]'))$a$, $b$jsonb_build_object('id', x.v->>'id', 't', gp.navn(x.v->>'t', 120), 'ok', coalesce((x.v->>'ok')::boolean, false)) order by x.i) from jsonb_array_elements(gp.med_id(coalesce(d->'sjekk', '[]')))$b$),
    ('public.gp_lagre(text,text,jsonb)', 'f0 jsonb; ', 'f0 jsonb; kr jsonb := ''{}''; nye text[] := ''{}''; '),
    ('public.gp_lagre(text,text,jsonb)', $a$        d := gp.oppgave(d);$a$, $b$        if o is not null and jsonb_typeof(e->'fra') = 'object' then
          f0 := gp.flett_oppgave(o, e->'fra', d); d := f0->'r'; if f0->'krasj' <> '[]' then kr := kr || jsonb_build_object(k, f0->'krasj'); end if; f0 := null; end if;
        d := gp.oppgave(d); if exists (select 1 from jsonb_array_elements_text(d->'deps') x where not coalesce(o->'deps', '[]') ? x) then nye := nye || k; end if;$b$),
    ('public.gp_lagre(text,text,jsonb)', $a$        delete from gp.meetings where plan = p.id and id = k;
        if o is not null then$a$, $b$        if o is not null and not eier and (o->>'av' is null or o->>'av' is distinct from meg) then raise exception 'bare_mote'; end if;
        delete from gp.meetings where plan = p.id and id = k;
        if o is not null then delete from gp.papirkurv q where q.plan = p.id and q.oppgave = k; insert into gp.papirkurv (plan, oppgave, data, hvem, slag) values (p.id, k, o, u.name, 'meetings');$b$),
    ('public.gp_lagre(text,text,jsonb)', $a$        d := gp.mote(coalesce(o, '{}'::jsonb) || d);$a$, $b$        if o is null then select q.data into f0 from gp.papirkurv q where q.plan = p.id and q.oppgave = k and q.slag = 'meetings' limit 1; delete from gp.papirkurv q where q.plan = p.id and q.oppgave = k and q.slag = 'meetings'; else f0 := o; end if;
        d := gp.mote(coalesce(o, '{}'::jsonb) || d) || jsonb_build_object('av', case when f0 is null then meg else f0->>'av' end); f0 := null;$b$),
    ('public.gp_lagre(text,text,jsonb)', $a$  update gp.plans set rev = rev + 1 where id = p.id returning * into p;$a$, $b$  if exists (select 1 from unnest(nye) y join gp.tasks t on t.plan = p.id and t.id = y cross join jsonb_array_elements_text(t.data->'deps') a where gp.nar(p.id, a, y)) then raise exception 'ring'; end if;
  update gp.plans set rev = rev + 1 where id = p.id returning * into p;$b$),
    ('public.gp_lagre(text,text,jsonb)', $a$'flettet', f)$a$, $b$'flettet', f, 'krasj', kr)$b$),
    ('public.gp_nytt_prosjekt(text,jsonb,jsonb,jsonb,text)', $a$'1 day') >= 300$a$, $b$'1 day') >= 2000$b$),
    ('public.gp_nytt_prosjekt(text,jsonb,jsonb,jsonb,text)', $a$  insert into gp.members (plan, usr, person, eier)$a$, $b$  if exists (select 1 from gp.tasks t cross join jsonb_array_elements_text(t.data->'deps') a where t.plan = p.id and gp.nar(p.id, a, t.id)) then raise exception 'ring'; end if;
  insert into gp.members (plan, usr, person, eier)$b$),
    ('public.gp_bli_med(text,text,text)', $a$  perform 1 from gp.plans where id = p.id for update;$a$, $b$  if exists (select 1 from gp.sperret s where s.plan = p.id and s.usr = u.id) then return '{"feil":"sperret"}'; end if;
  perform 1 from gp.plans where id = p.id for update;$b$),
    ('public.gp_bli_med_lenke(text,text)', $a$  if not exists (select 1 from gp.members$a$, $b$  if exists (select 1 from gp.sperret s where s.plan = p.id and s.usr = u.id) then return '{"feil":"sperret"}'; end if;
  if not exists (select 1 from gp.members$b$),
    ('public.gp_hent(text,text)', $a$'kommentarer', coalesce($a$, $b$'sperret', case when m.eier then coalesce((select jsonb_agg(jsonb_build_object('id', s.usr, 'name', x.name) order by s.at) from gp.sperret s join gp.users x on x.id = s.usr where s.plan = p.id), '[]') else '[]' end, 'kommentarer', coalesce($b$),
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
  'fag', (select count(*) from gp.studie where slag = 'fag'), 'notater', (select count(*) from gp.studie where slag = 'notat'), 'bunker', (select count(*) from gp.studie where slag = 'bunke'), 'kort', (select count(*) from gp.studie where slag = 'kort'), 'trar', (select count(*) from gp.studie where slag = 'tre'), 'kalendere', (select count(distinct usr) from gp.kalendere)) $$;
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

-- Flashcards: kortstokker (slag «bunke»), avstand og letthet på kortene, og et bibliotek med ferdige kortstokker
alter table gp.studie drop constraint studie_slag_check;
alter table gp.studie add constraint studie_slag_check check (slag in ('fag', 'notat', 'kort', 'tre', 'bunke'));
do $do$ declare r record; s text; n text; begin
  for r in select * from (values
    ('gp.studie_rad(text,jsonb)', $a$  if slag = 'tre' then$a$, $b$  if slag = 'bunke' then return jsonb_strip_nulls(jsonb_build_object('t', gp.navn(d->>'t', 80), 'tema', nullif(left(btrim(coalesce(d->>'tema', '')), 80), ''), 'kilde', nullif(left(coalesce(d->>'kilde', ''), 40), ''))); end if;
  if slag = 'tre' then$b$),
    ('gp.studie_rad(text,jsonb)', $a$'d', gp.dato(d->>'d'))$a$, $b$'d', gp.dato(d->>'d')) || case when d ? 'i' then jsonb_build_object('i', greatest(0, least(365, coalesce((d->>'i')::int, 0))), 'l', greatest(130, least(300, coalesce((d->>'l')::int, 250)))) else '{}' end$b$),
    ('public.gp_studie(text)', $a$'kort', 'tre'])$a$, $b$'kort', 'tre', 'bunke'])$b$),
    ('public.gp_studie_lagre(text,jsonb)', $a$'kort', 'tre')$a$, $b$'kort', 'tre', 'bunke')$b$),
    ('public.gp_hjem(text)', $a$x.slag = 'kort' group by 1$a$, $b$x.slag = 'kort' and (x.data ? 'i' or (x.data->>'b')::int > 0) group by 1$b$)) v(f, a, b) loop
    s := pg_get_functiondef(r.f::regprocedure); n := replace(s, r.a, r.b); if n = s then raise exception 'fant ikke % i %', r.a, r.f; end if; execute n; end loop; end $do$;

create table gp.bibliotek (id uuid primary key default gen_random_uuid(), t text not null, tema text not null default '', kort jsonb not null, endret timestamptz not null default now());
alter table gp.bibliotek enable row level security; revoke all on gp.bibliotek from public, anon, authenticated;
create function public.gp_bib_sok(token text, q text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); begin
  return (select jsonb_build_object('n', (select count(*) from gp.bibliotek), 'treff', coalesce(jsonb_agg(jsonb_build_object('id', x.id, 't', x.t, 'tema', x.tema, 'n', x.n)), '[]'::jsonb)) from (
    select b.id, b.t, b.tema, jsonb_array_length(b.kort) as n from gp.bibliotek b
    where not exists (select 1 from regexp_split_to_table(lower(btrim(left(coalesce(q, ''), 80))), '\s+') o where o <> '' and position(o in lower(b.t || ' ' || b.tema)) = 0) order by b.tema, b.t limit 60) x); end $$;
create function public.gp_bib_hent(token text, id uuid) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); r jsonb; begin
  select jsonb_build_object('id', b.id, 't', b.t, 'tema', b.tema, 'kort', b.kort) into r from gp.bibliotek b where b.id = gp_bib_hent.id;
  if r is null then raise exception 'finnes_ikke'; end if; return r; end $$;
-- Bare den som driver siden, legger ferdige kortstokker i biblioteket
create function public.gp_bib_legg(token text, id uuid, navn text, tema text, kort jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); r uuid; k jsonb; begin
  if not u.admin then raise exception 'ingen_tilgang'; end if;
  if jsonb_typeof(kort) is distinct from 'array' or jsonb_array_length(kort) not between 1 and 2000 then raise exception 'ugyldig'; end if;
  select jsonb_agg(jsonb_build_object('s', left(x->>'s', 2000), 'v', left(x->>'v', 4000)) order by o) into k from jsonb_array_elements(kort) with ordinality as e(x, o) where btrim(coalesce(x->>'s', '')) <> '' and btrim(coalesce(x->>'v', '')) <> '';
  if k is null then raise exception 'ugyldig'; end if;
  insert into gp.bibliotek as b (id, t, tema, kort) values (coalesce(gp_bib_legg.id, gen_random_uuid()), gp.navn(navn, 80), left(btrim(coalesce(gp_bib_legg.tema, '')), 80), k)
    on conflict on constraint bibliotek_pkey do update set t = excluded.t, tema = excluded.tema, kort = excluded.kort, endret = now() returning b.id into r;
  return jsonb_build_object('id', r); end $$;
create function public.gp_bib_slett(token text, id uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); begin
  if not u.admin then raise exception 'ingen_tilgang'; end if;
  delete from gp.bibliotek b where b.id = gp_bib_slett.id; return '{"ok":true}'; end $$;
revoke all on function public.gp_bib_sok(text, text), public.gp_bib_hent(text, uuid), public.gp_bib_legg(text, uuid, text, text, jsonb), public.gp_bib_slett(text, uuid) from public, anon, authenticated;
grant execute on function public.gp_bib_sok(text, text), public.gp_bib_hent(text, uuid), public.gp_bib_legg(text, uuid, text, text, jsonb), public.gp_bib_slett(text, uuid) to anon;

revoke all on all functions in schema gp from public, anon, authenticated;
revoke all on function public.gp_fil_ny(text, text, text, text, text), public.gp_fil_slett(text, text, uuid), public.gp_bytt_brukerpassord(text, text, text), public.gp_bytt_epost(text, text, text), public.gp_logg_ut(text, boolean), public.gp_slett_bruker(text, text), public.gp_mine_data(text), public.gp_statistikk(text), public.gp_melding(text, text, text, text, text) from public, anon, authenticated;
grant execute on function public.gp_fil_ny(text, text, text, text, text), public.gp_fil_slett(text, text, uuid), public.gp_bytt_brukerpassord(text, text, text), public.gp_bytt_epost(text, text, text), public.gp_logg_ut(text, boolean), public.gp_slett_bruker(text, text), public.gp_mine_data(text), public.gp_statistikk(text), public.gp_melding(text, text, text, text, text) to anon;
notify pgrst, 'reload schema';
