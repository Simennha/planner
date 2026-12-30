alter table gp.users add column bekreftet boolean not null default false;
create table gp.koder (usr uuid not null references gp.users on delete cascade, slag text not null check (slag in ('passord', 'bekreft')), hash bytea not null, utloper timestamptz not null, forsok int not null default 0, primary key (usr, slag));
alter table gp.koder enable row level security;

create function gp.epost(e text) returns text language plpgsql immutable set search_path = '' as $$
declare r text := lower(btrim(coalesce(e, ''))); begin
  if r !~ '^[^[:space:]@,;<>"]+@[^[:space:]@,;<>"]+\.[^[:space:]@,;<>".]{2,}$' or length(r) > 200 then raise exception 'ugyldig_epost'; end if;
  return r; end $$;

create function public.gp_intern_kode(slag text, epost text, token text, ip text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users; w text := md5(coalesce(ip, 'ukjent')); hvem text; k text := ''; b int; begin
  if slag = 'bekreft' then u := gp.auth(token); hvem := u.email; if u.bekreftet then return '{"feil":"alt_bekreftet"}'; end if;
  elsif slag = 'passord' then hvem := gp.epost(epost); select * into u from gp.users where lower(email) = hvem;
  else raise exception 'ugyldig'; end if;
  if gp.count_attempts('post', md5(hvem), '1 hour') >= 4 or gp.count_attempts('post_ip', w, '1 hour') >= 20 then return '{"feil":"for_mange"}'; end if;
  insert into gp.attempts (kind, who) values ('post', md5(hvem)), ('post_ip', w);
  if u.id is null then return '{"til":null}'; end if;
  if gp.count_attempts('post_alle', 'alle', '1 day') >= 280 then return '{"feil":"epost_full"}'; end if;
  insert into gp.attempts (kind, who) values ('post_alle', 'alle');
  while length(k) < 6 loop b := get_byte(extensions.gen_random_bytes(1), 0); if b < 250 then k := k || (b % 10)::text; end if; end loop;
  insert into gp.koder as c (usr, slag, hash, utloper) values (u.id, gp_intern_kode.slag, extensions.digest(u.id::text || k, 'sha256'), now() + interval '30 minutes')
    on conflict on constraint koder_pkey do update set hash = excluded.hash, utloper = excluded.utloper, forsok = 0;
  return jsonb_build_object('til', u.email, 'kode', k); end $$;

create function gp.bruk_kode(u uuid, s text, k text) returns boolean language plpgsql set search_path = '' as $$
declare h bytea; begin
  update gp.koder set forsok = forsok + 1 where usr = u and slag = s and utloper > now() and forsok < 5 returning hash into h;
  if h is null or h <> extensions.digest(u::text || regexp_replace(coalesce(k, ''), '\s', '', 'g'), 'sha256') then return false; end if;
  delete from gp.koder where usr = u and slag = s; return true; end $$;

create function public.gp_nytt_passord(epost text, kode text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users; w text := gp.ip(); h text := gp.brukerpassord(passord); begin
  if gp.count_attempts('kodegjett', w, '1 hour') >= 30 then return '{"feil":"for_mange"}'; end if;
  select * into u from gp.users where lower(email) = lower(btrim(epost));
  if u.id is null or not gp.bruk_kode(u.id, 'passord', kode) then
    insert into gp.attempts (kind, who) values ('kodegjett', w); return '{"feil":"feil_kode"}'; end if;
  update gp.users set pass_hash = h, bekreftet = true where id = u.id;
  delete from gp.tokens where usr = u.id;
  return jsonb_build_object('token', gp.ny_token(u.id), 'email', u.email, 'name', u.name); end $$;

create function public.gp_bekreft(token text, kode text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); begin
  if not u.bekreftet and not gp.bruk_kode(u.id, 'bekreft', kode) then return '{"feil":"feil_kode"}'; end if;
  update gp.users set bekreftet = true where id = u.id; return '{"ok":true}'; end $$;

create function public.gp_bytt_epost(token text, epost text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); e text := gp.epost(epost); begin
  if e = u.email then return jsonb_build_object('email', e, 'bekreftet', u.bekreftet); end if;
  if gp.count_attempts('bytt_epost', u.id::text, '1 day') >= 10 then return '{"feil":"for_mange"}'; end if;
  insert into gp.attempts (kind, who) values ('bytt_epost', u.id::text);
  begin update gp.users set email = e, bekreftet = false where id = u.id;
  exception when unique_violation then return '{"feil":"opptatt"}'; end;
  delete from gp.koder where usr = u.id;
  return jsonb_build_object('email', e, 'bekreftet', false); end $$;

create or replace function public.gp_adresser(token text, kode text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  return coalesce((select jsonb_agg(jsonb_build_object('name', x.name, 'email', x.email, 'bekreftet', x.bekreftet, 'person', m.person, 'self', x.id = u.id) order by x.name) from gp.members m join gp.users x on x.id = m.usr where m.plan = p.id), '[]'::jsonb); end $$;

create or replace function public.gp_hjem(token text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); begin
  return jsonb_build_object('name', u.name, 'email', u.email, 'bekreftet', u.bekreftet, 'plans', coalesce((select jsonb_agg(jsonb_build_object('code', p.code, 'title', p.title, 'end', p."end", 'solo', p.solo, 'start', p.start, 'me', m.person,
    'personer', (select jsonb_object_agg(x.id, jsonb_build_object('name', x.name, 'pos', x.pos)) from gp.people x where x.plan = p.id),
    'oppgaver', (select jsonb_object_agg(x.id, x.data - 'desc') from gp.tasks x where x.plan = p.id),
    'people', (select count(*) from gp.people x where x.plan = p.id), 'tasks', (select count(*) from gp.tasks x where x.plan = p.id),
    'done', (select count(*) from gp.tasks x where x.plan = p.id and (x.data->>'done')::boolean)) order by m.joined desc)
    from gp.members m join gp.plans p on p.id = m.plan where m.usr = u.id), '[]'::jsonb)); end $$;

revoke all on function gp.epost(text), gp.bruk_kode(uuid, text, text) from public, anon, authenticated;
revoke all on function public.gp_intern_kode(text, text, text, text), public.gp_nytt_passord(text, text, text), public.gp_bekreft(text, text), public.gp_bytt_epost(text, text) from public, anon, authenticated;
grant execute on function public.gp_intern_kode(text, text, text, text) to service_role;
grant execute on function public.gp_nytt_passord(text, text, text), public.gp_bekreft(text, text), public.gp_bytt_epost(text, text) to anon;
notify pgrst, 'reload schema';
