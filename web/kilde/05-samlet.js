// Samlet tidslinje: hvert prosjekt regnes ut for seg og legges på en felles datolinje
let rullet = false;
const alle = () => home.filter((x) => x.oppgaver && (x.done < x.tasks || !x.tasks)).map((x) => { const S = { plan: { title: x.title, helg: x.helg, start: x.start, end: x.end || '' } }; for (const k in x.personer) S['people/' + k] = x.personer[k]; for (const k in x.oppgaver) S['tasks/' + k] = x.oppgaver[k]; return { x, m: model(S) }; });
const drawAlt = () => {
  const A = alle(); $('alt').hidden = !A.length; if (!A.length) return ''; const mine = A.filter((a) => a.x.me && a.m.name[a.x.me]), uten = A.filter((a) => !mine.includes(a));
  const n = new Date(), td = new Date(n.getFullYear(), n.getMonth(), n.getDate()), f0 = A.reduce((s, a) => (a.m.start < s ? a.m.start : s), A[0].m.start), bak = new Date(td.getFullYear(), td.getMonth(), td.getDate() - 84);
  let s0 = f0 < bak ? bak : f0; s0 = new Date(s0.getFullYear(), s0.getMonth(), s0.getDate() - (s0.getDay() + 6) % 7 - (uk() ? 0 : 28)); const hg = A.some((a) => a.m.helg), nr = (d) => dagnr(s0, d, hg);
  const felles = { start: s0, helg: hg, now: nr(td), workday: hg || td.getDay() % 6 !== 0, end: null };
  for (const a of A) a.x1 = (e) => nr(date(a.m, e - 1)) + 1;
  const rader = mine.map((a) => ({ a, w: a.x.me, t: '', navn: `<button type="button" class="pn" data-pk="${esc(a.x.code)}">${esc(a.x.title)}</button>` }));
  if (rader.length === 1 && rader[0].a.m.end) felles.end = rader[0].a.x1(rader[0].a.m.end);
  const last = Math.min(400, Math.max((uk() ? 0 : hg ? 28 : 20) + 10, felles.now + 1, ...rader.flatMap((r) => [r.a.m.end ? r.a.x1(r.a.m.end) : 0, ...r.a.m.order[r.w].map((k) => r.a.x1(r.a.m.L[k].e))])) + 1), luft = uk() ? 0 : hg ? 28 : 20, b = $('alt-b'), g = mal(last - luft, b.clientWidth || innerWidth), slutt = last + luft, W = g.pad * 2 + slutt * g.D; for (const a of mine) a.mt = (a.x.moter || []).map((q) => ({ ...q, t: q.title + ' (' + a.x.title + ')', kode: a.x.code, i: nr(u.iso(q.at.slice(0, 10))) })).filter((q) => q.i >= 0).sort((p, q) => (p.at < q.at ? -1 : 1)); felles.mt = mine.flatMap((a) => a.mt); const ring = (a, st) => a.mt.filter((q, i, l) => q.i < slutt && l.findIndex((z) => z.i === q.i) === i).map((q) => mtKnapp({ mt: a.mt }, q, date(felles, q.i).getDate(), st(q))).join(''); altG = { g, rader, nr };
  let y = 56, s = ''; for (const r of rader) { const m = r.a.m, x1 = r.a.x1;
    s += radnavn(r.navn, ferdigInfo(m, r.w) + (m.end ? ', frist ' + fmt(m, m.end - 1) : '') + (r.a.x.nytt ? ', ' + r.a.x.nytt + (r.a.x.nytt === 1 ? ' ny endring' : ' nye endringer') : ''), y + 10, W, g.pad);
    if (m.end && x1(m.end) > 0) s += `<div class="end" style="left:${g.pad + (x1(m.end) - 1) * g.D - 1}px;top:${y + 8}px;height:${g.pitch - 8}px"></div>`;
    for (const k of m.order[r.w]) { const l = m.L[k], t = m.T[k], fra = Math.max(0, nr(date(m, l.s))), til = Math.min(last, x1(l.e)); if (til <= fra) continue; s += `<button type="button" class="bl k-${m.kind[k]}${m.feil.has(k) ? ' feil' : ''}${gjort(t)[1] ? ' dl' : ''}${hjP && pid === r.a.x.code && sel === k && ark === 'opp' ? ' on' : ''}" data-k="${esc(r.a.x.code)}" data-t="${esc(k)}" style="left:${g.pad + fra * g.D + 1}px;top:${y + g.top}px;width:${(til - fra) * g.D - 2}px;height:${g.H}px;--p:${gjort(t)[1] ? gjort(t)[0] / gjort(t)[1] : 0}" aria-label="${esc(t.title + ' ' + blinfo(t, m) + ', ' + r.a.x.title + ', ' + m.name[r.w] + ', ' + dg(t.days) + ', ' + tilst(m, k))}"><b>${esc(t.title)}</b> <small>${blinfo(t, m)}</small>${(til - fra) * g.D / gjort(t)[1] > 4 ? delt(gjort(t)[1]) : ''}</button>`; }
    s += ring(r.a, (q) => `left:${g.pad + (q.i + 1) * g.D - 17}px;top:${y + g.top + g.H - 8}px`); y += g.pitch; }
  y += 52; html('alt-c', rader.length ? s + `<div class="now" style="left:${g.pad + felles.now * g.D - 1}px;top:56px;height:${y - 56}px"></div><div class="days" style="top:0;width:${W}px">${dagrad(felles, slutt, g)}</div>` : ''); Object.assign($('alt-c').style, { width: W + 'px', height: (rader.length ? y : 0) + 'px' });
  $('alt-l').hidden = !rader.length; { const v = uk() && rader.length > 0; $('alt-u').hidden = !v; b.hidden = v; if (v) html('alt-u', ukeHTML('hjem', felles, rader.map((r) => ({ id: r.a.x.code, navn: r.navn, mt: r.a.mt, b: r.a.m.order[r.w].map((k) => { const m = r.a.m, t = m.T[k]; return { s: Math.max(0, nr(date(m, m.L[k].s))), e: r.a.x1(m.L[k].e), t: t.title, g: gjort(t), k: m.kind[k], feil: m.feil.has(k), at: `data-k="${esc(r.a.x.code)}" data-t="${esc(k)}"`, al: t.title + ', ' + r.a.x.title + ', ' + tilst(m, k) }; }).filter((x) => x.e > x.s) })))); }
  $('alt-t').textContent = ''; $('alt-t').parentElement.hidden = !$('alt-t').textContent;
  if (!rullet && b.clientWidth && b.scrollWidth > b.clientWidth) { rullet = true; b.scrollLeft = (last - luft) * g.D + 2 * g.pad <= b.clientWidth + 2 ? luft * g.D : g.pad + felles.now * g.D - b.clientWidth * 0.5; } altNaa = g.pad + felles.now * g.D;
  return '';
};
// Under musa på startsiden: det blokken venter på, også hos de andre, og det av ditt eget som venter på den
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
