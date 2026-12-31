-- Trærne fra fokusøktene. Hver bruker har sin egen skog
alter table gp.studie drop constraint studie_slag_check;
alter table gp.studie add constraint studie_slag_check check (slag in ('fag', 'notat', 'kort', 'tre'));
do $do$ declare s text; n text; begin
  s := pg_get_functiondef('gp.studie_rad(text,jsonb)'::regprocedure);
  n := replace(s, $a$  if coalesce(btrim(d->>'s'), '') = ''$a$, $b$  if slag = 'tre' then
    if coalesce(d->>'kind', '') not in ('linden', 'spruce', 'birch', 'cherry', 'maple', 'willow') or coalesce((d->>'seed')::int, 0) not between 1 and 9999 or coalesce((d->>'min')::int, 0) not between 1 and 1500 or coalesce((d->>'at')::bigint, 0) not between 1700000000000 and 4000000000000 then raise exception 'ugyldig'; end if;
    return jsonb_build_object('kind', d->>'kind', 'seed', (d->>'seed')::int, 'min', (d->>'min')::int, 'at', (d->>'at')::bigint);
  end if;
  if coalesce(btrim(d->>'s'), '') = ''$b$);
  if n = s then raise exception 'fant ikke rad'; end if; execute n;
  s := pg_get_functiondef('public.gp_studie(text)'::regprocedure); n := replace(s, $a$'notat', 'kort'])$a$, $b$'notat', 'kort', 'tre'])$b$);
  if n = s then raise exception 'fant ikke studie'; end if; execute n;
  s := pg_get_functiondef('public.gp_studie_lagre(text,jsonb)'::regprocedure); n := replace(s, $a$('fag', 'notat', 'kort')$a$, $b$('fag', 'notat', 'kort', 'tre')$b$);
  if n = s then raise exception 'fant ikke lagre'; end if; execute n; end $do$;
