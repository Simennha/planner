-- Fravær for alle prosjektene: brukeren har én liste, og raden i hvert prosjekt får en kopi merket med g. Grunnen står bare der den ble skrevet
alter table gp.users add column fravar jsonb not null default '[]';

create or replace function gp.medlem_person() returns trigger language plpgsql set search_path = '' as $$
begin
  if tg_op <> 'INSERT' and old.person is not null and (tg_op = 'DELETE' or new.person is distinct from old.person) then
    update gp.people q set name = coalesce(q.orig, q.name), orig = null, borte = coalesce((select jsonb_agg(x order by x->>'fra') from jsonb_array_elements(q.borte) x where not x ? 'g'), '[]'::jsonb) where plan = old.plan and id = old.person; end if;
  if tg_op <> 'DELETE' and new.person is not null and (tg_op = 'INSERT' or new.person is distinct from old.person) then
    update gp.people q set orig = q.name, name = u.name, borte = (select coalesce(jsonb_agg(x order by x->>'fra'), '[]'::jsonb) from (select e as x from jsonb_array_elements(q.borte) e
      union all select jsonb_build_object('fra', f->'fra', 'til', f->'til', 't', '', 'g', f->'id') from jsonb_array_elements(u.fravar) f where (f->>'til')::date >= current_date) y)
      from gp.users u where u.id = new.usr and q.plan = new.plan and q.id = new.person; end if;
  if tg_op = 'DELETE' then delete from gp.users where id = old.usr and gjest; end if;
  return null; end $$;

create function public.gp_fravar_alle(token text, kode text, legg jsonb, fjern text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); a date; b date; i text; r record; begin
  select * into u from gp.users where id = u.id for update;
  if legg is not null then
    a := (legg->>'fra')::date; b := (legg->>'til')::date; if a is null or b is null or b < a or b > a + 366 then raise exception 'ugyldig_fravar'; end if;
    u.fravar := coalesce((select jsonb_agg(x) from jsonb_array_elements(u.fravar) x where (x->>'til')::date >= current_date), '[]'::jsonb);
    if jsonb_array_length(u.fravar) >= 20 then raise exception 'ugyldig_fravar'; end if;
    i := left(replace(gen_random_uuid()::text, '-', ''), 12); update gp.users set fravar = u.fravar || jsonb_build_object('id', i, 'fra', a::text, 'til', b::text) where id = u.id;
  else
    i := fjern; update gp.users set fravar = coalesce((select jsonb_agg(x) from jsonb_array_elements(u.fravar) x where x->>'id' <> i), '[]'::jsonb) where id = u.id;
  end if;
  for r in select m.plan, m.person from gp.members m join gp.people q on q.plan = m.plan and q.id = m.person where m.usr = u.id and (legg is not null or q.borte @> jsonb_build_array(jsonb_build_object('g', i))) order by m.plan loop
    update gp.people q set borte = (select coalesce(jsonb_agg(x order by x->>'fra'), '[]'::jsonb) from (select e as x from jsonb_array_elements(q.borte) e where e->>'g' is distinct from i
      union all select jsonb_build_object('fra', a::text, 'til', b::text, 't', case when r.plan = p.id then left(btrim(coalesce(legg->>'t', '')), 40) else '' end, 'g', i) where legg is not null) y) where q.plan = r.plan and q.id = r.person;
    perform gp.loggfor(r.plan, u.id, 'endret fraværet til ' || coalesce(gp.vist(r.plan, r.person), 'noen')); perform gp.endret(r.plan);
  end loop;
  return '{"ok":true}'; end $$;

do $do$ declare s text; n text; begin
  s := pg_get_functiondef('public.gp_fravar(text,text,text,jsonb)'::regprocedure);
  n := replace(s, '> 20 or', '> 40 or'); if n = s then raise exception 'fant ikke grensen'; end if; s := n;
  n := replace(s, $a$40)) order by$a$, $b$40)) || case when x->>'g' ~ '^[0-9a-f]{12}$' and exists (select 1 from gp.people q where q.plan = p.id and q.id = gp_fravar.person and q.borte @> jsonb_build_array(jsonb_build_object('g', x->'g'))) then jsonb_build_object('g', x->'g') else '{}'::jsonb end order by$b$);
  if n = s then raise exception 'fant ikke fravær'; end if; execute n; end $do$;

revoke all on function gp.medlem_person() from public, anon, authenticated;
revoke all on function public.gp_fravar_alle(text, text, jsonb, text) from public, anon, authenticated;
grant execute on function public.gp_fravar_alle(text, text, jsonb, text) to anon;
