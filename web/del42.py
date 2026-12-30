# --- v17: startsiden. Sidepanel uten å gå inn i prosjektet, avhengigheter under musa, møteringer og datolinje man kan dra
# 1. panelet: prosjektet lastes i bakgrunnen mens startsiden blir stående
R("if (pid !== id || side !== 'plan') return;","if (pid !== id || (side !== 'plan' && !hjP)) return;")
R("const clear = () => { lesL = null;","const clear = () => { hjP = false; $('sel').after($('sj')); lesL = null;")
R("const render = () => {\n","""// Prosjektet som er åpnet i sidepanelet på startsiden. Endringer der skal synes i tidslinjen med en gang
let hjP = false; const pan = () => side === 'hjem' && !under && hjP && !!D.plan;
const synkHjem = () => { const x = home.find((q) => q.code === pid); if (!x) return; const T = {}; for (const k in D) if (k.startsWith('tasks/')) T[k.slice(6)] = D[k]; const l = Object.values(T); x.oppgaver = T; x.tasks = l.length; x.done = l.filter((t) => t.done).length; x.moter = col('meetings'); };
const tegnPan = () => { M = model(); if (me && !M.name[me]) me = null; const a = ark; $('sel').hidden = a !== 'opp'; $('ny').hidden = $('sok').hidden = true; $('mo').hidden = a !== 'mote'; $('ark').setAttribute('aria-label', a === 'mote' ? 'Møter' : 'Oppgave'); $('ark').hidden = false; drawSel(); drawSj(); drawFil(); drawKomm(); if (a === 'mote') drawMeet(); };
const lukkPan = () => { nlagre(); unlive(); hjP = false; pid = null; D = {}; sel = null; ark = null; hist = []; $('sel').after($('sj')); };
const hjApne = async (kode, oppg, mote) => {
  if (hjP && pid === kode && D.plan) { if (oppg) { sel = oppg; visArk('opp'); } else visMote(mote); return; }
  clear(); hjP = true; pid = kode; D = {}; sel = oppg; ark = oppg ? 'opp' : null; note(''); await chain; if (!hjP || pid !== kode) return;
  try { await load(); if (mote && pid === kode) visMote(mote); } catch (e) { if (pid === kode && hjP) { lukkPan(); render(); note(msg(e)); } }
};
const render = () => {
  if (hjP && D.plan && ((ark === 'opp' && !D['tasks/' + sel]) || (ark === 'mote' && !D['meetings/' + msel]) || !ark)) { if (ark || !venterMote) lukkPan(); }
  const paa = pan() && !!ark; if (pan()) synkHjem(); if (side === 'hjem') document.body.classList.toggle('ark', paa);
""")
R("let hjP = false; const pan","let hjP = false, venterMote = false; const pan")
R("try { await load(); if (mote && pid === kode) visMote(mote); }","venterMote = !!mote; try { await load(); venterMote = false; if (mote && pid === kode) visMote(mote); else if (!uk()) $('alt-c').querySelector('.bl.on')?.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }")
R("$('hj-b').hidden = $('hjelp').hidden = true; document.body.classList.remove('ark'); $('ark').hidden = true;","$('hj-b').hidden = $('hjelp').hidden = true; if (!paa) { document.body.classList.remove('ark'); $('ark').hidden = true; }")
R("if (side === 'avt') drawAvt(); return; }","if (paa) tegnPan(); if (side === 'avt') drawAvt(); return; }")
R(".then((j) => { rev = j.rev; note(''); flett(j.flettet || {}); return true; }",".then((j) => { if (pid === id) { rev = j.rev; flett(j.flettet || {}); } note(''); return true; }")
R("if (!t || !D['meetings/' + t.dataset.mid] || side !== 'plan') return;","if (!t || !D['meetings/' + t.dataset.mid] || (side !== 'plan' && !hjP)) return;")
R("if (k && side === 'plan') visMote(k); });","if (k && (side === 'plan' || pan())) visMote(k); });")
R("const P = () => (side === 'plan' ? D.plan : null)","const P = () => (side === 'plan' || hjP ? D.plan : null)")
R("$('alt-c').onclick = $('alt-u').onclick = (e) => { const b = e.target.closest('[data-t]'); if (!b) return; open(b.dataset.k); sel = b.dataset.t; };","""$('alt-c').onclick = $('alt-u').onclick = (e) => { if (altDrog) return; const q = e.target.closest('[data-hm]'); if (q) { e.stopPropagation(); hjApne(q.dataset.hk, null, q.dataset.hm); return; } const b = e.target.closest('[data-t]'); if (b) hjApne(b.dataset.k, b.dataset.t); };
addEventListener('keydown', (e) => { if (!pan() || e.defaultPrevented) return; const felt = /INPUT|TEXTAREA|SELECT/.test(e.target.tagName); if (e.key === 'Escape' && $('meny').hidden) { document.activeElement?.blur(); visArk(null); } else if (!felt && (e.ctrlKey || e.metaKey) && !e.shiftKey && e.key.toLowerCase() === 'z' && hist.length) { e.preventDefault(); undo(); } });""")
R("setInterval(() => { if (side === 'plan' &&","setInterval(() => { if ((side === 'plan' || pan()) &&")
# 2. startsidens tidslinje: valgt blokk, luft på hver side av planen, og møter
R("${gjort(t)[1] ? ' dl' : ''}\" data-k","${gjort(t)[1] ? ' dl' : ''}${hjP && pid === r.a.x.code && sel === k && ark === 'opp' ? ' on' : ''}\" data-k")
R("s0 = new Date(s0.getFullYear(), s0.getMonth(), s0.getDate() - (s0.getDay() + 6) % 7);","s0 = new Date(s0.getFullYear(), s0.getMonth(), s0.getDate() - (s0.getDay() + 6) % 7 - (uk() ? 0 : 28));")
R("+ 1), b = $('alt-b'), g = mal(last, b.clientWidth || innerWidth), W = g.pad * 2 + last * g.D;","+ 1), luft = uk() ? 0 : hg ? 28 : 20, b = $('alt-b'), g = mal(last - luft, b.clientWidth || innerWidth), slutt = last + luft, W = g.pad * 2 + slutt * g.D; felles.mt = mine.flatMap((a) => (a.x.moter || []).map((q) => ({ ...q, t: q.title + ' (' + a.x.title + ')', kode: a.x.code, i: nr(u.iso(q.at.slice(0, 10))) }))).filter((q) => q.i >= 0).sort((p, q) => (p.at < q.at ? -1 : 1)); altG = { g, rader, nr };")
R("Math.max(10, felles.now + 1, ...rader","Math.max((uk() ? 0 : hg ? 28 : 20) + 10, felles.now + 1, ...rader")
R("""<div class="days" style="top:0;width:${W}px">${dagrad(felles, last, g)}</div>`""","""<div id="alt-m">${felles.mt.filter((q, i, l) => q.i < slutt && l.findIndex((z) => z.i === q.i) === i).map((q) => mtKnapp(felles, q, date(felles, q.i).getDate(), `left:${g.pad + q.i * g.D + 2}px`)).join('')}</div><div class="days" style="top:0;width:${W}px">${dagrad(felles, slutt, g)}</div>`""")
R("""class="dm" data-mt="${esc(x.id)}" aria""","""class="dm" ${x.kode ? `data-hk="${esc(x.kode)}" data-hm` : 'data-mt'}="${esc(x.id)}" aria""")
R("(solo ? [] : m.mt || []).map((x) => Math.min(x.i, 400))","(solo && nk !== 'hjem' ? [] : m.mt || []).map((x) => Math.min(x.i, 400))"); R("const y = solo ? null : (m.mt || []).find((q) => q.i === k)","const y = solo && nk !== 'hjem' ? null : (m.mt || []).find((q) => q.i === k)")
R("${y ? ` data-mt=\"${esc(y.id)}\"` : ''}>${t ? 'I dag'","${y ? (y.kode ? ` data-hk=\"${esc(y.kode)}\" data-hm=\"${esc(y.id)}\"` : ` data-mt=\"${esc(y.id)}\"`) : ''}>${t ? 'I dag'")
R("if (!rullet && b.scrollWidth > b.clientWidth) { rullet = true; b.scrollLeft = g.pad + felles.now * g.D - b.clientWidth * 0.5; }","if (!rullet && b.clientWidth && b.scrollWidth > b.clientWidth) { rullet = true; b.scrollLeft = (last - luft) * g.D + 2 * g.pad <= b.clientWidth + 2 ? luft * g.D : g.pad + felles.now * g.D - b.clientWidth * 0.5; } altNaa = g.pad + felles.now * g.D;")
R("  y += 22; html('alt-c',","  y += 52; html('alt-c',")
# 3. mindre tekst
R("|| 'Trykk på en blokk for å åpne den i prosjektet.';","; $('alt-t').parentElement.hidden = !$('alt-t').textContent;")
R("if (hj && !under) { $('sum').textContent = drawAlt() || $('sum').textContent;","if (hj && !under) { const harT = home.length; drawAlt(); if (harT) $('sum').textContent = '';")
R("m.now < 0 ? 'Starter ' + fmt(m, 0) : status(r, y, m.forbi.size);","m.now < 0 ? 'Starter ' + fmt(m, 0) : '';")
R("if (q) $('sum').innerHTML = esc($('sum').textContent) + ' ' +","if (q) $('sum').innerHTML = esc($('sum').textContent) + ($('sum').textContent ? ' ' : '') +")
a=s.index("const status = (r, y, f) =>"); b=s.index('\n',a); s=s[:a]+s[b+1:]
a=s.index("  if (!mine.length) return ''; const ant ="); b=s.index('\n',a); s=s[:a]+"  return '';"+s[b:]
R("  const n = (k) => Object.values(m.kind).filter((x) => x === k).length, r = n('red'), y = n('yellow');\n","")
# 4. avhengigheter under musa, og datolinje man kan dra
R("// Dra og slipp\n","""// Under musa på startsiden: det blokken venter på, også hos de andre, og det av ditt eget som venter på den
let altG = null, altT = 0, altV = null, altNaa = 0, altDrog = false;
const altSpor = (el) => {
  const c = $('alt-c'); if (altV === el && (!el || c.querySelector('#alt-h'))) return; altV = el; c.querySelector('#alt-h')?.remove(); for (const x of c.querySelectorAll('.svak')) x.classList.remove('svak'); if (c.dataset.h) { c.style.height = c.dataset.h; delete c.dataset.h; } if (!el || !altG) return;
  const { g, rader, nr } = altG, r = rader.find((q) => q.a.x.code === el.dataset.k), k = el.dataset.t; if (!r) return; const m = r.a.m, opp_ = m.deps.filter((q) => q[1] === k).map((q) => q[0]), ned = m.deps.filter((q) => q[0] === k && m.T[q[1]].who === r.w).map((q) => q[1]); if (!opp_.length && !ned.length) return;
  const X = (i) => { const l = m.L[i], a = g.pad + nr(date(m, l.s)) * g.D + 1; return { x: a, r: Math.max(a + 20, g.pad + r.a.x1(l.e) * g.D - 1) }; }, egne = {}; for (const b of c.querySelectorAll('.bl[data-t]')) { if (b.dataset.k === el.dataset.k) egne[b.dataset.t] = b; }
  const bunn = el.offsetTop + g.H, B = X(k), skygge = opp_.filter((i) => !egne[i]).map((i) => ({ i, ...X(i) })).sort((p, q) => p.x - q.x), rad = []; let s = '', p = '', n = 0;
  for (const q of skygge) { q.w = Math.max(q.r - q.x, 132); q.v = Math.max(g.pad, q.x); let i = rad.findIndex((e) => e + 6 <= q.v); if (i < 0) i = rad.length; rad[i] = q.v + q.w; q.y = bunn + 30 + i * 36; s += `<div class="spk k-${m.kind[q.i]}" style="left:${q.v}px;top:${q.y}px;width:${q.w}px">${esc(m.T[q.i].title)}, ${esc(m.name[m.T[q.i].who])}</div>`; }
  const strek = (x1, y1, x2, bad, ferdig) => { const my = bunn + 12 + 4 * (n % 3), f = bad ? 'red' : 'ink', d = `M${x1} ${y1}V${my}H${x2}V${bunn + 8}`; n++; p += `<g${ferdig ? ' class="innfridd"' : ''}><path d="${d}" stroke="var(--bg)" stroke-width="6"/><path d="${d}" stroke="var(--${f})" stroke-width="2.4"${bad ? ' stroke-dasharray="6 5"' : ''}/><path d="M0 0L-6 10L6 10Z" transform="translate(${x2} ${bunn})" fill="var(--${f})"/></g>`; };
  const galt = (a, b) => m.bad.some((q) => q[0] === a && q[1] === b); let inn = 0;
  for (const i of opp_) { const q = skygge.find((z) => z.i === i), x2 = Math.min(B.r - 10, B.x + 14 + 14 * inn++); if (q) strek(q.v + Math.min(q.w - 14, Math.max(14, q.r - q.v - 14)), q.y, x2, galt(i, k)); else { const A = X(i); strek(Math.max(A.x + 6, A.r - 14), bunn, x2, galt(i, k)); } }
  ned.forEach((i, j) => { if (!egne[i]) return; const A = X(i); strek(Math.max(B.x + 6, B.r - 14 - 12 * j), bunn, Math.min(A.r - 10, A.x + 14), galt(k, i)); });
  for (const b of c.querySelectorAll('.bl[data-t]')) if (b !== el && !(b.dataset.k === el.dataset.k && (opp_.includes(b.dataset.t) || ned.includes(b.dataset.t)))) b.classList.add('svak');
  const h = parseFloat(c.style.height), maa = Math.max(bunn + 30, ...skygge.map((q) => q.y + 34)); if (maa > h) { c.dataset.h = c.style.height; c.style.height = maa + 'px'; }
  const e = document.createElement('div'); e.id = 'alt-h'; e.innerHTML = `<svg width="${c.offsetWidth}" height="${Math.max(h, maa)}" fill="none" aria-hidden="true">${p}</svg>${s}`; c.append(e);
};
$('alt-c').addEventListener('pointerover', (e) => { if (e.pointerType === 'touch' || altDra) return; const b = e.target.closest('.bl[data-t]'); clearTimeout(altT); altT = setTimeout(() => altSpor(b), b ? (altV ? 40 : 140) : 90); });
$('alt-c').addEventListener('pointerleave', () => { clearTimeout(altT); altT = setTimeout(() => altSpor(null), 90); });
$('alt-c').addEventListener('focusin', (e) => { if (e.target.matches('.bl[data-t]:focus-visible')) altSpor(e.target); }); $('alt-c').addEventListener('focusout', () => altSpor(null));
// Datolinjen: dra for å bla, dobbelttrykk for å komme tilbake til i dag
let altDra = null;
const idagX = () => (side === 'plan' ? G.pad + M.now * G.D : altNaa);
for (const id of ['box', 'alt-b']) { const b = $(id), paaD = (e) => !fdag && !e.target.closest('button,#prk') && e.clientY - b.getBoundingClientRect().top < 56; let forrige = 0;
  b.addEventListener('pointerdown', (e) => { if (e.button || e.pointerType === 'touch' || !paaD(e)) return; altDra = { b, x: e.clientX, sl: b.scrollLeft, pt: e.pointerId, on: false }; });
  b.addEventListener('click', (e) => { if (altDrog || !paaD(e)) return; const n = performance.now(); if (n - forrige < 450) { forrige = 0; b.scrollTo({ left: Math.max(0, idagX() - b.clientWidth * 0.4), behavior: still.matches ? 'auto' : 'smooth' }); } else forrige = n; });
}
addEventListener('pointermove', (e) => { const g = altDra; if (!g || e.pointerId !== g.pt) return; if (!g.on && Math.abs(e.clientX - g.x) < 4) return; g.on = true; document.body.classList.add('blar'); g.b.scrollLeft = g.sl - (e.clientX - g.x); });
for (const t of ['pointerup', 'pointercancel']) addEventListener(t, (e) => { const g = altDra; if (!g || e.pointerId !== g.pt) return; altDra = null; document.body.classList.remove('blar'); if (g.on) { altDrog = true; setTimeout(() => { altDrog = false; }, 0); } });
// Dra og slipp
""")
R("...(m.helg ? [] : ['Helger er utelatt.'])","...(uk() ? [] : ['Dra i datolinjen for å bla. Dobbelttrykk på den for å komme tilbake til i dag.']), ...(m.helg ? [] : ['Helger er utelatt.'])")
CSS='''
#alt-h{position:absolute;inset:0;z-index:3;pointer-events:none}#alt-h svg{position:absolute;left:0;top:0}.spk{position:absolute;height:28px;padding:0 9px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:14px;font-weight:600;line-height:28px;box-shadow:0 0 0 2px var(--bg)}#alt-h .innfridd{opacity:.4}
#alt-m{position:relative;z-index:4}.days{cursor:grab}.cv.bare .days{cursor:pointer}.blar,.blar *{cursor:grabbing!important;user-select:none!important}#sum:empty{display:none}
#cv>.days,#alt-c>.days{pointer-events:auto}
'''
i=s.rindex('</style>'); s=s[:i]+CSS+s[i:]
