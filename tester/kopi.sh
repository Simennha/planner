#!/bin/sh
# Tar en kryptert kopi av testdatabasen, henter den tilbake i en tom database og sammenligner hver tabell. Kjøres som root
set -eu
T="$(cd "$(dirname "$0")" && pwd)"; R=$(mktemp -d); trap 'rm -rf "$R"' EXIT; export GNUPGHOME="$R/gpg"; mkdir -m 700 "$GNUPGHOME"
timeout 120 bash "$T/../db/ny_db.sh" >/dev/null; A='postgresql://postgres@/postgres?host=/var/tmp&port=5499'; B='postgresql://postgres@/kopi?host=/var/tmp&port=5499'
psql "$A" -q -v ON_ERROR_STOP=1 -c "set role anon; select public.gp_ny_bruker('kari@example.com','Kari','langtpassord')" >/dev/null
tok=$(psql "$A" -Atc "set role anon; select public.gp_logg_inn('kari@example.com','langtpassord')->>'token'" | tail -1)
psql "$A" -q -v ON_ERROR_STOP=1 -c "set role anon; select public.gp_studie_lagre('$tok','[{\"c\":\"bunke\",\"id\":\"b1\",\"data\":{\"t\":\"Æøå\"}},{\"c\":\"kort\",\"id\":\"k1\",\"data\":{\"s\":\"a\",\"v\":\"b\",\"f\":\"b1\",\"d\":\"2027-01-01\"}}]')" >/dev/null
gpg --batch --quiet --passphrase '' --quick-generate-key kopi default default never; gpg --armor --export kopi >"$R/offentlig.asc"
GP_DB="$A" GP_NOKKEL="$R/offentlig.asc" GP_MAPPE="$R/kopier" sh "$T/../verktoy/sikkerhetskopi.sh"
f=$(ls "$R"/kopier/*.gpg); ! grep -q 'kari@example.com' "$f"; psql "$A" -q -c 'create database kopi'; psql "$B" -q -v ON_ERROR_STOP=1 -c 'create schema extensions; create extension pgcrypto with schema extensions' -f "$T/../db/lokal.sql"
sh "$T/../verktoy/gjenopprett.sh" "$f" "$B"
tell() { psql "$1" -Atc "select format('select %L, count(*), md5(coalesce(string_agg(t::text, ''|'' order by t::text), '''')) from gp.%I t;', tablename, tablename) from pg_tables where schemaname = 'gp' order by 1" | psql "$1" -At; }
tell "$A" >"$R/a"; tell "$B" >"$R/b"; cmp "$R/a" "$R/b"; echo "$(wc -l <"$R/a") tabeller er like"
psql "$B" -Atc "set role anon; select public.gp_logg_inn('kari@example.com','langtpassord')->>'name'" | tail -1 | grep -qx Kari && echo 'Innlogging virker i kopien'
