-- Soloprosjekter har en egen liste med gjøremål som ikke hører til noen oppgave
alter table gp.plans add column gjoremal jsonb not null default '[]';
create function gp.gjoremal(d jsonb) returns jsonb language plpgsql immutable set search_path = '' as $$
declare r jsonb; begin
  if jsonb_typeof(d) <> 'array' or jsonb_array_length(d) > 200 then raise exception 'ugyldig'; end if;
  select coalesce(jsonb_agg(jsonb_build_object('t', gp.navn(x->>'t', 120), 'ok', coalesce((x->>'ok')::boolean, false)) order by n), '[]'::jsonb) into r from jsonb_array_elements(d) with ordinality q(x, n);
  return r; end $$;
revoke all on function gp.gjoremal(jsonb) from public, anon, authenticated;
do $do$ declare s text; n text; begin
  s := pg_get_functiondef('public.gp_lagre(text,text,jsonb)'::regprocedure);
  n := replace(s, $a$milepaeler = gp.milepaeler(coalesce(d->'milepaeler', p.milepaeler)) where$a$, $b$milepaeler = gp.milepaeler(coalesce(d->'milepaeler', p.milepaeler)), gjoremal = case when p.solo then gp.gjoremal(coalesce(d->'gjoremal', p.gjoremal)) else p.gjoremal end where$b$);
  if n = s then raise exception 'fant ikke lagre'; end if; execute n;
  s := pg_get_functiondef('public.gp_hent(text,text)'::regprocedure);
  n := replace(s, $a$'milepaeler', p.milepaeler),$a$, $b$'milepaeler', p.milepaeler) || case when p.solo then jsonb_build_object('gjoremal', p.gjoremal) else '{}'::jsonb end,$b$);
  if n = s then raise exception 'fant ikke hent'; end if; execute n; end $do$;
