# Personvern og vilkår. Publiseres først når navn og e-post står i ansvarlig.json
import json as _j, os as _o, html as _h
_w=_o.path.dirname(_o.path.abspath(__file__))+'/'; _a=_j.load(open(_w+'ansvarlig.json')) if _o.path.exists(_w+'ansvarlig.json') else {}
_kl=bool(_a.get('navn') and _a.get('epost')); _n=_h.escape(_a.get('navn') or '[navn]'); _e=_h.escape(_a.get('epost') or '[e-post]'); _e=f'<a href="mailto:{_e}">{_e}</a>'; _L=lambda u,t:f'<a href="{u}" rel="noopener noreferrer">{t}</a>'
def _side(t,b): return '''<!DOCTYPE html>
<html lang="nb"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'''+t+''' | Gruppeplan</title><meta name="robots" content="noindex">
<style>@font-face{font-family:Barlow;font-weight:400;font-display:swap;src:url(/skrift/barlow-400.woff2) format('woff2')}@font-face{font-family:Barlow;font-weight:700;font-display:swap;src:url(/skrift/barlow-700.woff2) format('woff2')}@font-face{font-family:'Barlow Semi Condensed';font-weight:600;font-display:swap;src:url(/skrift/barlow-semi-condensed-600.woff2) format('woff2')}
:root{color-scheme:light dark;--bg:#f7fafc;--ink:#13233a;--dus:#4d6078;--str:#b9cade}@media(prefers-color-scheme:dark){:root{--bg:#10233d;--ink:#e8f0f8;--dus:#a9bdd4;--str:#35506f}}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Barlow,Arial,sans-serif}main,header{max-width:680px;padding:0 24px;margin:0 auto}header{padding-top:28px}main{padding-bottom:80px}h1,h2{font-family:'Barlow Semi Condensed',Arial,sans-serif;font-weight:600;line-height:1.2}h1{font-size:34px;margin:18px 0 4px}h2{font-size:23px;margin:34px 0 6px}p{margin:0 0 12px}li{margin-bottom:6px}ul{padding-left:20px;margin:0 0 12px}a{color:inherit;text-underline-offset:3px}.d{color:var(--dus)}table{border-collapse:collapse;width:100%;margin:6px 0 14px}td,th{border:1px solid var(--str);padding:8px 10px;text-align:left;vertical-align:top}</style></head>
<body><header><a href="/">Til Gruppeplan</a><h1>'''+t+'''</h1><p class="d">Sist endret 1. januar 2027.</p></header><main>'''+b+'''</main></body></html>
'''
PERS=f"""<p>Gruppeplan er et gratis planleggingsverktøy for studenter. Her står det hva som lagres om deg, hvorfor og hva du kan gjøre med det.</p>
<h2>Hvem har ansvaret?</h2><p>{_n} er behandlingsansvarlig. Gruppeplan drives ikke av NTNU. Spørsmål sendes til {_e}.</p>
<h2>Hva lagres, og hvor lenge?</h2><table><tr><th>Hva</th><th>Hvor lenge</th></tr>
<tr><td>Navn, e-post og passord. Passordet lagres bare som en hash som ikke kan leses. Gjester oppgir bare navn.</td><td>Til du sletter brukeren</td></tr>
<tr><td>Fag, notater, kort til repetisjon, gjøremål og trærne fra Fokus. Bare du ser dem.</td><td>Til du sletter dem eller brukeren</td></tr>
<tr><td>Oppgaver, møter, referater, fravær, beskjeder og lenker i prosjekter. Andre kan skrive inn navnet ditt før du selv blir med.</td><td>Til prosjektet slettes. Slettede prosjekter kan hentes tilbake i 30 dager</td></tr>
<tr><td>Kalenderlenken din, kryptert. Navn og rom lagres bare for undervisning og eksamen. For andre avtaler lagres bare tidspunktet.</td><td>Til du fjerner den</td></tr>
<tr><td>Hvem som gjorde hva i et prosjekt.</td><td>60 dager</td></tr>
<tr><td>Innlogginger på enhetene dine, og hvilken dag du sist brukte siden.</td><td>90 dager uten bruk</td></tr>
<tr><td>En kode laget av IP-adressen din, for å stoppe misbruk. Adressen kan ikke regnes tilbake uten en hemmelig nøkkel.</td><td>2 dager</td></tr>
<tr><td>Tekniske feil, med nettlesertype, men uten navn.</td><td>30 dager</td></tr>
<tr><td>Meldinger du sender via «Gi tilbakemelding».</td><td>1 år</td></tr></table>
<p>Antall brukere, prosjekter og lignende telles hver natt. Tallene sier ikke hvem. Siden har ingen reklame, sporing eller analyseverktøy fra andre.</p>
<h2>Hvorfor har vi lov?</h2><p>Det meste er nødvendig for å gi deg tjenesten du har bedt om (personvernforordningen artikkel 6 nr. 1 bokstav b). Vern mot misbruk, feillogg, statistikk og navn som andre i gruppa legger inn, bygger på en berettiget interesse i å holde tjenesten trygg og nyttig (bokstav f).</p>
<p>Ikke skriv helseopplysninger eller annet sensitivt. Ved fravær holder det å si når, ikke hvorfor.</p>
<h2>Hvem kan se det?</h2><ul><li>Alle i et prosjekt ser navn og innhold i prosjektet. Medlemmer med bruker ser også e-posten til hverandre.</li><li>Den som har lenken til et prosjekt eller en møteavtale, ser det lenken gir tilgang til.</li><li>Den som driver Gruppeplan, har teknisk tilgang til databasen.</li></ul>
<h2>Hvem hjelper til med driften?</h2><ul><li>{_L('https://supabase.com/privacy','Supabase')} lagrer databasen. Den ligger i Stockholm.</li><li>{_L('https://vercel.com/legal/privacy-policy','Vercel')} leverer nettsiden.</li><li>{_L('https://www.brevo.com/legal/privacypolicy/','Brevo')} sender koder på e-post.</li></ul>
<p>Supabase og Vercel er amerikanske selskaper, så opplysninger kan bli behandlet utenfor EØS. Overføringen bygger på EUs beslutning om USA eller på EUs standardvilkår.</p>
<h2>Filer i OneDrive</h2><p>Gruppeplan lagrer ikke filer, bare lenken og navnet. Når en oppgave eller et notat viser en fil, henter nettleseren din den fra {_L('https://privacy.microsoft.com/privacystatement','Microsoft')}. Microsoft får da IP-adressen din og kan bruke egne informasjonskapsler. Hvem som får se filen, bestemmer eieren i OneDrive.</p>
<h2>Lagring i nettleseren</h2><p>Nettleseren lagrer innloggingen, innstillinger og en kopi av dine egne fag og notater, så siden virker uten nett. Det er nødvendig for at siden skal virke, og kopien slettes når du logger ut. Gruppeplan bruker ingen informasjonskapsler selv.</p>
<h2>Rettighetene dine</h2><p>Under «Profil» kan du laste ned alt som er lagret om deg, rette opplysninger og slette brukeren. Sletter du brukeren, byttes navnet ditt i prosjekter til «Tidligere medlem». Du kan også be om begrensning og protestere mot behandling som bygger på berettiget interesse. Skriv til {_e}, så får du svar innen en måned. Det gjelder også hvis noen har skrevet inn navnet ditt uten at du har bruker.</p>
<p>Mener du at opplysningene behandles feil, kan du klage til {_L('https://www.datatilsynet.no','Datatilsynet')}.</p>"""
VILK=f"""<p>Gruppeplan drives av {_n} og er gratis. Ved å bruke siden godtar du dette.</p>
<h2>Tjenesten</h2><p>Gruppeplan leveres som den er. Siden kan være nede, inneholde feil eller bli endret. Ta en kopi av det du ikke kan miste, med «Last ned alt» under «Profil». Frister og rom hentes fra kalenderne du kobler til. Det er alltid fagets egne sider som gjelder.</p>
<h2>Det du legger inn</h2><p>Du eier det du skriver, og er ansvarlig for det. Skriv ikke inn helseopplysninger, fødselsnummer eller passord til andre tjenester. Del bare innhold og filer du har lov til å dele. Forelesningsnotater, lærebøker og løsningsforslag kan være vernet av opphavsrett.</p>
<h2>Riktig bruk</h2><p>Du skal være minst 16 år. Ikke bruk siden til noe ulovlig, til å plage andre eller til å skaffe deg tilgang du ikke har fått. Følg reglene for samarbeid i faget ditt. Brukere og innhold som bryter med dette, kan bli fjernet.</p>
<h2>Meld fra om innhold</h2><p>Bruk «Gi tilbakemelding» eller skriv til {_e}. Si hvor innholdet er, og hva som er galt.</p>
<h2>Ansvar</h2><p>Du er selv ansvarlig for å holde frister og levere oppgaver. Så langt loven tillater det, dekkes ikke tap som skyldes feil eller nedetid. Rettigheter du har etter ufravikelig lov, gjelder uansett.</p>
<h2>Endringer og avslutning</h2><p>Du kan slette brukeren når du vil. Blir siden lagt ned eller vilkårene vesentlig endret, får du beskjed på siden minst 60 dager før. Norsk lov gjelder.</p>
<h2>Kontakt</h2><p>{_n}, {_e}. Se også <a href="/personvern.html">personvernerklæringen</a>.</p>"""
for _f,_t,_b in(('personvern','Personvern',PERS),('vilkar','Vilkår',VILK)): open(_w+('' if _kl else 'utkast-')+_f+'.html','w').write(_side(_t,_b)); _x=_w+('utkast-' if _kl else '')+_f+'.html'; _o.path.exists(_x) and _o.remove(_x)
if _kl:
    R('<button type="button" class="pl-k" data-melding>Kontakt</button></p>','<button type="button" class="pl-k" data-melding>Kontakt</button> <a href="/personvern.html">Personvern</a> <a href="/vilkar.html">Vilkår</a></p>')
    R('<div class="row"><button class="b p" id="r-ok">','<p class="small" id="r-v" style="margin-top:6px">Ved å lage bruker godtar du <a href="/vilkar.html">vilkårene</a>. Les om <a href="/personvern.html">personvern</a>.</p><div class="row"><button class="b p" id="r-ok">')
    R('<button type="button" class="b" data-melding>Spørsmål eller feil</button></div>','<button type="button" class="b" data-melding>Spørsmål eller feil</button></div><p class="small"><a href="/personvern.html">Personvern</a> <a href="/vilkar.html">Vilkår</a></p>')
else: print('Personvern og vilkår er bare utkast: navn og e-post mangler i ansvarlig.json')
