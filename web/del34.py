# --- v14: dra en blokk til ledig plass i raden, og tett mellomrom med dobbelttrykk
R("tidl[id] = T[id].fra ? Math","tidl[id] = T[id].fra && !(S === D && utenFra === id) ? Math")
R("const model = (S = D) => {","let utenFra = null;\nconst model = (S = D) => {")
R("const ut = { p, helg, forbi, legg, et,","const ut = { p, helg, forbi, legg, et, plass: (w, x, n) => { const a = inn(w, x); return { s: a, e: fram(w, a, n) }; },")
R("...B.map((b) => b.e - 1), m.now","...(solo ? [] : m.mt || []).map((x) => Math.min(x.i, 400)), ...B.map((b) => b.e - 1), m.now")
R("const down = (e, id, holdt) => {","""// Forskyvning: en blokk kan starte senere eller tidligere så lenge dagene er ledige. Bare den ene blokken flytter seg.
// Gir endringene, eller null når plassen er opptatt eller rekkefølgen ville blitt en annen
const datoS = (m, i) => isoS(date(m, i));
const skyv = (m, id, x) => {
  const t = m.T[id], w = t.who, l = m.base[w], n = l.indexOf(id), P = m.plass(w, Math.max(x, m.off[w] || 0, 0), t.days); if (P.s === m.L[id].s) return null;
  if (l.some((k) => k !== id && m.L[k].s < P.e && m.L[k].e > P.s) || l.filter((k) => k !== id && m.L[k].s < P.s).length !== n) return null;
  const ops = [setTask(id, { fra: P.s === (n ? m.L[l[n - 1]].e : m.off[w] || 0) ? '' : datoS(m, P.s) })], prov = () => model({ ...D, ...Object.fromEntries(ops) }); let q = prov(); const neste = l[n + 1];
  if (neste && q.L[neste].s !== m.L[neste].s) { ops.push(setTask(neste, { fra: datoS(m, m.L[neste].s) })); q = prov(); }
  return q.L[id].s === P.s && l.every((k) => k === id || (q.L[k].s === m.L[k].s && q.L[k].e === m.L[k].e)) ? ops : null;
};
// Ny rekkefølge i samme rad når midten av blokken har passert midten av en annen
const bytt = (m, id, x) => { const w = m.T[id].who, l = m.base[w].filter((k) => k !== id), mid = x + (m.L[id].e - m.L[id].s) / 2; let i = 0; l.forEach((k, n) => { if (m.T[k].done || (m.L[k].s + m.L[k].e) / 2 < mid) i = n + 1; }); l.splice(i, 0, id); return { o: l, i, ny: i !== m.base[w].indexOf(id) }; };
// Dobbelttrykk i et mellomrom: blokken til høyre legges inntil den til venstre, og de neste følger med samme mellomrom
const tett = (w, dag) => {
  const m = M, l = m.base[w] || [], j = l.findIndex((k) => m.L[k].s > dag); if (!me || lesL || !(leder(m) || w === me) || j < 1 || m.L[l[j - 1]].e > dag || m.T[l[j]].done) return;
  const ops = []; let e = m.L[l[j - 1]].e; for (let k = j; k < l.length; k++) { const t = m.T[l[k]], luke = k === j ? 0 : m.L[l[k]].s - m.L[l[k - 1]].e, P = m.plass(w, e + luke, t.days), fra = luke ? datoS(m, P.s) : ''; if ((t.fra || '') !== fra) ops.push(setTask(l[k], { fra })); e = P.e; }
  if (!ops.length || model({ ...D, ...Object.fromEntries(ops) }).L[l[j]].s >= m.L[l[j]].s) return; sel = l[j]; commit(ops);
};
let lukeT = { n: 0 }; const lukeTrykk = (w, dag) => { const n = performance.now(), j = (M.base[w] || []).findIndex((k) => M.L[k].s > dag), key = w + '/' + j; if (lukeT.key === key && n - lukeT.n < 450) { lukeT = { n: 0 }; tett(w, dag); } else lukeT = { key, n }; };
$('cv').addEventListener('click', (e) => { if (fdag || skip || side !== 'plan' || e.target.closest('button,#prk,#days')) return; const r = $('cv').getBoundingClientRect(), k = Math.floor((e.clientY - r.top - G.bh) / G.pitch), w = M.people[k]; if (w) lukeTrykk(w.id, Math.floor((e.clientX - r.left - G.pad) / G.D)); });
$('uker').addEventListener('click', (e) => { const l = e.target.closest('.ul'); if (skip || !l || e.target.closest('button')) return; const r = l.getBoundingClientRect(); lukeTrykk(l.dataset.p, +l.dataset.a + Math.floor((e.clientX - r.left) / r.width * +l.dataset.n)); });
const down = (e, id, holdt) => {""")
# PC: forhåndsvisning og slipp
R("on: false, holdt: !!holdt, base: M.base };","on: false, holdt: !!holdt, base: M.base, m0: M };")
R("k = M.people.findIndex((w) => w.id === til); let o = g.base;\n  if (","k = M.people.findIndex((w) => w.id === til), egen = til === g.m0.T[g.id].who, x0 = Math.round((g.x - G.pad) / G.D); let o = g.base; g.ops = null; utenFra = null;\n  if (egen) { if (x0 !== g.x0) { g.x0 = x0; g.sk = skyv(g.m0, g.id, x0); } g.ops = g.sk; if (!g.ops) { const q = bytt(g.m0, g.id, (g.x - G.pad) / G.D); if (q.ny) { o = { ...g.base, [til]: q.o }; utenFra = g.id; } } }\n  else if (")
R("maal(g.id, g.x + cur[g.id].w / 2);\n};","const pl = g.ops && M.plass(til, Math.max(x0, M.off[til] || 0, 0), M.T[g.id].days); maal(g.id, g.x + cur[g.id].w / 2, pl);\n};")
R("const maal = (id, x) => { const e = $('maal'), l = id && M.L[id],","const maal = (id, x, pl) => { const e = $('maal'), l = id && (pl || M.L[id]),")
R("const o = over || g.base; over = null;","const o = over || g.base; over = null; utenFra = null;")
R("if (e.type !== 'pointercancel' && i >= 0 && JSON","if (e.type !== 'pointercancel' && g.ops) { M = g.m0; commit(g.ops); } else if (e.type !== 'pointercancel' && i >= 0 && JSON")
R("commit([setTask(g.id, { who: til, pos: between(l, i) })]); else { render(); if (stale) refresh(); }\n};","commit([setTask(g.id, { who: til, pos: between(l, i), ...(til === g.m0.T[g.id].who ? { fra: '' } : {}) })]); else { render(); if (stale) refresh(); }\n};")
# Mobil: ukevisningen
R("uSlutt(); clearTimeout(arkT);\n  udra = { id,","uSlutt(); clearTimeout(arkT); const ul = b.closest('.ul'), ur = ul.getBoundingClientRect();\n  udra = { id, d0: +ul.dataset.a + (e.clientX - ur.left) / ur.width * +ul.dataset.n,")
R("til = l.dataset.p, o = M.base[til]","til = l.dataset.p; if (til === M.T[g.id].who) { const x = M.L[g.id].s + Math.round(dag - g.d0), ops = skyv(M, g.id, x), q = !ops && bytt(M, g.id, x); if (ops) commit(ops); else if (q.ny) commit([setTask(g.id, { pos: between(q.o, q.i), fra: '' })]); else { render(); if (stale) refresh(); } return; }\n  const o = M.base[til]")
R("if (ops.length > 1) return 'Rekkefølgen er rettet.';","if (o && d && (o.fra || '') !== (d.fra || '') && o.who === d.who && o.done === d.done && o.title === d.title) return `«${d.title}» er flyttet.`; if (ops.length > 1) return 'Rekkefølgen er rettet.';")
R("'Dra blokkene for å endre rekkefølgen.'","'Dra blokkene for å endre rekkefølgen, eller til ledig plass i raden for å endre når de starter. Dobbelttrykk på et mellomrom for å tette det.'")
R("Dra dine egne blokker for å endre rekkefølgen, eller dra en annens oppgave til din rad for å ta den over.","Dra dine egne blokker for å endre rekkefølgen, eller til ledig plass i raden for å endre når de starter. Dobbelttrykk på et mellomrom for å tette det. Dra en annens oppgave til din rad for å ta den over.")
R("Som gruppeleder kan du dra alle oppgaver, også mellom de andre.","Som gruppeleder kan du dra alle oppgaver, også mellom de andre. Dra en blokk til ledig plass i raden for å endre når den starter. Dobbelttrykk på et mellomrom for å tette det.")
i=s.rindex('</style>'); s=s[:i]+"#cv,.uker,#alt-c{-webkit-user-select:none;user-select:none}#cv,.ul{touch-action:manipulation}\n"+s[i:]
R("$('box').addEventListener('contextmenu',","$('box').addEventListener('mousedown', (e) => { if (e.detail > 1) e.preventDefault(); }); $('box').addEventListener('dragstart', (e) => e.preventDefault());\n$('box').addEventListener('contextmenu',")
R("+ ' ' + q + '.'; }","+ ' ' + (/\\.(<\\/strong>)?$/.test(q) ? q : q + '.'); }")
i=s.rindex('</style>'); s=s[:i]+"#tools .b{white-space:nowrap}@media(max-width:699px){#tools{flex-wrap:wrap;gap:8px}#tools .b{padding-inline:12px}}\n"+s[i:]
# Dobbelttrykk på høyre kant fyller mellomrommet fram til neste blokk
R("const rsU = (e) => {","""let kantT = { n: 0 };
const fyll = (id) => { const m = M, t = m.T[id], l = m.base[t.who], neste = l[l.indexOf(id) + 1]; if (!neste) return; let n = t.days; while (n < 200 && m.plass(t.who, m.L[id].s, n + 1).e <= m.L[neste].s) n++; if (n > t.days) { sel = id; commit([setTask(id, { days: n })]); } };
const rsU = (e) => {""")
R("commit([setTask(g.id, { days: g.n })]); } else { render(); if (stale) refresh(); }","commit([setTask(g.id, { days: g.n })]); } else { const n = performance.now(), to2 = e.type === 'pointerup' && kantT.id === g.id && n - kantT.n < 450; kantT = to2 ? { n: 0 } : { id: g.id, n }; render(); if (to2) fyll(g.id); if (stale) refresh(); }")
R("Dra i høyre kant på en av dine blokker for å endre varigheten.","Dra i høyre kant på en av dine blokker for å endre varigheten. Dobbelttrykk på kanten for å fylle fram til neste blokk.")
