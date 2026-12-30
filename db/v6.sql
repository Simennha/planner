alter table gp.users alter column email drop not null, alter column pass_hash drop not null, add column gjest boolean not null default false;
alter table gp.users add constraint gjest_uten_konto check (gjest = (email is null) and gjest = (pass_hash is null));
alter table gp.people add column orig text, add column fra date;
alter table gp.plans add column gjest_lenke text unique, add column helg boolean not null default false;
alter table gp.members add column sett bigint not null default 0;
create unique index en_per_person on gp.members (plan, person) where person is not null;
create table gp.logg (id bigint generated always as identity primary key, plan uuid not null references gp.plans on delete cascade, usr uuid not null, hvem text not null, tekst text not null, at timestamptz not null default now());
create index on gp.logg (plan, id);
alter table gp.logg enable row level security;

-- Ledige personer vises i firkantparenteser, så ingen bruker kan ha dem i navnet sitt
create function gp.brukernavn() returns trigger language plpgsql set search_path = '' as $$
begin if new.name ~ '[][]' then raise exception 'ugyldig_navn'; end if; return new; end $$;
create trigger brukernavn before insert or update of name on gp.users for each row execute function gp.brukernavn();
create function gp.personnavn() returns trigger language plpgsql set search_path = '' as $$
begin new.name := coalesce(nullif(btrim(translate(new.name, '[]', '')), ''), 'Person'); return new; end $$;
create trigger personnavn before insert or update of name on gp.people for each row execute function gp.personnavn();
create function gp.vist(p uuid, k text) returns text language sql stable set search_path = '' as $$
  select case when exists (select 1 from gp.members m where m.plan = p and m.person = k) then x.name else '[' || x.name || ']' end from gp.people x where x.plan = p and x.id = k $$;

create function gp.medlem_person() returns trigger language plpgsql set search_path = '' as $$
begin
  if tg_op <> 'INSERT' and old.person is not null and (tg_op = 'DELETE' or new.person is distinct from old.person) then
    update gp.people set name = coalesce(orig, name), orig = null where plan = old.plan and id = old.person; end if;
  if tg_op <> 'DELETE' and new.person is not null and (tg_op = 'INSERT' or new.person is distinct from old.person) then
    update gp.people set orig = name, name = (select u.name from gp.users u where u.id = new.usr) where plan = new.plan and id = new.person; end if;
  if tg_op = 'DELETE' then delete from gp.users where id = old.usr and gjest; end if;
  return null; end $$;
create trigger medlem_person after insert or update of person or delete on gp.members for each row execute function gp.medlem_person();

create function gp.bruker(token text) returns gp.users language plpgsql stable set search_path = '' as $$
declare u gp.users := gp.auth(token); begin if u.gjest then raise exception 'bare_bruker'; end if; return u; end $$;
create function gp.er_leder(p uuid, u uuid) returns boolean language sql stable set search_path = '' as $$ select gp.er_eier(p, u) and (select count(*) from gp.people where plan = p) > 2 $$;
create function gp.loggfor(p uuid, u uuid, t text) returns void language plpgsql set search_path = '' as $$
begin
  delete from gp.logg where plan = p and ((usr = u and tekst = t and at > now() - interval '12 hours') or at < now() - interval '60 days');
  insert into gp.logg (plan, usr, hvem, tekst) select p, u, x.name, left(t, 300) from gp.users x where x.id = u; end $$;
create or replace function gp.finn_person(p uuid, navn text) returns text language sql stable set search_path = '' as $$
  select case when count(*) = 1 then min(x.id) end from gp.people x where x.plan = p and lower(btrim(x.name)) = lower(btrim(navn))
    and not exists (select 1 from gp.members m where m.plan = p and m.person = x.id) $$;
create or replace function gp.sikre_eier(p uuid) returns void language plpgsql set search_path = '' as $$
begin
  if not exists (select 1 from gp.members m join gp.users x on x.id = m.usr where m.plan = p and not x.gjest) then delete from gp.plans where id = p; return; end if;
  update gp.members set eier = true where plan = p and not exists (select 1 from gp.members where plan = p and eier)
    and usr = (select m.usr from gp.members m join gp.users x on x.id = m.usr where m.plan = p and not x.gjest order by m.joined, m.usr limit 1); end $$;

create function gp.velg_person(p uuid, u uuid, person text) returns text language plpgsql set search_path = '' as $$
declare k text := person; begin
  perform 1 from gp.plans where id = p for update;
  if person = '+' then
    if exists (select 1 from gp.people x where x.plan = p and not exists (select 1 from gp.members m where m.plan = p and m.person = x.id)) then raise exception 'ledig_finnes'; end if;
    if (select count(*) from gp.people where plan = p) >= 30 then raise exception 'for_stort'; end if;
    k := 'm' || encode(extensions.gen_random_bytes(5), 'hex');
    insert into gp.people (plan, id, name, pos, fra) select p, k, x.name, coalesce((select max(pos) from gp.people where plan = p), 0) + 1, (now() at time zone 'Europe/Oslo')::date from gp.users x where x.id = u;
  elsif not exists (select 1 from gp.people x where x.plan = p and x.id = k) then raise exception 'person_finnes_ikke';
  elsif exists (select 1 from gp.members m where m.plan = p and m.person = k and m.usr <> u) then raise exception 'opptatt_person'; end if;
  return k; end $$;

create or replace function public.gp_jeg_er(token text, kode text, person text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); k text := gp.velg_person(p.id, u.id, person); begin
  update gp.members m set person = k where m.plan = p.id and m.usr = u.id;
  perform gp.endret(p.id); return jsonb_build_object('person', k); end $$;

create function gp.finn_lenke(lenke text) returns gp.plans language plpgsql set search_path = '' as $$
declare p gp.plans; w text := gp.ip(); begin
  if gp.count_attempts('lenke', w, '1 hour') >= 60 then return null; end if;
  select * into p from gp.plans where gjest_lenke = lenke and not solo;
  if p.id is null then insert into gp.attempts (kind, who) values ('lenke', w); end if;
  return p; end $$;

create function public.gp_gjest_se(lenke text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare p gp.plans := gp.finn_lenke(lenke); begin
  if p.id is null then return '{"feil":"ugyldig_lenke"}'; end if;
  return jsonb_build_object('title', p.title, 'personer', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'name', x.name) order by x.pos, x.id) from gp.people x where x.plan = p.id and not exists (select 1 from gp.members m where m.plan = p.id and m.person = x.id)), '[]'::jsonb)); end $$;

create function public.gp_gjest_inn(lenke text, person text, navn text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare n text := gp.navn(navn, 30); p gp.plans := gp.finn_lenke(lenke); w text := gp.ip(); i uuid; k text; begin
  if p.id is null then return '{"feil":"ugyldig_lenke"}'; end if;
  if gp.count_attempts('gjest', w, '1 hour') >= 60 then return '{"feil":"for_mange"}'; end if;
  insert into gp.attempts (kind, who) values ('gjest', w);
  insert into gp.users (name, gjest) values (n, true) returning id into i;
  k := gp.velg_person(p.id, i, person);
  insert into gp.members (plan, usr, person, sett) values (p.id, i, k, coalesce((select max(id) from gp.logg where plan = p.id), 0));
  perform gp.loggfor(p.id, i, 'ble med som gjest'); perform gp.endret(p.id);
  return jsonb_build_object('token', gp.ny_token(i), 'name', n, 'gjest', true, 'kode', p.code); end $$;

create function public.gp_bli_med_lenke(token text, lenke text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); p gp.plans := gp.finn_lenke(lenke); begin
  if p.id is null then return '{"feil":"ugyldig_lenke"}'; end if;
  if not exists (select 1 from gp.members where plan = p.id and usr = u.id) then
    insert into gp.members (plan, usr, person, sett) values (p.id, u.id, gp.finn_person(p.id, u.name), coalesce((select max(id) from gp.logg where plan = p.id), 0));
    perform gp.loggfor(p.id, u.id, 'ble med i prosjektet'); perform gp.endret(p.id); end if;
  return jsonb_build_object('code', p.code); end $$;

create function public.gp_gjestelenke(token text, kode text, ny boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); p gp.plans := gp.plan(token, kode); begin
  if p.solo then raise exception 'ugyldig'; end if;
  if ny and not gp.er_eier(p.id, u.id) then raise exception 'bare_eier'; end if;
  if ny or p.gjest_lenke is null then update gp.plans set gjest_lenke = encode(extensions.gen_random_bytes(12), 'hex') where id = p.id returning * into p; end if;
  return jsonb_build_object('lenke', p.gjest_lenke); end $$;

create function public.gp_gjest_til_bruker(token text, epost text, navn text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); e text := gp.epost(epost); n text := gp.navn(navn, 30); h text := gp.brukerpassord(passord); begin
  if not u.gjest then raise exception 'ugyldig'; end if;
  begin update gp.users set email = e, name = n, pass_hash = h, gjest = false where id = u.id;
  exception when unique_violation then return '{"feil":"opptatt"}'; end;
  update gp.people x set name = n from gp.members m where m.usr = u.id and x.plan = m.plan and x.id = m.person;
  perform gp.endret(m.plan) from gp.members m where m.usr = u.id;
  return jsonb_build_object('email', e, 'name', n); end $$;

create function public.gp_sett(token text, kode text, til bigint) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  update gp.members set sett = greatest(sett, til) where plan = p.id and usr = u.id; return '{"ok":true}'; end $$;

create or replace function public.gp_bytt_navn(token text, navn text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); n text := gp.navn(navn, 30); begin
  update gp.users set name = n where id = u.id;
  update gp.people x set name = n from gp.members m where m.usr = u.id and x.plan = m.plan and x.id = m.person;
  update gp.members m set person = gp.finn_person(m.plan, n) where m.usr = u.id and m.person is null;
  perform gp.endret(m.plan) from gp.members m where m.usr = u.id;
  return jsonb_build_object('name', n); end $$;

create or replace function public.gp_nytt_prosjekt(token text, prosjekt jsonb, personer jsonb, oppgaver jsonb, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); alene boolean := coalesce((prosjekt->>'solo')::boolean, false); h text; p gp.plans; k text; i int; begin
  if not alene then h := gp.passord(passord); end if;
  if gp.count_attempts('prosjekt', u.id::text, '1 day') >= 30 or gp.count_attempts('prosjekt_ip', gp.ip(), '1 day') >= 300 then return jsonb_build_object('feil', 'for_mange'); end if;
  if jsonb_array_length(personer) not between 1 and (case when alene then 1 else 30 end) or jsonb_array_length(oppgaver) > 500 then raise exception 'for_stort'; end if;
  insert into gp.attempts (kind, who) values ('prosjekt', u.id::text), ('prosjekt_ip', gp.ip());
  for i in 1..50 loop k := gp.bokstaver(5); exit when not exists (select 1 from gp.plans where code = k); end loop;
  insert into gp.plans (code, title, start, "end", pass_hash, solo, helg) values (k, gp.navn(prosjekt->>'title', 80), (prosjekt->>'start')::date, nullif(prosjekt->>'end', '')::date, h, alene, coalesce((prosjekt->>'helg')::boolean, false)) returning * into p;
  insert into gp.people (plan, id, name, pos) select p.id, left(x->>'id', 40), gp.navn(x->>'name', 30), (x->>'pos')::float8 from jsonb_array_elements(personer) x;
  insert into gp.tasks (plan, id, data) select p.id, left(x->>'id', 40), gp.oppgave(x) from jsonb_array_elements(oppgaver) x;
  if exists (select 1 from gp.tasks t where t.plan = p.id and not exists (select 1 from gp.people x where x.plan = p.id and x.id = t.data->>'who')) then raise exception 'person_finnes_ikke'; end if;
  insert into gp.members (plan, usr, person, eier) values (p.id, u.id, case when alene then personer->0->>'id' else gp.finn_person(p.id, u.name) end, true);
  return jsonb_build_object('code', k); end $$;

create or replace function public.gp_bli_med(token text, kode text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); w text := gp.ip(); k text := upper(btrim(coalesce(kode, ''))); p gp.plans; begin
  select * into p from gp.plans where code = k;
  if p.id is not null and exists (select 1 from gp.members m where m.plan = p.id and m.usr = u.id) then return jsonb_build_object('code', p.code); end if;
  if gp.count_attempts('kode', u.id::text, '1 hour') >= 10 or gp.count_attempts('kode', w, '1 hour') >= 60 or gp.count_attempts('kode_p', k, '1 hour') >= 100 then return jsonb_build_object('feil', 'for_mange'); end if;
  if coalesce(passord, '') = '' then return jsonb_build_object('feil', 'trenger_passord'); end if;
  if p.id is null or p.solo or p.pass_hash is null or extensions.crypt(passord, p.pass_hash) <> p.pass_hash then
    insert into gp.attempts (kind, who) values ('kode', u.id::text), ('kode', w), ('kode_p', left(k, 10));
    return jsonb_build_object('feil', 'feil_id_passord'); end if;
  perform 1 from gp.plans where id = p.id for update;
  insert into gp.members (plan, usr, person, sett) values (p.id, u.id, gp.finn_person(p.id, u.name), coalesce((select max(id) from gp.logg where plan = p.id), 0)) on conflict (plan, usr) do nothing;
  perform gp.loggfor(p.id, u.id, 'ble med i prosjektet'); perform gp.endret(p.id); return jsonb_build_object('code', p.code); end $$;

-- Prosjektpassord: ingen krav, bare at det ikke er tomt
create or replace function gp.passord(p text) returns text language plpgsql set search_path = '' as $$
begin if coalesce(p, '') = '' or length(p) > 200 then raise exception 'svakt_passord'; end if; return extensions.crypt(p, extensions.gen_salt('bf', 9)); end $$;

create or replace function public.gp_sett_passord(token text, kode text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  if not gp.er_eier(p.id, u.id) then raise exception 'bare_eier'; end if;
  update gp.plans set pass_hash = gp.passord(passord), solo = false, gjest_lenke = null where id = p.id; return '{"ok":true}'; end $$;

create or replace function public.gp_adresser(token text, kode text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); p gp.plans := gp.plan(token, kode); begin
  return coalesce((select jsonb_agg(jsonb_build_object('name', x.name, 'email', x.email, 'bekreftet', x.bekreftet, 'person', m.person, 'self', x.id = u.id) order by x.name) from gp.members m join gp.users x on x.id = m.usr where m.plan = p.id and not x.gjest), '[]'::jsonb); end $$;

create function gp.personer(p uuid) returns jsonb language sql stable set search_path = '' as $$
  select coalesce(jsonb_object_agg(x.id, jsonb_build_object('name', x.name, 'pos', x.pos, 'fra', coalesce(x.fra::text, ''), 'tatt', m.usr is not null, 'gjest', coalesce(b.gjest, false),
    'leder', coalesce(m.eier, false) and (select count(*) from gp.people where plan = p) > 2)), '{}'::jsonb)
  from gp.people x left join gp.members m on m.plan = p and m.person = x.id left join gp.users b on b.id = m.usr where x.plan = p $$;

create or replace function public.gp_hent(token text, kode text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); m gp.members; begin
  select * into m from gp.members where plan = p.id and usr = u.id;
  return jsonb_build_object('rev', p.rev, 'channel', p.channel, 'me', m.person, 'owner', m.eier, 'solo', p.solo,
    'nytt', coalesce((select jsonb_agg(y order by y.id desc) from (select l.id, l.hvem, l.tekst, l.at from gp.logg l where l.plan = p.id and l.id > m.sett and l.usr <> u.id order by l.id desc limit 50) y), '[]'::jsonb),
    'members', case when m.eier and not p.solo then (select jsonb_agg(jsonb_build_object('id', q.usr, 'name', x.name, 'email', x.email, 'gjest', x.gjest, 'person', q.person, 'owner', q.eier, 'self', q.usr = u.id) order by q.joined, x.name) from gp.members q join gp.users x on x.id = q.usr where q.plan = p.id) else '[]'::jsonb end,
    'plan', jsonb_build_object('title', p.title, 'start', p.start, 'end', coalesce(p."end"::text, ''), 'helg', p.helg),
    'people', gp.personer(p.id), 'finn', (select gp.finn_data(q, u.id) from gp.finn q where q.plan = p.id),
    'tasks', coalesce((select jsonb_object_agg(id, data) from gp.tasks where plan = p.id), '{}'::jsonb),
    'meetings', coalesce((select jsonb_object_agg(id, data) from gp.meetings where plan = p.id), '{}'::jsonb)); end $$;

create or replace function public.gp_hjem(token text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); begin
  return jsonb_build_object('name', u.name, 'email', u.email, 'bekreftet', u.bekreftet,
    'avtaler', coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'title', q.title, 'valgt', q.valgt, 'fra', q.dager[1], 'til', q.dager[cardinality(q.dager)], 'svar', (select count(*) from gp.finn_svar x where x.finn = q.id)) order by q.created desc)
      from gp.finn q where q.plan is null and (q.eier = u.id or exists (select 1 from gp.finn_svar x where x.finn = q.id and x.usr = u.id))), '[]'::jsonb), 'plans', coalesce((select jsonb_agg(jsonb_build_object('code', p.code, 'title', p.title, 'end', p."end", 'solo', p.solo, 'start', p.start, 'helg', p.helg, 'me', m.person,
    'nytt', (select count(*) from gp.logg l where l.plan = p.id and l.id > m.sett and l.usr <> u.id),
    'personer', gp.personer(p.id), 'oppgaver', (select jsonb_object_agg(x.id, x.data - 'desc') from gp.tasks x where x.plan = p.id),
    'people', (select count(*) from gp.people x where x.plan = p.id), 'tasks', (select count(*) from gp.tasks x where x.plan = p.id),
    'done', (select count(*) from gp.tasks x where x.plan = p.id and (x.data->>'done')::boolean)) order by m.joined desc)
    from gp.members m join gp.plans p on p.id = m.plan where m.usr = u.id), '[]'::jsonb)); end $$;

create or replace function public.gp_medlem(token text, kode text, bruker uuid, handling text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  if not gp.er_eier(p.id, u.id) then raise exception 'bare_eier'; end if;
  if handling = 'fjern' and bruker <> u.id then delete from gp.members where plan = p.id and usr = bruker; update gp.plans set gjest_lenke = null where id = p.id;
  elsif handling = 'eier' and exists (select 1 from gp.users where id = bruker and gjest) then raise exception 'bare_bruker';
  elsif handling in ('eier', 'ikke_eier') then update gp.members set eier = (handling = 'eier') where plan = p.id and usr = bruker;
  else raise exception 'ugyldig'; end if;
  if not exists (select 1 from gp.members where plan = p.id and eier) then raise exception 'siste_eier'; end if;
  perform gp.endret(p.id); return '{"ok":true}'; end $$;

create or replace function public.gp_lagre(token text, kode text, endringer jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); e jsonb; d jsonb; k text; o jsonb; f jsonb := '{}'; meg text; leder boolean := gp.er_leder(p.id, u.id); fra text; til text; t text; begin
  if jsonb_array_length(endringer) not between 1 and 200 then raise exception 'for_stort'; end if;
  perform 1 from gp.plans where id = p.id for update;
  select person into meg from gp.members where plan = p.id and usr = u.id;
  for e in select * from jsonb_array_elements(endringer) loop
    d := nullif(e->'data', 'null'::jsonb); k := left(e->>'id', 40); o := null;
    if e->>'c' = 'tasks' then
      select data into o from gp.tasks where plan = p.id and id = k;
      if d is null then
        delete from gp.tasks where plan = p.id and id = k;
        if o is not null then perform gp.loggfor(p.id, u.id, 'slettet «' || (o->>'title') || '»'); end if;
      else
        d := gp.oppgave(d); t := '«' || (d->>'title') || '»';
        til := gp.vist(p.id, d->>'who');
        if o is not null and o->>'who' <> d->>'who' and not leder and o->>'who' is distinct from meg and d->>'who' is distinct from meg then raise exception 'bare_leder'; end if;
        insert into gp.tasks values (p.id, k, d) on conflict (plan, id) do update set data = excluded.data;
        if o is null then perform gp.loggfor(p.id, u.id, 'la til ' || t);
        else
          fra := gp.vist(p.id, o->>'who');
          if o->>'who' <> d->>'who' then perform gp.loggfor(p.id, u.id, case when d->>'who' = meg then 'tok over ' || t || ' fra ' || coalesce(fra, 'noen') else 'flyttet ' || t || ' fra ' || coalesce(fra, 'noen') || ' til ' || coalesce(til, 'noen') end); end if;
          if o->>'done' <> d->>'done' then perform gp.loggfor(p.id, u.id, case when (d->>'done')::boolean then 'ble ferdig med ' || t else 'åpnet ' || t || ' igjen' end); end if;
          if o->>'days' <> d->>'days' then perform gp.loggfor(p.id, u.id, 'endret ' || t || ' til ' || (d->>'days') || case when d->>'days' = '1' then ' dag' else ' dager' end); end if;
          if coalesce(o->>'due', '') <> d->>'due' then perform gp.loggfor(p.id, u.id, 'endret fristen på ' || t); end if;
          if o->>'title' <> d->>'title' then perform gp.loggfor(p.id, u.id, 'ga «' || (o->>'title') || '» navnet ' || t); end if;
        end if;
      end if;
    elsif e->>'c' = 'meetings' then
      select data into o from gp.meetings where plan = p.id and id = k;
      if d is null then
        delete from gp.meetings where plan = p.id and id = k;
        if o is not null then perform gp.loggfor(p.id, u.id, 'slettet møtet «' || (o->>'title') || '»'); end if;
      else
        if o is null and not d ? 'at' then raise exception 'mote_slettet'; end if;
        if o is not null and d ? 'notes0' and o->>'notes' <> d->>'notes0' and o->>'notes' <> d->>'notes' then
          d := jsonb_set(d, '{notes}', to_jsonb((o->>'notes') || E'\n\n[Skrevet samtidig av en annen]\n' || (d->>'notes'))); f := f || jsonb_build_object(k, d->>'notes'); end if;
        d := gp.mote(coalesce(o, '{}'::jsonb) || d); t := '«' || (d->>'title') || '»';
        insert into gp.meetings values (p.id, k, d) on conflict (plan, id) do update set data = excluded.data;
        if o is null then perform gp.loggfor(p.id, u.id, 'la inn møtet ' || t);
        else
          if o->>'at' <> d->>'at' or o->>'place' <> d->>'place' or o->>'mins' <> d->>'mins' then perform gp.loggfor(p.id, u.id, 'endret tid eller sted for ' || t); end if;
          if o->>'notes' <> d->>'notes' then perform gp.loggfor(p.id, u.id, 'skrev i referatet fra ' || t); end if;
        end if;
      end if;
    elsif not gp.er_eier(p.id, u.id) then raise exception 'bare_eier';
    elsif e->>'c' = 'people' then
      if d is null then
        if exists (select 1 from gp.tasks where plan = p.id and data->>'who' = k) then raise exception 'har_oppgaver'; end if;
        if exists (select 1 from gp.members where plan = p.id and person = k) then raise exception 'opptatt_person'; end if;
        delete from gp.people where plan = p.id and id = k;
      else insert into gp.people as x (plan, id, name, pos) values (p.id, k, gp.navn(d->>'name', 30), (d->>'pos')::float8)
        on conflict (plan, id) do update set pos = excluded.pos, name = case when exists (select 1 from gp.members m where m.plan = p.id and m.person = k) then x.name else excluded.name end; end if;
    elsif e->>'c' = 'plan' and d is not null then
      update gp.plans set title = gp.navn(d->>'title', 80), start = (d->>'start')::date, "end" = nullif(d->>'end', '')::date, helg = coalesce((d->>'helg')::boolean, helg) where id = p.id;
      if p.start <> (d->>'start')::date or p."end" is distinct from nullif(d->>'end', '')::date then perform gp.loggfor(p.id, u.id, 'endret datoene for prosjektet'); end if;
    else raise exception 'ugyldig'; end if;
  end loop;
  if (select count(*) from gp.tasks where plan = p.id) > 500 or (select count(*) from gp.people where plan = p.id) > 30 or (select count(*) from gp.meetings where plan = p.id) > 200 then raise exception 'for_stort'; end if;
  if exists (select 1 from gp.tasks t where t.plan = p.id and not exists (select 1 from gp.people x where x.plan = p.id and x.id = t.data->>'who')) then raise exception 'person_finnes_ikke'; end if;
  update gp.plans set rev = rev + 1 where id = p.id returning * into p;
  perform gp.meld(p); return jsonb_build_object('rev', p.rev, 'flettet', f); end $$;

create or replace function public.gp_forlat(token text, kode text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  perform gp.loggfor(p.id, u.id, 'forlot prosjektet');
  delete from gp.members m where m.plan = p.id and m.usr = u.id;
  perform gp.sikre_eier(p.id); perform gp.endret(p.id); return '{"ok":true}'; end $$;
create or replace function public.gp_slett_bruker(token text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); r uuid[]; x uuid; begin
  select array_agg(plan) into r from gp.members where usr = u.id;
  delete from gp.users where id = u.id;
  foreach x in array coalesce(r, '{}') loop perform gp.sikre_eier(x); perform gp.endret(x); end loop; return '{"ok":true}'; end $$;

-- Møteplanlegger: i et prosjekt, eller frittstående med lenke
create table gp.finn (id text primary key, plan uuid unique references gp.plans on delete cascade, eier uuid not null references gp.users on delete cascade, title text not null, dager date[] not null, valgt jsonb, created timestamptz not null default now());
create table gp.finn_svar (finn text not null references gp.finn on delete cascade, usr uuid not null references gp.users on delete cascade, tider jsonb not null default '{}', created timestamptz not null default now(), primary key (finn, usr));
create index on gp.finn (eier); create index on gp.finn_svar (usr);
alter table gp.finn enable row level security; alter table gp.finn_svar enable row level security;
create function gp.rydd_gjest() returns trigger language plpgsql set search_path = '' as $$
begin delete from gp.users u where u.id = old.usr and u.gjest and not exists (select 1 from gp.members where usr = u.id) and not exists (select 1 from gp.finn_svar where usr = u.id); return null; end $$;
create trigger rydd_gjest after delete on gp.finn_svar for each row execute function gp.rydd_gjest();

create function gp.finn_data(f gp.finn, u uuid) returns jsonb language sql stable set search_path = '' as $$
  select jsonb_build_object('id', f.id, 'title', f.title, 'dager', to_jsonb(f.dager), 'valgt', f.valgt, 'eier', coalesce(f.eier = u, false), 'prosjekt', f.plan is not null,
    'antall', case when f.plan is null then 0 else (select count(*) from gp.members where plan = f.plan) end,
    'svar', coalesce((select jsonb_agg(jsonb_build_object('name', x.name, 'gjest', x.gjest, 'meg', coalesce(x.id = u, false), 'tider', q.tider) order by q.created, x.id) from gp.finn_svar q join gp.users x on x.id = q.usr
      where q.finn = f.id and (f.plan is null or exists (select 1 from gp.members m where m.plan = f.plan and m.usr = x.id))), '[]'::jsonb)) $$;
create function gp.finn_en(finn text, u uuid) returns gp.finn language plpgsql set search_path = '' as $$
declare f gp.finn; w text := gp.ip(); begin
  if gp.count_attempts('lenke', w, '1 hour') >= 60 then raise exception 'for_mange'; end if;
  select * into f from gp.finn x where x.id = finn;
  if f.id is null or (f.plan is not null and not exists (select 1 from gp.members where plan = f.plan and usr = u)) then return null; end if;
  return f; end $$;

create function public.gp_finn_ny(token text, kode text, tittel text, dager jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans; d date[]; i text := encode(extensions.gen_random_bytes(12), 'hex'); t text := gp.navn(tittel, 80); begin
  if kode is null then u := gp.bruker(token); else p := gp.plan(token, kode); if p.solo then raise exception 'ugyldig'; end if; end if;
  if gp.count_attempts('finn', u.id::text, '1 day') >= 40 then return '{"feil":"for_mange"}'; end if;
  select array_agg(distinct x::date order by x::date) into d from jsonb_array_elements_text(dager) x;
  if coalesce(cardinality(d), 0) not between 1 and 45 or d[1] < current_date - 1 then raise exception 'ugyldige_dager'; end if;
  if p.id is not null and exists (select 1 from gp.finn where plan = p.id) then raise exception 'finn_pagar'; end if;
  insert into gp.attempts (kind, who) values ('finn', u.id::text);
  delete from gp.finn x where x.plan is null and x.dager[cardinality(x.dager)] < current_date - 60;
  insert into gp.finn (id, plan, eier, title, dager) values (i, p.id, u.id, t, d);
  if p.id is not null then perform gp.loggfor(p.id, u.id, 'vil finne tid til «' || t || '»'); perform gp.endret(p.id); end if;
  return jsonb_build_object('id', i); end $$;
create function public.gp_finn_hent(token text, finn text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users; f gp.finn; begin
  if token is not null then u := gp.auth(token); end if;
  f := gp.finn_en(finn, u.id); if f.id is null then insert into gp.attempts (kind, who) values ('lenke', gp.ip()); return '{"feil":"ukjent_avtale"}'; end if;
  return gp.finn_data(f, u.id); end $$;
create function public.gp_finn_gjest(finn text, navn text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare n text := gp.navn(navn, 30); f gp.finn := gp.finn_en(finn, null); w text := gp.ip(); i uuid; begin
  if f.id is null then return '{"feil":"ukjent_avtale"}'; end if;
  if gp.count_attempts('gjest', w, '1 hour') >= 60 or (select count(*) from gp.finn_svar x where x.finn = f.id) >= 100 then return '{"feil":"for_mange"}'; end if;
  insert into gp.attempts (kind, who) values ('gjest', w);
  insert into gp.users (name, gjest) values (n, true) returning id into i;
  insert into gp.finn_svar (finn, usr) values (f.id, i);
  return jsonb_build_object('token', gp.ny_token(i), 'name', n); end $$;
create function public.gp_finn_svar(token text, finn text, tider jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); f gp.finn := gp.finn_en(finn, u.id); begin
  if f.id is null then return '{"feil":"ukjent_avtale"}'; end if;
  if exists (select 1 from jsonb_each_text(tider) x where x.value !~ '^[01]{48}$' or not (x.key::date = any (f.dager))) then raise exception 'ugyldig'; end if;
  if (select count(*) from gp.finn_svar x where x.finn = f.id) >= 100 and not exists (select 1 from gp.finn_svar x where x.finn = f.id and x.usr = u.id) then return '{"feil":"for_mange"}'; end if;
  insert into gp.finn_svar as x (finn, usr, tider) values (f.id, u.id, tider) on conflict on constraint finn_svar_pkey do update set tider = x.tider || excluded.tider;
  if f.plan is not null then perform gp.endret(f.plan); end if;
  return '{"ok":true}'; end $$;
create function public.gp_finn_velg(token text, finn text, at text, mins int) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); begin
  if at is not null and (at !~ '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$' or mins not between 15 and 720) then raise exception 'ugyldig'; end if;
  update gp.finn x set valgt = case when at is null then null else jsonb_build_object('at', at, 'mins', mins) end where x.id = finn and x.eier = u.id and x.plan is null;
  if not found then raise exception 'bare_eier'; end if; return '{"ok":true}'; end $$;
create function public.gp_finn_slett(token text, finn text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); f gp.finn := gp.finn_en(finn, u.id); begin
  if f.id is null then return '{"ok":true}'; end if;
  if f.eier <> u.id and not (f.plan is not null and gp.er_eier(f.plan, u.id)) then raise exception 'bare_eier'; end if;
  delete from gp.finn x where x.id = f.id; if f.plan is not null then perform gp.endret(f.plan); end if; return '{"ok":true}'; end $$;
revoke all on function public.gp_finn_ny(text, text, text, jsonb), public.gp_finn_hent(text, text), public.gp_finn_gjest(text, text), public.gp_finn_svar(text, text, jsonb), public.gp_finn_velg(text, text, text, int), public.gp_finn_slett(text, text) from public, anon, authenticated;
grant execute on function public.gp_finn_ny(text, text, text, jsonb), public.gp_finn_hent(text, text), public.gp_finn_gjest(text, text), public.gp_finn_svar(text, text, jsonb), public.gp_finn_velg(text, text, text, int), public.gp_finn_slett(text, text) to anon;

revoke all on all functions in schema gp from public, anon, authenticated;
revoke all on function public.gp_gjest_se(text), public.gp_gjest_inn(text, text, text), public.gp_bli_med_lenke(text, text), public.gp_gjestelenke(text, text, boolean), public.gp_gjest_til_bruker(text, text, text, text), public.gp_sett(text, text, bigint) from public, anon, authenticated;
grant execute on function public.gp_gjest_se(text), public.gp_gjest_inn(text, text, text), public.gp_bli_med_lenke(text, text), public.gp_gjestelenke(text, text, boolean), public.gp_gjest_til_bruker(text, text, text, text), public.gp_sett(text, text, bigint) to anon;
notify pgrst, 'reload schema';
