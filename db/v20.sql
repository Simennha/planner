-- Innboks, oppsett og kalenderlenker for hver bruker. Kryss fra startsiden, og «jeg står fast»
create table gp.innboks (usr uuid not null references gp.users on delete cascade, id text not null, data jsonb not null, laget timestamptz not null default now(), primary key (usr, id));
create table gp.kalendere (id uuid primary key default gen_random_uuid(), usr uuid not null references gp.users on delete cascade, lenke text not null, navn text not null default '', hentet timestamptz, provd timestamptz, feil text, opptatt jsonb not null default '[]', frister jsonb not null default '[]', unique (usr, lenke));
alter table gp.innboks enable row level security; alter table gp.kalendere enable row level security;
revoke all on gp.innboks, gp.kalendere from public, anon, authenticated;
alter table gp.users add column oppsett jsonb not null default '{}';

create function public.gp_innboks(token text, endringer jsonb) returns void language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); e jsonb; d jsonb; begin
  if jsonb_typeof(endringer) <> 'array' or jsonb_array_length(endringer) not between 1 and 200 then raise exception 'for_stort'; end if;
  for e in select * from jsonb_array_elements(endringer) loop
    d := nullif(e->'data', 'null'::jsonb);
    if d is null then delete from gp.innboks where usr = u.id and id = e->>'id';
    else insert into gp.innboks (usr, id, data) values (u.id, left(e->>'id', 40), jsonb_strip_nulls(jsonb_build_object('t', gp.navn(d->>'t', 120), 'd', nullif(gp.dato(d->>'d'), ''), 'g', case when d->>'g' in ('1', '2') then d->'g' end, 'u', left(d->>'u', 200))))
      on conflict (usr, id) do update set data = excluded.data; end if;
  end loop;
  if (select count(*) from gp.innboks where usr = u.id) > 500 then raise exception 'for_stort'; end if; end $$;

create function public.gp_oppsett(token text, endring jsonb) returns void language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); n jsonb; k text; begin
  if jsonb_typeof(endring) <> 'object' then raise exception 'ugyldig'; end if;
  for k in select jsonb_object_keys(endring) loop if k not in ('tak', 'fest', 'skjult') then raise exception 'ugyldig'; end if; end loop;
  if endring ? 'tak' and (endring->>'tak')::numeric not between 1 and 12 then raise exception 'ugyldig'; end if;
  foreach k in array array['fest', 'skjult'] loop if endring ? k and jsonb_typeof(endring->k) <> 'array' then raise exception 'ugyldig'; end if; end loop;
  n := u.oppsett || endring; if length(n::text) > 60000 then raise exception 'for_stort'; end if;
  update gp.users set oppsett = n where id = u.id; end $$;

-- Lenken er som et passord: den sendes inn, men aldri ut igjen. Bare kalenderfunksjonen på serveren får lese den
create function public.gp_kal_start(token text, lenke text, id uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); q gp.kalendere; begin
  if lenke is not null then
    if length(lenke) > 1000 or lenke !~ '^https://' then raise exception 'ugyldig_kalender'; end if;
    if (select count(*) from gp.kalendere x where x.usr = u.id) >= 5 and not exists (select 1 from gp.kalendere x where x.usr = u.id and x.lenke = gp_kal_start.lenke) then raise exception 'for_mange_kalendere'; end if;
    if gp.count_attempts('kal', u.id::text, '1 hour') >= 20 then raise exception 'for_mange'; end if; insert into gp.attempts (kind, who) values ('kal', u.id::text);
    return jsonb_build_object('lenke', lenke, 'usr', u.id);
  end if;
  update gp.kalendere x set provd = now() where x.usr = u.id and x.id = gp_kal_start.id and (x.provd is null or x.provd < now() - interval '10 minutes') returning x.* into q;
  if q.id is null then return '{}'; end if; return jsonb_build_object('lenke', q.lenke, 'usr', u.id); end $$;
create function public.gp_kal_lagre(usr uuid, lenke text, navn text, opptatt jsonb, frister jsonb, feil text) returns void language sql security definer set search_path = '' as $$
  insert into gp.kalendere as k (usr, lenke, navn, hentet, provd, opptatt, frister) select usr, lenke, left(navn, 80), now(), now(), opptatt, frister where feil is null
    on conflict (usr, lenke) do update set navn = excluded.navn, hentet = now(), provd = now(), feil = null, opptatt = excluded.opptatt, frister = excluded.frister;
  update gp.kalendere k set feil = gp_kal_lagre.feil, provd = now() where gp_kal_lagre.feil is not null and k.usr = gp_kal_lagre.usr and k.lenke = gp_kal_lagre.lenke $$;
create function public.gp_kal_slett(token text, id uuid) returns void language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); begin delete from gp.kalendere k where k.usr = u.id and k.id = gp_kal_slett.id; end $$;

create function public.gp_kryss(token text, kode text, oppgave text, gjoremal text, ok boolean, dato text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare p gp.plans := gp.plan(token, kode); d jsonb; s jsonb; begin
  select data into d from gp.tasks where plan = p.id and id = oppgave for update; if d is null then raise exception 'oppgave_slettet'; end if;
  if gjoremal is null then d := d || jsonb_build_object('done', ok, 'gjort', case when ok then dato else '' end);
  else
    select jsonb_agg(case when x.v->>'t' = gjoremal then x.v || jsonb_build_object('ok', ok) else x.v end order by x.i) into s from jsonb_array_elements(d->'sjekk') with ordinality x(v, i);
    d := d || jsonb_build_object('sjekk', coalesce(s, '[]'::jsonb));
    if ok and not exists (select 1 from jsonb_array_elements(s) x where not (x->>'ok')::boolean) then d := d || jsonb_build_object('done', true, 'gjort', dato);
    elsif not ok and (d->>'done')::boolean then d := d || '{"done":false,"gjort":""}'; end if;
  end if;
  return public.gp_lagre(token, kode, jsonb_build_array(jsonb_build_object('c', 'tasks', 'id', oppgave, 'data', d))); end $$;

do $do$ declare s text; n text; begin
  s := pg_get_functiondef('gp.oppgave(jsonb)'::regprocedure);
  n := replace(s, $a$coalesce(d->'deps', '[]')) x), '[]'::jsonb)); end$a$, $b$coalesce(d->'deps', '[]')) x), '[]'::jsonb)) || case when coalesce((d->>'fast')::boolean, false) and not coalesce((d->>'done')::boolean, false) then '{"fast":true}'::jsonb else '{}'::jsonb end; end$b$);
  if n = s then raise exception 'fant ikke oppgave'; end if; execute n;
  s := pg_get_functiondef('public.gp_lagre(text,text,jsonb)'::regprocedure);
  n := replace(s, $a$          if o->>'done' <> d->>'done' then$a$, $b$          if d ? 'fast' and not o ? 'fast' then perform gp.loggfor(p.id, u.id, 'står fast med ' || t); for r in select x.id from gp.people x where x.plan = p.id loop perform gp.varsle(p.id, r.id, u.id, k, u.name || ' står fast med ' || t || '.'); end loop; end if;
          if o->>'done' <> d->>'done' then$b$);
  if n = s then raise exception 'fant ikke lagre'; end if; execute n;
  s := pg_get_functiondef('public.gp_hjem(text)'::regprocedure);
  n := replace(s, $a$jsonb_agg(jsonb_build_object('ok', q->'ok'))$a$, $b$jsonb_agg(case when x.data->>'who' = m.person then q else jsonb_build_object('ok', q->'ok') end)$b$);
  if n = s then raise exception 'fant ikke hjem 1'; end if; s := n;
  n := replace(s, $a$'varsler', gp.uleste(u.id),$a$, $b$'varsler', gp.uleste(u.id), 'oppsett', u.oppsett,
    'innboks', coalesce((select jsonb_agg(x.data || jsonb_build_object('id', x.id) order by x.laget) from gp.innboks x where x.usr = u.id), '[]'::jsonb),
    'kalendere', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'navn', x.navn, 'hentet', x.hentet, 'feil', x.feil, 'opptatt', x.opptatt, 'frister', x.frister) order by x.navn) from gp.kalendere x where x.usr = u.id), '[]'::jsonb),$b$);
  if n = s then raise exception 'fant ikke hjem 2'; end if; execute n; end $do$;

revoke all on all functions in schema gp from public, anon, authenticated;
revoke all on function public.gp_innboks(text, jsonb), public.gp_oppsett(text, jsonb), public.gp_kal_start(text, text, uuid), public.gp_kal_lagre(uuid, text, text, jsonb, jsonb, text), public.gp_kal_slett(text, uuid), public.gp_kryss(text, text, text, text, boolean, text) from public, anon, authenticated;
grant execute on function public.gp_innboks(text, jsonb), public.gp_oppsett(text, jsonb), public.gp_kal_slett(text, uuid), public.gp_kryss(text, text, text, text, boolean, text) to anon;
grant execute on function public.gp_kal_start(text, text, uuid), public.gp_kal_lagre(uuid, text, text, jsonb, jsonb, text) to service_role;
