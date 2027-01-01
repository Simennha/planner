#!/bin/sh
# Henter en sikkerhetskopi tilbake til en TOM database: gjenopprett.sh kopi.dump.gpg "postgresql://…"
# Trenger den private nøkkelen i gpg. Kalenderlenkene må kobles til på nytt, fordi nøkkelen deres ligger i Supabase Vault og ikke følger med
set -eu
fil=$1; til=$2; rom=$(mktemp -d); trap 'rm -rf "$rom"' EXIT; umask 077
[ "$(psql "$til" -Atc "select count(*) from information_schema.schemata where schema_name = 'gp'")" = 0 ] || { echo 'Databasen har allerede skjemaet gp. Bruk en tom database' >&2; exit 1; }
gpg --batch --quiet --output "$rom/db" --decrypt "$fil"
psql "$til" -q -v ON_ERROR_STOP=1 -c 'set client_min_messages = warning; create schema if not exists extensions; create extension if not exists pgcrypto with schema extensions'
psql "$til" -q -v ON_ERROR_STOP=1 -c "do \$\$ begin if not exists (select 1 from vault.decrypted_secrets where name = 'gp_nokkel') then perform vault.create_secret(encode(extensions.gen_random_bytes(32), 'hex'), 'gp_nokkel', 'Gruppeplan'); end if; end \$\$"
pg_restore --list "$rom/db" | grep -v ' SCHEMA - public \| COMMENT - SCHEMA public \| ACL - SCHEMA public \|DEFAULT ACL' >"$rom/liste"
pg_restore --no-owner --exit-on-error --single-transaction --use-list="$rom/liste" --dbname="$til" "$rom/db"
psql "$til" -Atc "select 'Brukere: ' || (select count(*) from gp.users) || ', prosjekter: ' || (select count(*) from gp.plans)"
