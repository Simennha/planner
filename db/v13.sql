-- Fravær, milepæler, varsler, papirkurv, lesetilgang, filer og feillogg
alter table gp.people add column borte jsonb not null default '[]';
alter table gp.plans add column milepaeler jsonb not null default '[]', add column leselenke text unique, add column slettet timestamptz;
create table gp.papirkurv (id bigint generated always as identity primary key, plan uuid not null references gp.plans on delete cascade, oppgave text not null, data jsonb not null, hvem text not null, at timestamptz not null default now());
create table gp.varsler (id bigint generated always as identity primary key, usr uuid not null references gp.users on delete cascade, plan uuid not null references gp.plans on delete cascade, oppgave text, tekst text not null, lest boolean not null default false, at timestamptz not null default now());
create table gp.filer (id uuid primary key default gen_random_uuid(), plan uuid references gp.plans on delete set null, oppgave text not null, usr uuid references gp.users on delete set null, hvem text not null, navn text not null, storrelse int not null, klar boolean not null default false, at timestamptz not null default now());
create table gp.feil (id bigint generated always as identity primary key, at timestamptz not null default now(), side text not null, melding text not null, agent text not null);
create index on gp.papirkurv (plan); create index on gp.varsler (usr, id); create index on gp.varsler (plan); create index on gp.filer (plan); create index on gp.filer (usr);
alter table gp.papirkurv enable row level security; alter table gp.varsler enable row level security; alter table gp.filer enable row level security; alter table gp.feil enable row level security;

create or replace function gp.plan(token text, kode text) returns gp.plans language plpgsql stable set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans; begin
  select x.* into p from gp.plans x join gp.members m on m.plan = x.id and m.usr = u.id where x.code = upper(kode) and x.slettet is null;
  if p.id is null then raise exception 'ingen_tilgang'; end if;
  return p; end $$;

create function gp.dato(t text) returns text language plpgsql immutable set search_path = '' as $$
begin if coalesce(t, '') !~ '^(\d{4}-\d{2}-\d{2})?$' then raise exception 'ugyldig_oppgave'; end if; return coalesce(nullif(t, '')::date::text, ''); end $$;
create or replace function gp.oppgave(d jsonb) returns jsonb language plpgsql immutable set search_path = '' as $$
declare n int := (d->>'days')::int; k text; begin
  if n is null or n < 1 or n > 200 or coalesce(d->>'who', '') = '' then raise exception 'ugyldig_oppgave'; end if;
  foreach k in array array['deps', 'med', 'sjekk'] loop
    if jsonb_typeof(coalesce(d->k, '[]')) <> 'array' or jsonb_array_length(coalesce(d->k, '[]')) > 100 then raise exception 'ugyldig_oppgave'; end if; end loop;
  return jsonb_build_object('title', gp.navn(d->>'title', 60), 'days', n, 'who', left(d->>'who', 40), 'home', left(coalesce(d->>'home', d->>'who'), 40),
    'pos', coalesce((d->>'pos')::float8, 1), 'done', coalesce((d->>'done')::boolean, false), 'desc', left(coalesce(d->>'desc', ''), 2000), 'due', gp.dato(d->>'due'), 'fra', gp.dato(d->>'fra'),
    'gjort', case when coalesce((d->>'done')::boolean, false) then gp.dato(d->>'gjort') else '' end,
    'med', coalesce((select jsonb_agg(distinct left(x, 40)) from jsonb_array_elements_text(coalesce(d->'med', '[]')) x where x <> d->>'who'), '[]'::jsonb),
    'sjekk', coalesce((select jsonb_agg(jsonb_build_object('t', gp.navn(x.v->>'t', 120), 'ok', coalesce((x.v->>'ok')::boolean, false)) order by x.i) from jsonb_array_elements(coalesce(d->'sjekk', '[]')) with ordinality x(v, i) where x.i <= 40), '[]'::jsonb),
    'deps', coalesce((select jsonb_agg(left(x, 40)) from jsonb_array_elements_text(coalesce(d->'deps', '[]')) x), '[]'::jsonb)); end $$;
create function gp.milepaeler(d jsonb) returns jsonb language plpgsql immutable set search_path = '' as $$
begin if jsonb_typeof(d) <> 'array' or jsonb_array_length(d) > 30 then raise exception 'for_stort'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('t', gp.navn(x->>'t', 40), 'd', (x->>'d')::date::text) order by (x->>'d')::date) from jsonb_array_elements(d) x), '[]'::jsonb); end $$;

-- Varsler går til den som har personen, ikke til den som gjorde endringen, og ikke til gjester
create function gp.varsle(p uuid, person text, av uuid, oppg text, t text) returns void language sql set search_path = '' as $$
  insert into gp.varsler (usr, plan, oppgave, tekst) select m.usr, p, oppg, left(t, 300) from gp.members m join gp.users x on x.id = m.usr where m.plan = p and m.person = varsle.person and m.usr <> av and not x.gjest $$;
create function public.gp_varsler(token text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); begin
  return coalesce((select jsonb_agg(y) from (select v.id, v.tekst, v.oppgave, v.lest, v.at, p.code as kode, p.title as prosjekt from gp.varsler v join gp.plans p on p.id = v.plan where v.usr = u.id and p.slettet is null order by v.id desc limit 60) y), '[]'::jsonb); end $$;
create function public.gp_varsler_lest(token text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); begin update gp.varsler set lest = true where usr = u.id and not lest; delete from gp.varsler where usr = u.id and at < now() - interval '60 days'; return '{"ok":true}'; end $$;
create function gp.uleste(u uuid) returns bigint language sql stable set search_path = '' as $$ select count(*) from gp.varsler v join gp.plans p on p.id = v.plan where v.usr = u and not v.lest and p.slettet is null $$;

create or replace function gp.personer(p uuid) returns jsonb language sql stable set search_path = '' as $$
  select coalesce(jsonb_object_agg(x.id, jsonb_build_object('name', x.name, 'pos', x.pos, 'fra', coalesce(x.fra::text, ''), 'borte', x.borte, 'tatt', m.usr is not null, 'gjest', coalesce(b.gjest, false),
    'leder', coalesce(m.eier, false) and (select count(*) from gp.people where plan = p) > 2)), '{}'::jsonb)
  from gp.people x left join gp.members m on m.plan = p and m.person = x.id left join gp.users b on b.id = m.usr where x.plan = p $$;
create function public.gp_fravar(token text, kode text, person text, borte jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); r jsonb; begin
  if not gp.er_eier(p.id, u.id) and not exists (select 1 from gp.members m where m.plan = p.id and m.usr = u.id and m.person = gp_fravar.person) then raise exception 'bare_eier'; end if;
  if jsonb_typeof(borte) <> 'array' or jsonb_array_length(borte) > 20 or exists (select 1 from jsonb_array_elements(borte) x where (x->>'til')::date < (x->>'fra')::date or (x->>'til')::date > (x->>'fra')::date + 366) then raise exception 'ugyldig_fravar'; end if;
  select coalesce(jsonb_agg(jsonb_build_object('fra', (x->>'fra')::date::text, 'til', (x->>'til')::date::text, 't', left(btrim(coalesce(x->>'t', '')), 40)) order by x->>'fra'), '[]'::jsonb) into r from jsonb_array_elements(borte) x;
  update gp.people q set borte = r where q.plan = p.id and q.id = gp_fravar.person; if not found then raise exception 'person_finnes_ikke'; end if;
  perform gp.loggfor(p.id, u.id, 'endret fraværet til ' || coalesce(gp.vist(p.id, person), 'noen')); perform gp.endret(p.id); return '{"ok":true}'; end $$;

create or replace function public.gp_lagre(token text, kode text, endringer jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); e jsonb; d jsonb; k text; o jsonb; f jsonb := '{}'; meg text; leder boolean := gp.er_leder(p.id, u.id); eier boolean := gp.er_eier(p.id, u.id); fra text; til text; t text; r record; begin
  if jsonb_array_length(endringer) not between 1 and 200 then raise exception 'for_stort'; end if;
  perform 1 from gp.plans where id = p.id for update;
  select person into meg from gp.members where plan = p.id and usr = u.id;
  for e in select * from jsonb_array_elements(endringer) loop
    d := nullif(e->'data', 'null'::jsonb); k := left(e->>'id', 40); o := null;
    if e->>'c' = 'tasks' then
      select data into o from gp.tasks where plan = p.id and id = k;
      if o is not null and not eier and o->>'who' is distinct from meg and d->>'who' is distinct from meg and (d is null or not coalesce(o->'med', '[]') ? coalesce(meg, '')) then raise exception 'bare_egne'; end if;
      if d is null then
        if o is not null then
          delete from gp.tasks where plan = p.id and id = k; delete from gp.papirkurv q where q.plan = p.id and (q.oppgave = k or q.at < now() - interval '30 days');
          insert into gp.papirkurv (plan, oppgave, data, hvem) values (p.id, k, o, u.name); perform gp.loggfor(p.id, u.id, 'slettet «' || (o->>'title') || '»'); end if;
      else
        d := gp.oppgave(d); t := '«' || (d->>'title') || '»';
        til := gp.vist(p.id, d->>'who');
        if o is not null and o->>'who' <> d->>'who' and not leder and o->>'who' is distinct from meg and d->>'who' is distinct from meg then raise exception 'bare_leder'; end if;
        insert into gp.tasks values (p.id, k, d) on conflict (plan, id) do update set data = excluded.data;
        for r in select x from jsonb_array_elements_text(d->'med') x where not coalesce(o->'med', '[]') ? x loop perform gp.varsle(p.id, r.x, u.id, k, u.name || ' satte deg på ' || t || '.'); end loop;
        if o is null or o->>'who' <> d->>'who' then perform gp.varsle(p.id, d->>'who', u.id, k, u.name || ' ga deg ' || t || '.'); end if;
        if o is null then delete from gp.papirkurv q where q.plan = p.id and q.oppgave = k; perform gp.loggfor(p.id, u.id, 'la til ' || t);
        else
          fra := gp.vist(p.id, o->>'who');
          if o->>'who' <> d->>'who' then perform gp.varsle(p.id, o->>'who', u.id, k, u.name || case when d->>'who' = meg then ' tok over ' else ' flyttet ' end || t || '.');
            perform gp.loggfor(p.id, u.id, case when d->>'who' = meg then 'tok over ' || t || ' fra ' || coalesce(fra, 'noen') else 'flyttet ' || t || ' fra ' || coalesce(fra, 'noen') || ' til ' || coalesce(til, 'noen') end); end if;
          if o->>'done' <> d->>'done' then perform gp.loggfor(p.id, u.id, case when (d->>'done')::boolean then 'ble ferdig med ' || t else 'åpnet ' || t || ' igjen' end);
            if (d->>'done')::boolean then
              for r in select x.id, x.data from gp.tasks x where x.plan = p.id and x.data->'deps' ? k and not (x.data->>'done')::boolean and not exists (select 1 from gp.tasks y where y.plan = p.id and x.data->'deps' ? y.id and not (y.data->>'done')::boolean) loop
                perform gp.varsle(p.id, r.data->>'who', u.id, r.id, t || ' er ferdig. Alt «' || (r.data->>'title') || '» ventet på, er klart.'); end loop; end if; end if;
          if o->>'days' <> d->>'days' then perform gp.loggfor(p.id, u.id, 'endret ' || t || ' til ' || (d->>'days') || case when d->>'days' = '1' then ' dag' else ' dager' end); end if;
          if coalesce(o->>'due', '') <> d->>'due' then perform gp.loggfor(p.id, u.id, 'endret fristen på ' || t); end if;
          if coalesce(o->>'fra', '') <> d->>'fra' then perform gp.loggfor(p.id, u.id, 'endret tidligste start for ' || t); end if;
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
    elsif not eier then raise exception 'bare_eier';
    elsif e->>'c' = 'people' then
      if d is null then
        if exists (select 1 from gp.tasks where plan = p.id and data->>'who' = k) then raise exception 'har_oppgaver'; end if;
        if exists (select 1 from gp.members where plan = p.id and person = k) then raise exception 'opptatt_person'; end if;
        delete from gp.people where plan = p.id and id = k;
      else insert into gp.people as x (plan, id, name, pos) values (p.id, k, gp.navn(d->>'name', 30), (d->>'pos')::float8)
        on conflict (plan, id) do update set pos = excluded.pos, name = case when exists (select 1 from gp.members m where m.plan = p.id and m.person = k) then x.name else excluded.name end; end if;
    elsif e->>'c' = 'plan' and d is not null then
      update gp.plans set title = gp.navn(d->>'title', 80), start = (d->>'start')::date, "end" = nullif(d->>'end', '')::date, helg = coalesce((d->>'helg')::boolean, helg), milepaeler = gp.milepaeler(coalesce(d->'milepaeler', p.milepaeler)) where id = p.id;
      if p.start <> (d->>'start')::date or p."end" is distinct from nullif(d->>'end', '')::date then perform gp.loggfor(p.id, u.id, 'endret datoene for prosjektet'); end if;
      if d ? 'milepaeler' and gp.milepaeler(d->'milepaeler') <> p.milepaeler then perform gp.loggfor(p.id, u.id, 'endret milepælene'); end if;
    else raise exception 'ugyldig'; end if;
  end loop;
  if (select count(*) from gp.tasks where plan = p.id) > 500 or (select count(*) from gp.people where plan = p.id) > 30 or (select count(*) from gp.meetings where plan = p.id) > 200 then raise exception 'for_stort'; end if;
  if exists (select 1 from gp.tasks t where t.plan = p.id and not exists (select 1 from gp.people x where x.plan = p.id and x.id = t.data->>'who')) then raise exception 'person_finnes_ikke'; end if;
  update gp.plans set rev = rev + 1 where id = p.id returning * into p;
  perform gp.meld(p); return jsonb_build_object('rev', p.rev, 'flettet', f); end $$;

create or replace function public.gp_kommenter(token text, kode text, oppgave text, tekst text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); s text := btrim(coalesce(tekst, '')); d jsonb; begin
  if s = '' or length(s) > 1000 then raise exception 'ugyldig_kommentar'; end if;
  select x.data into d from gp.tasks x where x.plan = p.id and x.id = gp_kommenter.oppgave;
  if d is null then raise exception 'oppgave_slettet'; end if;
  delete from gp.kommentarer k where k.plan = p.id and k.at < now() - interval '30 days' and not exists (select 1 from gp.tasks x where x.plan = p.id and x.id = k.oppgave);
  if (select count(*) from gp.kommentarer k where k.plan = p.id) >= 2000 then raise exception 'for_stort'; end if;
  perform gp.varsle(p.id, q.person, u.id, gp_kommenter.oppgave, u.name || ' kommenterte «' || (d->>'title') || '»: ' || s) from
    (select d->>'who' as person union select jsonb_array_elements_text(coalesce(d->'med', '[]')) union select m.person from gp.kommentarer k join gp.members m on m.plan = p.id and m.usr = k.usr where k.plan = p.id and k.oppgave = gp_kommenter.oppgave) q where q.person is not null;
  insert into gp.kommentarer (plan, oppgave, usr, tekst) values (p.id, gp_kommenter.oppgave, u.id, s);
  perform gp.loggfor(p.id, u.id, 'kommenterte «' || (d->>'title') || '»'); perform gp.endret(p.id); return '{"ok":true}'; end $$;

-- Historikk og papirkurv
create function public.gp_historikk(token text, kode text, eldre bigint) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare p gp.plans := gp.plan(token, kode); begin
  return jsonb_build_object('logg', coalesce((select jsonb_agg(y) from (select l.id, l.hvem, l.tekst, l.at from gp.logg l where l.plan = p.id and (eldre is null or l.id < eldre) order by l.id desc limit 40) y), '[]'::jsonb),
    'kurv', coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'title', q.data->>'title', 'hvem', q.hvem, 'at', q.at) order by q.id desc) from gp.papirkurv q where q.plan = p.id and q.at > now() - interval '30 days'), '[]'::jsonb)); end $$;
create function public.gp_gjenopprett_oppgave(token text, kode text, id bigint) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); q gp.papirkurv; w text; begin
  delete from gp.papirkurv x where x.plan = p.id and x.id = gp_gjenopprett_oppgave.id returning * into q; if q.id is null then raise exception 'oppgave_slettet'; end if;
  w := q.data->>'who'; if not exists (select 1 from gp.people x where x.plan = p.id and x.id = w) then select x.id into w from gp.people x where x.plan = p.id order by x.pos limit 1; end if;
  insert into gp.tasks values (p.id, q.oppgave, q.data || jsonb_build_object('who', w)) on conflict do nothing;
  perform gp.loggfor(p.id, u.id, 'hentet tilbake «' || (q.data->>'title') || '»'); perform gp.endret(p.id); return '{"ok":true}'; end $$;
create or replace function public.gp_slett_prosjekt(token text, kode text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  if not gp.er_eier(p.id, u.id) then raise exception 'bare_eier'; end if;
  delete from gp.plans where slettet < now() - interval '30 days'; update gp.plans set slettet = now() where id = p.id; perform gp.endret(p.id); return '{"ok":true}'; end $$;
create function public.gp_gjenopprett_prosjekt(token text, kode text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); i uuid; begin
  update gp.plans p set slettet = null where p.code = upper(kode) and p.slettet is not null and gp.er_eier(p.id, u.id) returning p.id into i; if i is null then raise exception 'ingen_tilgang'; end if;
  perform gp.loggfor(i, u.id, 'hentet tilbake prosjektet'); return jsonb_build_object('code', upper(kode)); end $$;

create or replace function public.gp_bli_med(token text, kode text, passord text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); w text := gp.ip(); k text := upper(btrim(coalesce(kode, ''))); p gp.plans; begin
  select * into p from gp.plans where code = k and slettet is null;
  if p.id is not null and exists (select 1 from gp.members m where m.plan = p.id and m.usr = u.id) then return jsonb_build_object('code', p.code); end if;
  if gp.count_attempts('kode', u.id::text, '1 hour') >= 10 or gp.count_attempts('kode', w, '1 hour') >= 60 or gp.count_attempts('kode_p', k, '1 hour') >= 100 then return jsonb_build_object('feil', 'for_mange'); end if;
  if coalesce(passord, '') = '' then return jsonb_build_object('feil', 'trenger_passord'); end if;
  if p.id is null or p.solo or p.pass_hash is null or extensions.crypt(passord, p.pass_hash) <> p.pass_hash then
    insert into gp.attempts (kind, who) values ('kode', u.id::text), ('kode', w), ('kode_p', left(k, 10));
    return jsonb_build_object('feil', 'feil_id_passord'); end if;
  perform 1 from gp.plans where id = p.id for update;
  insert into gp.members (plan, usr, person, sett) values (p.id, u.id, gp.finn_person(p.id, u.name), coalesce((select max(id) from gp.logg where plan = p.id), 0)) on conflict (plan, usr) do nothing;
  perform gp.loggfor(p.id, u.id, 'ble med i prosjektet'); perform gp.endret(p.id); return jsonb_build_object('code', p.code); end $$;
create or replace function gp.finn_lenke(lenke text) returns gp.plans language plpgsql set search_path = '' as $$
declare p gp.plans; w text := gp.ip(); begin
  if gp.count_attempts('lenke', w, '1 hour') >= 60 then return null; end if;
  select * into p from gp.plans where gjest_lenke = lenke and not solo and slettet is null;
  if p.id is null then insert into gp.attempts (kind, who) values ('lenke', w); end if;
  return p; end $$;

-- Lesetilgang uten bruker: planen, men ikke kommentarer, filer, møtereferat, e-poster eller logg
create function public.gp_leselenke(token text, kode text, paa boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); p gp.plans := gp.plan(token, kode); begin
  if not gp.er_eier(p.id, u.id) then raise exception 'bare_eier'; end if;
  if paa is not null then update gp.plans set leselenke = case when paa then encode(extensions.gen_random_bytes(16), 'hex') end where id = p.id returning * into p; end if;
  return jsonb_build_object('lenke', p.leselenke); end $$;
create function public.gp_les(lenke text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare p gp.plans; w text := gp.ip(); begin
  if gp.count_attempts('lenke', w, '1 hour') >= 60 then return '{"feil":"for_mange"}'; end if;
  select * into p from gp.plans where leselenke = lenke and slettet is null;
  if p.id is null then insert into gp.attempts (kind, who) values ('lenke', w); return '{"feil":"ugyldig_leselenke"}'; end if;
  return jsonb_build_object('rev', p.rev, 'channel', p.channel, 'me', null, 'owner', false, 'solo', p.solo, 'nytt', '[]'::jsonb, 'members', '[]'::jsonb, 'finn', null, 'kommentarer', '[]'::jsonb, 'filer', '[]'::jsonb, 'varsler', 0,
    'plan', jsonb_build_object('title', p.title, 'start', p.start, 'end', coalesce(p."end"::text, ''), 'helg', p.helg, 'milepaeler', p.milepaeler),
    'people', (select coalesce(jsonb_object_agg(x.key, x.value || jsonb_build_object('borte', (select coalesce(jsonb_agg(b - 't'), '[]'::jsonb) from jsonb_array_elements(x.value->'borte') b))), '{}'::jsonb) from jsonb_each(gp.personer(p.id)) x),
    'tasks', coalesce((select jsonb_object_agg(id, data) from gp.tasks where plan = p.id), '{}'::jsonb), 'meetings', '{}'::jsonb); end $$;

create or replace function public.gp_hent(token text, kode text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); m gp.members; begin
  select * into m from gp.members where plan = p.id and usr = u.id;
  return jsonb_build_object('rev', p.rev, 'channel', p.channel, 'me', m.person, 'owner', m.eier, 'solo', p.solo, 'varsler', gp.uleste(u.id),
    'nytt', coalesce((select jsonb_agg(y order by y.id desc) from (select l.id, l.hvem, l.tekst, l.at from gp.logg l where l.plan = p.id and l.id > m.sett and l.usr <> u.id order by l.id desc limit 50) y), '[]'::jsonb),
    'members', case when m.eier and not p.solo then (select jsonb_agg(jsonb_build_object('id', q.usr, 'name', x.name, 'email', x.email, 'gjest', x.gjest, 'person', q.person, 'owner', q.eier, 'self', q.usr = u.id) order by q.joined, x.name) from gp.members q join gp.users x on x.id = q.usr where q.plan = p.id) else '[]'::jsonb end,
    'plan', jsonb_build_object('title', p.title, 'start', p.start, 'end', coalesce(p."end"::text, ''), 'helg', p.helg, 'milepaeler', p.milepaeler),
    'people', gp.personer(p.id), 'finn', (select gp.finn_data(q, u.id) from gp.finn q where q.plan = p.id),
    'kommentarer', coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'oppgave', q.oppgave, 'navn', x.name, 'gjest', x.gjest, 'meg', q.usr = u.id, 'tekst', q.tekst, 'at', q.at) order by q.id) from gp.kommentarer q join gp.users x on x.id = q.usr where q.plan = p.id), '[]'::jsonb),
    'filer', coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'oppgave', q.oppgave, 'navn', q.navn, 'str', q.storrelse, 'hvem', q.hvem, 'meg', q.usr is not distinct from u.id, 'at', q.at) order by q.at) from gp.filer q where q.plan = p.id and q.klar), '[]'::jsonb),
    'tasks', coalesce((select jsonb_object_agg(id, data) from gp.tasks where plan = p.id), '{}'::jsonb),
    'meetings', coalesce((select jsonb_object_agg(id, data) from gp.meetings where plan = p.id), '{}'::jsonb)); end $$;

create or replace function public.gp_hjem(token text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); begin
  return jsonb_build_object('name', u.name, 'email', u.email, 'bekreftet', u.bekreftet, 'varsler', gp.uleste(u.id),
    'slettede', coalesce((select jsonb_agg(jsonb_build_object('code', p.code, 'title', p.title, 'at', p.slettet) order by p.slettet desc) from gp.members m join gp.plans p on p.id = m.plan where m.usr = u.id and m.eier and p.slettet > now() - interval '30 days'), '[]'::jsonb),
    'avtaler', coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'title', q.title, 'valgt', q.valgt, 'fra', q.dager[1], 'til', q.dager[cardinality(q.dager)], 'svar', (select count(*) from gp.finn_svar x where x.finn = q.id)) order by q.created desc)
      from gp.finn q where q.plan is null and (q.eier = u.id or exists (select 1 from gp.finn_svar x where x.finn = q.id and x.usr = u.id))), '[]'::jsonb), 'plans', coalesce((select jsonb_agg(jsonb_build_object('code', p.code, 'title', p.title, 'end', p."end", 'solo', p.solo, 'start', p.start, 'helg', p.helg, 'me', m.person,
    'nytt', (select count(*) from gp.logg l where l.plan = p.id and l.id > m.sett and l.usr <> u.id),
    'personer', gp.personer(p.id), 'oppgaver', (select jsonb_object_agg(x.id, x.data - 'desc' - 'sjekk') from gp.tasks x where x.plan = p.id),
    'people', (select count(*) from gp.people x where x.plan = p.id), 'tasks', (select count(*) from gp.tasks x where x.plan = p.id),
    'done', (select count(*) from gp.tasks x where x.plan = p.id and (x.data->>'done')::boolean)) order by m.joined desc)
    from gp.members m join gp.plans p on p.id = m.plan where m.usr = u.id and p.slettet is null), '[]'::jsonb)); end $$;

create or replace function public.gp_kalender(nokkel text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare i uuid; w text := gp.ip(); begin
  select x.id into i from gp.users x where x.kalender = nokkel;
  if i is null then
    if gp.count_attempts('kalender', w, '1 hour') < 60 then insert into gp.attempts (kind, who) values ('kalender', w); end if;
    return '{"feil":"ukjent"}'; end if;
  return jsonb_build_object('planer', coalesce((select jsonb_agg(jsonb_build_object('kode', p.code, 'tittel', p.title, 'start', p.start, 'slutt', p."end", 'helg', p.helg, 'meg', m.person, 'milepaeler', p.milepaeler, 'personer', gp.personer(p.id),
    'oppgaver', coalesce((select jsonb_agg(jsonb_build_object('id', x.id) || x.data) from gp.tasks x where x.plan = p.id), '[]'::jsonb),
    'moter', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'title', x.data->'title', 'at', x.data->'at', 'mins', x.data->'mins', 'place', x.data->'place', 'agenda', x.data->'agenda')) from gp.meetings x where x.plan = p.id), '[]'::jsonb)))
    from gp.members m join gp.plans p on p.id = m.plan where m.usr = i and p.slettet is null), '[]'::jsonb)); end $$;

-- Filer: innholdet ligger i en lukket bøtte. Bare funksjonen «fil» kan kalle disse
insert into storage.buckets (id, name, public, file_size_limit) values ('filer', 'filer', false, 20971520) on conflict (id) do nothing;
create function public.gp_fil_ny(token text, kode text, oppgave text, navn text, storrelse bigint) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); i uuid; begin
  if storrelse not between 1 and 20971520 then raise exception 'fil_stor'; end if;
  if not exists (select 1 from gp.tasks x where x.plan = p.id and x.id = gp_fil_ny.oppgave) then raise exception 'oppgave_slettet'; end if;
  if (select coalesce(sum(q.storrelse), 0) from gp.filer q where q.plan = p.id) + storrelse > 104857600 or (select coalesce(sum(q.storrelse), 0) from gp.filer q) + storrelse > 943718400 then raise exception 'fil_fullt'; end if;
  if gp.count_attempts('fil', u.id::text, '1 day') >= 100 then raise exception 'for_mange'; end if; insert into gp.attempts (kind, who) values ('fil', u.id::text);
  insert into gp.filer (plan, oppgave, usr, hvem, navn, storrelse) values (p.id, gp_fil_ny.oppgave, u.id, u.name, gp.navn(translate(gp_fil_ny.navn, '/\', '__'), 120), storrelse) returning id into i;
  return jsonb_build_object('id', i); end $$;
create function public.gp_fil_klar(token text, kode text, id uuid, storrelse bigint) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); n text; begin
  update gp.filer q set klar = true where q.id = gp_fil_klar.id and q.plan = p.id and q.usr = u.id and not q.klar and q.storrelse = gp_fil_klar.storrelse returning q.navn into n; if n is null then raise exception 'ugyldig'; end if;
  perform gp.loggfor(p.id, u.id, 'la ved filen «' || n || '»'); perform gp.endret(p.id); return '{"ok":true}'; end $$;
create function public.gp_fil_hent(token text, kode text, id uuid) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare p gp.plans := gp.plan(token, kode); n text; begin
  select q.navn into n from gp.filer q where q.id = gp_fil_hent.id and q.plan = p.id and q.klar; if n is null then raise exception 'fil_borte'; end if; return jsonb_build_object('navn', n); end $$;
create function public.gp_fil_slett(token text, kode text, id uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); n text; begin
  delete from gp.filer q where q.id = gp_fil_slett.id and q.plan = p.id and (q.usr = u.id or gp.er_eier(p.id, u.id)) returning q.navn into n; if n is null then raise exception 'bare_egne'; end if;
  perform gp.loggfor(p.id, u.id, 'slettet filen «' || n || '»'); perform gp.endret(p.id); return '{"ok":true}'; end $$;
create function public.gp_fil_rydd() returns jsonb language sql security definer set search_path = '' as $$
  with x as (delete from gp.filer q where q.plan is null or (not q.klar and q.at < now() - interval '1 day') or (q.at < now() - interval '31 days' and not exists (select 1 from gp.tasks t where t.plan = q.plan and t.id = q.oppgave) and not exists (select 1 from gp.papirkurv t where t.plan = q.plan and t.oppgave = q.oppgave)) returning q.id) select coalesce(jsonb_agg(id), '[]'::jsonb) from x $$;

create function public.gp_feil(side text, melding text, agent text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare w text := gp.ip(); begin
  if gp.count_attempts('feil', w, '1 hour') >= 20 then return '{"ok":true}'; end if; insert into gp.attempts (kind, who) values ('feil', w);
  insert into gp.feil (side, melding, agent) values (left(coalesce(side, ''), 40), left(coalesce(melding, ''), 1000), left(coalesce(agent, ''), 200));
  delete from gp.feil where at < now() - interval '30 days' or id < (select max(id) - 1000 from gp.feil); return '{"ok":true}'; end $$;

revoke all on all functions in schema gp from public, anon, authenticated;
revoke all on function public.gp_varsler(text), public.gp_varsler_lest(text), public.gp_fravar(text, text, text, jsonb), public.gp_historikk(text, text, bigint), public.gp_gjenopprett_oppgave(text, text, bigint), public.gp_gjenopprett_prosjekt(text, text), public.gp_leselenke(text, text, boolean), public.gp_les(text), public.gp_feil(text, text, text),
  public.gp_fil_ny(text, text, text, text, bigint), public.gp_fil_klar(text, text, uuid, bigint), public.gp_fil_hent(text, text, uuid), public.gp_fil_slett(text, text, uuid), public.gp_fil_rydd() from public, anon, authenticated;
grant execute on function public.gp_varsler(text), public.gp_varsler_lest(text), public.gp_fravar(text, text, text, jsonb), public.gp_historikk(text, text, bigint), public.gp_gjenopprett_oppgave(text, text, bigint), public.gp_gjenopprett_prosjekt(text, text), public.gp_leselenke(text, text, boolean), public.gp_les(text), public.gp_feil(text, text, text) to anon;
grant execute on function public.gp_fil_ny(text, text, text, text, bigint), public.gp_fil_klar(text, text, uuid, bigint), public.gp_fil_hent(text, text, uuid), public.gp_fil_slett(text, text, uuid), public.gp_fil_rydd() to service_role;
notify pgrst, 'reload schema';
