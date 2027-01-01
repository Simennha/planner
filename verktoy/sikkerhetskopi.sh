#!/bin/sh
# Kryptert sikkerhetskopi av databasen. Kjøres av cron på en maskin du eier, aldri i dette repoet (det er offentlig).
#   GP_DB     tilkoblingen fra Supabase: Project Settings, Database, Connection string, «Session pooler»
#   GP_NOKKEL den offentlige nøkkelen (fil). Den private trengs bare for å hente noe tilbake, og skal ikke ligge på samme maskin
#   GP_MAPPE  hvor kopiene havner. Alt eldre enn 30 dager slettes
# Filene til brukerne ligger i deres egen OneDrive, så databasen er alt som må kopieres
set -eu
: "${GP_DB:?}" "${GP_NOKKEL:?}" "${GP_MAPPE:?}"
umask 077; mkdir -p "$GP_MAPPE"; ut="$GP_MAPPE/gruppeplan-$(date +%Y%m%d-%H%M).dump.gpg"; rom=$(mktemp -d); trap 'rm -rf "$rom"' EXIT
pg_dump "$GP_DB" --format=custom --no-owner --schema=gp --schema=public --file="$rom/db"
[ "$(pg_restore --list "$rom/db" | grep -c 'TABLE DATA gp ')" -gt 5 ] || { echo 'Kopien mangler tabeller' >&2; exit 1; }
gpg --batch --quiet --homedir "$rom" --trust-model always --recipient-file "$GP_NOKKEL" --output "$ut.del" --encrypt "$rom/db"; mv "$ut.del" "$ut"
find "$GP_MAPPE" -name 'gruppeplan-*.dump.gpg' -mtime +30 -delete
echo "Lagret $ut ($(wc -c <"$ut") byte)"
