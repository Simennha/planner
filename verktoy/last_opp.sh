V=$1; cd /home/claude/gp/web; K=${SUPABASE_ANON_KEY:?mangler}; U=https://uvzfpmkpmbllqqbctvzh.supabase.co/storage/v1/object
for f in index.html app.js en/index.html en/app.js manifest.webmanifest ikon-192.png ikon-512.png apple-touch-icon.png forside.png forside-en.png sw.js pc/index.html pc.js pc-modell.js pc.webmanifest; do case $f in *.html) t=text/html;; *.js) t=text/javascript;; *.png) t=image/png;; *) t=application/json;; esac
curl -s -o /tmp/r.txt -w '%{http_code} ' -X POST "$U/kilde/$V/$f" -H "apikey: $K" -H "Authorization: Bearer $K" -H "Content-Type: $t" --data-binary @$f; done; echo
mkdir -p /tmp/p$V && cd /tmp/p$V && rm -rf public sum.txt && sh /home/claude/gp/web/ut${V#v}/bygg.sh | grep -c OK; base64 -w0 /home/claude/gp/web/ut${V#v}/bygg.sh
