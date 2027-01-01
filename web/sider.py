# Personvern og vilkår. Publiseres først når navn og e-post står i ansvarlig.json
import json as _j, os as _o, html as _h
_w=_o.path.dirname(_o.path.abspath(__file__))+'/'; _a=_j.load(open(_w+'ansvarlig.json')) if _o.path.exists(_w+'ansvarlig.json') else {}
_kl=bool(_a.get('navn') and _a.get('epost')); _n=_h.escape(_a.get('navn') or '[navn]'); _e=_h.escape(_a.get('epost') or '[e-post]'); _e=f'<a href="mailto:{_e}">{_e}</a>'; _L=lambda u,t:f'<a href="{u}" rel="noopener noreferrer">{t}</a>'
def _side(t,b,l='nb'): return '''<!DOCTYPE html>
<html lang="'''+l+'''"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'''+t+''' | Gruppeplan</title><meta name="robots" content="noindex">
<style>@font-face{font-family:Barlow;font-weight:400;font-display:swap;src:url(/skrift/barlow-400.woff2) format('woff2')}@font-face{font-family:Barlow;font-weight:700;font-display:swap;src:url(/skrift/barlow-700.woff2) format('woff2')}@font-face{font-family:'Barlow Semi Condensed';font-weight:600;font-display:swap;src:url(/skrift/barlow-semi-condensed-600.woff2) format('woff2')}
:root{color-scheme:light dark;--bg:#f7fafc;--ink:#13233a;--dus:#4d6078;--str:#b9cade}@media(prefers-color-scheme:dark){:root{--bg:#10233d;--ink:#e8f0f8;--dus:#a9bdd4;--str:#35506f}}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Barlow,Arial,sans-serif}main,header{max-width:680px;padding:0 24px;margin:0 auto}header{padding-top:28px}main{padding-bottom:80px}h1,h2{font-family:'Barlow Semi Condensed',Arial,sans-serif;font-weight:600;line-height:1.2}h1{font-size:34px;margin:18px 0 4px}h2{font-size:23px;margin:34px 0 6px}p{margin:0 0 12px}li{margin-bottom:6px}ul{padding-left:20px;margin:0 0 12px}a{color:inherit;text-underline-offset:3px}.d{color:var(--dus)}table{border-collapse:collapse;width:100%;margin:6px 0 14px}td,th{border:1px solid var(--str);padding:8px 10px;text-align:left;vertical-align:top}</style></head>
<body><header><a href="'''+('/en' if l=='en' else '/')+'''">'''+('To Gruppeplan' if l=='en' else 'Til Gruppeplan')+'''</a><h1>'''+t+'''</h1><p class="d">'''+('Last changed 1 January 2027. The Norwegian version applies if the two differ.' if l=='en' else 'Sist endret 1. januar 2027.')+'''</p></header><main>'''+b+'''</main></body></html>
'''
PERS=f"""<p>Gruppeplan er et gratis planleggingsverktøy for studenter. Her står det hva som lagres om deg, hvorfor og hva du kan gjøre med det.</p>
<h2>Hvem har ansvaret?</h2><p>{_n} er behandlingsansvarlig. Gruppeplan drives ikke av NTNU. Spørsmål sendes til {_e}.</p>
<h2>Hva lagres, og hvor lenge?</h2><table><tr><th>Hva</th><th>Hvor lenge</th></tr>
<tr><td>Navn, e-post og passord. Passordet lagres bare som en hash som ikke kan leses. Gjester oppgir bare navn.</td><td>Til du sletter brukeren</td></tr>
<tr><td>Kortstokker, gjøremål, og fag og notater du har skrevet tidligere. Bare du ser dem.</td><td>Til du sletter dem eller brukeren</td></tr>
<tr><td>Fokusøkter: lengde og tidspunkt. Vennene dine ser lengden og dagen, ikke klokkeslettet.</td><td>Til du sletter brukeren</td></tr>
<tr><td>Vennekoden din, hvem du er venn med, og invitasjoner mellom dere. Venner ser navnet ditt.</td><td>Til du fjerner vennen eller sletter brukeren</td></tr>
<tr><td>Oppgaver, møter, referater, fravær, beskjeder og lenker i prosjekter. Andre kan skrive inn navnet ditt før du selv blir med.</td><td>Til prosjektet slettes. Slettede prosjekter kan hentes tilbake i 30 dager</td></tr>
<tr><td>Kalenderlenken din, kryptert. Navn og rom lagres bare for undervisning og eksamen. For andre avtaler lagres bare tidspunktet.</td><td>Til du fjerner den</td></tr>
<tr><td>Hvem som gjorde hva i et prosjekt.</td><td>60 dager</td></tr>
<tr><td>Innlogginger på enhetene dine, og hvilken dag du sist brukte siden.</td><td>90 dager uten bruk</td></tr>
<tr><td>En kode laget av IP-adressen din, for å stoppe misbruk. Adressen kan ikke regnes tilbake uten en hemmelig nøkkel.</td><td>2 dager</td></tr>
<tr><td>Tekniske feil, med nettlesertype, men uten navn.</td><td>30 dager</td></tr>
<tr><td>Meldinger du sender via «Gi tilbakemelding».</td><td>1 år</td></tr>
<tr><td>Krypterte sikkerhetskopier av databasen.</td><td>30 dager</td></tr></table>
<p>Antall brukere, prosjekter og lignende telles hver natt. Tallene sier ikke hvem. Siden har ingen reklame, sporing eller analyseverktøy fra andre.</p>
<h2>Hvorfor har vi lov?</h2><p>Det meste er nødvendig for å gi deg tjenesten du har bedt om (personvernforordningen artikkel 6 nr. 1 bokstav b). Vern mot misbruk, feillogg, statistikk og navn som andre i gruppa legger inn, bygger på en berettiget interesse i å holde tjenesten trygg og nyttig (bokstav f).</p>
<p>Ikke skriv helseopplysninger eller annet sensitivt. Ved fravær holder det å si når, ikke hvorfor.</p>
<h2>Hvem kan se det?</h2><ul><li>Alle i et prosjekt ser navn og innhold i prosjektet. Medlemmer med bruker ser også e-posten til hverandre.</li><li>Den som har lenken til et prosjekt eller en møteavtale, ser det lenken gir tilgang til.</li><li>Den som driver Gruppeplan, har teknisk tilgang til databasen.</li></ul>
<h2>Hvem hjelper til med driften?</h2><ul><li>{_L('https://supabase.com/privacy','Supabase')} lagrer databasen. Den ligger i Stockholm.</li><li>{_L('https://vercel.com/legal/privacy-policy','Vercel')} leverer nettsiden.</li><li>{_L('https://www.brevo.com/legal/privacypolicy/','Brevo')} sender koder på e-post.</li></ul>
<p>Supabase og Vercel er amerikanske selskaper, så opplysninger kan bli behandlet utenfor EØS. Overføringen bygger på EUs beslutning om USA eller på EUs standardvilkår.</p>
<h2>Filer i OneDrive</h2><p>Gruppeplan lagrer ikke filer, bare lenken og navnet. Når en oppgave eller et notat viser en fil, henter nettleseren din den fra {_L('https://privacy.microsoft.com/privacystatement','Microsoft')}. Microsoft får da IP-adressen din og kan bruke egne informasjonskapsler. Hvem som får se filen, bestemmer eieren i OneDrive.</p>
<h2>Lagring i nettleseren</h2><p>Nettleseren lagrer innloggingen, innstillinger og en kopi av dine egne kort, så siden virker uten nett. Det er nødvendig for at siden skal virke, og kopien slettes når du logger ut. Gruppeplan bruker ingen informasjonskapsler selv.</p>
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
PERS_EN=f"""<p>Gruppeplan is a free planning tool for students. This page explains what is stored about you, why, and what you can do about it.</p>
<h2>Who is responsible?</h2><p>{_n} is the data controller. Gruppeplan is not run by NTNU. Send questions to {_e}.</p>
<h2>What is stored, and for how long?</h2><table><tr><th>What</th><th>How long</th></tr>
<tr><td>Name, email and password. The password is stored only as a hash that cannot be read. Guests give only a name.</td><td>Until you delete the account</td></tr>
<tr><td>Flashcard decks, to-dos, and subjects and notes you wrote earlier. Only you see them.</td><td>Until you delete them or the account</td></tr>
<tr><td>Focus sessions: length and time. Your friends see the length and the day, not the time of day.</td><td>Until you delete the account</td></tr>
<tr><td>Your friend code, who your friends are, and invitations between you. Friends see your name.</td><td>Until you remove the friend or delete the account</td></tr>
<tr><td>Tasks, meetings, minutes, absence, messages and links in projects. Others can enter your name before you join.</td><td>Until the project is deleted. Deleted projects can be restored for 30 days</td></tr>
<tr><td>Your calendar link, encrypted. Name and room are stored only for teaching and exams. For other events, only the time is stored.</td><td>Until you remove it</td></tr>
<tr><td>Who did what in a project.</td><td>60 days</td></tr>
<tr><td>Logins on your devices, and the last day you used the site.</td><td>90 days without use</td></tr>
<tr><td>A code made from your IP address, to stop abuse. The address cannot be worked out without a secret key.</td><td>2 days</td></tr>
<tr><td>Technical errors, with browser type but no name.</td><td>30 days</td></tr>
<tr><td>Messages you send through “Give feedback”.</td><td>1 year</td></tr>
<tr><td>Encrypted backups of the database.</td><td>30 days</td></tr></table>
<p>Users, projects and similar are counted every night. The numbers do not say who. The site has no ads, tracking or third-party analytics.</p>
<h2>Why are we allowed to?</h2><p>Most of it is necessary to give you the service you asked for (GDPR Article 6(1)(b)). Protection against abuse, error logs, statistics and names entered by others in the group rest on a legitimate interest in keeping the service safe and useful (Article 6(1)(f)).</p>
<p>Do not enter health information or other sensitive details. For absence it is enough to say when, not why.</p>
<h2>Who can see it?</h2><ul><li>Everyone in a project sees names and content in the project. Members with an account also see each other’s email.</li><li>Anyone with the link to a project or a meeting poll sees what the link gives access to.</li><li>The person who runs Gruppeplan has technical access to the database.</li></ul>
<h2>Who helps run it?</h2><ul><li>{_L('https://supabase.com/privacy','Supabase')} stores the database. It is in Stockholm.</li><li>{_L('https://vercel.com/legal/privacy-policy','Vercel')} delivers the website.</li><li>{_L('https://www.brevo.com/legal/privacypolicy/','Brevo')} sends codes by email.</li></ul>
<p>Supabase and Vercel are American companies, so data may be processed outside the EEA. The transfer rests on the EU decision on the United States or on the EU standard contractual clauses.</p>
<h2>Files in OneDrive</h2><p>Gruppeplan does not store files, only the link and the name. When a task or a note shows a file, your browser fetches it from {_L('https://privacy.microsoft.com/privacystatement','Microsoft')}. Microsoft then receives your IP address and may use its own cookies. The owner decides in OneDrive who can see the file.</p>
<h2>Storage in the browser</h2><p>The browser stores your login, settings and a copy of your own cards, so the site works offline. This is necessary for the site to work, and the copy is deleted when you log out. Gruppeplan uses no cookies of its own.</p>
<h2>Your rights</h2><p>Under “Profile” you can download everything stored about you, correct it and delete the account. If you delete the account, your name in projects is changed to “Tidligere medlem” (former member). You can also ask for restriction and object to processing based on legitimate interest. Write to {_e} and you will get an answer within a month. This also applies if someone entered your name and you have no account.</p>
<p>If you think the data is handled wrongly, you can complain to the Norwegian Data Protection Authority, {_L('https://www.datatilsynet.no/en/','Datatilsynet')}.</p>"""
VILK_EN=f"""<p>Gruppeplan is run by {_n} and is free. By using the site you accept these terms.</p>
<h2>The service</h2><p>Gruppeplan is provided as it is. The site can be down, contain errors or change. Keep a copy of what you cannot lose, with “Download everything” under “Profile”. Deadlines and rooms come from the calendars you connect. The course’s own pages always apply.</p>
<h2>What you enter</h2><p>You own what you write, and you are responsible for it. Do not enter health information, national identity numbers or passwords to other services. Only share content and files you are allowed to share. Lecture notes, textbooks and solutions may be protected by copyright.</p>
<h2>Acceptable use</h2><p>You must be at least 16. Do not use the site for anything illegal, to harass others or to gain access you have not been given. Follow the rules for cooperation in your course. Accounts and content that break this can be removed.</p>
<h2>Report content</h2><p>Use “Give feedback” or write to {_e}. Say where the content is and what is wrong.</p>
<h2>Liability</h2><p>You are responsible for meeting deadlines and handing in work. As far as the law allows, losses caused by errors or downtime are not covered. Rights you have under mandatory law always apply.</p>
<h2>Changes and ending</h2><p>You can delete your account at any time. If the site closes or the terms change significantly, you will be told on the site at least 60 days before. Norwegian law applies.</p>
<h2>Contact</h2><p>{_n}, {_e}. See also the <a href="/en/privacy.html">privacy policy</a>.</p>"""
_o.makedirs(_w+'en',exist_ok=True)
for _f,_t,_b,_l in(('personvern','Personvern',PERS,'nb'),('vilkar','Vilkår',VILK,'nb'),('en/privacy','Privacy',PERS_EN,'en'),('en/terms','Terms',VILK_EN,'en')):
    _u=_o.path.join(_w,_o.path.dirname(_f),'utkast-'+_o.path.basename(_f)+'.html'); _p=_w+_f+'.html'; open(_p if _kl else _u,'w').write(_side(_t,_b,_l)); _x=_u if _kl else _p; _o.path.exists(_x) and _o.remove(_x)
if _kl:
    R('<span id="om-hvem">Laget av en student, ikke av NTNU.</span>',f'<span id="om-hvem"><span>Laget og drevet av</span> {_n}. <span>Ikke en del av NTNU.</span></span>')
    R('<button type="button" class="pl-k" data-melding>Kontakt</button></p>','<button type="button" class="pl-k" data-melding>Kontakt</button> <a href="/personvern.html">Personvern</a> <a href="/vilkar.html">Vilkår</a></p>')
    R('<div class="row"><button class="b p" id="r-ok">','<p class="small" id="r-v" style="margin-top:6px">Ved å lage bruker godtar du <a href="/vilkar.html">vilkårene</a>. Les om <a href="/personvern.html">personvern</a>.</p><div class="row"><button class="b p" id="r-ok">')
    R('<button type="button" class="b" data-melding>Spørsmål eller feil</button></div>','<button type="button" class="b" data-melding>Spørsmål eller feil</button></div><p class="small"><a href="/personvern.html">Personvern</a> <a href="/vilkar.html">Vilkår</a></p>')
else: print('Personvern og vilkår er bare utkast: navn og e-post mangler i ansvarlig.json')
