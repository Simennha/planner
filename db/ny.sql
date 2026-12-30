-- Gruppeplan: soloprosjekt, eiere, e-post og passord, møter med referat
create table gp.tokens (token_hash bytea primary key, usr uuid not null references gp.users on delete cascade, created timestamptz not null default now());
create index on gp.tokens (usr);
alter table gp.tokens enable row level security;
insert into gp.tokens (token_hash, usr) select token_hash, id from gp.users;
create table gp.meetings (plan uuid not null references gp.plans on delete cascade, id text not null, data jsonb not null, primary key (plan, id));
alter table gp.meetings enable row level security;
alter table gp.members add column eier boolean not null default false;
update gp.members m set eier = true from gp.plans p where p.id = m.plan and p.owner = m.usr;
alter table gp.plans add column solo boolean not null default false;
alter table gp.users rename column username to email;
alter table gp.users add column pass_hash text not null;

create or replace function gp.auth(token text) returns gp.users language plpgsql stable set search_path = '' as $$
declare u gp.users; begin
  select x.* into u from gp.users x join gp.tokens t on t.usr = x.id where t.token_hash = extensions.digest(coalesce(token, ''), 'sha256');
  if u.id is null then raise exception 'ingen_bruker'; end if;
  return u; end $$;
create function gp.ny_token(u uuid) returns text language plpgsql set search_path = '' as $$
declare t text := encode(extensions.gen_random_bytes(24), 'hex'); begin
  insert into gp.tokens (token_hash, usr) values (extensions.digest(t, 'sha256'), u); return t; end $$;
create function gp.brukerpassord(p text) returns text language plpgsql set search_path = '' as $$
begin
  if length(coalesce(p, '')) < 8 or octet_length(p) > 72 then raise exception 'svakt_brukerpassord'; end if;
  return extensions.crypt(p, extensions.gen_salt('bf', 10)); end $$;
alter table gp.users drop column token_hash;

drop function public.gp_ny_bruker(text, text);
create function public.gp_ny_bruker(epost text, navn text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare e text := lower(btrim(coalesce(epost, ''))); n text := gp.navn(navn, 30); w text := gp.ip(); i uuid; begin
  if e !~ '^[^[:space:]@,;<>"]+@[^[:space:]@,;<>"]+\.[^[:space:]@,;<>".]{2,}$' or length(e) > 200 then return jsonb_build_object('feil', 'ugyldig_epost'); end if;
  if gp.count_attempts('bruker', w, '1 hour') >= 200 then return jsonb_build_object('feil', 'for_mange'); end if;
  insert into gp.attempts (kind, who) values ('bruker', w);
  delete from gp.attempts where at < now() - interval '2 days';
  begin insert into gp.users (email, name, pass_hash) values (e, n, gp.brukerpassord(passord)) returning id into i;
  exception when unique_violation then return jsonb_build_object('feil', 'opptatt'); end;
  return jsonb_build_object('token', gp.ny_token(i), 'email', e, 'name', n); end $$;

create function public.gp_logg_inn(epost text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare e text := lower(btrim(coalesce(epost, ''))); w text := gp.ip(); u gp.users; k text := md5(e); begin
  if gp.count_attempts('inn', k || w, '1 hour') >= 10 or gp.count_attempts('inn_ip', w, '1 hour') >= 60 or gp.count_attempts('inn_e', k, '1 hour') >= 50 then return jsonb_build_object('feil', 'for_mange'); end if;
  select * into u from gp.users where lower(email) = e;
  if u.id is null or extensions.crypt(coalesce(passord, ''), u.pass_hash) <> u.pass_hash then
    insert into gp.attempts (kind, who) values ('inn', k || w), ('inn_ip', w), ('inn_e', k);
    return jsonb_build_object('feil', 'feil_innlogging'); end if;
  return jsonb_build_object('token', gp.ny_token(u.id), 'email', u.email, 'name', u.name); end $$;

create function public.gp_logg_ut(token text) returns jsonb language plpgsql security definer set search_path = '' as $$
begin delete from gp.tokens t where t.token_hash = extensions.digest(coalesce(token, ''), 'sha256'); return '{"ok":true}'; end $$;

create function public.gp_bytt_brukerpassord(token text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); begin
  update gp.users set pass_hash = gp.brukerpassord(passord) where id = u.id;
  delete from gp.tokens t where t.usr = u.id and t.token_hash <> extensions.digest(token, 'sha256');
  return '{"ok":true}'; end $$;

create or replace function public.gp_bytt_navn(token text, navn text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); n text := gp.navn(navn, 30); begin
  update gp.users set name = n where id = u.id;
  update gp.members m set person = gp.finn_person(m.plan, n) where m.usr = u.id and m.person is null;
  return jsonb_build_object('name', n); end $$;

create function gp.bokstaver(antall int) returns text language plpgsql set search_path = '' as $$
declare k text := ''; b int; begin
  while length(k) < antall loop b := get_byte(extensions.gen_random_bytes(1), 0); if b < 234 then k := k || chr(65 + b % 26); end if; end loop; return k; end $$;
create function gp.sikre_eier(p uuid) returns void language sql set search_path = '' as $$
  update gp.members set eier = true where plan = p and not exists (select 1 from gp.members where plan = p and eier)
    and usr = (select usr from gp.members where plan = p order by joined, usr limit 1) $$;
create function gp.er_eier(p uuid, u uuid) returns boolean language sql stable set search_path = '' as $$ select coalesce((select eier from gp.members where plan = p and usr = u), false) $$;
create function gp.endret(p uuid) returns void language plpgsql set search_path = '' as $$
declare r gp.plans; begin update gp.plans set rev = rev + 1 where id = p returning * into r; if r.id is not null then perform gp.meld(r); end if; end $$;

create or replace function public.gp_nytt_prosjekt(token text, prosjekt jsonb, personer jsonb, oppgaver jsonb, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); alene boolean := coalesce((prosjekt->>'solo')::boolean, false); h text; p gp.plans; k text; i int; begin
  if not alene then h := gp.passord(passord); end if;
  if gp.count_attempts('prosjekt', u.id::text, '1 day') >= 30 or gp.count_attempts('prosjekt_ip', gp.ip(), '1 day') >= 300 then return jsonb_build_object('feil', 'for_mange'); end if;
  if jsonb_array_length(personer) not between 1 and (case when alene then 1 else 30 end) or jsonb_array_length(oppgaver) > 500 then raise exception 'for_stort'; end if;
  insert into gp.attempts (kind, who) values ('prosjekt', u.id::text), ('prosjekt_ip', gp.ip());
  for i in 1..50 loop k := gp.bokstaver(5); exit when not exists (select 1 from gp.plans where code = k); end loop;
  insert into gp.plans (code, title, start, "end", pass_hash, solo) values (k, gp.navn(prosjekt->>'title', 80), (prosjekt->>'start')::date, nullif(prosjekt->>'end', '')::date, h, alene) returning * into p;
  insert into gp.people (plan, id, name, pos) select p.id, left(x->>'id', 40), gp.navn(x->>'name', 30), (x->>'pos')::float8 from jsonb_array_elements(personer) x;
  insert into gp.tasks (plan, id, data) select p.id, left(x->>'id', 40), gp.oppgave(x) from jsonb_array_elements(oppgaver) x;
  if exists (select 1 from gp.tasks t where t.plan = p.id and not exists (select 1 from gp.people x where x.plan = p.id and x.id = t.data->>'who')) then raise exception 'person_finnes_ikke'; end if;
  insert into gp.members (plan, usr, person, eier) values (p.id, u.id, case when alene then personer->0->>'id' else gp.finn_person(p.id, u.name) end, true);
  return jsonb_build_object('code', k); end $$;
drop function if exists gp.gp_nytt_prosjekt(text, jsonb, jsonb, jsonb);

create or replace function public.gp_bli_med(token text, kode text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); w text := gp.ip(); k text := upper(btrim(coalesce(kode, ''))); p gp.plans; begin
  select * into p from gp.plans where code = k;
  if p.id is not null and exists (select 1 from gp.members m where m.plan = p.id and m.usr = u.id) then return jsonb_build_object('code', p.code); end if;
  if gp.count_attempts('kode', u.id::text, '1 hour') >= 10 or gp.count_attempts('kode', w, '1 hour') >= 60 or gp.count_attempts('kode_p', k, '1 hour') >= 100 then return jsonb_build_object('feil', 'for_mange'); end if;
  if btrim(coalesce(passord, '')) = '' then return jsonb_build_object('feil', 'trenger_passord'); end if;
  if p.id is null or p.solo or p.pass_hash is null or extensions.crypt(btrim(passord), p.pass_hash) <> p.pass_hash then
    insert into gp.attempts (kind, who) values ('kode', u.id::text), ('kode', w), ('kode_p', left(k, 10));
    return jsonb_build_object('feil', 'feil_id_passord'); end if;
  insert into gp.members (plan, usr, person) values (p.id, u.id, gp.finn_person(p.id, u.name)) on conflict do nothing;
  perform gp.endret(p.id); return jsonb_build_object('code', p.code); end $$;

create or replace function public.gp_sett_passord(token text, kode text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  if not gp.er_eier(p.id, u.id) then raise exception 'bare_eier'; end if;
  update gp.plans set pass_hash = gp.passord(passord), solo = false where id = p.id; return '{"ok":true}'; end $$;

create or replace function public.gp_hent(token text, kode text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); e boolean := gp.er_eier(p.id, u.id); begin
  return jsonb_build_object('rev', p.rev, 'channel', p.channel, 'me', (select person from gp.members where plan = p.id and usr = u.id), 'owner', e, 'solo', p.solo,
    'members', case when e and not p.solo then (select jsonb_agg(jsonb_build_object('id', m.usr, 'name', x.name, 'email', x.email, 'owner', m.eier, 'self', m.usr = u.id) order by m.joined, x.email) from gp.members m join gp.users x on x.id = m.usr where m.plan = p.id) else '[]'::jsonb end,
    'plan', jsonb_build_object('title', p.title, 'start', p.start, 'end', coalesce(p."end"::text, '')),
    'people', coalesce((select jsonb_object_agg(id, jsonb_build_object('name', name, 'pos', pos)) from gp.people where plan = p.id), '{}'::jsonb),
    'tasks', coalesce((select jsonb_object_agg(id, data) from gp.tasks where plan = p.id), '{}'::jsonb),
    'meetings', coalesce((select jsonb_object_agg(id, data) from gp.meetings where plan = p.id), '{}'::jsonb)); end $$;

create function public.gp_adresser(token text, kode text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  return coalesce((select jsonb_agg(jsonb_build_object('name', x.name, 'email', x.email, 'person', m.person, 'self', x.id = u.id) order by x.name) from gp.members m join gp.users x on x.id = m.usr where m.plan = p.id), '[]'::jsonb); end $$;

create function gp.mote(d jsonb) returns jsonb language plpgsql stable set search_path = '' as $$
begin
  if coalesce(d->>'at', '') !~ '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$' or coalesce((d->>'mins')::int, 0) not between 5 and 1440 then raise exception 'ugyldig_mote'; end if;
  perform (d->>'at')::timestamp;
  if length(d->>'notes') > 60000 or length(d->>'agenda') > 5000 or (jsonb_typeof(d->'present') = 'array' and jsonb_array_length(d->'present') > 60) then raise exception 'for_langt'; end if;
  return jsonb_build_object('title', gp.navn(d->>'title', 80), 'at', d->>'at', 'mins', (d->>'mins')::int, 'place', left(coalesce(d->>'place', ''), 200),
    'agenda', coalesce(d->>'agenda', ''), 'notes', coalesce(d->>'notes', ''),
    'present', case when jsonb_typeof(d->'present') = 'array' then (select coalesce(jsonb_agg(left(x, 40)), '[]'::jsonb) from jsonb_array_elements_text(d->'present') x) else '[]'::jsonb end); end $$;

create or replace function public.gp_lagre(token text, kode text, endringer jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare p gp.plans := gp.plan(token, kode); e jsonb; d jsonb; k text; o jsonb; f jsonb := '{}'; begin
  if jsonb_array_length(endringer) not between 1 and 200 then raise exception 'for_stort'; end if;
  perform 1 from gp.plans where id = p.id for update;
  for e in select * from jsonb_array_elements(endringer) loop
    d := nullif(e->'data', 'null'::jsonb); k := left(e->>'id', 40);
    if e->>'c' = 'tasks' then
      if d is null then delete from gp.tasks where plan = p.id and id = k;
      else insert into gp.tasks values (p.id, k, gp.oppgave(d)) on conflict (plan, id) do update set data = excluded.data; end if;
    elsif e->>'c' = 'meetings' then
      if d is null then delete from gp.meetings where plan = p.id and id = k;
      else
        o := null; select data into o from gp.meetings where plan = p.id and id = k;
        if o is null and not d ? 'at' then raise exception 'mote_slettet'; end if;
        if o is not null and d ? 'notes0' and o->>'notes' <> d->>'notes0' and o->>'notes' <> d->>'notes' then
          d := jsonb_set(d, '{notes}', to_jsonb((o->>'notes') || E'\n\n[Skrevet samtidig av en annen]\n' || (d->>'notes'))); f := f || jsonb_build_object(k, d->>'notes'); end if;
        insert into gp.meetings values (p.id, k, gp.mote(coalesce(o, '{}'::jsonb) || d)) on conflict (plan, id) do update set data = excluded.data;
      end if;
    elsif e->>'c' = 'people' then
      if d is null then
        if exists (select 1 from gp.tasks where plan = p.id and data->>'who' = k) then raise exception 'har_oppgaver'; end if;
        delete from gp.people where plan = p.id and id = k; update gp.members set person = null where plan = p.id and person = k;
      else insert into gp.people values (p.id, k, gp.navn(d->>'name', 30), (d->>'pos')::float8) on conflict (plan, id) do update set name = excluded.name, pos = excluded.pos; end if;
    elsif e->>'c' = 'plan' and d is not null then
      update gp.plans set title = gp.navn(d->>'title', 80), start = (d->>'start')::date, "end" = nullif(d->>'end', '')::date where id = p.id;
    else raise exception 'ugyldig'; end if;
  end loop;
  if (select count(*) from gp.tasks where plan = p.id) > 500 or (select count(*) from gp.people where plan = p.id) > 30 or (select count(*) from gp.meetings where plan = p.id) > 200 then raise exception 'for_stort'; end if;
  if exists (select 1 from gp.tasks t where t.plan = p.id and not exists (select 1 from gp.people x where x.plan = p.id and x.id = t.data->>'who')) then raise exception 'person_finnes_ikke'; end if;
  update gp.plans set rev = rev + 1 where id = p.id returning * into p;
  perform gp.meld(p); return jsonb_build_object('rev', p.rev, 'flettet', f); end $$;

create or replace function public.gp_hjem(token text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); begin
  return jsonb_build_object('name', u.name, 'email', u.email, 'plans', coalesce((select jsonb_agg(jsonb_build_object('code', p.code, 'title', p.title, 'end', p."end", 'solo', p.solo, 'start', p.start, 'me', m.person,
    'personer', (select jsonb_object_agg(x.id, jsonb_build_object('name', x.name, 'pos', x.pos)) from gp.people x where x.plan = p.id),
    'oppgaver', (select jsonb_object_agg(x.id, x.data - 'desc') from gp.tasks x where x.plan = p.id),
    'people', (select count(*) from gp.people x where x.plan = p.id), 'tasks', (select count(*) from gp.tasks x where x.plan = p.id),
    'done', (select count(*) from gp.tasks x where x.plan = p.id and (x.data->>'done')::boolean)) order by m.joined desc)
    from gp.members m join gp.plans p on p.id = m.plan where m.usr = u.id), '[]'::jsonb)); end $$;

create function public.gp_medlem(token text, kode text, bruker uuid, handling text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  if not gp.er_eier(p.id, u.id) then raise exception 'bare_eier'; end if;
  if handling = 'fjern' and bruker <> u.id then delete from gp.members where plan = p.id and usr = bruker;
  elsif handling in ('eier', 'ikke_eier') then update gp.members set eier = (handling = 'eier') where plan = p.id and usr = bruker;
  else raise exception 'ugyldig'; end if;
  if not exists (select 1 from gp.members where plan = p.id and eier) then raise exception 'siste_eier'; end if;
  perform gp.endret(p.id); return '{"ok":true}'; end $$;

create or replace function public.gp_forlat(token text, kode text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  delete from gp.members m where m.plan = p.id and m.usr = u.id;
  delete from gp.plans x where x.id = p.id and not exists (select 1 from gp.members m where m.plan = p.id);
  perform gp.sikre_eier(p.id); perform gp.endret(p.id); return '{"ok":true}'; end $$;

create or replace function public.gp_slett_prosjekt(token text, kode text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  if not gp.er_eier(p.id, u.id) then raise exception 'bare_eier'; end if;
  delete from gp.plans where id = p.id; p.rev := p.rev + 1; perform gp.meld(p); return '{"ok":true}'; end $$;

create or replace function public.gp_slett_bruker(token text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); r uuid[]; x uuid; begin
  select array_agg(plan) into r from gp.members where usr = u.id;
  delete from gp.users where id = u.id;
  foreach x in array coalesce(r, '{}') loop
    if exists (select 1 from gp.members where plan = x) then perform gp.sikre_eier(x); perform gp.endret(x); else delete from gp.plans where id = x; end if;
  end loop; return '{"ok":true}'; end $$;

alter table gp.plans drop column owner;
revoke all on all functions in schema gp from public, anon, authenticated;
do $$ declare f record; begin
  for f in select oid::regprocedure as s from pg_proc where pronamespace = 'public'::regnamespace and proname like 'gp\_%' loop
    execute format('revoke all on function %s from public, authenticated', f.s); execute format('grant execute on function %s to anon', f.s);
  end loop; end $$;
notify pgrst, 'reload schema';
