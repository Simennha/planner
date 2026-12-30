-- Startsiden viser møtedatoene fra hvert prosjekt. Bare tema og tid sendes
do $do$ declare s text := pg_get_functiondef('public.gp_hjem(text)'::regprocedure); n text; begin
  n := replace(s, $a$'personer', gp.personer(p.id), 'oppgaver', $a$, $b$'moter', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'title', x.data->'title', 'at', x.data->'at', 'mins', x.data->'mins')) from gp.meetings x where x.plan = p.id), '[]'::jsonb), 'personer', gp.personer(p.id), 'oppgaver', $b$);
  if n = s then raise exception 'fant ikke'; end if; execute n; end $do$;
