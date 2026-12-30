# --- nytt prosjekt, strammet inn, og datofelt med dd-mm-åå
i0=s.index('<section id="new"'); i1=s.index('</section>',i0)
s=s[:i0]+'''<section id="new" class="band" hidden><div style="max-width:560px">
<div id="type" class="velg" role="group" aria-label="Hvem er prosjektet for?"><button type="button" data-s="0" aria-pressed="true">For en gruppe</button><button type="button" data-s="1" aria-pressed="false">Bare for meg</button></div>
<label class="hake" style="margin-bottom:14px"><input type="checkbox" id="helg"><span>Ta med helger</span></label>
<div class="steg"><button type="button" data-o="tomt" aria-expanded="false" aria-controls="o-tomt">Tomt prosjekt</button><div id="o-tomt" hidden><div class="two like"><div><label for="b-a">Start</label><input id="b-a" type="date"></div><div><label for="b-b">Frist</label><input id="b-b" type="date"></div></div><p class="err" id="b-e" role="alert"></p></div></div>
<div class="steg"><button type="button" data-o="prompt" aria-expanded="false" aria-controls="o-prompt" id="pr-k">Prompt til arbeidsfordeling</button><div id="o-prompt" hidden><div id="three"><div id="q-nb"><label for="q-n">Personer</label><input id="q-n" type="number" min="1" max="12" value="4"></div><div><label for="q-a">Start</label><input id="q-a" type="date"></div><div><label for="q-b">Frist</label><input id="q-b" type="date"></div></div><div class="row"><button class="b p" id="q-c" type="button">Kopier prompt</button><span role="status" id="q-s"></span></div><textarea id="q-t" aria-label="Prompt" readonly hidden style="margin-top:10px"></textarea></div></div>
<div class="steg"><button type="button" id="i-k">Importer</button><input id="i-f" type="file" accept=".csv,.ics,text/csv,text/plain,text/calendar" aria-label="Importer CSV- eller kalenderfil" hidden><div id="o-import" hidden><p id="i-s" role="status"></p><div id="i-c"></div><div class="err" id="i-e" role="alert"></div></div></div>
<div id="np" style="margin-top:22px" hidden><button type="button" class="b p" id="np-k">Opprett prosjekt</button><form id="np-f" hidden><label for="np-t">Navn på prosjektet</label><input id="np-t" maxlength="80" autocomplete="off"><div id="np-pb"><label for="np-p">Passord for prosjektet</label><input id="np-p" maxlength="200" autocomplete="off" autocapitalize="none" spellcheck="false"></div><div class="row"><button class="b p" id="np-ok">Opprett</button><span class="err" id="np-e" role="alert"></span></div></form></div></div>'''+s[i1:]
R('.hake{display:flex','.like{grid-template-columns:1fr 1fr}.steg{margin-top:10px;border:2px solid var(--ink);border-radius:var(--r);background:var(--bg)}.steg>button{display:flex;align-items:center;justify-content:space-between;width:100%;min-height:56px;padding:0 16px;border:0;border-radius:8px;background:none;font-weight:700;font-size:17px;text-align:left;cursor:pointer}.steg>button::after{content:"";width:9px;height:9px;margin:-4px 4px 0 12px;border:solid var(--ink);border-width:0 3px 3px 0;transform:rotate(45deg);transition:transform .18s ease-out}.steg>button[aria-expanded=true]::after{transform:translateY(5px) rotate(225deg)}#i-k::after{content:"Velg fil";width:auto;height:auto;margin:0;border:0;transform:none;font-weight:500;font-size:15px;text-decoration:underline;text-underline-offset:3px}.steg>div{padding:0 16px 16px}dato-felt{display:block;position:relative}dato-felt input:first-child{padding-right:44px}dato-felt button{position:absolute;right:0;top:0;width:44px;height:44px;padding:0;border:0;background:none;color:var(--ink);cursor:pointer;display:grid;place-items:center}dato-felt input[type=date]{position:absolute;right:0;bottom:0;width:44px;height:1px;min-height:0;padding:0;border:0;opacity:0;pointer-events:none}.hake{display:flex')
R("#three{display:grid;grid-template-columns:1fr 1fr;gap:0 10px}#q-nb{grid-column:1/-1}","#three{display:grid;grid-template-columns:92px 1fr 1fr;gap:0 10px}#three.en{grid-template-columns:1fr 1fr}@media(max-width:420px){#three{grid-template-columns:1fr 1fr}#q-nb{grid-column:1/-1}}")
a0=s.index("// Kalenderfil: Canvas merker"); a1=s.index("$('i-c').onchange",a0); ICS=s[a0:a1]
b0=s.index("  // Tidligste frist først"); b1=s.index("  $('i-ok').disabled = true; const ok = await make(p.title",b0); SORT=s[b0:b1]
q0=s.index("const ask = () =>"); q1=s.index("\n",q0); ASK=s[q0:q1]
i0=s.index("// Nytt prosjekt\n"); i1=s.index("// Sider\n",i0)
ASK=ASK.replace("$('q-t').hidden = true; $('q-c').classList.remove('ok'); $('q-s').textContent = alene ? 'Tilpasset én person og datoene over' : 'Tilpasset antall personer og datoene over';","$('q-t').hidden = true; $('q-s').textContent = '';")
s=s[:i0]+"// Nytt prosjekt\n"+ASK+"""
for (const i of ['q-n', 'q-a', 'q-b']) $(i).addEventListener('input', () => ask());
$('q-c').onclick = async () => { const t = $('q-t').value; try { await navigator.clipboard.writeText(t); $('q-s').textContent = 'Kopiert.'; } catch { $('q-t').hidden = false; $('q-t').select(); $('q-s').textContent = 'Kopier teksten under.'; } };
"""+ICS+"""$('i-c').onchange = (e) => { const x = ics.l[e.target.dataset.i]; if (!x) return; if (e.target.type === 'checkbox') x.med = e.target.checked; else { const n = Math.round(Number(e.target.value)); if (n >= 1 && n <= 200) x.dager = n; else e.target.value = x.dager; } read(raa); };
let steg = null;
const visSteg = (o) => { steg = o; for (const b of document.querySelectorAll('#new [data-o]')) { const v = b.dataset.o === o; b.setAttribute('aria-expanded', v); $('o-' + b.dataset.o).hidden = !v; } $('o-import').hidden = o !== 'import'; $('np-f').hidden = true; $('np-k').hidden = false; $('np-e').textContent = ''; klart(); };
const klart = () => { let ok = false; $('b-e').textContent = ''; if (steg === 'import') ok = !!imp; else if (steg === 'tomt') { const a = $('b-a').value, b = $('b-b').value; ok = !!a && !!b && b >= a; if (a && b && b < a) $('b-e').textContent = 'Fristen er før start.'; } $('np').hidden = !ok; return ok; };
const read = (t) => { raa = t; imp = null; const kf = /BEGIN:VCALENDAR/.test(t); if (!kf) { ics = null; $('i-c').innerHTML = ''; } else { if (!alene) { setType(true); return; } if (!ics) { ics = lesIcs(t); $('i-c').innerHTML = ics.l.length ? '<div class="deps" style="max-height:320px;margin-top:8px">' + ics.l.map((x, i) => `<div style="display:flex;gap:10px;align-items:center;padding:4px 0"><label style="flex:1"><input type="checkbox" data-i="${i}" checked><span>${esc(x.t)}<br><span class="small">${x.fag ? esc(x.fag) + ', ' : ''}frist ${kort(u.iso(x.d))}</span></span></label><input type="number" min="1" max="200" value="4" data-i="${i}" aria-label="Dager på ${esc(x.t)}" style="width:72px;flex:none"><span class="small">dager</span></div>`).join('') + '</div>' : ''; } if (ics.l.some((x) => x.med)) t = icsCsv(); }
  const r = kf && !ics.l.some((x) => x.med) ? { errs: [ics.l.length ? 'Velg minst én innlevering.' : 'Fant ingen kommende frister i filen.'] } : t.trim() ? u.parse(t, alene, $('helg').checked) : { errs: [] }, er = r.errs; imp = er.length ? null : r.plan || null;
  $('i-e').innerHTML = er.slice(0, 6).concat(er.length > 6 ? ['og ' + (er.length - 6) + ' til.'] : []).map((x) => `<p style="margin-top:8px">${esc(x)}</p>`).join(''); const n = imp ? Object.keys(imp.T).length : 0, m = imp ? Object.keys(imp.order).length : 0;
  $('i-s').textContent = imp ? `${imp.title}: ${n} ${n === 1 ? 'oppgave' : 'oppgaver'}${alene ? '' : `, ${m} ${m === 1 ? 'person' : 'personer'}`}` : ''; klart(); };
$('i-k').onclick = () => $('i-f').click();
$('i-f').onchange = async (e) => { const f = e.target.files[0]; if (!f) return; let t = await f.text(); if (t.includes('\\uFFFD')) t = new TextDecoder('windows-1252').decode(await f.arrayBuffer()); e.target.value = ''; ics = null; visSteg('import'); read(t.trim() ? t : ' '); if (!t.trim()) $('i-e').innerHTML = '<p>Filen er tom.</p>'; };
for (const b of document.querySelectorAll('#new [data-o]')) b.onclick = () => visSteg(steg === b.dataset.o ? null : b.dataset.o);
for (const i of ['b-a', 'b-b']) $(i).addEventListener('change', () => { $('np-f').hidden = true; $('np-k').hidden = false; klart(); });
$('helg').onchange = () => { ask(); if (raa) read(raa); };
const setType = (x) => { if (!x && /BEGIN:VCALENDAR/.test(raa)) { raa = ''; ics = null; imp = null; } alene = x; for (const b of $('type').children) b.setAttribute('aria-pressed', (b.dataset.s === '1') === x); $('pr-k').textContent = x ? 'Prompt til arbeidsplan' : 'Prompt til arbeidsfordeling'; $('q-nb').hidden = $('np-pb').hidden = x; $('three').classList.toggle('en', x); ask(); if (raa) read(raa); else if (steg === 'import') visSteg(null); klart(); };
$('type').onclick = (e) => { const b = e.target.closest('[data-s]'); if (b) setType(b.dataset.s === '1'); };
const nullstill = () => { raa = ''; ics = null; imp = null; $('b-a').value = $('b-b').value = $('np-t').value = $('np-p').value = $('i-s').textContent = $('i-e').textContent = $('i-c').innerHTML = ''; $('helg').checked = false; setType(false); visSteg(null); };
$('np-k').onclick = () => { $('np-k').hidden = true; $('np-f').hidden = false; if (steg === 'import' && !$('np-t').value) $('np-t').value = imp.title === 'Uten navn' ? '' : imp.title; $('np-t').focus(); };
// Oppgavene fra filen: i grupper beholdes radene, alene sorteres alt etter frist
const fraFil = () => {
  const p = imp, tid = {}, opp = (k, who, pos) => ({ id: tid[k], title: p.T[k].slice(0, 60), days: p.dur[k], who, home: who, pos, done: p.done.includes(k), desc: (p.desc[k] || '').slice(0, 2000), due: p.due[k] || '', deps: p.dep.filter((d) => d[1] === k).map((d) => tid[d[0]]) });
  if (!alene) { const old = Object.keys(p.order); Object.keys(p.T).forEach((k, i) => { tid[k] = 't' + i; }); return { people: old.map((name, i) => ({ id: 'm' + i, name: name.slice(0, 30), pos: i + 1 })), tasks: old.flatMap((w, i) => p.order[w].map((k, j) => opp(k, 'm' + i, j + 1))) }; }
"""+SORT.replace("const p = imp, tid = {}, at","const at").replace("  // Tidligste","  // Tidligste")+"""  return { people: [{ id: 'm0', name: user.name, pos: 1 }], tasks: at.map(([, k], i) => opp(k, 'm0', i + 1)) };
};
$('np-f').onsubmit = async (e) => { e.preventDefault(); const title = $('np-t').value.trim(), passord = $('np-p').value, er = !title ? 'Skriv et navn.' : !alene && !passord ? 'Skriv et passord.' : ''; $('np-e').textContent = er; if (er || !klart()) return;
  const fil = steg === 'import', helg = $('helg').checked || (fil && !!imp.helg); let a = fil ? imp.start : u.iso($('b-a').value); while (!helg && a.getDay() % 6 === 0) a = new Date(a.getFullYear(), a.getMonth(), a.getDate() + 1);
  const x = fil ? fraFil() : { people: [{ id: 'm0', name: user.name, pos: 1 }], tasks: [] }; $('np-ok').disabled = true;
  try { const j = await rpc('nytt_prosjekt', { prosjekt: { title, start: isoS(a), end: fil ? (imp.frist ? isoS(imp.frist) : '') : $('b-b').value, solo: alene, helg }, personer: x.people, oppgaver: x.tasks, passord }); nullstill(); open(j.code); } catch (y) { $('np-e').textContent = msg(y); } $('np-ok').disabled = false; };

"""+s[i1:]
R("if (!$('b-n').value) $('b-n').value = j.name; ","")
R("for (const i of ['i-t', 'i-p', 'b-p', 'b-n', 'k-p', 'k-inn']) $(i).value = ''; read('');","for (const i of ['k-p', 'k-inn']) $(i).value = ''; nullstill();")
R("svakt_passord: 'Passordet må ha 6 til 60 tegn.'","svakt_passord: 'Skriv et passord.'")
R("<p class=\"small\" style=\"margin-top:4px\">${solo ? 'Minst 6 tegn. Bare du ser prosjektet til du deler det.'","<p class=\"small\" style=\"margin-top:4px\">${solo ? 'Bare du ser prosjektet til du deler det.'")
s=s.replace('id="p-pw" maxlength="60"','id="p-pw" maxlength="200"').replace('id="k-p" type="password" maxlength="60"','id="k-p" type="password" maxlength="200"')
# datofelt overalt
s,n=re.subn(r'<input ((?:[^>`]|\$\{[^}]*\})*?)type="date"((?:[^>`]|\$\{[^}]*\})*?)>',r'<dato-felt \1\2></dato-felt>',s.replace('<input type="date"','<INP')); assert n>=9,n
R("const u = new U();","""// Datofelt som viser dd-mm-åå uansett språk i nettleseren. value er alltid åååå-mm-dd
customElements.define('dato-felt', class extends HTMLElement {
  static formAssociated = true;
  connectedCallback() {
    if (this.f) return; this.innerHTML = '<input inputmode="numeric" maxlength="10" placeholder="dd-mm-åå" autocomplete="off"><button type="button" tabindex="-1" aria-label="Åpne kalender"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M4 6h16v14H4zM4 10.500h16M8 3v4M16 3v4"/></svg></button><input type="date" tabindex="-1" aria-hidden="true">';
    const [f, b, n] = this.children; this.f = f; this.n = n; const l = this.id && document.querySelector(`label[for="${this.id}"]`); f.setAttribute('aria-label', (l ? l.textContent : 'Dato') + ', dag, måned, år'); this.value = this.getAttribute('value') || '';
    const si = (t) => this.dispatchEvent(new Event(t, { bubbles: true }));
    f.oninput = (e) => { e.stopPropagation(); if (/-[-./ ]/.test(f.value)) f.value = f.value.replace(/-[-./ ]+/g, '-'); if (e.inputType === 'insertText' && /^(\\d\\d|\\d\\d-\\d\\d)$/.test(f.value)) f.value += '-'; f.removeAttribute('aria-invalid'); si('input'); };
    f.onchange = (e) => { e.stopPropagation(); const v = this.value; if (v) this.value = v; else if (f.value) f.setAttribute('aria-invalid', 'true'); si('change'); };
    n.oninput = (e) => e.stopPropagation(); n.onchange = (e) => { e.stopPropagation(); this.value = n.value; si('input'); si('change'); };
    b.onclick = () => { n.value = this.value; n.min = this.min || ''; try { n.showPicker(); } catch { f.focus(); } };
    this.addEventListener('click', (e) => { if (e.target === this) f.focus(); });
  }
  get value() { const k = /^(\\d{1,2})\\D?(\\d{1,2})\\D?(\\d{4}|\\d{2})$/.exec(this.f ? this.f.value.trim() : ''); if (!k) return ''; const y = k[3].length === 2 ? 2000 + +k[3] : +k[3], d = new Date(y, k[2] - 1, +k[1]); return d.getMonth() === k[2] - 1 && d.getDate() === +k[1] ? isoS(d) : ''; }
  set value(v) { const k = /^\\d\\d(\\d\\d)-(\\d\\d)-(\\d\\d)$/.exec(v || ''); if (this.f) { this.f.value = k ? k[3] + '-' + k[2] + '-' + k[1] : ''; this.f.removeAttribute('aria-invalid'); } }
  focus() { this.f?.focus(); }
  formResetCallback() { this.value = this.getAttribute('value') || ''; }
});
const u = new U();""")
