# Gruppeplan

Studieplass for ingeniørstudenter, med timeplan, oppgaver, notater, repetisjon og gruppeprosjekter på ett sted: [gruppeplan.vercel.app](https://gruppeplan.vercel.app).

Oppgavene ligger som blokker på en tidslinje. Planen regnes ut på nytt når noe blir forsinket, og startsiden viser hva som gjelder i dag på tvers av prosjektene.

Nettsiden er ren HTML, CSS og JavaScript på Vercel. Databasen og serverfunksjonene ligger i Supabase. Filer ligger i brukernes egen OneDrive.

## Mapper

| Mappe | Innhold |
| --- | --- |
| `app/index.html` | Grunnlaget nettsiden bygges fra |
| `web/del*.py`, `web/idag.js`, `web/fag.js` | Endringene som legges oppå, i rekkefølge |
| `web/bygg.py` | Slår sammen alt til `web/index.html` og `web/app.js` |
| `web/lag_en.mjs`, `web/en.txt` | Den engelske utgaven, `web/en/` |
| `web/pc/`, `web/pc.js` | Den lille PC-appen på `/pc` |
| `vercel.json`, `verktoy/vercel.sh` | Byggeskript og innstillinger for Vercel |
| `web/*.py` ellers | Tester i nettleser mot en lokal database |
| `web/katex.js` | KaTeX 0.19.6 (MIT), uendret. Tegner formlene i notatene, og hentes bare når et notat har en formel |
| `web/fokus.js`, `web/skog.js` | Fokus: `fokus.js` tegner treet og styrer timeren (fra artefactet Focus, hentes bare ved bruk), `skog.js` kobler det til siden. Skogen lagres per bruker, se `db/v24.sql` |
| `web/klar.js` | OneDrive-lenker, passordspørsmål, egne data, meldinger, kom i gang og statistikk |
| `web/skrift/` | Barlow og Barlow Semi Condensed (SIL Open Font License 1.1) |
| `web/sider.py` | Personvern og vilkår. Legg `{"navn": "…", "epost": "…"}` i `web/ansvarlig.json` for å publisere dem |
| `web/DESIGN.md` | Regler for utseende og oppførsel |
| `db/*.sql` | Databasen. `ny_db.sh` viser rekkefølgen |
| `db/*.ts` | Serverfunksjonene `epost`, `kalender` og `hent` |
| `pc/` | PC-appen som artifact i Claude |
| `verktoy/` | Bygging, utrulling og testkjøring |

`index.html`, `app.js` og `en/` er bygget. Endre kilden, kjør `verktoy/bygg.sh`, og legg med de bygde filene. Vercel kopierer dem til nettsiden og bygger ikke fra kilden.

## Bygge og teste

Skriptene bruker faste stier, `/home/claude/gp` og `/tmp`. Legg prosjektet der, eller bytt stiene.

```sh
sh verktoy/bygg.sh             # bygger norsk og engelsk
cd web && sh kjor.sh hjem ny   # kjører to av testsettene
```

Testene trenger PostgreSQL, Python med Playwright og psycopg2, og Node 22. Den engelske byggingen trenger pakken `acorn` i `/tmp/x`.

Nøkkelen som står i `app.js`, er den offentlige nøkkelen til Supabase. Tilgangen styres av databasefunksjonene.
