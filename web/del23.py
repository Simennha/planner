# --- footer, personvern og vilkår som egne sider. Navn og e-post må fylles ut i ansvarlig.json før publisering
import json as _j, os as _o
_a={'navn':'','epost':''}
if _o.path.exists('/home/claude/gp/web/ansvarlig.json'): _a.update(_j.load(open('/home/claude/gp/web/ansvarlig.json')))
PUBLISERBAR=bool(_a['navn'] and _a['epost'])
FOT='' if not (PUBLISERBAR or _o.environ.get('FOT')) else '<footer class="band fot"><a href="/personvern.html">Personvern</a><a href="/vilkar.html">Vilkår</a></footer>\n'
R("#tid-b .prow{",".fot{display:flex;flex-wrap:wrap;gap:0 24px;margin-top:40px;padding-block:14px 22px!important;font-size:14px}.fot a{color:inherit;display:inline-block;padding:10px 0;text-underline-offset:3px}#tid-b .prow{")
i=s.rindex('<script>'); s=s[:i]+FOT+s[i:]
def side(tittel,innhold):
    hode=s[:s.index('</head>')]; hode=hode[:hode.index('<title>')]+'<title>'+tittel+' | Gruppeplan</title>'+hode[hode.index('</title>')+8:]
    hode=re.sub(r'<meta name="description"[^>]*>\n?','',hode)
    return hode+'''<style>.tekst{max-width:680px}.tekst h2{margin-top:30px}.tekst h2:first-child{margin-top:0}.tekst p,.tekst ul{margin-top:8px;line-height:1.55}.tekst ul{padding-left:20px}.tekst li{margin-top:5px}.tekst a{color:inherit;text-underline-offset:3px}.fot{display:flex;flex-wrap:wrap;gap:0 24px;margin-top:20px;font-size:14px}.fot a{color:inherit;display:inline-block;padding:10px 0;text-underline-offset:3px}</style>
</head>
<body>
<header class="band"><div><p><a href="/" style="color:inherit;font-weight:700;text-underline-offset:3px">Til Gruppeplan</a></p><h1>'''+tittel+'''</h1><p>Sist endret 28. desember 2026.</p></div></header>
<main class="band"><div class="tekst">'''+innhold+'''</div></main>
'''+FOT+'</body>\n</html>\n'
_n=_a['navn'] or '[navn]'; _e='<a href="mailto:'+_a['epost']+'">'+_a['epost']+'</a>' if _a['epost'] else '[e-postadresse]'
PERS=f'''<p>Gruppeplan er et planleggingsverktøy for gruppeoppgaver. Her står det hvilke opplysninger appen lagrer om deg, hvorfor, og hva du kan gjøre med dem.</p>
<h2>Hvem er ansvarlig?</h2><p>{_n} er behandlingsansvarlig for Gruppeplan. Spørsmål og krav om personvern sendes til {_e}.</p>
<h2>Hva lagres?</h2><ul>
<li><strong>Bruker:</strong> navn, e-postadresse og passord. Passordet lagres bare som en kryptografisk hash, så det kan ikke leses.</li>
<li><strong>Gjest:</strong> bare navnet du skriver.</li>
<li><strong>Prosjekter:</strong> det du og gruppa legger inn, som oppgaver, datoer, møter, referater og hvem som gjør hva. Andre kan skrive inn navnet ditt før du selv blir med.</li>
<li><strong>Kommentarer:</strong> det du skriver på oppgaver, med navn og tidspunkt.</li>
<li><strong>Møtetider:</strong> hvilke timer du har merket at du kan.</li>
<li><strong>Endringslogg:</strong> hvem som gjorde hva i et prosjekt, og når. Den brukes til «Siden sist».</li>
<li><strong>Vern mot misbruk:</strong> en hash av IP-adressen din når du blant annet lager bruker, åpner en lenke eller taster feil passord.</li></ul>
<h2>Hvorfor, og med hvilket grunnlag?</h2><p>Opplysningene brukes til å gi deg tjenesten du har bedt om (personvernforordningen artikkel 6 nr. 1 bokstav b). Vernet mot misbruk og navn som andre i gruppa legger inn, bygger på en berettiget interesse i å holde tjenesten sikker og å kunne planlegge sammen (bokstav f). Opplysningene brukes ikke til reklame eller profilering, og de selges ikke.</p>
<h2>Hvem kan se dem?</h2><ul><li>Alle i et prosjekt ser navn og innhold i prosjektet. Medlemmer med egen bruker kan også se hverandres e-postadresser, så de kan invitere til møter.</li><li>Alle som har lenken til en møteavtale, ser navnene og tidene i den.</li><li>Alle som har gjestelenken til et prosjekt, kan bli med i det.</li><li>Den som driver Gruppeplan, har teknisk tilgang til databasen.</li></ul>
<h2>Hvem hjelper til med driften?</h2><ul>
<li><a href="https://supabase.com/privacy" rel="noopener noreferrer">Supabase</a> lagrer databasen. Den ligger i Stockholm.</li>
<li><a href="https://vercel.com/legal/privacy-policy" rel="noopener noreferrer">Vercel</a> leverer selve nettsiden.</li>
<li><a href="https://policies.google.com/privacy" rel="noopener noreferrer">Google Fonts</a> leverer skrifttypen.</li></ul>
<p>Nettleseren din kontakter disse direkte, så de mottar IP-adressen din og kan ha egne tekniske logger. Selskapene holder til utenfor EØS, og opplysninger kan derfor bli behandlet der. Les mer i erklæringene deres.</p>
<p>Fyller du ut møtetider fra en kalenderfil, leses filen bare i nettleseren din. Slår du på kalenderabonnement, kan alle som har den hemmelige adressen, lese oppgavene og møtene dine. Du kan lage en ny adresse når som helst.</p>
<p>Appen sender ikke noe til Claude, Google Kalender eller Outlook av seg selv. Det skjer bare når du kopierer en plan eller åpner en kalenderlenke.</p>
<h2>Hvor lenge?</h2><ul>
<li>Brukeren din lagres til du sletter den. Det gjør du under «Profil».</li>
<li>Prosjekter lagres til de slettes, eller til det ikke er igjen noen med egen bruker i dem.</li>
<li>Linjer i endringsloggen ryddes bort når de er mer enn 60 dager gamle.</li>
<li>Møteavtaler med lenke ryddes bort når det har gått mer enn 60 dager siden den siste dagen i avtalen.</li>
<li>Hashene av IP-adresser ryddes bort når de er mer enn to dager gamle.</li></ul>
<p>Ryddingen skjer når appen er i bruk, så det kan ta noe lengre tid. Sletter du brukeren, slettes kommentarene dine, mens oppgaver og referater blir stående i prosjekter andre fortsatt er med i. Navnet ditt kan stå i endringsloggen til den ryddes.</p>
<h2>Lagring i nettleseren</h2><p>Gruppeplan setter ingen informasjonskapsler og bruker ingen sporing eller statistikk. Nettleseren lagrer en innloggingsnøkkel og hvilke gjeste- og møtelenker du har brukt, så du slipper å logge inn hver gang. Dette er nødvendig for at appen skal virke. Nøkkelen fjernes når du logger ut.</p>
<h2>Rettighetene dine</h2><p>Du kan be om innsyn, retting, sletting, begrensning og en kopi av opplysningene dine, og du kan protestere mot behandling som bygger på berettiget interesse. Navn, e-post og passord endrer du selv under «Profil». Ellers skriver du til {_e}, og får svar innen en måned.</p>
<p>Mener du at opplysningene dine behandles feil, kan du klage til <a href="https://www.datatilsynet.no" rel="noopener noreferrer">Datatilsynet</a>.</p>'''
VILK=f'''<p>Gruppeplan drives av {_n}. Ved å bruke appen godtar du dette.</p>
<h2>Tjenesten</h2><p>Gruppeplan er gratis og leveres som den er. Den kan være nede, inneholde feil eller bli endret. Ta en kopi av det du ikke kan miste. Du kan kopiere hele planen under «Innstillinger» i prosjektet.</p>
<h2>Det du legger inn</h2><p>Du eier det du skriver, og er ansvarlig for det. Ikke legg inn helseopplysninger, fødselsnummer, passord til andre tjenester eller annet sensitivt. Skriv bare inn navn på andre når de er med i prosjektet.</p>
<h2>Riktig bruk</h2><p>Ikke bruk appen til noe ulovlig, til å plage andre eller til å prøve å få tilgang til prosjekter du ikke er invitert til. Brukere og prosjekter som bryter med dette, kan bli slettet.</p>
<h2>Prosjekter og lenker</h2><p>Del prosjektpassord og lenker bare med dem som skal ha tilgang. Gruppelederen kan fjerne medlemmer, lage ny gjestelenke og slette prosjektet for alle.</p>
<h2>Ansvar</h2><p>Du er selv ansvarlig for å holde frister og levere oppgaver. Så langt loven tillater det, dekkes ikke tap som skyldes feil eller nedetid i appen. Rettigheter du har etter ufravikelig lov, gjelder uansett.</p>
<h2>Endringer og avslutning</h2><p>Du kan slutte når du vil og slette brukeren under «Profil». Blir appen lagt ned eller vilkårene vesentlig endret, blir det varslet i appen på forhånd. Norsk lov gjelder.</p>
<h2>Kontakt</h2><p>{_e}. Se også <a href="/personvern.html">personvernerklæringen</a>.</p>'''
open('/home/claude/gp/web/personvern.html','w').write(side('Personvern',PERS)); open('/home/claude/gp/web/vilkar.html','w').write(side('Vilkår',VILK))
print('Klar til publisering' if PUBLISERBAR else 'IKKE publiser: navn og e-post mangler')
