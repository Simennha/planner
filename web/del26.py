# --- bevegelse som forteller noe: dagmarkør, sporing av koblinger, drakant for varighet, løpende datoer, andres endringer
R('<div id="prk" title=','<div id="sikt" aria-hidden="true" hidden></div><div id="maal" aria-hidden="true" hidden></div><div id="prk" title=')
R('.uker{margin:16px','''#sikt{position:absolute;top:0;bottom:0;z-index:0;pointer-events:none;background:rgba(40,64,122,.09);border-top:3px solid var(--acc)}#maal{position:absolute;z-index:7;pointer-events:none;padding:4px 8px;border-radius:3px;background:var(--ink);color:#fff;font-size:13px;font-weight:600;line-height:1.3;white-space:nowrap;font-variant-numeric:tabular-nums}
.bl .hk{position:absolute;right:0;top:0;bottom:0;width:11px;cursor:ew-resize;display:none}.bl .hk::before{content:'';position:absolute;right:4px;top:30%;bottom:30%;border-right:2px solid currentColor;opacity:0}@media(hover:hover){.bl .hk.kan{display:block}.bl:hover .hk::before{opacity:.75}}.cv.maaler,.cv.maaler *{cursor:ew-resize!important}
.box .bl,.ub{transition:background-color .2s,color .2s,opacity .16s}.box .bl.svak{opacity:.32}#ar g{transition:opacity .16s}#ar .svak{opacity:.12}
.b,.velg button,.pl button,.ml button{transition:background-color .12s,border-color .12s,color .12s,transform .08s}.b:active,.velg button:active,.pl button:active{transform:translateY(1px)}
.verk #fane{background:linear-gradient(var(--acc),var(--acc)) var(--fx,0) 100%/var(--fw,0) 3px no-repeat;transition:background-position .2s ease-out,background-size .2s ease-out}.verk #fane button[aria-pressed=true]{border-bottom-color:transparent}
.uker{margin:16px''')
R("el.innerHTML = '<b></b><small></small><i class=\"kb\" hidden></i>'","el.innerHTML = '<b></b><small></small><i class=\"kb\" hidden></i><i class=\"hk\"></i>'")
R("i.hidden = !k; i.textContent = k; }","i.hidden = !k; i.textContent = k; } el.children[3].classList.toggle('kan', t.who === me && !t.done);")
# sporing
R("a === sel || b === sel, M.bad.some((q) => q[0] === a && q[1] === b)); }","a === (spor || sel) || b === (spor || sel), M.bad.some((q) => q[0] === a && q[1] === b)).replace(/^(.*)$/s, spor && a !== spor && b !== spor ? '<g class=\"svak\">$1</g>' : '$1'); }")
R("// Ukevisning for smale skjermer","""// Under musa: hvilken dag det er, og hva oppgaven henger sammen med
let spor = null, sporT = 0, rs = null;
const visSpor = (id) => { if (spor === id) return; spor = id; const med = new Set([id]); if (id) for (const [a, b] of M.deps) if (a === id || b === id) med.add(a).add(b); for (const k in els) els[k].classList.toggle('svak', !!id && !med.has(k)); place(); };
const maal = (id, x) => { const e = $('maal'), l = id && M.L[id], q = l && (to[id] || cur[id]); e.hidden = !l; if (!l) return; e.textContent = dg(M.T[id].days) + ', ' + fmt(M, l.s) + (l.e - l.s > 1 ? ' til ' + fmt(M, l.e - 1) : ''); const y = drag?.on && drag.id === id ? drag.y : q.y; e.style.top = Math.max(58, y - 32) + 'px'; const b = $('box'); e.style.left = Math.max(b.scrollLeft + 4, Math.min(b.scrollLeft + b.clientWidth - e.offsetWidth - 4, (x ?? q.x + q.w) - e.offsetWidth / 2)) + 'px'; };
$('cv').addEventListener('pointermove', (e) => { if (e.pointerType === 'touch' || fdag || !G.D) return; const x = e.clientX - $('cv').getBoundingClientRect().left, d = Math.floor((x - G.pad) / G.D), s = $('sikt'); s.hidden = d < 0 || x > parseFloat($('cv').style.width) - G.pad; s.style.left = G.pad + d * G.D + 'px'; s.style.width = G.D + 'px'; });
$('cv').addEventListener('pointerover', (e) => { if (e.pointerType === 'touch' || pil || rs || drag?.on) return; const b = e.target.closest('.bl,#prk'), id = !b ? null : b.id === 'prk' ? prk : Object.keys(els).find((k) => els[k] === b); clearTimeout(sporT); if (id && M.deps.some((q) => q.includes(id))) sporT = setTimeout(() => { if (!pil && !rs && !drag?.on) visSpor(id); }, spor ? 40 : 260); else sporT = setTimeout(() => visSpor(null), 80); });
$('cv').addEventListener('pointerleave', () => { $('sikt').hidden = true; clearTimeout(sporT); visSpor(null); });
// Dra i høyre kant for å endre varighet. Det som kommer etter, flytter seg med
const rsHor = (on) => { const f = on ? 'addEventListener' : 'removeEventListener'; window[f]('pointermove', rsM); window[f]('pointerup', rsU); window[f]('pointercancel', rsU); window[f]('keydown', rsK, true); };
const rsStart = (e, id) => { e.preventDefault(); clearTimeout(sporT); visSpor(null); rs = { id, pt: e.pointerId, x: e.clientX, sl: $('box').scrollLeft, t: task(id), n: task(id).days }; $('cv').classList.add('maaler'); rsHor(true); maal(id); };
const rsM = (e) => { const g = rs; if (!g || e.pointerId !== g.pt) return; const b = $('box'), r = b.getBoundingClientRect(); if (e.clientX > r.right - 30) b.scrollLeft += 12; const n = Math.max(1, Math.min(200, g.t.days + Math.round((e.clientX - g.x + b.scrollLeft - g.sl) / G.D))); if (n === g.n) return; g.n = n; D['tasks/' + g.id] = { ...g.t, days: n }; M = model(); drawTime(110); maal(g.id); };
const rsSlutt = () => { const g = rs; rsHor(false); rs = null; $('cv').classList.remove('maaler'); D['tasks/' + g.id] = g.t; maal(null); skip = true; setTimeout(() => { skip = false; }, 0); return g; };
const rsU = (e) => { if (!rs || e.pointerId !== rs.pt) return; const g = rsSlutt(); if (e.type === 'pointerup' && g.n !== g.t.days) { sel = g.id; commit([setTask(g.id, { days: g.n })]); } else { render(); if (stale) refresh(); } };
const rsK = (e) => { if (e.key === 'Escape') { e.stopPropagation(); rsSlutt(); render(); } };
// Endringer fra andre får en kort ramme
const blink = (ids) => { if (still.matches) return; for (const id of ids) for (const el of [els[id], ...document.querySelectorAll(`#uker [data-u="${CSS.escape(id)}"]`)]) el?.animate([{ boxShadow: '0 0 0 0 rgba(40,64,122,.9)' }, { boxShadow: '0 0 0 5px rgba(40,64,122,.75)', offset: 0.25 }, { boxShadow: '0 0 0 9px rgba(40,64,122,0)' }], { duration: 1100, iterations: 2, easing: 'ease-out' }); };
let fremF = null;

// Ukevisning for smale skjermer""")
R("|| udra?.on) { stale = true; return; }\n  D = {","|| udra?.on || rs) { stale = true; return; }\n  const gml = D.plan ? D : null; D = {")
R("live(j.channel); render();\n};","live(j.channel); render(); if (gml) blink(Object.keys(D).filter((k) => k.startsWith('tasks/') && JSON.stringify(gml[k]) !== JSON.stringify(D[k])).map((k) => k.slice(6)));\n};")
R("const down = (e, id, holdt) => { clearTimeout(arkT);","const down = (e, id, holdt) => { clearTimeout(arkT); if (!e.button && e.pointerType !== 'touch' && e.target?.classList.contains('kan')) { rsStart(e, id); return; }")
R("over = o; M = model(); drawTime(220); place();","over = o; M = model(); drawTime(220); place(); maal(g.id, g.x + cur[g.id].w / 2);")
R("if (!g || e.pointerId !== g.pt) return; listen(false); drag = null;","if (!g || e.pointerId !== g.pt) return; listen(false); drag = null; maal(null);")
R("if (!g.on) { g.on = true; sel = g.id; }","if (!g.on) { g.on = true; sel = g.id; clearTimeout(sporT); visSpor(null); }")
R("$('mo').hidden = fane !== 'mote';","{ const k = $('fane').querySelector('[aria-pressed=true]'); if (k) { $('fane').style.setProperty('--fx', k.offsetLeft - $('fane').offsetLeft + 'px'); $('fane').style.setProperty('--fw', k.offsetWidth + 'px'); } } $('mo').hidden = fane !== 'mote';")
R("  html('naa', `<div class=\"naa-k\"><button type=\"button\" class=\"naa-b k-","  { const v = Math.round(100 * gj / alt.length); if (fremF && fremF[0] === pid && fremF[1] !== v && !still.matches) { const f = fremF[1]; setTimeout(() => $('naa').querySelector('.frem i')?.animate([{ width: f + '%' }, { width: v + '%' }], { duration: 450, easing: 'ease-out' }), 0); } fremF = [pid, v]; }\n  html('naa', `<div class=\"naa-k\"><button type=\"button\" class=\"naa-b k-")
R("'På mobil: hold inne en blokk og dra.',","uk() ? 'Hold inne en blokk og dra for å flytte den.' : 'Dra i høyre kant på en av dine blokker for å endre varigheten.',")
R("max-width:none","max-width:none",s.count("max-width:none"))
R("right:0;top:-8px;border-top:1px solid var(--lin)}","right:0;top:-10px;border-top:1px solid var(--lin)}")
R("#sikt{position:absolute","#alt>.band:first-child{padding-top:6px}#sel h2+p{padding-right:52px}.b.p#qf{background:#fff;color:var(--acc)}.b.p#qf:hover{background:#eef1f8}#ar .innfridd{opacity:.28}#sikt{position:absolute")
R("""spor && a !== spor && b !== spor ? '<g class=\"svak\">$1</g>' : '$1')""","""spor && a !== spor && b !== spor ? '<g class=\"svak\">$1</g>' : M.T[a].done && ![a, b].includes(spor || sel) ? '<g class=\"innfridd\">$1</g>' : '$1')""")
R("i === m.end - 1 ? 'Frist' : mon ?","i === m.end - 1 ? 'Frist' : mon && (i !== m.end || g.D > 44) ?")
R("  const last = Math.min(400, Math.max(10, felles.now + 1,","  if (rader.length === 1 && rader[0].a.m.end) felles.end = rader[0].a.x1(rader[0].a.m.end);\n  const last = Math.min(400, Math.max(10, felles.now + 1,")
# pilene går utenom navnet på raden
R(".who{z-index:5;color",".who{z-index:3;color")
R("  for (const [a, b] of M.deps) { const A = pos(a)","  const navnB = [...$('rows').children].map((e) => e.firstElementChild.offsetWidth + 12);\n  for (const [a, b] of M.deps) { const A = pos(a)")
R("x2 = Math.min(B.x + B.w - 8, B.x + 14 + 14 * j), rad =","kl = G.pad + (navnB[M.L[b]?.k] || 0), rad =")
R("ned = !rad && B.y > A.y, y1","ned = !rad && B.y > A.y, x2 = Math.min(B.x + B.w - 12, Math.max(B.x + 14, ned && B.x + B.w - 12 > kl ? kl : 0) + 14 * j), y1")
R("(rad ? 15 + 4 * j : 20 + 5 * (j % 3))","(ned ? 39 - 5 * (j % 3) : 14 + 4 * (j % 3))")
