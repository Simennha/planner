-- Bare for tester: Supabase har Vault fra før
create schema if not exists vault; create table vault.hemmelig (name text primary key, decrypted_secret text not null);
create view vault.decrypted_secrets as select * from vault.hemmelig;
create function vault.create_secret(s text, n text, d text default '') returns uuid language sql as $$ insert into vault.hemmelig values (n, s); select gen_random_uuid() $$;
