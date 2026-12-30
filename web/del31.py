# --- v13 del 3: maler, eksempel, hjemskjerm, mørk modus, forside og feillogg
R("header.band{padding:0 0 10px!important}}","header.band{padding:0 0 10px!important}}\nheader:has(#hj-b[hidden]) #kode:not([hidden]){right:calc(max(16px,min(40px,4vw)) + 56px)}")
# feillogg: teknisk melding uten lenker, nøkler eller innhold fra planen
R("const render = () => {","""let feilN = 0; const feilet = (x) => { if (feilN++ > 2 || !x) return; const t = ((x.message || String(x)) + ' | ' + String(x.stack || '').split('\\n').slice(0, 4).join(' ')).replace(/#[^\\s:)]*/g, '').replace(/[0-9a-f]{16,}/g, '…').replace(/«[^»]*»/g, '«…»'); rpc('feil', { side: side + '/' + (fane || ''), melding: t.slice(0, 900), agent: navigator.userAgent }).catch(() => {}); };
addEventListener('error', (e) => { if (e.error) feilet(e.error); }); addEventListener('unhandledrejection', (e) => { if (e.reason instanceof Error) feilet(e.reason); });
const render = () => {""")
# eksempel: et ferdig prosjekt man kan se på uten bruker
R("const load = async () => {","""const eksempel = () => {
  const d = (n) => { const x = new Date(); x.setDate(x.getDate() + n); return isoS(x); }, P = (name, pos, borte = []) => ({ name, pos, fra: '', borte, tatt: true, gjest: false, leder: pos === 1 }), man = (new Date().getDay() + 6) % 7, L = -14 - man, O = {};
  [['a', 'Laster', 'p1', 4, 1, ''], ['b', 'Geometri og snitt', 'p2', 6, 1, ''], ['c', 'Materialvalg', 'p3', 5, 1, ''], ['e', 'Teorikapittel', 'p4', 9, 1, ''], ['f', 'Stavkrefter', 'p1', 8, 0, 'a b'], ['g', 'Tegninger', 'p2', 7, 0, 'b'], ['h', 'Knutepunkter', 'p3', 6, 0, 'c'], ['i', 'Metode', 'p4', 4, 0, 'e'], ['j', 'Nedbøyning', 'p1', 4, 0, 'f'], ['k', 'Kontroll av stavkrefter', 'p2', 3, 0, 'f'], ['l', 'Resultater og figurer', 'p3', 5, 0, 'k'], ['m', 'Diskusjon', 'p4', 5, 0, 'k'], ['n', 'Felles gjennomlesning', 'p1', 2, 0, 'l m']].forEach((x, i) => { O[x[0]] = { title: x[1], who: x[2], home: x[2], days: x[3], done: !!x[4], deps: x[5] ? x[5].split(' ') : [], pos: i, desc: '', due: '', fra: { l: d(L + 22), m: d(L + 22), n: d(L + 31) }[x[0]] || '', gjort: '', med: x[0] === 'n' ? ['p2', 'p3', 'p4'] : [], sjekk: x[0] === 'f' ? [{ t: 'Frilegemediagram', ok: true }, { t: 'Knutepunktsmetoden', ok: true }, { t: 'Kontroll med snittmetoden', ok: false }] : [] }; });
  return { rev: 1, plan: { title: 'Eksempel: fagverksbro', start: d(L), end: d(L + 39), helg: false, milepaeler: [{ t: 'Beregninger ferdig', d: d(L + 21) }] }, people: { p1: P('Ida', 1), p2: P('Jonas', 2), p3: P('Sara', 3, [{ fra: d(L + 28), til: d(L + 29), t: 'Borte' }]), p4: P('Emil', 4) }, tasks: O, meetings: {}, nytt: [], finn: null, me: null, owner: false, solo: false };
};
const load = async () => {""")
R("const j = await (lesL ?","const j = await (lesL === 'eks' ? eksempel() : lesL ?")
R("stale = false; live(j.channel);","stale = false; if (j.channel) live(j.channel);")
R("  if (/^l=[0-9a-f]{32}$/.test(h))","  if (h === 'eksempel') { lesInn('eks'); return; }\n  if (/^l=[0-9a-f]{32}$/.test(h))")
R("$('hjem').hidden = !!lesL ||","$('hjem').hidden = lesL ? lesL !== 'eks' : "); R("$('hjem').textContent = !gjest ?","$('hjem').textContent = lesL ? 'Tilbake' : !gjest ?")
R("if (!user?.gjest) goHome();","if (lesL) { clear(); history.pushState(null, '', location.pathname); if (user?.gjest) open(user.kode); else goHome(); } else if (!user?.gjest) goHome();")
R("const show = (x) => { side = x;","const show = (x) => { side = x; if (x !== 'plan') lesL = null;")
R("ws.readyState !== 1)) refresh();","ws.readyState !== 1) && lesL !== 'eks') refresh();")
R("['Du ser planen, men kan ikke endre den.',","[lesL === 'eks' ? 'Dette er et eksempel. Lag en bruker for å lage din egen plan.' : 'Du ser planen, men kan ikke endre den.',")
R("'<p>Du er ikke med i noen prosjekter ennå.</p>'","'<p>Du er ikke med i noen prosjekter ennå.</p><div class=\"row\"><a class=\"b\" href=\"#eksempel\">Se et eksempel</a></div>'")
# maler
R('<div class="steg"><button type="button" data-o="prompt"','<div class="steg"><button type="button" data-o="mal" aria-expanded="false" aria-controls="o-mal">Fra en mal</button><div id="o-mal" hidden><label for="ma-v">Mal</label><select id="ma-v"></select><div id="ma-nb"><label for="ma-n">Personer</label><input id="ma-n" type="number" min="1" max="12" value="4" style="max-width:120px"></div><div class="two like"><div><label for="ma-a">Start</label><dato-felt id="ma-a"></dato-felt></div><div><label for="ma-b">Frist</label><dato-felt id="ma-b"></dato-felt></div></div><p id="ma-s" role="status" style="margin-top:10px"></p></div></div>\n<div class="steg"><button type="button" data-o="prompt"')
R("const klart = () => {","""// Maler: [navn, dager, venter på, skal gjøres av en annen enn]. Dagene strekkes eller krympes til å passe fristen
const MALER = [
  { t: 'Labrapport', o: [['Teori og formler', 3], ['Forsøksplan', 2], ['Gjennomføre forsøk', 1, [1]], ['Databehandling', 3, [2]], ['Usikkerhet', 2, [3]], ['Teorikapittel', 3, [0]], ['Metode og utstyr', 2, [2]], ['Resultater og figurer', 3, [3]], ['Kontroll av beregninger', 1, [3], 3], ['Diskusjon', 3, [4, 7]], ['Konklusjon og sammendrag', 1, [9]], ['Felles gjennomlesning', 1, [5, 6, 8, 10]]], m: [['Forsøket gjennomført', 2], ['Førsteutkast', 9]] },
  { t: 'Prosjektoppgave', o: [['Problemstilling og krav', 2], ['Litteratur og standarder', 4, [0]], ['Løsningsforslag', 4, [0]], ['Valg av løsning', 1, [1, 2]], ['Laster og forutsetninger', 3, [3]], ['Modell og tegninger', 5, [3]], ['Beregninger', 6, [4]], ['Kontroll av beregninger', 3, [6], 6], ['Teori og metode', 4, [1]], ['Resultater og figurer', 3, [5, 6]], ['Diskusjon', 3, [7, 9]], ['Konklusjon og sammendrag', 1, [10]], ['Felles gjennomlesning', 2, [8, 11]]], m: [['Løsning valgt', 3], ['Beregninger ferdig', 6], ['Førsteutkast', 10]] },
  { t: 'Bacheloroppgave', o: [['Problemstilling', 5], ['Prosjektplan', 4, [0]], ['Litteratursøk', 10, [0]], ['Teorikapittel', 10, [2]], ['Metodekapittel', 6, [2]], ['Avklare data og utstyr', 5, [1]], ['Datainnsamling', 15, [4, 5]], ['Analyse', 12, [6]], ['Kontroll av analysen', 4, [7], 7], ['Resultater', 7, [7]], ['Diskusjon', 8, [3, 8, 9]], ['Innledning og konklusjon', 4, [10]], ['Sammendrag', 2, [11]], ['Kilder og oppsett', 4, [11]], ['Felles gjennomlesning', 3, [12, 13]], ['Presentasjon', 4, [14]]], m: [['Datainnsamling ferdig', 6], ['Førsteutkast', 10]] }];
const lagMal = () => {
  const ml = MALER[+$('ma-v').value], a0 = u.iso($('ma-a').value), b = u.iso($('ma-b').value), helg = $('helg').checked, n = alene ? 1 : Math.min(12, Math.max(1, Math.round(+$('ma-n').value) || 1)); if (!a0 || !b || b < a0) return null;
  const dager = []; for (let d = new Date(a0); dager.length < 700; d = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1)) if (helg || d.getDay() % 6) dager.push(d); const rom = dager.filter((d) => d <= b).length;
  // Hver oppgave går til den som er ledig først. Er flere ledige samtidig, får den med minst arbeid oppgaven
  const plan = (f) => { const D2 = ml.o.map((x) => Math.min(200, Math.max(1, Math.round(x[1] * f)))), fri = Array(n).fill(0), jobb = Array(n).fill(0), S = [], E = [], W = []; ml.o.forEach((x, i) => { const kl = Math.max(0, ...(x[2] || []).map((k) => E[k])), w = [...Array(n).keys()].filter((q) => n < 2 || x[3] === undefined || W[x[3]] !== q).sort((p, q) => Math.max(fri[p], kl) - Math.max(fri[q], kl) || jobb[p] - jobb[q] || p - q)[0]; W[i] = w; S[i] = Math.max(fri[w], kl); E[i] = fri[w] = S[i] + D2[i]; jobb[w] += D2[i]; }); return { D2, S, E, W, slutt: Math.max(...E) }; };
  let best = plan(0.01); for (let f = 0.05; f <= 4; f += 0.05) { const q = plan(f); if (q.slutt <= rom && q.slutt >= best.slutt) best = q; }
  const iso = (i) => isoS(dager[Math.min(i, dager.length - 1)]), rad = Array(n).fill(0), fri = Array(n).fill(0);
  return { title: ml.t, start: dager[0], end: b, helg, slutt: dager[best.slutt - 1], sen: best.slutt > rom, n, people: [...Array(n).keys()].map((i) => ({ id: 'm' + i, name: i ? 'Person ' + (i + 1) : user.name, pos: i + 1 })), tasks: ml.o.map((x, i) => { const w = best.W[i], gap = best.S[i] > fri[w]; fri[w] = best.E[i]; return { id: 't' + i, title: x[0], days: best.D2[i], who: 'm' + w, home: 'm' + w, pos: ++rad[w], done: false, desc: '', due: '', fra: gap ? iso(best.S[i]) : '', med: x[0] === 'Felles gjennomlesning' ? [...Array(n).keys()].filter((q) => q !== w).map((q) => 'm' + q) : [], deps: (x[2] || []).map((k) => 't' + k) }; }), milepaeler: ml.m.map(([t, k]) => ({ t, d: iso(best.E[k] - 1) })) };
};
$('ma-v').innerHTML = MALER.map((x, i) => `<option value="${i}">${esc(x.t)}</option>`).join('');
const visMal = () => { const x = lagMal(), a = $('ma-a').value, b = $('ma-b').value; $('ma-nb').hidden = alene; $('ma-s').textContent = x ? `${x.tasks.length} oppgaver, ferdig ${kort(x.slutt)}${x.sen ? ' Fristen er for kort for hele malen.' : ''}` : a && b && b < a ? 'Fristen er før start.' : ''; };
for (const i of ['ma-v', 'ma-n', 'ma-a', 'ma-b', 'helg']) $(i).addEventListener('change', () => { if (steg !== 'mal') return; $('np-f').hidden = true; $('np-k').hidden = false; klart(); });
const klart = () => {""")
R("if (steg === 'import') ok = !!imp; else","if (steg === 'import') ok = !!imp; else if (steg === 'mal') { visMal(); ok = !!lagMal(); } else")
R("if (steg === 'import' && !$('np-t').value) $('np-t').value = imp.title === 'Uten navn' ? '' : imp.title;","if (steg === 'import' && !$('np-t').value) $('np-t').value = imp.title === 'Uten navn' ? '' : imp.title; if (steg === 'mal') $('np-t').value = lagMal().title;")
R("const fil = steg === 'import', helg","const mal2 = steg === 'mal' ? lagMal() : null, fil = steg === 'import', helg")
R("let a = fil ? imp.start :","let a = mal2 ? mal2.start : fil ? imp.start :"); R("const x = fil ? fraFil() :","const x = mal2 || (fil ? fraFil() :"); R("tasks: [] }; $('np-ok')","tasks: [] }); $('np-ok')")
R("(imp.frist ? isoS(imp.frist) : '') :","(imp.frist ? isoS(imp.frist) : '') : mal2 ? isoS(mal2.end) :")
R("passord }); nullstill(); open(j.code);","passord }); if (mal2) await rpc('lagre', { kode: j.code, endringer: [{ c: 'plan', data: { title, start: isoS(a), end: isoS(mal2.end), helg, milepaeler: mal2.milepaeler } }] }); nullstill(); open(j.code);")
R("$('b-a').value = $('b-b').value =","$('ma-a').value = $('ma-b').value = $('b-a').value = $('b-b').value =")
# hjemskjerm og deling
R('<meta name="theme-color" content="#f7f7f5">','<meta name="theme-color" content="#f7f7f5">\n<link rel="manifest" href="/manifest.webmanifest">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<meta property="og:title" content="Gruppeplan">\n<meta property="og:description" content="Planlegg gruppeoppgaver sammen.">\n<meta property="og:type" content="website">\n<meta property="og:image" content="https://gruppeplan.vercel.app/forside.png">')
# forside
R('<section id="inn" class="band" hidden><form id="reg">','<section id="inn" class="band" hidden><div class="fors"><div><form id="reg">')
R('<p id="g-e" class="err" role="alert" style="margin-top:8px"></p></form></form></section>','<p id="g-e" class="err" role="alert" style="margin-top:8px"></p></form></div><div id="vis"><a href="#eksempel"><img src="/forside.png" width="1240" height="660" alt="En plan for fire personer, med oppgaver, avhengigheter og frist"></a><div class="row"><a class="b" href="#eksempel">Se et eksempel</a></div><dl><div><dt>Alle ser hvem som venter på hvem</dt><dd>Pilene viser hva som må være ferdig først, og hva som ikke går opp.</dd></div><div><dt>Planen følger med</dt><dd>Blir noe forsinket, ser dere med en gang når alt trolig er ferdig.</dd></div><div><dt>Gruppa blir med via en lenke</dt><dd>De andre trenger ikke lage bruker.</dd></div></dl></div></div></section>')
R("$('inn').hidden = side !== 'inn';","$('inn').hidden = side !== 'inn'; $('vis').hidden = gjest;")
# mørk modus
R('<div class="prow"><button type="button" class="b p" id="u-ut">','<div class="prow"><strong id="mo-h">Utseende</strong><div id="mork" class="velg" role="group" aria-labelledby="mo-h" style="margin-top:8px"><button type="button" data-mm="">Som enheten</button><button type="button" data-mm="light">Lyst</button><button type="button" data-mm="dark">Mørkt</button></div></div>\n<div class="prow"><button type="button" class="b p" id="u-ut">')
R("// Leselenke: planen uten bruker","""// Mørkt eller lyst
const visMork = () => { const v = ls.get('mork') || ''; v ? (document.documentElement.dataset.m = v) : delete document.documentElement.dataset.m; for (const b of $('mork').children) b.setAttribute('aria-pressed', b.dataset.mm === v); };
$('mork').onclick = (e) => { const v = e.target.dataset.mm; if (v === undefined) return; ls.set('mork', v); visMork(); }; visMork();

// Leselenke: planen uten bruker""")
def _farger(m):
    c=m[1]
    def regel(r):
        b=r[2]
        if ':root' in r[1]: return r[0]
        if _re.search(r'background:var\(--(acc|ink)\)',b) or '#toast' in r[1]: b=b.replace('color:#fff','color:var(--pa)')
        for a,v in(('#fff','--flate'),('#eeeff1','--hov'),('#eceef1','--hov'),('#eef1f8','--hov2'),('#dfe5f3','--hov2'),('#b9bcc4','--kant2'),('#e6e8ec','--lin'),('#1d3165','--acc2'),('#3c414b','--dus'),('#6d5c65','--dus'),('var(--papir,#f7f7f5)','--bg')): b=_re.sub(_re.escape(a)+r'(?![0-9a-f])','var('+v+')',b)
        b=b.replace('rgba(32,36,44,','rgba(var(--ir),').replace('rgba(74,18,48,','rgba(var(--ir),').replace('rgba(40,64,122,','rgba(var(--ar),')
        return r[1]+'{'+b+'}'
    return '<style>'+_re.sub(r'([^{}]*)\{([^{}]*)\}',regel,c)+'</style>'
s=_re.sub(r'<style>(.*?)</style>',_farger,s,flags=_re.S)
MORK="color-scheme:dark;--bg:#171a20;--flate:#20242c;--ink:#e8eaee;--acc:#a9bdf0;--acc2:#c6d4f7;--pa:#14171d;--lin:#363b45;--kant:#777d8a;--kant2:#4b515d;--dus:#b3b8c3;--band:#1c2027;--hb:#171a20;--hf:#e8eaee;--rf:#e8eaee;--err:#ff9d93;--best:#7fd0a5;--done:#3b404b;--done-t:#c3c8d2;--red:#cf4036;--hov:#262b34;--hov2:#2b3550;--ir:225,230,240;--ar:169,189,240"
R(":root{color-scheme:light;",":root{color-scheme:light;--flate:#fff;--pa:#fff;--acc2:#1d3165;--hov:#eeeff1;--hov2:#e8edf7;--kant2:#b9bcc4;--ir:32,36,44;--ar:40,64,122;")
i=s.index('</style>')
s=s[:i]+"@media screen and (prefers-color-scheme:dark){:root:not([data-m=light]){"+MORK+"}}@media screen{:root[data-m=dark]{"+MORK+"}}\na.b{display:inline-flex;align-items:center;text-decoration:none}.fors{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:28px clamp(28px,5vw,80px);align-items:start}#vis img{display:block;width:100%;height:auto;border:1px solid var(--kant2);border-radius:var(--r)}#vis dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:16px 26px;margin:24px 0 0}#vis dt{font-weight:600}#vis dd{margin:3px 0 0;color:var(--dus)}@media(max-width:899px){.fors{grid-template-columns:minmax(0,1fr)}}#ma-s:empty{display:none}\n"+s[i:]
R("(L[id].pe <= now ? 'yellow' : 'green')","(L[id].pe <= now ? 'yellow' : tidl[id] > Math.max(now, 0) ? 'blue' : 'green')")
