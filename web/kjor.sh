#!/bin/sh
# kjor.sh test… : ny database før hver test, bare feil og sluttlinjen vises
cd /home/claude/gp/web
for t in "$@"; do timeout 60 bash ../db/ny_db.sh </dev/null >/dev/null 2>&1; timeout 170 python3 -u $t.py </dev/null >/tmp/$t.log 2>&1; echo "== $t"; grep -E "^FEIL|sjekker|Error|error" /tmp/$t.log | cut -c1-700; pkill -f "^node --experimental-strip"; done; true
