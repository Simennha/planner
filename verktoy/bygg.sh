#!/bin/sh
# Bygger norsk og engelsk. Trenger Python 3, Node 22 og «npm ci»
set -e
cd "$(dirname "$0")/../web"
python3 bygg.py && node --check app.js && node lag_en.mjs && node --check en/app.js
(cd ../pc && python3 bygg.py)
cp ../pc/modell.js pc-modell.js; cp ../pc/pc.js pc.js
