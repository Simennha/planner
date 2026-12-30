# --- dra en pil fra egen blokk til det den er avhengig av. Alle piler peker mot forutsetningen
R("let over = null, drag = null;","let over = null, drag = null, pil = null, prk = null;")
R("if (pending || (drag && drag.on)) {","if (pending || pil || (drag && drag.on)) {")
i0=s.index("  for (const [a, b] of M.deps) { const A = pos(a)"); i1=s.index("  $('ar').innerHTML = s;\n",i0)
s=s[:i0]+"""  const strek = (d, x, y, v, hot, bad) => `<path d="${d}" stroke="var(--bg)" stroke-width="${hot ? 8 : 5.5}"/><path d="${d}" stroke="var(--ink)" stroke-width="${hot ? 4 : 2.2}"${bad ? ' stroke-dasharray="6 5"' : ''}/><path d="M0 1L-7 12L7 12Z" transform="translate(${x} ${y}) rotate(${v})" fill="var(--ink)" stroke="var(--bg)" stroke-width="1.5"/>`;
  for (const [a, b] of M.deps) { const A = pos(a), B = pos(b); if (!A || !B) continue;
    const i = nOut[a] = (nOut[a] ?? -1) + 1, j = nIn[b] = (nIn[b] ?? -1) + 1, x1 = Math.max(A.x + 6, A.x + A.w - 14 - 14 * i), x2 = Math.min(B.x + B.w - 8, B.x + 14 + 14 * j), rad = Math.abs(A.y - B.y) < 6, dn = rad || B.y > A.y, y1 = dn ? A.y + H : A.y, y2 = rad || !dn ? B.y + H : B.y, v = dn ? 1 : -1, k = rad ? 24 : Math.max(20, Math.abs(y2 - y1) * 0.5);
    s += strek(`M${x2} ${y2}C${x2} ${y2 + (rad ? k : -k * v)} ${x1} ${y1 + k * v} ${x1} ${y1 + 9 * v}`, x1, y1, dn ? 0 : 180, a === sel || b === sel, M.bad.some((q) => q[0] === a && q[1] === b)); }
  if (pil && cur[pil.id]) { const A = cur[pil.id], x = A.x + A.w / 2, y = A.y, m = pil.til && cur[pil.til], ex = m ? Math.max(m.x + 8, Math.min(m.x + m.w - 8, pil.x)) : pil.x, opp = m && m.y < A.y - 6, ey = m ? (opp ? m.y + H : m.y) : pil.y;
    const kx = ex, ky = m ? ey + (opp ? 1 : -1) * Math.max(26, Math.abs(ey - y) * 0.4) : ey + Math.max(-40, Math.min(40, (y - ey) * 0.5)), cy = y - Math.max(26, Math.min(70, Math.abs(ey - y) * 0.5)), vx = kx - ex || (x - ex) * 0.2, vy = ky - ey || 1, n = Math.hypot(vx, vy);
    s += strek(`M${x} ${y}C${x} ${cy} ${kx} ${ky} ${ex + vx / n * 9} ${ey + vy / n * 9}`, ex, ey, Math.atan2(-vx, vy) * 180 / Math.PI, true, false); }
  const P = $('prk'), q = prk && !(drag && drag.on) && pos(prk); P.hidden = !q || !kobles(prk); if (q) { P.style.left = q.x + q.w / 2 + 'px'; P.style.top = q.y + 'px'; }
"""+s[i1:]
R("const place = () => {","// Prikken vises på egne oppgaver som ikke er ferdige: under musa, eller på valgt blokk ved berøring\nconst kobles = (id) => { const t = M.T[id]; return !!t && !!me && t.who === me && !t.done && Object.keys(M.L).length > 1; };\nconst place = () => {")
R("// Valgt oppgave\n","""// Dra fra prikken til oppgaven som må være ferdig først
const musa = matchMedia('(hover: hover)');
$('cv').addEventListener('pointerover', (e) => { if (pil || e.pointerType === 'touch') return; const b = e.target.closest('.bl,#prk'), id = !b ? null : b.id === 'prk' ? prk : Object.keys(els).find((k) => els[k] === b); if (id !== prk) { prk = id || null; place(); } });
$('cv').addEventListener('pointerleave', (e) => { if (!pil && e.pointerType !== 'touch') { prk = null; place(); } });
const pilHor = (on) => { const f = on ? 'addEventListener' : 'removeEventListener'; window[f]('pointermove', pilM); window[f]('pointerup', pilU); window[f]('pointercancel', pilU); window[f]('keydown', pilK, true); };
const pilVis = () => { $('cv').classList.toggle('kobler', !!pil); for (const id in els) { els[id].classList.toggle('mal', !!pil && pil.til === id); els[id].classList.toggle('nei', !!pil && pil.nei.has(id) && pil.id !== id); } place(); };
$('prk').onpointerdown = (e) => { if (e.button || pil || !kobles(prk)) return; e.preventDefault(); e.stopPropagation(); if (e.target.hasPointerCapture?.(e.pointerId)) e.target.releasePointerCapture(e.pointerId); pil = { id: prk, pt: e.pointerId, nei: after(prk, M), til: null }; pilHor(true); pilM(e); };
const pilM = (e) => { if (!pil || e.pointerId !== pil.pt) return; const b = $('box'), r = b.getBoundingClientRect();
  if (e.clientX > r.right - 30) b.scrollLeft += 14; else if (e.clientX < r.left + 30) b.scrollLeft -= 14; if (e.clientY > innerHeight - 40) scrollBy(0, 12); else if (e.clientY < 40) scrollBy(0, -12);
  const c = $('cv').getBoundingClientRect(); pil.x = e.clientX - c.left; pil.y = e.clientY - c.top;
  const h = Object.keys(cur).find((k) => { const q = cur[k]; return k !== pil.id && pil.x >= q.x && pil.x <= q.x + q.w && pil.y >= q.y - 6 && pil.y <= q.y + G.H + 6; }); pil.til = h && !pil.nei.has(h) ? h : null; pil.feil = h && !pil.til ? h : null; pilVis(); };
const pilSlutt = () => { pilHor(false); pil = null; prk = null; pilVis(); };
const pilK = (e) => { if (e.key === 'Escape') { e.stopPropagation(); pilSlutt(); if (stale) refresh(); } };
const pilU = (e) => { if (!pil || e.pointerId !== pil.pt) return; const { id, til, feil } = pil; pilSlutt(); const t = M.T[id];
  if (e.type === 'pointerup' && feil) note(`«${M.T[feil].title}» venter allerede på «${t.title}», så det ville gått i ring.`);
  if (e.type !== 'pointerup' || !til || (t.deps || []).includes(til)) { if (stale) refresh(); return; }
  sel = id; note(''); commit([setTask(id, { deps: [...(t.deps || []).filter((k) => M.T[k]), til] })]); };

// Valgt oppgave
""")
R("  $('leg').hidden = !!fdag; drawFin(); drawTime();","  if (!pil && !musa.matches) prk = sel; $('leg').hidden = !!fdag; drawFin(); drawTime();")
R('<svg id="ar" aria-hidden="true"></svg>','<svg id="ar" aria-hidden="true"></svg><div id="prk" title="Dra til oppgaven denne er avhengig av" aria-hidden="true" hidden></div>')
R("#ar{position:absolute;","#prk{position:absolute;width:32px;height:32px;margin:-16px 0 0 -16px;z-index:5;cursor:crosshair;touch-action:none;display:grid;place-items:center}#prk[hidden]{display:none}#prk::before{content:'';width:12px;height:12px;border-radius:50%;background:var(--ink);box-shadow:0 0 0 3px var(--bg);transition:transform .15s}#prk:hover::before,.kobler #prk::before{transform:scale(1.35)}.kobler,.kobler .bl,.kobler #prk{cursor:crosshair!important}.box .bl.mal{outline:4px solid var(--ink);outline-offset:3px;z-index:2}.box .bl.nei{opacity:.4}@media(hover:none){#prk{width:44px;height:44px;margin:-22px 0 0 -22px}#prk::before{width:16px;height:16px}}@media(prefers-reduced-motion:reduce){#prk::before{transition:none}}\n#ar{position:absolute;")
R("' På mobil trykker du på blokken først, og drar etterpå.'","' Dra fra prikken på en av dine blokker til oppgaven den er avhengig av. På mobil trykker du på blokken først, og drar etterpå.'")
