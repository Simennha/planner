-- Forsiden får vite hvor mange gjøremål som er krysset av i hver oppgave, så blokkene kan deles inn der også. Teksten sendes ikke
do $do$ declare s text := pg_get_functiondef('public.gp_hjem(text)'::regprocedure); n text; begin
  n := replace(s, $a$x.data - 'desc' - 'sjekk')$a$, $b$(x.data - 'desc') || jsonb_build_object('sjekk', coalesce((select jsonb_agg(jsonb_build_object('ok', q->'ok')) from jsonb_array_elements(coalesce(x.data->'sjekk', '[]'::jsonb)) q), '[]'::jsonb)))$b$);
  if n = s then raise exception 'fant ikke'; end if; execute n; end $do$;
