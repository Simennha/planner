create or replace function gp.oppgave(d jsonb) returns jsonb language plpgsql immutable set search_path = '' as $$
declare n int := (d->>'days')::int; begin
  if n is null or n < 1 or n > 200 or coalesce(d->>'who', '') = '' then raise exception 'ugyldig_oppgave'; end if;
  if jsonb_typeof(coalesce(d->'deps', '[]')) <> 'array' or jsonb_array_length(coalesce(d->'deps', '[]')) > 100 then raise exception 'ugyldig_oppgave'; end if;
  if coalesce(d->>'due', '') !~ '^(\d{4}-\d{2}-\d{2})?$' then raise exception 'ugyldig_oppgave'; end if;
  return jsonb_build_object('title', gp.navn(d->>'title', 60), 'days', n, 'who', left(d->>'who', 40), 'home', left(coalesce(d->>'home', d->>'who'), 40),
    'pos', coalesce((d->>'pos')::float8, 1), 'done', coalesce((d->>'done')::boolean, false), 'desc', left(coalesce(d->>'desc', ''), 2000), 'due', coalesce(d->>'due', ''),
    'deps', coalesce((select jsonb_agg(left(x, 40)) from jsonb_array_elements_text(coalesce(d->'deps', '[]')) x), '[]'::jsonb)); end $$;
