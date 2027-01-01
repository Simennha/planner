#!/bin/sh
# kjor.sh test… : ny database før hver test. Bare feil og sluttlinjen vises. Uten navn kjøres alle. Gir feilkode når noe feiler
T="$(cd "$(dirname "$0")" && pwd)"; cd "$T/../web"; feil=0
[ $# -gt 0 ] || set -- uten idagt solo slett merk hjem gj ny nytt plan samarb resten tid engelsk skyv mote gjest dobb fiks frav frist velgtid pct studie kort uu sql venner klynge
node --experimental-strip-types --no-warnings "$T/modell.mjs" | grep -E "^FEIL|sjekker" || feil=1
for t in "$@"; do timeout 60 bash ../db/ny_db.sh </dev/null >/dev/null 2>&1; timeout 285 python3 -u "$T/$t.py" </dev/null >/tmp/$t.log 2>&1 || feil=1; echo "== $t"; grep -E "^FEIL|sjekker|Error|error" /tmp/$t.log | cut -c1-700; grep -q "^FEIL" /tmp/$t.log && feil=1; pkill -f "^node --experimental-strip"; done; exit $feil
