-- Fag, notater og repetisjonskort for hver bruker
create table gp.studie (usr uuid not null references gp.users on delete cascade, slag text not null check (slag in ('fag', 'notat', 'kort')), id text not null, data jsonb not null, rev int not null default 1, endret timestamptz not null default now(), primary key (usr, slag, id));
alter table gp.studie enable row level security;
revoke all on gp.studie from public, anon, authenticated;

create function gp.studie_rad(slag text, d jsonb) returns jsonb language plpgsql immutable set search_path = '' as $$
begin
  if jsonb_typeof(d) is distinct from 'object' then raise exception 'ugyldig'; end if;
  if slag = 'fag' then return jsonb_build_object('t', gp.navn(d->>'t', 80), 'c', greatest(0, least(7, coalesce((d->>'c')::int, 0))));
  elsif slag = 'notat' then
    if length(d->>'x') > 60000 then raise exception 'notat_langt'; end if;
    return jsonb_build_object('t', gp.navn(coalesce(nullif(btrim(d->>'t'), ''), '–'), 120), 'x', coalesce(d->>'x', ''), 'f', left(coalesce(d->>'f', ''), 40));
  end if;
  if coalesce(btrim(d->>'s'), '') = '' or coalesce(btrim(d->>'v'), '') = '' or gp.dato(d->>'d') = '' then raise exception 'ugyldig'; end if;
  return jsonb_build_object('s', left(d->>'s', 2000), 'v', left(d->>'v', 4000), 'f', left(coalesce(d->>'f', ''), 40), 'n', left(coalesce(d->>'n', ''), 40), 'b', greatest(0, least(4, coalesce((d->>'b')::int, 0))), 'd', gp.dato(d->>'d'));
end $$;

create function public.gp_studie(token text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); begin
  return (select jsonb_object_agg(s, coalesce((select jsonb_object_agg(x.id, x.data || jsonb_build_object('rev', x.rev, 'e', x.endret)) from gp.studie x where x.usr = u.id and x.slag = s), '{}'::jsonb)) from unnest(array['fag', 'notat', 'kort']) s); end $$;

-- Et notat som er endret på en annen enhet i mellomtiden, skrives aldri over. Da blir det en egen kopi
create function public.gp_studie_lagre(token text, endringer jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); e jsonb; d jsonb; o gp.studie; k text; i text; n int; revs jsonb := '{}'; kopi jsonb := '{}'; begin
  if jsonb_typeof(endringer) is distinct from 'array' or jsonb_array_length(endringer) not between 1 and 200 then raise exception 'ugyldig'; end if;
  perform 1 from gp.users where id = u.id for update;
  for e in select * from jsonb_array_elements(endringer) loop
    k := e->>'c'; i := e->>'id'; if coalesce(i, '') !~ '^[a-z0-9-]{1,40}$' or coalesce(k, '') not in ('fag', 'notat', 'kort') then raise exception 'ugyldig'; end if;
    if coalesce(e->'data', 'null') = 'null' then delete from gp.studie where usr = u.id and slag = k and id = i; continue; end if;
    d := gp.studie_rad(k, e->'data'); select * into o from gp.studie where usr = u.id and slag = k and id = i;
    if o.id is null then insert into gp.studie (usr, slag, id, data) values (u.id, k, i, d); n := 1;
    elsif o.data = d then n := o.rev;
    elsif k = 'notat' and o.rev <> coalesce((e->'data'->>'rev')::int, 0) and o.data->>'x' <> '' then
      kopi := kopi || jsonb_build_object(i, 'n' || left(replace(gen_random_uuid()::text, '-', ''), 12)); i := kopi->>i;
      insert into gp.studie (usr, slag, id, data) values (u.id, k, i, d || jsonb_build_object('t', left(d->>'t', 112) || ' (2)')); n := 1;
    else update gp.studie set data = d, rev = rev + 1, endret = now() where usr = u.id and slag = k and id = i returning rev into n; end if;
    revs := revs || jsonb_build_object(k || '/' || i, n);
  end loop;
  if (select count(*) > 8000 or coalesce(sum(length(data::text)), 0) > 3000000 from gp.studie where usr = u.id) then raise exception 'studie_fullt'; end if;
  return jsonb_build_object('rev', revs, 'kopi', kopi); end $$;

-- Startsiden trenger bare å vite hvor mange kort som skal repeteres, og når
do $do$ declare s text; n text; begin
  s := pg_get_functiondef('public.gp_hjem(text)'::regprocedure);
  n := replace(s, $a$'oppsett', u.oppsett,$a$, $b$'oppsett', u.oppsett, 'rep', coalesce((select jsonb_object_agg(q.d, q.n) from (select x.data->>'d' as d, count(*) as n from gp.studie x where x.usr = u.id and x.slag = 'kort' group by 1) q), '{}'::jsonb),$b$);
  if n = s then raise exception 'fant ikke hjem'; end if; execute n; end $do$;

-- Beskjeder til hele gruppa ligger sammen med kommentarene, uten oppgave
create function public.gp_beskjed(token text, kode text, tekst text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); s text := btrim(coalesce(tekst, '')); r record; begin
  if s = '' or length(s) > 1000 then raise exception 'ugyldig_kommentar'; end if;
  if (select count(*) from gp.kommentarer k where k.plan = p.id) >= 2000 then raise exception 'for_stort'; end if;
  insert into gp.kommentarer (plan, oppgave, usr, tekst) values (p.id, '', u.id, s);
  for r in select x.id from gp.people x where x.plan = p.id loop perform gp.varsle(p.id, r.id, u.id, '', u.name || ': ' || s); end loop;
  perform gp.endret(p.id); return '{"ok":true}'; end $$;
do $do$ declare s text; n text; begin
  s := pg_get_functiondef('public.gp_kommenter(text,text,text,text)'::regprocedure);
  n := replace(s, $a$k.plan = p.id and k.at < now()$a$, $b$k.plan = p.id and k.oppgave <> '' and k.at < now()$b$);
  if n = s then raise exception 'fant ikke kommenter'; end if; execute n; end $do$;

revoke all on function gp.studie_rad(text, jsonb) from public, anon, authenticated;
revoke all on function public.gp_studie(text), public.gp_studie_lagre(text, jsonb), public.gp_beskjed(text, text, text) from public, anon, authenticated;
grant execute on function public.gp_studie(text), public.gp_studie_lagre(text, jsonb), public.gp_beskjed(text, text, text) to anon;
