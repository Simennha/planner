# Gruppeplan

Studieplass for studenter, med timeplan, oppgaver, flashcards, fokusøkter og gruppeprosjekter på ett sted: [gruppeplan.vercel.app](https://gruppeplan.vercel.app).

Oppgavene ligger som blokker på en tidslinje. Planen regnes ut på nytt når noe blir forsinket, også når det er noen andre man venter på. Startsiden viser hva som gjelder i dag på tvers av prosjektene.

Nettsiden er ren HTML, CSS og JavaScript på Vercel. Databasen og serverfunksjonene ligger i Supabase. Filer ligger i brukernes egen OneDrive.

## Mapper

| Mappe | Innhold |
| --- | --- |
| `web/kilde/` | Kilden: `index.html`, og JavaScript i nummererte filer som settes sammen i rekkefølge |
| `web/bygg.py`, `web/sider.py` | Lager `web/index.html`, `web/app.js`, personvern og vilkår |
| `web/lag_en.mjs`, `web/en.txt` | Den engelske utgaven, `web/en/`. Byggingen stopper hvis en tekst mangler oversettelse |
| `web/klynge.js` | Prikklyngene i Fokus, en React-komponent. Hentes bare når noen åpner Fokus |
| `web/react.js` | React og ReactDOM 18.3.1, uendret fra npm (MIT, se `react.LICENSE`) |
| `web/katex.js`, `web/skrift/` | KaTeX 0.19.6 (MIT) og Barlow (SIL OFL 1.1), uendret |
| `web/sw.js` | Gjør at siden åpner uten nett |
| `pc/`, `web/pc/` | PC-appen. Den henter regnestykket fra nettsiden når den bygges |
| `db/*.sql` | Databasen. `ny_db.sh` viser rekkefølgen, `lokal.sql` er bare for tester |
| `db/*.ts` | Serverfunksjonene `epost`, `kalender` og `hent` |
| `tester/` | Testene |
| `verktoy/` | Bygging, sikkerhetskopi og gjenoppretting |
| `web/DESIGN.md` | Regler for utseende og oppførsel |

`web/index.html`, `web/app.js`, `web/en/` og `web/pc-*.js` er bygget. Endre kilden, bygg, og legg med de bygde filene. Vercel kopierer dem og bygger ikke fra kilden. GitHub Actions stopper hvis de ikke stemmer med kilden.

## Bygge og teste

```sh
npm ci
sh verktoy/bygg.sh              # bygger norsk, engelsk og PC-appen
sudo sh tester/kjor.sh          # alle testene
sudo sh tester/kjor.sh kort uu  # to av dem
sudo sh tester/kopi.sh          # sikkerhetskopi og gjenoppretting
```

Bygging trenger Python 3 og Node 22. Testene trenger også PostgreSQL 16, Chrome og Python-pakkene `playwright`, `psycopg2-binary` og `python-docx`. De kjører mot en egen database i `/var/tmp`, aldri mot produksjon, og må kjøres som root fordi databasen startes av brukeren `postgres`.

## Personvern og vilkår

Tekstene skrives i `web/sider.py`. De publiseres når `web/ansvarlig.json` finnes, med navnet og adressen til den som har ansvaret: `{"navn": "…", "epost": "…"}`. Uten filen lages bare utkast, som ikke legges i repoet.

## Sikkerhetskopi

`verktoy/sikkerhetskopi.sh` lager en kryptert kopi av databasen og sletter kopier eldre enn 30 dager. Den kjøres av cron på en maskin du eier. **Dette repoet er offentlig, så verken kopier, tilkoblingen til databasen eller den private nøkkelen skal ligge her.**

1. Lag nøkkelen på din egen PC: `gpg --quick-generate-key gruppeplan default default never`. Ta vare på den private nøkkelen to steder. Uten den kan ingen kopi leses.
2. Legg den offentlige nøkkelen på maskinen som tar kopien: `gpg --armor --export gruppeplan > nokkel.asc`.
3. Legg dette i crontab, med tilkoblingen fra Supabase («Session pooler»):
   `15 4 * * * GP_DB='postgresql://…' GP_NOKKEL=/sti/nokkel.asc GP_MAPPE=/sti/kopier sh /sti/sikkerhetskopi.sh`
4. Prøv å hente tilbake en kopi: `sh verktoy/gjenopprett.sh kopi.dump.gpg "postgresql://…"` mot en tom database.

Kalenderlenkene er kryptert med en nøkkel i Supabase Vault som ikke følger med kopien. De må kobles til på nytt etter en gjenoppretting.

## Hemmeligheter

Nøkkelen i `app.js` er den offentlige nøkkelen til Supabase. Tilgangen styres av databasefunksjonene. `epost` trenger `BREVO_API_KEY` og `BREVO_AVSENDER` som hemmeligheter i Supabase. Uten dem er bekreftelse av e-post og «Glemt passordet?» slått av.
