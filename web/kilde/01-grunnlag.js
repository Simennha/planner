{
class U {
iso(t) { const k = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(t.trim()) || (/^(\d{1,2})\.(\d{1,2})\.(\d{4})$/.exec(t.trim()) || []).slice().reverse(); const v = k.length === 4 ? (k[0].includes('-') ? [k[1], k[2], k[3]] : [k[0], k[1], k[2]]) : null; if (!v) return null; const d = new Date(+v[0], v[1] - 1, +v[2]); return d.getMonth() === v[1] - 1 && d.getDate() === +v[2] ? d : null; }
index(start, d) { const off = (start.getDay() + 6) % 7, mon = new Date(start.getFullYear(), start.getMonth(), start.getDate() - off), n = Math.round((d - mon) / 864e5); return Math.floor(n / 7) * 5 + Math.min(((n % 7) + 7) % 7, 5) - off; }
week(d) { const x = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 3 - (d.getDay() + 6) % 7), j = new Date(x.getFullYear(), 0, 4); return 1 + Math.round(((x - j) / 864e5 - 3 + (j.getDay() + 6) % 7) / 7); }
parse(text, solo, helg) {
const errs = [], meta = {}, rows = []; const src = text.replace(/^\uFEFF/, '').replace(/^\s*```\w*\s*|\s*```\s*$/g, '');
const first = src.split(/\r?\n/).find((l) => l.trim() && l.trim()[0] !== '#') || '', sep = first.includes(';') ? ';' : first.includes('\t') ? '\t' : ',';
let row = [''], q = false, line = 1, at = 1;
const push = () => { if (row.some((c) => c.trim())) rows.push({ c: row.map((c) => c.trim()), at }); row = ['']; at = line; };
for (let i = 0; i < src.length; i++) { const ch = src[i];
if (q) { if (ch === '"' && src[i + 1] === '"') { row[row.length - 1] += '"'; i++; } else if (ch === '"') q = false; else { if (ch === '\n') line++; row[row.length - 1] += ch; } }
else if (ch === '"' && !row[row.length - 1].trim()) { q = true; row[row.length - 1] = ''; } else if (ch === sep) row.push(''); else if (ch === '\n') { line++; push(); } else if (ch !== '\r') row[row.length - 1] += ch; }
push();
const body = rows.filter((r) => { if (r.c[0][0] !== '#') return true; const k = r.c[0].slice(1).trim().toLowerCase(); meta[k] = r.c.slice(1).filter(Boolean).join(' '); return false; });
if (!body.length) return { errs: ['Filen er tom.'] };
const head = body.shift().c.map((c) => c.toLowerCase().replace(/\s+/g, '_')), col = (...n) => head.findIndex((h) => n.includes(h));
const I = { id: col('id', 'nr'), t: col('oppgave', 'navn'), who: col('person', 'ansvarlig'), d: col('dager', 'varighet'), dep: col('avhengig_av', 'avhengighet'), txt: col('beskrivelse'), gj: head.findIndex((h) => /^(gj.{1,2}rem.{1,2}l|gjoremal|to-?_?dos?|sjekkliste)$/.test(h)), fd: col('ferdig'), due: col('frist', 'innleveringsfrist') };
const miss = [['id', I.id], ['oppgave', I.t], ['person', I.who], ['dager', I.d]].filter((x) => x[1] < 0 && !(solo && (x[0] === 'person' || x[0] === 'dager'))).map((x) => x[0]);
if (miss.length) return { errs: ['Dette mangler i overskriftsraden: ' + miss.join(', ') + '.'] };
const T = {}, order = {}, dur = {}, home = {}, desc = {}, gj = {}, want = [], done = [], due = {};
for (const r of body) { const g = (k) => (I[k] < 0 ? '' : r.c[I[k]] || ''), L = 'Linje ' + r.at + ': ', id = 'i' + g('id'), days = solo && !g('d') ? 4 : Number(g('d').replace(',', '.')), hvem = solo ? 'Meg' : g('who');
if (!g('id')) { errs.push(L + 'id mangler.'); continue; } if (T[id]) { errs.push(L + 'id ' + g('id') + ' er brukt to ganger.'); continue; }
if (!g('t')) errs.push(L + 'oppgaven mangler navn.'); if (!hvem) errs.push(L + 'person mangler.'); if (g('due')) { const f = this.iso(g('due')); if (f) due[id] = isoS(f); else errs.push(L + 'fristen må skrives som 2027-02-12.'); }
if (!Number.isInteger(days) || days < 1 || days > 200) errs.push(L + 'dager må være et helt tall fra 1 til 200.');
T[id] = g('t') || '?'; dur[id] = days; home[id] = hvem; desc[id] = g('txt'); gj[id] = linjer(g('gj').replace(/\|/g, '\n')).slice(0, 40); if (/^(ja|x|1|true)$/i.test(g('fd'))) done.push(id); (order[hvem] = order[hvem] || []).push(id);
for (const a of g('dep').split(/[|,+\s]+/).filter(Boolean)) want.push(['i' + a, id, r.at]); }
const dep = []; for (const [a, b, n] of want) { if (!T[a]) errs.push('Linje ' + n + ': avhengig av id ' + a.slice(1) + ', som ikke finnes.'); else dep.push([a, b]); }
const seen = {}; const loop = (id) => { if (seen[id] === 1) return true; if (seen[id] === 2) return false; seen[id] = 1; const y = dep.filter((x) => x[1] === id).some((x) => loop(x[0])); seen[id] = 2; return y; };
if (!errs.length && Object.keys(T).some(loop)) errs.push('Noen oppgaver er avhengige av hverandre i ring.');
if (!errs.length && !Object.keys(T).length) errs.push('Filen har ingen oppgaver.');
const now = new Date(), today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
let start = meta.start ? this.iso(meta.start) : today; if (!start) { errs.push('Startdatoen må skrives som 2027-01-11.'); start = today; }
helg = helg || /^(ja|x|1|true)$/i.test(meta.helger || ''); while (!helg && start.getDay() % 6 === 0) start = new Date(start.getFullYear(), start.getMonth(), start.getDate() + 1);
const f = meta.frist ? this.iso(meta.frist) : null; if (meta.frist && !f) errs.push('Fristen må skrives som 2027-02-12.'); if (f && f <= start) errs.push('Fristen må være etter startdatoen.');
return { errs, plan: errs.length ? null : { T, order, dur, home, desc, gj, due, dep, done, start, helg, frist: f, now: this.index(start, today), end: f ? this.index(start, f) + 1 : null, title: meta.prosjekt || 'Uten navn' } };
}
ask() {
const q = this.q;
return ['Lag en arbeidsfordeling for en gruppeoppgave. Oppgaveteksten, beskrivelsen og kravene ligger ved eller står nederst.', '', 'Antall personer: ' + q.n, 'Start: ' + (q.a || '[åååå-mm-dd]'), 'Frist: ' + (q.b || '[åååå-mm-dd]'), '', 'Svar med én CSV-fil i UTF-8 med semikolon som skilletegn, nøyaktig etter denne malen:', '', '#prosjekt;Navn på prosjektet', '#start;' + (q.a || '2027-01-11'), '#frist;' + (q.b || '2027-02-12'), 'id;oppgave;person;dager;avhengig_av;beskrivelse;gj\u00f8rem\u00e5l;frist', '1;Laster;Person 1;4;;Finn lastene på brua;Egenlast|Nyttelast|Snølast;', '2;Geometri;Person 2;3;;Tegn oppriss med mål;Skisse|Oppriss|Målsetting;', '3;Stavkrefter;Person 1;5;1|2;Regn ut kreftene i fagverket;Frilegemediagram|Knutepunktsmetoden|Kontroll med snittmetoden;' + (q.b || '2027-02-12'), '', 'Regler:', '- id er et eget tall per oppgave. avhengig_av er id-er skilt med |, eller tomt.', '- frist er en egen innleveringsfrist for oppgaven, skrevet som 2027-02-12. Oppgaven må være ferdig før den datoen. La den stå tom hvis oppgaven ikke har en.', '- dager er hele arbeidsdager. Del opp oppgaver over 8 dager. Navnet er på høyst 25 tegn.', '- Bruk Person 1, Person 2 og så videre. Fordel dagene jevnt.', '- Radene til en person står i den rekkefølgen de skal gjøres. Personen starter på neste oppgave med en gang den forrige er ferdig, uten pauser.', '- En oppgave skal ikke starte før alle den er avhengig av, er ferdige. Legg opp til at alle kan jobbe samtidig, og ta bare med reelle avhengigheter.', '- Ta med kontroll av beregninger, rapportskriving og felles gjennomlesning. En annen enn den som regnet, kontrollerer.', '- Alt skal være ferdig før fristen, altså senest dagen før. Si fra utenfor filen hvis det ikke går, og hva du har antatt.', '- gj\u00f8rem\u00e5l er 2 til 6 korte og konkrete steg i oppgaven, i den rekkefølgen de gjøres, skilt med |. De krysses av underveis, så hvert steg skal være lett å se om er gjort.', '- Ikke bruk semikolon eller linjeskift i beskrivelsen eller gjøremålene.', '', 'Oppgavetekst og krav:', ''].join('\n');
}
}

// Datofelt som viser dd-mm-åå uansett språk i nettleseren. value er alltid åååå-mm-dd
customElements.define('dato-felt', class extends HTMLElement {
  static formAssociated = true;
  connectedCallback() {
    if (this.f) return; this.innerHTML = '<input inputmode="numeric" maxlength="10" placeholder="dd-mm-åå" autocomplete="off"><button type="button" tabindex="-1" aria-label="Åpne kalender"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M4 6h16v14H4zM4 10.500h16M8 3v4M16 3v4"/></svg></button><input type="date" tabindex="-1" aria-hidden="true">';
    const [f, b, n] = this.children; this.f = f; this.n = n; const l = this.id && document.querySelector(`label[for="${this.id}"]`); f.setAttribute('aria-label', (l ? l.textContent : 'Dato') + ', dag, måned, år'); this.value = this.getAttribute('value') || '';
    const si = (t) => this.dispatchEvent(new Event(t, { bubbles: true }));
    f.oninput = (e) => { e.stopPropagation(); if (/-[-./ ]/.test(f.value)) f.value = f.value.replace(/-[-./ ]+/g, '-'); if (e.inputType === 'insertText' && /^(\d\d|\d\d-\d\d)$/.test(f.value)) f.value += '-'; f.removeAttribute('aria-invalid'); si('input'); };
    f.onchange = (e) => { e.stopPropagation(); const v = this.value; if (v) this.value = v; else if (f.value) f.setAttribute('aria-invalid', 'true'); si('change'); };
    n.oninput = (e) => e.stopPropagation(); n.onchange = (e) => { e.stopPropagation(); this.value = n.value; si('input'); si('change'); };
    b.onclick = () => { n.value = this.value; n.min = this.min || ''; try { n.showPicker(); } catch { f.focus(); } };
    this.addEventListener('click', (e) => { if (e.target === this) f.focus(); });
  }
  get value() { const k = /^(\d{1,2})\D?(\d{1,2})\D?(\d{4}|\d{2})$/.exec(this.f ? this.f.value.trim() : ''); if (!k) return ''; const y = k[3].length === 2 ? 2000 + +k[3] : +k[3], d = new Date(y, k[2] - 1, +k[1]); return d.getMonth() === k[2] - 1 && d.getDate() === +k[1] ? isoS(d) : ''; }
  set value(v) { const k = /^\d\d(\d\d)-(\d\d)-(\d\d)$/.exec(v || ''); if (this.f) { this.f.value = k ? k[3] + '-' + k[2] + '-' + k[1] : ''; this.f.removeAttribute('aria-invalid'); } }
  focus() { this.f?.focus(); }
  formResetCallback() { this.value = this.getAttribute('value') || ''; }
});
// Dato og klokkeslett sammen. value er åååå-mm-ddTtt:mm, eller tom til begge er fylt ut
customElements.define('tid-felt', class extends HTMLElement {
  static formAssociated = true;
  connectedCallback() {
    if (this.d) return; this.innerHTML = '<dato-felt></dato-felt><input inputmode="numeric" maxlength="5" placeholder="tt:mm" autocomplete="off" aria-label="Klokkeslett, timer og minutter">'; [this.d, this.k] = this.children; this.value = this.getAttribute('value') || '';
    const si = () => { if (this.value) this.dispatchEvent(new Event('change', { bubbles: true })); };
    this.d.addEventListener('change', (e) => { e.stopPropagation(); si(); });
    this.k.oninput = (e) => { e.stopPropagation(); if (e.inputType === 'insertText' && /^\d\d$/.test(this.k.value)) this.k.value += ':'; else if (/:[.: ]/.test(this.k.value)) this.k.value = this.k.value.replace(/:[.: ]+/g, ':'); this.k.removeAttribute('aria-invalid'); };
    this.k.onchange = (e) => { e.stopPropagation(); const t = this.kl; if (t) this.k.value = t; else if (this.k.value) this.k.setAttribute('aria-invalid', 'true'); si(); };
    this.addEventListener('click', (e) => { if (e.target === this) this.d.focus(); });
  }
  get kl() { const k = /^(\d{1,2})(?:\D?(\d\d))?$/.exec(this.k ? this.k.value.trim() : ''); return k && +k[1] < 24 && +(k[2] || 0) < 60 ? String(k[1]).padStart(2, '0') + ':' + (k[2] || '00') : ''; }
  get value() { const d = this.d?.value, t = this.kl; return d && t ? d + 'T' + t : ''; }
  set value(v) { if (!this.d) return; const [d, t] = (v || '').split('T'); this.d.value = d; this.k.value = (t || '').slice(0, 5); }
  formResetCallback() { this.value = this.getAttribute('value') || ''; }
});
const u = new U(); let imp = null; u.q = { n: 4, a: '', b: '' };
const $ = (i) => document.getElementById(i);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => '&#' + c.charCodeAt(0) + ';');
const ls = { get(k) { try { return localStorage.getItem('gp-' + k); } catch { return null; } }, set(k, v) { try { localStorage.setItem('gp-' + k, v); } catch {} } };
const rid = () => Math.random().toString(36).slice(2, 10);
const dg = (n) => n + (n === 1 ? ' dag' : ' dager');
const isoS = (d) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const KIND = { done: 'Ferdig', green: 'I gang', yellow: 'I gang, over tiden', blue: 'Ikke startet', red: 'Skulle vært startet, eller fristen er passert' };
const UD = ['søn.', 'man.', 'tir.', 'ons.', 'tor.', 'fre.', 'lør.'];
const MON = ['jan.', 'feb.', 'mars', 'april', 'mai', 'juni', 'juli', 'aug.', 'sep.', 'okt.', 'nov.', 'des.'];

