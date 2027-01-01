# Gruppeplan: designregler (v14, «miksen»: Rolig med Kalender-palett)
- Farger betyr alltid det samme: grå = ferdig, grønn = i gang, gul = i gang over tiden, blå = ikke startet, rød = skulle vært startet eller frist passert. Ikke bruk dem til pynt.
- Bunn #f7f7f5, hvite flater, skrift #20242c, handlinger mørkeblå #28407a. Libre Franklin. 5 px hjørner, 1 px streker, ingen skygger unntatt det som ligger over siden.
- Én fylt knapp per visning («+ Ny oppgave»). Resten er hvite med ramme. Faner er understreket.
- PC (fra 700 px): sammenhengende tidslinje. Mobil: ukevisning (#uker) uten piler; avhengigheter velges i arket.
- Piler går fra oppgaven som må bli ferdig, og peker på den som venter. Rød stiplet = går ikke opp. Forutsetningen er ferdig = svak pil.
- Bevegelse skal fortelle noe: dagmarkør, sporing av koblinger, løpende datoer ved dra, drakant for varighet, blink på andres endringer. Slås av med prefers-reduced-motion.
- Korte setninger på bokmål. Hver side sjekkes i 1280 og 390 px.

- Prognose: forsinket arbeid strekkes til i dag og skyver resten. Tid over planen skraveres i blokken; arket viser både plan og prognose. Samme regler i app.js (`legg`) og db/kalender.ts: endres den ene, må den andre endres.
- Fravær skraveres i raden, milepæler er en rute med prikket linje. Ingen nye farger for nye ting.
- Alle flater bruker variabler (--flate, --hov, --kant2, --pa), så mørk modus følger med. Aldri faste farger i ny CSS.
- Tekst skrives på bokmål i kilden og får en linje i en.txt. lag_en.mjs stopper hvis en oversettelse mangler.
- Møter ligger i panelet på Oppgaver, ikke i egen fane. De vises som ring i tidslinjen og egen linje i ukevisningen.
- Tidsvalget har én rute per kvarter. Trykk utenfor gyldige dager går tilbake til planen.
- Ledig plass i en rad = datofeltet «fra» på oppgaven. Drag som ikke går, spretter tilbake uten melding.
- Fristen er rød, og streken går ned fra venstre kant av datoen. Milepæler likt. Møtedatoer har ring i datolinjen; trykk åpner referatet i sidepanelet.
- Gjestelenken viser datolinje og blokker i samme side som planen (lesL 'gj'). Ved innmelding byttes bare det rundt.
- Plassbytte og å gi/slette tildelte oppgaver er bare for gruppelederen. «home» = raden oppgaven hører til, «av» = den som laget den; begge settes i databasen.

# v15 «Tittelfelt» (del39.py)
- Felter er ruter i én felles ramme: liten etikett øverst, verdien i halvfet under. Naboer deler strek (margin -1 px). Bruk <div class="fe"><label>…</label><felt></div>; del39 pakker inn etikett + felt automatisk.
- Send-knappen er siste rute i rammen. Knapper som hører sammen, står inntil hverandre. Ingen avrunding, heller ikke på blokkene.
- Hovedvalg og valgt fane er mørke (--ink). Aktivt felt er blått, feil er rødt. Rammefargen er --str, dempet i mørk modus.
- «Hjelp» og «Meny» står som ord på PC og ikoner på mobil.

# v16 gjøremål (del40.py, db/v16.sql)
- Grønt betyr gjort. Helt grønn = ferdig, lys grønn = i gang, blå = ikke startet, gul = over tiden, rød = skulle vært startet. (Grå for ferdig er ute.)
- En oppgave med gjøremål deles i like store deler og fylles grønn fra venstre etter antall kryss. Streker: svak blå i blå blokker, svak grå ellers. --p (0–1) er andelen, --n antallet.
- Siste kryss gjør oppgaven ferdig. Dobbelttrykk gjør hele grønn uten å røre kryssene, så angring husker dem.
- CSV: kolonnen gjøremål, skilt med |, [x] foran det som er gjort.

# v17 (del41.py, del42.py, db/v17.sql)
- Frist = arbeidet er ferdig før datoen. fristEtter() gir selve datoen som første dag som er for sent.
- Ledige dager merkes med trykk eller dra. Dobbelttrykk, Enter, «Ny oppgave» eller å begynne å skrive åpner navnefeltet i tidslinjen. Enter lagrer, Esc avbryter.
- Startsiden: blokker og møter åpnes i sidepanelet (hjP), prosjektet lastes bak. Under musa vises avhengigheter, også andres oppgaver som venter-på.
- Datolinjen dras for å bla, dobbelttrykk går til i dag. Startsiden har fire uker luft på hver side.

# v18 (del43.py)
- Delete sletter valgt blokk. Det går ikke når noe venter på den: egne avhengigheter fjernes først, andres stopper slettingen. Samme regel for knappen.
- «Venter på» kan endres i panelet på alle skjermer.

# v19 (del44.py, db/v19.sql)
- Soloprosjekter har fanen «Gjøremål»: løse gjøremål (gp.plans.gjoremal, høyst 200) og under dem gjøremålene fra hver oppgave. Tittelen åpner oppgaven, ferdige oppgaver ligger i en foldet del.
- Samme regler som i oppgaven: Enter for flere på rad, lim inn liste, ett trykk krysser av. Leselenken får ikke de løse gjøremålene.

# Regel for nye funksjoner
- Appen skal gi netto mindre arbeid. Ingen obligatoriske felt utover tittel, ingen loggføring, ingenting skrives to ganger. Appen foreslår, brukeren godtar med ett trykk.

# v20 (idag.js, del45.py, del46.py, sw.js, db/v20.sql, db/hent.ts)
- Startsiden begynner med «I dag»: neste gjøremål fra hvert prosjekt, og innboksen. Tidspunkt leses av teksten (hurtig). Fem linjer vises, resten bak «Vis til» og «Senere».
- Til høyre vises bare det som krever noe: tid som mangler, tre frister i samme uke, gjøremål som ble igjen, og frister fra kalenderen. Er det ingenting, finnes ikke kolonnen.
- Kalenderlenker hentes av funksjonen «hent». Bare tidspunkter og frister lagres. Lenken sendes aldri ut igjen.
- Ukeplanen: én dag i planen er 4 timer, høyst 6 timer om dagen (kan endres), kl. 08 til 20. Flyttede blokker festes i oppsett.fest.
- «Hva om»: alt går til hva[] i stedet for serveren til man lagrer. «Fordel på nytt» bruker samme visning.
- Uten nett: siste kopi av startsiden og åtte prosjekter ligger på enheten, og endringer i kø (gp-ko). Utlogging tømmer alt.

# v21 (del47.py)
- Ferdige oppgaver er grå (--fer). Grønt brukes bare om framdrift i en oppgave som er i gang.

# PC-appen (pc/, og web/pc/ på nettsiden)
- Bare tidslinjen øverst og gjøremål under. Innlogging første gang. Et trykk på en blokk viser gjøremålene i oppgaven.
- Artifactet henter data med curl (krever «full-access», gjelder bare egen Claude-organisasjon). Nettutgaven /pc henter direkte og kan installeres av alle.
- modell.js lages av pc/bygg.py fra web/app.js og web/idag.js.

# v22 (del48.py, db/kalender.ts)
- Alle egne blokker kan dobbelttrykkes ferdige, også på startsiden. Rekkefølgen i raden er bare pos: en oppgave som blir ferdig før tiden, blir liggende der den er. De ferdige forrest ligger fast (ferdN).
- Møteringen på startsiden ligger i raden til prosjektet, ikke i datolinjen.

# v23 (del49.py, del50.py, db/v22.sql)
- Eget fravær gjelder som standard alle prosjektene (gp.users.fravar, kopi i radene merket g). Grunnen vises bare der den ble skrevet.
- Møtesirkelen ligger i nedre høyre hjørne av dagen, litt utenfor blokken. Flere møter samme dag vises som to eller tre lag.
- Startsiden har ingen prosjektbokser: navnet på tidslinjen åpner prosjektet. Ferdige prosjekter står som lenker under.
- Ctrl + Z virker også på startsiden, og et tomt svar fra databasen regnes ikke som nettbrudd.

# v25 (del52.py)
- Startsiden har én angreliste (hjH) for flytting, avkryssing og endringer i panelet. Den tømmes ikke når panelet lukkes. Ctrl + Z overlates til nettleseren bare når det står ulagret tekst i feltet.

# v26 og v27 (del53.py, del54.py)
- Logo: to forskjøvne blokker og navnet (logo.txt, tegnet i Libre Franklin). App-ikonet er de samme blokkene. Forsidebildene lages lyse og mørke med bilde.py.
- Alt skal være ferdig dagen før fristen. Det gjelder oppgavens egen frist og prosjektets.
- Spørsmålstegnet ligger ved Meny på alle sider der det er noe å forklare: startsiden, nytt prosjekt, avtal møte, møtesiden og prosjektet. Ikke innlogging, profil, varsler og innstillinger.
- Møtesiden: «Opprett møte» bruker den beste tiden, «Velg annen tid» lar eieren merke et område.
- Åpne faner laster seg selv på nytt når en ny utgave er lagt ut, men ikke mens noe skrives eller venter på å bli lagret.

# v28 Fag (fag.js, del55.py, db/v23.sql)
- «Fag og notater» (#fag, #fag/<fag eller notat>, #fag/repetisjon) er en side som profil og varsler: `under === 'fag'`.
- Ingenting kobles for hånd: prosjekter, oppgaver, gjøremål og forelesninger hører til et fag når emnekoden eller navnet står i dem. Hver ting finnes bare ett sted.
- Alt lagres mens du skriver. Siste utgave av hver ting ligger i køen (gp-c-stko) og sendes når du tar en pause eller får nett. Er notatet endret på en annen enhet i mellomtiden, blir din utgave en egen kopi.
- Ingen KI i appen: «Lag kort» kopierer en bestilling, og svaret limes inn (S: og V:).
- Notater er Markdown. All tekst går gjennom esc/lenk i mdT. Formler blir MathML, så siden trenger ingen nye skrifter eller unntak i CSP.

# v29 Uttrykket (del56.py). Går foran det som står om farger og skrift lenger opp
- Ruteark om dagen, blåkopi om natten. Barlow i teksten, Barlow Semi Condensed i overskrifter. Lyse streker (--str). Fylte knapper er mørke (--ink), aldri blå. «Legg til» er en hvit rute i samme ramme som feltet.
- Rutene er en skala, ikke pynt: på dagen er én rute et kvarter. Bruk dem ikke andre steder.
- Fagfargene (--f0 til --f7) er bare en liten rute ved navnet, og en svak tone i dagen. Hele fylte blokker er alltid status.
- Fra 1100 px står menyen fast til venstre. Det er samme meny som på mobil (#meny), så nye valg legges bare inn ett sted.
- Startsiden: hurtigfeltet, dagen, oppgavene. Stiplede blokker i dagen er forslag fra appen.
- Kalenderen: navn og rom lagres bare for undervisning og eksamen.

# v30 Hvem appen er for (del57.py)
- Appen er én studieplass for hver enkelt. Gruppeprosjekter er noe man kobler på. «Bare for meg» er standard, og en fil med flere personer gir gruppeprosjekt av seg selv.
- I gruppa er appen et verktøy for å koordinere: hvem har ansvar for hva, og ett sted for beskjeder, lenker, filer og møter («Felles»). Vis aldri hvem som har brukt mest tid eller gjort mest.
- «Be om gjennomlesing» lager en vanlig oppgave hos en annen, så varsel, avhengighet og angre virker som ellers.

## v31: Fokus

- Treet og skogen kommer fra artefactet Focus. `fokus.js` er tegneren og timerreglene derfra, lastet bare når noen bruker dem. `skog.js` er koblingen til siden og legges inn av `del58.py`.
- Bildet er pikselkunst på blåkopi, også om dagen. Bare trærne har farge. Rammen, knappene og skriften er sidens egne.
- Hver bruker har sin egen skog (`gp.studie`, `slag = 'tre'`). Den vises aldri til andre, og det finnes ingen sammenligning.
- Klokka følger virkelig tid, også når siden er lukket. Økten som går, ligger på enheten. Ferdige trær ligger på kontoen.
- Avbrytes økten tidlig, spør siden først og sier om treet blir med i skogen.
- Sperring av nettsteder og programmer er ikke med, fordi en nettside ikke kan se hva som ellers er åpent.

## v32: klar for flere brukere

- Filer lagres ikke. En oppgave har lenker til OneDrive, og en lenke alene på en linje i et notat vises på samme måte. Rammen er sperret med `sandbox`, og bare SharePoint og OneDrive er lov i `vercel.json`. Kan filen ikke vises, sier siden hva som må til, i stedet for å vise en tom ramme.
- Skriftene ligger i `web/skrift/`. Ingenting hentes fra Google.
- Passord, e-post og sletting av bruker krever passordet på nytt. Dialoger bruker `<dialog>`.
- «Kom i gang» ligger øverst til de tre stegene er gjort eller skjult.
- Statistikk er bare antall, én linje per døgn, og vises bare for brukere med `admin = true`. Aldri tall per person.
- Personvern og vilkår skrives i `sider.py` og publiseres først når `web/ansvarlig.json` har navn og e-post.
