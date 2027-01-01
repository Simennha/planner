-- v27: venner. Den som skriver inn koden din, blir venn med deg, og dere ser fokusklyngene til hverandre. Kjøres etter v26
alter table gp.users add column vennekode text unique;
-- Vennskap er gjensidig: to rader per par, så oppslag fra begge sider er like raske
create table gp.venner (bruker uuid not null references gp.users(id) on delete cascade, venn uuid not null references gp.users(id) on delete cascade, at timestamptz not null default now(), primary key (bruker, venn), check (bruker <> venn));
create index venner_venn_idx on gp.venner (venn);
alter table gp.venner enable row level security; revoke all on gp.venner from public, anon, authenticated;
-- Felles sjekk for alt venner skal kunne gjøre
create function gp.er_venn(a uuid, b uuid) returns boolean language sql stable set search_path = '' as $$ select exists (select 1 from gp.venner where bruker = a and venn = b) $$;

-- Åtte tegn uten I, L, O, 0, 1 og U: 30^8 er 656 milliarder koder
create function gp.ny_vennekode() returns text language plpgsql set search_path = '' as $$
declare k text := ''; b int; t constant text := 'ABCDEFGHJKMNPQRSTVWXYZ23456789'; begin
  while length(k) < 8 loop b := get_byte(extensions.gen_random_bytes(1), 0); if b < 240 then k := k || substr(t, 1 + b % 30, 1); end if; end loop; return k; end $$;

-- Koden min. ny = true lager en ny; vennene beholdes
create function public.gp_vennekode(token text, ny boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); k text := u.vennekode; begin
  if k is null or coalesce(ny, false) then
    for i in 1..20 loop k := gp.ny_vennekode(); begin update gp.users set vennekode = k where id = u.id; exit; exception when unique_violation then null; end; end loop; end if;
  return jsonb_build_object('kode', k); end $$;

create function public.gp_venn_legg(token text, vennekode text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); k text := regexp_replace(upper(coalesce(vennekode, '')), '[^A-Z0-9]', '', 'g'); e gp.users; begin
  if gp.count_attempts('venn', u.id::text, '1 hour') >= 20 or gp.count_attempts('venn', gp.ip(), '1 hour') >= 100 then return '{"feil":"for_mange"}'; end if;
  select * into e from gp.users x where x.vennekode = k and not x.gjest;
  if e.id is null then insert into gp.attempts (kind, who) values ('venn', u.id::text), ('venn', gp.ip()); return '{"feil":"ukjent_vennekode"}'; end if;
  if e.id = u.id then return '{"feil":"egen_vennekode"}'; end if;
  if (select count(*) from gp.venner v where v.bruker = u.id) >= 200 or (select count(*) from gp.venner v where v.bruker = e.id) >= 200 then return '{"feil":"for_mange_venner"}'; end if;
  insert into gp.venner (bruker, venn) values (u.id, e.id), (e.id, u.id) on conflict do nothing;
  return jsonb_build_object('id', e.id, 'navn', e.name); end $$;

-- Vennene, de som sist hadde en økt først. Klyngene følger med for de åtte første og for den som er valgt (vis).
-- Bare minutter, dag og lengden på en runde sendes. Klokkeslett, id og resten av kontoen sendes aldri
create function public.gp_venner(token text, vis uuid) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); begin
  return coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'navn', q.name) || case when q.n <= 8 or q.id = vis then jsonb_build_object('dots', coalesce((select jsonb_agg(jsonb_build_array((s.data->>'min')::int, coalesce((s.data->>'pomo')::int, 0), (to_timestamp((s.data->>'at')::bigint / 1000.0) at time zone 'Europe/Oslo')::date) order by (s.data->>'at')::bigint, s.id) from gp.studie s where s.usr = q.id and s.slag = 'tre'), '[]'::jsonb)) else '{}'::jsonb end order by q.n)
    from (select x.id, x.name, row_number() over (order by (select max((s.data->>'at')::bigint) from gp.studie s where s.usr = x.id and s.slag = 'tre') desc nulls last, v.at, x.id) as n from gp.venner v join gp.users x on x.id = v.venn where v.bruker = u.id) q), '[]'::jsonb); end $$;

-- Invitasjoner mellom venner, til et gruppeprosjekt eller til å finne et møtetidspunkt
create table gp.invitasjoner (id uuid primary key default gen_random_uuid(), fra uuid not null references gp.users(id) on delete cascade, til uuid not null references gp.users(id) on delete cascade,
  plan uuid references gp.plans(id) on delete cascade, finn text references gp.finn(id) on delete cascade, at timestamptz not null default now(), check ((plan is null) <> (finn is null)), unique (til, plan), unique (til, finn));
create index invitasjoner_fra_idx on gp.invitasjoner (fra); create index invitasjoner_plan_idx on gp.invitasjoner (plan); create index invitasjoner_finn_idx on gp.invitasjoner (finn);
alter table gp.invitasjoner enable row level security; revoke all on gp.invitasjoner from public, anon, authenticated;

create function public.gp_inviter_prosjekt(token text, kode text, venn uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); p gp.plans := gp.plan(token, kode); begin
  if not gp.er_venn(u.id, venn) then raise exception 'ikke_venn'; end if; if p.solo then raise exception 'ugyldig'; end if;
  if exists (select 1 from gp.members m where m.plan = p.id and m.usr = venn) then return '{"feil":"alt_med"}'; end if;
  if exists (select 1 from gp.sperret s where s.plan = p.id and s.usr = venn) then return '{"feil":"sperret_venn"}'; end if;
  if gp.count_attempts('inviter', u.id::text, '1 day') >= 60 then return '{"feil":"for_mange"}'; end if; insert into gp.attempts (kind, who) values ('inviter', u.id::text);
  insert into gp.invitasjoner (fra, til, plan) values (u.id, venn, p.id) on conflict on constraint invitasjoner_til_plan_key do update set fra = excluded.fra, at = now(); return '{"ok":true}'; end $$;

-- Bare den som laget avtalen, kan invitere, og bare til avtaler uten prosjekt (i et prosjekt ser alle den fra før)
create function public.gp_inviter_mote(token text, finn text, venner jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); v uuid; l uuid[]; n int := 0; begin
  if not exists (select 1 from gp.finn f where f.id = gp_inviter_mote.finn and f.eier = u.id and f.plan is null) then raise exception 'bare_eier'; end if;
  select array_agg(distinct x::uuid) into l from jsonb_array_elements_text(venner) x;
  if coalesce(cardinality(l), 0) not between 1 and 30 then raise exception 'ugyldig'; end if;
  if exists (select 1 from unnest(l) x where not gp.er_venn(u.id, x)) then raise exception 'ikke_venn'; end if;
  if gp.count_attempts('inviter', u.id::text, '1 day') + cardinality(l) > 60 then return '{"feil":"for_mange"}'; end if;
  foreach v in array l loop insert into gp.attempts (kind, who) values ('inviter', u.id::text);
    if not exists (select 1 from gp.finn_svar s where s.finn = gp_inviter_mote.finn and s.usr = v) then insert into gp.invitasjoner (fra, til, finn) values (u.id, v, gp_inviter_mote.finn) on conflict on constraint invitasjoner_til_finn_key do nothing; n := n + 1; end if; end loop;
  return jsonb_build_object('antall', n); end $$;

-- Det jeg ikke har svart på. En møteinvitasjon blir borte når jeg har lagt inn tider, eller når siste dag er forbi
create function gp.invitasjoner(u uuid) returns jsonb language sql stable set search_path = '' as $$
  select coalesce((select jsonb_agg(jsonb_build_object('id', i.id, 'fra', x.name, 'at', i.at) || case when i.plan is not null then jsonb_build_object('slag', 'prosjekt', 'tittel', p.title) else jsonb_build_object('slag', 'mote', 'tittel', f.title, 'finn', f.id) end order by i.at desc)
    from gp.invitasjoner i join gp.users x on x.id = i.fra left join gp.plans p on p.id = i.plan left join gp.finn f on f.id = i.finn
    where i.til = $1 and case when i.plan is not null then p.slettet is null else f.valgt is null and f.dager[cardinality(f.dager)] >= current_date and not exists (select 1 from gp.finn_svar s where s.finn = f.id and s.usr = $1) end), '[]'::jsonb) $$;

create function public.gp_invitasjon_svar(token text, id uuid, ja boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); i gp.invitasjoner; p gp.plans; begin
  select * into i from gp.invitasjoner x where x.id = gp_invitasjon_svar.id and x.til = u.id for update; if i.id is null then return '{"feil":"invitasjon_borte"}'; end if;
  if not coalesce(ja, false) then delete from gp.invitasjoner x where x.id = i.id; return '{"ok":true}'; end if;
  if i.finn is not null then return jsonb_build_object('finn', i.finn); end if;
  delete from gp.invitasjoner x where x.id = i.id;
  -- Den som inviterte, må fortsatt være med i prosjektet
  select * into p from gp.plans x where x.id = i.plan and x.slettet is null and not x.solo and exists (select 1 from gp.members m where m.plan = x.id and m.usr = i.fra) for update; if p.id is null then return '{"feil":"invitasjon_borte"}'; end if;
  if exists (select 1 from gp.sperret s where s.plan = p.id and s.usr = u.id) then return '{"feil":"sperret"}'; end if;
  if not exists (select 1 from gp.members m where m.plan = p.id and m.usr = u.id) then
    insert into gp.members (plan, usr, person, sett) values (p.id, u.id, gp.finn_person(p.id, u.name), coalesce((select max(l.id) from gp.logg l where l.plan = p.id), 0)); perform gp.loggfor(p.id, u.id, 'ble med i prosjektet'); perform gp.endret(p.id); end if;
  return jsonb_build_object('code', p.code); end $$;

-- Åpne invitasjoner mellom de to forsvinner også
create function public.gp_venn_fjern(token text, id uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); begin
  delete from gp.venner v where (v.bruker = u.id and v.venn = gp_venn_fjern.id) or (v.venn = u.id and v.bruker = gp_venn_fjern.id);
  delete from gp.invitasjoner i where (i.fra = u.id and i.til = gp_venn_fjern.id) or (i.til = u.id and i.fra = gp_venn_fjern.id); return '{"ok":true}'; end $$;

revoke all on function gp.er_venn(uuid, uuid), gp.invitasjoner(uuid) from public, anon, authenticated;
revoke all on function gp.ny_vennekode() from public, anon, authenticated;
do $$ declare f text; begin foreach f in array array['gp_vennekode(text,boolean)', 'gp_venn_legg(text,text)', 'gp_venner(text,uuid)', 'gp_venn_fjern(text,uuid)', 'gp_inviter_prosjekt(text,text,uuid)', 'gp_inviter_mote(text,text,jsonb)', 'gp_invitasjon_svar(text,uuid,boolean)'] loop
  execute 'revoke all on function public.' || f || ' from public, authenticated'; execute 'grant execute on function public.' || f || ' to anon, service_role'; end loop; end $$;


-- Endringer i funksjoner som ellers er like. Stopper hvis en av dem ikke ser ut som ventet
do $do$ declare r record; s text; n text; begin
  for r in select * from (values
    -- En prikk i Fokus trenger ikke lenger treslag. pomo er lengden på én runde, og gir rød prikk med en ring per runde
    ('gp.studie_rad(text,jsonb)', $a$if coalesce(d->>'kind', '') not in ('linden', 'spruce', 'birch', 'cherry', 'maple', 'willow') or coalesce((d->>'seed')::int, 0) not between 1 and 9999 or coalesce$a$, $b$if coalesce(d->>'kind', 'linden') not in ('linden', 'spruce', 'birch', 'cherry', 'maple', 'willow') or coalesce((d->>'seed')::int, 1) not between 1 and 9999 or coalesce((d->>'pomo')::int, 25) not between 5 and 120 or coalesce$b$),
    ('gp.studie_rad(text,jsonb)', $a$return jsonb_build_object('kind', d->>'kind', 'seed', (d->>'seed')::int, 'min', (d->>'min')::int, 'at', (d->>'at')::bigint);$a$, $b$return jsonb_strip_nulls(jsonb_build_object('kind', d->>'kind', 'seed', (d->>'seed')::int, 'min', (d->>'min')::int, 'at', (d->>'at')::bigint, 'pomo', (d->>'pomo')::int));$b$),
    ('public.gp_hjem(text)', $a$'varsler', gp.uleste(u.id),$a$, $b$'varsler', gp.uleste(u.id), 'invitasjoner', gp.invitasjoner(u.id),$b$),
    ('public.gp_mine_data(text)', $a$    'innboks', coalesce($a$, $b$    'venner', coalesce((select jsonb_agg(x.name order by x.name) from gp.venner v join gp.users x on x.id = v.venn where v.bruker = u.id), '[]'),
    'innboks', coalesce($b$)) as x(f, a, b) loop
    s := pg_get_functiondef(r.f::regprocedure); n := replace(s, r.a, r.b); if n = s then raise exception 'fant ikke teksten i %', r.f; end if; execute n; end loop; end $do$;
