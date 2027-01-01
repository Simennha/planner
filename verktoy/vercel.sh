#!/bin/sh
# Kjøres av Vercel ved hver push: legger de bygde filene i public/
set -e
rm -rf public; mkdir -p public/en public/pc public/skrift
for f in index.html app.js katex.js react.js react.LICENSE klynge.js en/index.html en/app.js manifest.webmanifest ikon-192.png ikon-512.png apple-touch-icon.png forside.png forside-en.png forside-mork.png forside-en-mork.png sw.js pc/index.html pc.js pc-modell.js pc.webmanifest; do cp "web/$f" "public/$f"; done
for f in public/*.js public/en/*.js; do node --check "$f"; done
cp web/skrift/* public/skrift/
for f in personvern vilkar en/privacy en/terms; do [ ! -f web/$f.html ] || cp web/$f.html public/$f.html; done
