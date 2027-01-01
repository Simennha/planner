# Gruppeplan: designregler

## Hva appen er
- En studieplass for hver enkelt. Gruppeprosjekter er noe man kobler på. «Bare for meg» er standard, og en fil med flere personer gir gruppeprosjekt av seg selv.
- I gruppa er appen et verktøy for å koordinere: hvem har ansvar for hva, og ett sted for beskjeder, lenker, filer og møter. Vis aldri hvem som har brukt mest tid eller gjort mest.
- Appen skal gi netto mindre arbeid. Ingen obligatoriske felt utover navn, ingen loggføring, ingenting skrives to ganger. Appen foreslår, brukeren godtar med ett trykk.
- Ingen KI i appen. Der KI er nyttig (arbeidsplan, flashcards), gir appen en prompt å kopiere, og leser CSV-filen som kommer tilbake.

## Utseende
- Ruteark om dagen, blåkopi om natten. Barlow i teksten, Barlow Semi Condensed i overskrifter. Lyse streker (`--str`), ingen avrunding, ingen skygger unntatt på det som ligger over siden, og kantene i en kortstokk.
- Status har faste farger på hele blokker: grå = ferdig, grønn = framdrift i en oppgave i gang, gul = i gang over tiden, blå = ikke startet eller venter på noen, rød = skulle vært startet eller fristen er passert. Ikke bruk dem til pynt.
- Felter er ruter i én felles ramme: liten etikett øverst, verdien under, naboer deler strek. Bruk `<div class="fe"><label>…</label><felt></div>`.
- Én fylt knapp per visning, mørk (`--ink`), aldri blå. Resten er hvite med ramme. Knapper som hører sammen, står inntil hverandre.
- Alle flater bruker variabler, så mørk modus følger med. Aldri faste farger i ny CSS, unntatt skrift på flater med fast farge.
- Bevegelse skal fortelle noe, og slås av med prefers-reduced-motion.
- Korte setninger på bokmål. Ny tekst får en linje i `en.txt`. Ikke bruk et ord som står alene i `en.txt`, som navn på en id i koden uten å legge det i NEI i `lag_en.mjs`.
- Hver side sjekkes i 1280 og 390 px, lyst og mørkt, med `tester/uu.py` (axe).

## Tidslinjen
- PC (fra 700 px): sammenhengende tidslinje. Mobil: ukevisning uten piler.
- Planen skal synes uten å rulle. Det over den holdes lavt.
- Navnet på en kort blokk står ved siden av blokken når det er ledig der. Ellers kortes det ned, og hele navnet vises ved hover og i panelet.
- Piler går fra oppgaven som må bli ferdig, til den som venter, og ligger bak blokkene. Delstrekene i en blokk står nederst, under teksten.
- Ledig plass mellom to blokker betyr at den siste venter på noen, har «Tidligst start», eller at personen er borte.

## Prognosen
- `regn` i `kilde/03-modell.js` og `db/kalender.ts` er samme regnestykke. Endres den ene, må den andre endres. `tester/modell.mjs` sammenligner dem på tilfeldige planer. PC-appen henter den fra nettsiden.
- En oppgave starter når den forrige i raden og alt den venter på, er ferdig, også hos andre. Forsinket arbeid strekkes til i dag og skyver resten.
- «Går ikke opp» er bare brutte frister, og krav som ikke kan holdes fordi rekkefølgen i raden er feil. Databasen avviser avhengigheter i ring.
- Ingenting er «i gang» før prosjektet har startet eller mens det venter på andre.
- Alt skal være ferdig dagen før fristen.

## Startsiden
- Hurtigfeltet leser dato, ukedag, «neste fredag», «hver tirsdag» og klokkeslett. Noe med et møteord og klokkeslett ligger på tidspunktet, ellers er klokkeslettet fristen. Appen foreslår aldri arbeid etter fristen.
- Til høyre vises bare det som krever noe. Er det ingenting, finnes ikke kolonnen.
- Stiplede blokker i dagen er forslag. Fra kalenderen lagres navn og rom bare for undervisning og eksamen.
- Uten nett: siste kopi ligger på enheten og endringer i kø. Utlogging tømmer alt.

## Flashcards (`kilde/11-kort.js`)
- En kortstokk er en bunke på siden. Den kan være et fag, et tema eller noe annet.
- Fire svar som i Anki: Igjen, Vanskelig, Bra og Lett. Knappene viser når kortet kommer tilbake. Høyst 20 nye kort om gangen.
- CSV: `#kortstokk;navn` og `#tema;fag` øverst, så `forside;bakside`. Det som eksporteres, kan importeres igjen uten tap. Tekstfiler fra Anki kan også leses.
- Biblioteket (`gp.bibliotek`) har ferdige kortstokker alle kan søke i. Bare brukere med `admin = true` kan legge inn. Den som legger til en kortstokk, får sin egen kopi.
- På telefonen kan man bare øve. Alt annet gjøres på PC.
- Fag og notater er tatt bort inntil videre. Det som er skrevet, ligger i `gp.studie` og følger med i «Last ned alt».

## Fokus
- Siden er én flate med prikklynger. Hver økt er en prikk, arealet følger minuttene, og de eldste ligger innerst. Gamle prikker flytter seg aldri.
- Full metning i dag, helt grå etter 60 dager. Blå er vanlige økter. Rødt brukes bare for pomodoro, med én ring per runde på 25 minutter.
- Egen klynge ligger i sentrum med en svak gul skygge langs omrisset, uten navn og ramme. Venner har navnet i midten. Skyggen toner ut når en økt starter.
- Venner ser lengde og dag, aldri klokkeslett. De åtte med nyligst økt vises. Det finnes ingen rangering eller poeng.
- Klokka følger virkelig tid, også når siden er lukket. Økter under fem minutter gir ingen prikk, og siden sier fra før økten avsluttes.

## Trygghet
- Alt som slettes, kan angres eller ligger i papirkurven i 30 dager, unntatt å slette brukeren. Å forlate et prosjekt må bekreftes.
- Passord, e-post og sletting av bruker krever passordet på nytt. Dialoger bruker `<dialog>`.
- Endrer to personer hver sitt felt i samme oppgave, blir begge med. Endrer de samme felt, får den siste beskjed om hva som ble endret.
- Den gruppelederen fjerner, kommer ikke inn igjen før lederen slipper vedkommende inn.
- Filer lagres ikke. En oppgave har lenker til OneDrive. Rammen er sperret med `sandbox`, og bare SharePoint og OneDrive er lov i `vercel.json`.
- Statistikk er bare antall, én linje per døgn, og vises bare for `admin`. Aldri tall per person.
