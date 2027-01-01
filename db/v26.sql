-- Eksamenstider fra emnesidene til NTNU. Felles for alle og uten persondata, så hvert emne hentes høyst én gang i døgnet
create table gp.eksamener (kode text primary key check (kode ~ '^[A-ZÆØÅ]{2,6}[0-9]{3,4}[A-Z]?$'), data jsonb not null check (length(data::text) < 20000), hentet timestamptz not null default now());
alter table gp.eksamener enable row level security;
revoke all on gp.eksamener from public, anon, authenticated;
create function public.gp_kal_eksamen(koder text[]) returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_object_agg(e.kode, e.data), '{}') from gp.eksamener e where e.kode = any (koder) and e.hentet > now() - interval '1 day' $$;
create function public.gp_kal_eksamen_ny(kode text, data jsonb) returns void language sql security definer set search_path = '' as $$
  insert into gp.eksamener values (kode, data, now()) on conflict on constraint eksamener_pkey do update set data = excluded.data, hentet = now() $$;
revoke all on function public.gp_kal_eksamen(text[]), public.gp_kal_eksamen_ny(text, jsonb) from public, anon, authenticated;
grant execute on function public.gp_kal_eksamen(text[]), public.gp_kal_eksamen_ny(text, jsonb) to service_role;
