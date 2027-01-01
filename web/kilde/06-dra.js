// Dra og slipp
let skip = false;
const listen = (on) => { const f = on ? 'addEventListener' : 'removeEventListener'; window[f]('pointermove', moved); window[f]('pointerup', up); window[f]('pointercancel', up); };
let holdT = null;
const slippHold = () => { if (holdT) { clearTimeout(holdT.t); holdT = null; } };
addEventListener('pointermove', (e) => { if (holdT && Math.hypot(e.clientX - holdT.x, e.clientY - holdT.y) > 9) slippHold(); }); for (const x of ['pointerup', 'pointercancel']) addEventListener(x, slippHold);
addEventListener('touchmove', (e) => { if (drag && drag.holdt) e.preventDefault(); }, { passive: false });
$('box').addEventListener('mousedown', (e) => { if (e.detail > 1) e.preventDefault(); }); $('box').addEventListener('dragstart', (e) => e.preventDefault());
$('box').addEventListener('contextmenu', (e) => { if (e.target.closest('.bl')) e.preventDefault(); });
// Forskyvning: en blokk kan starte senere eller tidligere så lenge dagene er ledige. Bare den ene blokken flytter seg.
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
const bytt = (m, id, x) => { const w = m.T[id].who, l = m.base[w].filter((k) => k !== id), mid = x + (m.L[id].e - m.L[id].s) / 2; let i = 0; l.forEach((k, n) => { if (n < ferdN(m, w) || (m.L[k].s + m.L[k].e) / 2 < mid) i = n + 1; }); l.splice(i, 0, id); return { o: l, i, ny: i !== m.base[w].indexOf(id) }; };
// Marker ledige dager ved å trykke eller dra, og skriv inn oppgaven rett i tidslinjen
let merk = null, mg = null, mSist = null, mT = 0, mR = 0, nyB = null;
const kanMerke = (w) => !!me && !lesL && !fdag && side === 'plan' && fane === 'opp' && (leder(M) || owner || w === me);
const celle = (x, y) => { if (uk()) { const l = document.elementFromPoint(x, y)?.closest('#uker .ul'); if (!l) return null; const r = l.getBoundingClientRect(); return { w: l.dataset.p, d: +l.dataset.a + Math.floor((x - r.left) / r.width * +l.dataset.n) }; } const r = $('cv').getBoundingClientRect(), w = M.people[Math.floor((y - r.top - G.bh) / G.pitch)]; return w ? { w: w.id, d: Math.floor((x - r.left - G.pad) / G.D) } : null; };
// Første og siste ledige dag rundt en dag, eller null når dagen er opptatt eller passert
const rom = (w, d) => { let a = Math.max(M.off[w] || 0, M.now, 0), b = 399; if (d < a || d > b) return null; for (const k of M.base[w] || []) { const l = M.L[k]; if (!l) continue; if (l.s <= d && l.e > d) return null; if (l.e <= d) a = Math.max(a, l.e); else b = Math.min(b, l.s - 1); } return [a, b]; };
const merkDager = (q) => { let n = 0; for (let i = q.a; i <= q.b; i++) if (!M.borte[q.w]?.has(i)) n++; return n; };
const setMerk = (q) => { merk = q && merkDager(q) ? q : null; visMerk(); };
const visMerk = () => {
  if (merk && (!kanMerke(merk.w) || !M.L || !rom(merk.w, merk.a))) merk = null;
  const e = $('merk'), k = merk ? M.people.findIndex((w) => w.id === merk.w) : -1, t = merk && merk.b > merk.a ? dg(merkDager(merk)) : ''; e.hidden = k < 0 || uk();
  if (!e.hidden) { Object.assign(e.style, { left: G.pad + merk.a * G.D + 1 + 'px', top: k * G.pitch + G.top + 'px', width: (merk.b - merk.a + 1) * G.D - 2 + 'px', height: G.H + 'px' }); e.textContent = t; }
  for (const x of document.querySelectorAll('#uker .merk')) x.remove();
  if (merk && uk()) for (const l of document.querySelectorAll('#uker .ul')) { const a0 = +l.dataset.a, n = +l.dataset.n, a = Math.max(merk.a, a0), b = Math.min(merk.b, a0 + n - 1); if (l.dataset.p !== merk.w || b < a) continue; const x = document.createElement('div'); x.className = 'merk'; x.style.left = `calc(${(a - a0) * 100 / n}% + 1px)`; x.style.width = `calc(${(b - a + 1) * 100 / n}% - 2px)`; x.textContent = a === merk.a ? t : ''; l.append(x); }
  if (nyB) plassNy();
};
const merkEl = () => (uk() ? document.querySelector('#uker .merk') : $('merk'));
const plassNy = () => { const r = merkEl()?.getBoundingClientRect(), f = $('nyb'), b = uk() ? null : $('box').getBoundingClientRect(); if (!r) { lukkNy(false); return; } const w = Math.max(r.width, 190), v = b ? Math.max(b.left, Math.min(r.left, b.right - w)) : Math.min(r.left, innerWidth - w - 6); Object.assign(f.style, { left: v + scrollX + 'px', top: r.top + scrollY + 'px', width: w + 'px', height: r.height + 'px' }); };
const aapneNy = () => { if (!merk || nyB) return; clearTimeout(mR); nyB = { ...merk }; $('nyb').hidden = false; $('nyb-t').value = ''; plassNy(); $('nyb-t').focus({ preventScroll: true }); };
const lukkNy = (lag) => { if (!nyB) return; const q = nyB, t = $('nyb-t').value.trim(); nyB = null; $('nyb').hidden = true; if (document.activeElement === $('nyb-t')) $('nyb-t').blur(); setMerk(null); if (lag && t) nyVed(q, t); };
// Lager oppgaven i det merkede området. De andre blokkene i raden blir stående der de er
const nyVed = (q, title) => {
  const m = M, l = m.base[q.w] || [], id = 't' + rid(), i = l.filter((k) => m.L[k] && m.L[k].s < q.a).length, o = [...l.slice(0, i), id, ...l.slice(i)], for_ = i ? m.L[l[i - 1]].e : m.off[q.w] || 0, n = merkDager(q);
  const ops = [[TC() + '/' + id, { title, days: n, who: q.w, home: q.w, av: me, pos: between(o, i), done: false, desc: '', due: '', deps: [], sjekk: [], fra: q.a === for_ ? '' : datoS(m, q.a) }]], neste = l[i];
  if (neste && !m.T[neste].done && model({ ...D, ...Object.fromEntries(ops) }).L[neste].s !== m.L[neste].s) ops.push(setTask(neste, { fra: datoS(m, m.L[neste].s) }));
  sel = id; commit(ops);
};
const mHor = (on) => { const f = on ? 'addEventListener' : 'removeEventListener'; window[f]('pointermove', mFlytt); window[f]('pointerup', mOpp); window[f]('pointercancel', mOpp); };
const mNed = (e) => {
  mSist = null; if (e.button || skip || pil || drag || nyB || e.target.closest('button,#prk,.ud,.uh')) return; const c = celle(e.clientX, e.clientY); if (!c || !kanMerke(c.w)) { setMerk(null); return; }
  const R0 = rom(c.w, c.d), inni = !!merk && merk.w === c.w && c.d >= merk.a && c.d <= merk.b, touch = e.pointerType === 'touch'; if (!R0) { setMerk(null); return; }
  mg = { ...c, R: R0, inni, x: e.clientX, y: e.clientY, pt: e.pointerId, touch, on: false }; mHor(true); if (!touch && !inni) setMerk({ w: c.w, a: c.d, b: c.d });
  if (touch) mg.t = setTimeout(() => { if (!mg) return; mg.on = true; setMerk({ w: c.w, a: c.d, b: c.d }); navigator.vibrate?.(12); }, 280);
};
const mFlytt = (e) => { const g = mg; if (!g || e.pointerId !== g.pt) return; if (!g.on) { if (Math.hypot(e.clientX - g.x, e.clientY - g.y) < 5) return; if (g.touch) { clearTimeout(g.t); mg = null; mHor(false); return; } g.on = true; }
  if (!uk()) { const b = $('box'), r = b.getBoundingClientRect(); if (e.clientX > r.right - 24) b.scrollLeft += 12; else if (e.clientX < r.left + 24) b.scrollLeft -= 12; }
  const c = uk() ? celle(e.clientX, e.clientY) : { w: g.w, d: Math.floor((e.clientX - $('cv').getBoundingClientRect().left - G.pad) / G.D) }; if (!c || c.w !== g.w) return; const d = Math.max(g.R[0], Math.min(g.R[1], c.d)); setMerk({ w: g.w, a: Math.min(g.d, d), b: Math.max(g.d, d) }); };
const mOpp = (e) => { const g = mg; if (!g || e.pointerId !== g.pt) return; clearTimeout(g.t); mg = null; mHor(false); if (e.type !== 'pointercancel') mSist = g; };
addEventListener('touchmove', (e) => { if (mg?.on && mg.touch) e.preventDefault(); }, { passive: false });
const mTrykk = (e) => {
  if (lesL === 'gj') { const c = !e.target.closest('button,#prk') && side === 'plan' && celle(e.clientX, e.clientY); if (c && c.w) velgRad(c.w); return; }
  const g = mSist; mSist = null; if (!g || g.on) { mT = 0; return; } const n = performance.now(); clearTimeout(mR);
  if (g.inni && n - mT < 450) { mT = 0; aapneNy(); return; } mT = n; if (!g.inni) setMerk({ w: g.w, a: g.d, b: g.d }); else if (merk && merk.b > merk.a) mR = setTimeout(() => { if (merk && !nyB) setMerk({ w: g.w, a: g.d, b: g.d }); }, 470);
};
for (const i of ['cv', 'uker']) { $(i).addEventListener('pointerdown', mNed); $(i).addEventListener('click', mTrykk); }
addEventListener('pointerdown', (e) => { if (merk && !nyB && (e.target.closest('.bl,.ub,#ark') || !e.target.closest('#cv,#uker,#ny-k,#nyb'))) setMerk(null); }, true);
$('nyb').onsubmit = (e) => { e.preventDefault(); lukkNy(true); }; $('nyb-t').onblur = () => setTimeout(() => { if (nyB && document.activeElement !== $('nyb-t')) lukkNy(true); }, 0); $('nyb-t').onkeydown = (e) => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); lukkNy(false); } };
$('box').addEventListener('scroll', () => { if (nyB) plassNy(); }, { passive: true }); addEventListener('resize', () => { if (nyB) plassNy(); });
// Når noe er merket, går det an å begynne å skrive med en gang
addEventListener('keydown', (e) => { if (!merk || nyB || e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return; if (e.key === 'Escape') { e.stopImmediatePropagation(); setMerk(null); } else if (e.key === 'Enter' && e.target.tagName !== 'BUTTON') { e.preventDefault(); aapneNy(); } else if (e.key.length === 1 && e.key !== ' ' && e.key !== '/') { e.stopImmediatePropagation(); aapneNy(); } }, true);
const down = (e, id, holdt) => { clearTimeout(arkT); if (!e.button && e.pointerType !== 'touch' && e.target?.classList.contains('kan')) { rsStart(e, id); return; } if (e.button || !movable(M, id)) return; if (e.pointerType === 'touch' && sel !== id && !holdt) { slippHold(); const k = { button: 0, pointerType: 'touch', pointerId: e.pointerId, clientX: e.clientX, clientY: e.clientY }; holdT = { x: e.clientX, y: e.clientY, t: setTimeout(() => { holdT = null; down(k, id, true); els[id]?.classList.add('fly'); navigator.vibrate?.(12); }, 280) }; return; } listen(false); drag = { id, pt: e.pointerId, sx: e.clientX, sy: e.clientY, sl: $('box').scrollLeft, ox: cur[id].x, oy: cur[id].y, on: false, holdt: !!holdt, base: M.base, m0: M }; listen(true); };
const moved = (e) => {
  const g = drag; if (!g || e.pointerId !== g.pt) return; const b = $('box'), r = b.getBoundingClientRect();
  if (!g.on && Math.hypot(e.clientX - g.sx, e.clientY - g.sy) < 6) return;
  if (!g.on) { g.on = true; sel = g.id; clearTimeout(sporT); visSpor(null); }
  if (e.clientX > r.right - 36) b.scrollLeft += 14; else if (e.clientX < r.left + 36) b.scrollLeft -= 14;
  g.x = g.ox + e.clientX - g.sx + b.scrollLeft - g.sl; g.y = g.oy + e.clientY - g.sy;
  const L0 = leder(M), til = g.til = L0 ? M.people[Math.max(0, Math.min(M.people.length - 1, Math.round((g.y - G.top) / G.pitch)))].id : me, k = M.people.findIndex((w) => w.id === til), egen = til === g.m0.T[g.id].who, x0 = Math.round((g.x - G.pad) / G.D); let o = g.base; g.ops = null; utenFra = null;
  if (egen) { if (x0 !== g.x0) { g.x0 = x0; g.sk = skyv(g.m0, g.id, x0); } g.ops = g.sk; if (!g.ops) { const q = bytt(g.m0, g.id, (g.x - G.pad) / G.D); if (q.ny) { o = { ...g.base, [til]: q.o }; utenFra = g.id; } } }
  else if (L0 || M.T[g.id].who === me || Math.abs(g.y - (k * G.pitch + G.top)) < G.pitch / 2) {
    o = {}; for (const w in g.base) o[w] = g.base[w].filter((x) => x !== g.id);
    const l = o[til], mid = g.x + Math.min(cur[g.id].w, M.T[g.id].days * G.D) / 2, Q = M.legg(til, l); let i = 0;
    l.forEach((id, n) => { if (n < ferdN(M, til) || G.pad + (Q[id].s + Q[id].e) / 2 * G.D < mid) i = n + 1; });
    o[til] = l.slice(0, i).concat(g.id, l.slice(i));
  }
  over = o; M = model(); drawTime(220); place(); const pl = g.ops && M.plass(til, Math.max(x0, M.off[til] || 0, 0), M.T[g.id].days); maal(g.id, g.x + cur[g.id].w / 2, pl);
};
const up = (e) => {
  const g = drag; if (!g || e.pointerId !== g.pt) return; listen(false); drag = null; maal(null); if (!g.on) { if (g.holdt) place(); return; }
  skip = true; setTimeout(() => { skip = false; }, 0);
  const o = over || g.base; over = null; utenFra = null; if (cur[g.id]) cur[g.id] = { ...cur[g.id], x: g.x, y: g.y };
  to = {};
  const til = g.til || me, l = o[til] || [], i = l.indexOf(g.id);
  if (e.type !== 'pointercancel' && g.ops) { M = g.m0; commit(g.ops); } else if (e.type !== 'pointercancel' && i >= 0 && JSON.stringify(o) !== JSON.stringify(g.base)) commit([setTask(g.id, { who: til, pos: between(l, i), ...(til === g.m0.T[g.id].who ? { fra: '' } : {}) })]); else { render(); if (stale) refresh(); }
};
const between = (l, i) => { const p = (k) => D['tasks/' + l[k]]?.pos, a = i > 0 ? p(i - 1) : null, b = i < l.length - 1 ? p(i + 1) : null; return a == null && b == null ? 1 : a == null ? b - 1 : b == null || b <= a ? a + 1 : (a + b) / 2; };

// Dra fra prikken til oppgaven som må være ferdig først
const musa = matchMedia('(hover: hover)');
$('cv').addEventListener('pointerover', (e) => { if (pil || e.pointerType === 'touch') return; const b = e.target.closest('.bl,#prk'), id = !b ? null : b.id === 'prk' ? prk : Object.keys(els).find((k) => els[k] === b); if (id !== prk) { prk = id || null; place(); } });
$('cv').addEventListener('pointerleave', (e) => { if (!pil && e.pointerType !== 'touch') { prk = null; place(); } });
const pilHor = (on) => { const f = on ? 'addEventListener' : 'removeEventListener'; window[f]('pointermove', pilM); window[f]('pointerup', pilU); window[f]('pointercancel', pilU); window[f]('keydown', pilK, true); };
const pilVis = () => { $('cv').classList.toggle('kobler', !!pil); for (const id in els) { els[id].classList.toggle('mal', !!pil && pil.til === id); els[id].classList.toggle('nei', !!pil && pil.nei.has(id) && pil.id !== id); } place(); };
$('prk').onpointerdown = (e) => { clearTimeout(arkT); if (e.button || pil || !kobles(prk)) return; e.preventDefault(); e.stopPropagation(); if (e.target.hasPointerCapture?.(e.pointerId)) e.target.releasePointerCapture(e.pointerId); pil = { id: prk, pt: e.pointerId, nei: after(prk, M), til: null }; pilHor(true); pilM(e); };
const pilM = (e) => { if (!pil || e.pointerId !== pil.pt) return; const b = $('box'), r = b.getBoundingClientRect();
  if (e.clientX > r.right - 30) b.scrollLeft += 14; else if (e.clientX < r.left + 30) b.scrollLeft -= 14; if (e.clientY > innerHeight - 40) scrollBy(0, 12); else if (e.clientY < 40) scrollBy(0, -12);
  const c = $('cv').getBoundingClientRect(); pil.x = e.clientX - c.left; pil.y = e.clientY - c.top;
  const h = Object.keys(cur).find((k) => { const q = cur[k]; return k !== pil.id && pil.x >= q.x && pil.x <= q.x + q.w && pil.y >= q.y - 6 && pil.y <= q.y + G.H + 6; }); pil.til = h && !pil.nei.has(h) ? h : null; pil.feil = h && !pil.til ? h : null; pilVis(); };
const pilSlutt = () => { pilHor(false); pil = null; prk = null; pilVis(); };
const pilK = (e) => { if (e.key === 'Escape') { e.stopPropagation(); pilSlutt(); if (stale) refresh(); } };
const pilU = (e) => { if (!pil || e.pointerId !== pil.pt) return; const { id, til, feil } = pil; pilSlutt(); const t = M.T[id];
  if (e.type === 'pointerup' && feil) note(`«${M.T[feil].title}» venter allerede på «${t.title}», så det ville gått i ring.`);
  if (e.type !== 'pointerup' || !til) { if (stale) refresh(); return; }
  sel = id; note(''); const har = (t.deps || []).filter((k) => M.T[k]); commit([setTask(id, { deps: har.includes(til) ? har.filter((k) => k !== til) : [...har, til] })]); };

