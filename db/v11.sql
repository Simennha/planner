-- Kommentarer på oppgaver, og kalenderabonnement
create table gp.kommentarer (id bigint generated always as identity primary key, plan uuid not null references gp.plans on delete cascade, oppgave text not null, usr uuid not null references gp.users on delete cascade, tekst text not null, at timestamptz not null default now());
create index on gp.kommentarer (plan); create index on gp.kommentarer (usr);
alter table gp.kommentarer enable row level security;
alter table gp.users add column kalender text unique;

create function public.gp_kommenter(token text, kode text, oppgave text, tekst text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); s text := btrim(coalesce(tekst, '')); t text; begin
  if s = '' or length(s) > 1000 then raise exception 'ugyldig_kommentar'; end if;
  select x.data->>'title' into t from gp.tasks x where x.plan = p.id and x.id = gp_kommenter.oppgave;
  if t is null then raise exception 'oppgave_slettet'; end if;
  delete from gp.kommentarer k where k.plan = p.id and k.at < now() - interval '30 days' and not exists (select 1 from gp.tasks x where x.plan = p.id and x.id = k.oppgave);
  if (select count(*) from gp.kommentarer k where k.plan = p.id) >= 2000 then raise exception 'for_stort'; end if;
  insert into gp.kommentarer (plan, oppgave, usr, tekst) values (p.id, gp_kommenter.oppgave, u.id, s);
  perform gp.loggfor(p.id, u.id, 'kommenterte «' || t || '»'); perform gp.endret(p.id); return '{"ok":true}'; end $$;
create function public.gp_slett_kommentar(token text, kode text, id bigint) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); begin
  delete from gp.kommentarer k where k.plan = p.id and k.id = gp_slett_kommentar.id and (k.usr = u.id or gp.er_eier(p.id, u.id)); perform gp.endret(p.id); return '{"ok":true}'; end $$;

create function public.gp_kalendernokkel(token text, ny boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u gp.users := gp.bruker(token); k text := u.kalender; begin
  if ny then k := encode(extensions.gen_random_bytes(20), 'hex'); update gp.users set kalender = k where id = u.id; end if;
  return jsonb_build_object('nokkel', k); end $$;
create function public.gp_kalender(nokkel text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare i uuid; w text := gp.ip(); begin
  select x.id into i from gp.users x where x.kalender = nokkel;
  if i is null then
    if gp.count_attempts('kalender', w, '1 hour') < 60 then insert into gp.attempts (kind, who) values ('kalender', w); end if;
    return '{"feil":"ukjent"}'; end if;
  return jsonb_build_object('planer', coalesce((select jsonb_agg(jsonb_build_object('kode', p.code, 'tittel', p.title, 'start', p.start, 'slutt', p."end", 'helg', p.helg, 'fra', (select x.fra from gp.people x where x.plan = p.id and x.id = m.person),
    'oppgaver', coalesce((select jsonb_agg(jsonb_build_object('id', x.id) || x.data) from gp.tasks x where x.plan = p.id and x.data->>'who' = m.person), '[]'::jsonb),
    'moter', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'title', x.data->'title', 'at', x.data->'at', 'mins', x.data->'mins', 'place', x.data->'place', 'agenda', x.data->'agenda')) from gp.meetings x where x.plan = p.id), '[]'::jsonb)))
    from gp.members m join gp.plans p on p.id = m.plan where m.usr = i), '[]'::jsonb)); end $$;

create or replace function public.gp_hent(token text, kode text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare u gp.users := gp.auth(token); p gp.plans := gp.plan(token, kode); m gp.members; begin
  select * into m from gp.members where plan = p.id and usr = u.id;
  return jsonb_build_object('rev', p.rev, 'channel', p.channel, 'me', m.person, 'owner', m.eier, 'solo', p.solo,
    'nytt', coalesce((select jsonb_agg(y order by y.id desc) from (select l.id, l.hvem, l.tekst, l.at from gp.logg l where l.plan = p.id and l.id > m.sett and l.usr <> u.id order by l.id desc limit 50) y), '[]'::jsonb),
    'members', case when m.eier and not p.solo then (select jsonb_agg(jsonb_build_object('id', q.usr, 'name', x.name, 'email', x.email, 'gjest', x.gjest, 'person', q.person, 'owner', q.eier, 'self', q.usr = u.id) order by q.joined, x.name) from gp.members q join gp.users x on x.id = q.usr where q.plan = p.id) else '[]'::jsonb end,
    'plan', jsonb_build_object('title', p.title, 'start', p.start, 'end', coalesce(p."end"::text, ''), 'helg', p.helg),
    'people', gp.personer(p.id), 'finn', (select gp.finn_data(q, u.id) from gp.finn q where q.plan = p.id),
    'kommentarer', coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'oppgave', q.oppgave, 'navn', x.name, 'gjest', x.gjest, 'meg', q.usr = u.id, 'tekst', q.tekst, 'at', q.at) order by q.id) from gp.kommentarer q join gp.users x on x.id = q.usr where q.plan = p.id), '[]'::jsonb),
    'tasks', coalesce((select jsonb_object_agg(id, data) from gp.tasks where plan = p.id), '{}'::jsonb),
    'meetings', coalesce((select jsonb_object_agg(id, data) from gp.meetings where plan = p.id), '{}'::jsonb)); end $$;

revoke all on function public.gp_kommenter(text, text, text, text), public.gp_slett_kommentar(text, text, bigint), public.gp_kalendernokkel(text, boolean), public.gp_kalender(text) from public, anon, authenticated;
grant execute on function public.gp_kommenter(text, text, text, text), public.gp_slett_kommentar(text, text, bigint), public.gp_kalendernokkel(text, boolean), public.gp_kalender(text) to anon;
notify pgrst, 'reload schema';
