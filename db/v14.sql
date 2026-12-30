-- Bare gruppelederen bytter plasser. Et medlem velger selv én gang, når det ikke har noen plass
create or replace function public.gp_jeg_er(token text, kode text, person text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); k text; begin
  if exists (select 1 from gp.members m where m.plan = p.id and m.usr = u.id and m.person is not null and m.person is distinct from gp_jeg_er.person) then raise exception 'bare_eier'; end if;
  k := gp.velg_person(p.id, u.id, person);
  update gp.members m set person = k where m.plan = p.id and m.usr = u.id;
  perform gp.endret(p.id); return jsonb_build_object('person', k); end $$;
create function public.gp_plass(token text, kode text, bruker uuid, person text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); a gp.members; b gp.members; begin
  if not gp.er_eier(p.id, u.id) then raise exception 'bare_eier'; end if;
  perform 1 from gp.plans where id = p.id for update;
  select * into a from gp.members m where m.plan = p.id and m.usr = bruker; if a.usr is null then raise exception 'person_finnes_ikke'; end if;
  if not exists (select 1 from gp.people x where x.plan = p.id and x.id = gp_plass.person) then raise exception 'person_finnes_ikke'; end if;
  if a.person is not distinct from gp_plass.person then return '{"ok":true}'; end if;
  select * into b from gp.members m where m.plan = p.id and m.person = gp_plass.person;
  if b.usr is not null then update gp.members m set person = null where m.plan = p.id and m.usr = b.usr; end if;
  update gp.members m set person = gp_plass.person where m.plan = p.id and m.usr = a.usr;
  if b.usr is not null and a.person is not null then update gp.members m set person = a.person where m.plan = p.id and m.usr = b.usr; end if;
  perform gp.loggfor(p.id, u.id, case when b.usr is null then 'ga ' || (select name from gp.users where id = a.usr) || ' en annen plass' else 'byttet plass på ' || (select name from gp.users where id = a.usr) || ' og ' || (select name from gp.users where id = b.usr) end);
  perform gp.endret(p.id); return '{"ok":true}'; end $$;
-- Gjestelenken viser bare datolinjen og blokkene: ingen beskrivelser, frister, avhengigheter, kommentarer, møter eller navn på milepæler
create or replace function public.gp_gjest_se(lenke text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare p gp.plans := gp.finn_lenke(lenke); begin
  if p.id is null then return '{"feil":"ugyldig_lenke"}'; end if;
  return jsonb_build_object('title', p.title, 'rev', p.rev, 'personer', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'name', x.name) order by x.pos, x.id) from gp.people x where x.plan = p.id and not exists (select 1 from gp.members m where m.plan = p.id and m.person = x.id)), '[]'::jsonb),
    'plan', jsonb_build_object('title', p.title, 'start', p.start, 'end', coalesce(p."end"::text, ''), 'helg', p.helg, 'milepaeler', coalesce((select jsonb_agg(jsonb_build_object('t', '', 'd', x->>'d')) from jsonb_array_elements(p.milepaeler) x), '[]'::jsonb)),
    'people', (select coalesce(jsonb_object_agg(x.key, x.value || jsonb_build_object('borte', (select coalesce(jsonb_agg(b - 't'), '[]'::jsonb) from jsonb_array_elements(x.value->'borte') b))), '{}'::jsonb) from jsonb_each(gp.personer(p.id)) x),
    'tasks', coalesce((select jsonb_object_agg(t.id, jsonb_build_object('title', t.data->'title', 'days', t.data->'days', 'who', t.data->'who', 'pos', t.data->'pos', 'done', t.data->'done', 'fra', t.data->'fra', 'gjort', t.data->'gjort')) from gp.tasks t where t.plan = p.id), '{}'::jsonb)); end $$;
revoke all on function public.gp_plass(text, text, uuid, text) from public, anon, authenticated;
grant execute on function public.gp_plass(text, text, uuid, text) to anon;
notify pgrst, 'reload schema';
-- Oppgaver: «home» er raden den hører til, «av» den som laget den. Settes her, ikke av nettleseren.
-- Et medlem kan ta over, og gi tilbake det det har tatt. Å gi bort eller slette noe man har fått, er det bare gruppelederen som kan
do $do$ declare s text := pg_get_functiondef('public.gp_lagre(text,text,jsonb)'::regprocedure); n text; r record; begin
  for r in select * from (values
    ($a$        if o is not null then
          delete from gp.tasks where$a$, $b$        if o is not null then
          if not eier and o->>'av' is distinct from meg then raise exception 'ikke_slette'; end if;
          delete from gp.tasks where$b$),
    ($a$        d := gp.oppgave(d); t :=$a$, $b$        d := gp.oppgave(d);
        select q.data into f0 from gp.papirkurv q where o is null and q.plan = p.id and q.oppgave = k limit 1;
        d := d || jsonb_build_object('av', case when o is null then coalesce(f0->>'av', meg) else o->>'av' end, 'home', case when o is null then coalesce(f0->>'home', d->>'who') when o->>'who' = d->>'who' or d->>'who' is not distinct from meg then coalesce(o->>'home', o->>'who') else d->>'who' end);
        t :=$b$),
    ($a$and not leder and o->>'who' is distinct from meg and d->>'who' is distinct from meg then raise$a$, $b$and not eier and d->>'who' is distinct from meg and not (o->>'who' is not distinct from meg and o->>'home' = d->>'who') then raise$b$),
    ($a$r record; begin$a$, $b$r record; f0 jsonb; begin$b$)) x(a, b) loop
    n := replace(s, r.a, r.b); if n = s then raise exception 'fant ikke: %', r.a; end if; s := n; end loop;
  execute s; end $do$;
