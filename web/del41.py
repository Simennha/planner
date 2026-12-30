# --- v17: marker ledige dager og skriv inn oppgaven der. Frist betyr ferdig før datoen
# frist: datoen selv er ikke en arbeidsdag for det som har fristen
R("return f ? dagnr(m.start, f, m.helg) + (m.helg || f.getDay() % 6 ? 1 : 0) : Infinity;","return f ? dagnr(m.start, f, m.helg) : Infinity;")
s,n1=re.subn(r"u\.iso\(T\[id\]\.due\) < td","u.iso(T[id].due) <= td",s); assert n1==2,n1
R("${d ? dg(d) + ' før fristen' : 'på fristen'}`;","${dg(d)} før fristen`;")
R("return d === null ? `Trolig ferdig ${nar}` : d < 0 ?","return d === null ? `Trolig ferdig ${nar}` : d === 0 ? `<strong class=\"rodt\">Trolig ferdig ${nar}, samme dag som fristen</strong>` : d < 0 ?")
R(", etter fristen ${kort(fristD(m.T[k]))}</p>`",", men fristen er ${kort(fristD(m.T[k]))}</p>`")
R("if (f && f < start) errs.push('Fristen er før startdatoen.');","if (f && f <= start) errs.push('Fristen må være etter startdatoen.');")
R("!a0 || !b || b < a0) return null;","!a0 || !b || b <= a0) return null;"); R("dager.filter((d) => d <= b).length;","dager.filter((d) => d < b).length;")
R("a && b && b < a ? 'Fristen er før start.' : ''","a && b && b <= a ? 'Fristen må være etter start.' : ''"); R("ok = !!a && !!b && b >= a; if (a && b && b < a) $('b-e').textContent = 'Fristen er før start.';","ok = !!a && !!b && b > a; if (a && b && b <= a) $('b-e').textContent = 'Fristen må være etter start.';")
R("skrevet som 2027-02-12. La den stå tom hvis oppgaven ikke har en.'","skrevet som 2027-02-12. Oppgaven må være ferdig før den datoen. La den stå tom hvis oppgaven ikke har en.'")
R("'- Alt skal være ferdig før fristen. Si fra","'- Alt skal være ferdig før fristen, altså senest dagen før. Si fra")
R("og alt skal være ferdig før fristen. Si fra","og alt skal være ferdig før fristen, altså senest dagen før. Si fra")
# markering av ledige dager
a=s.index("// Dobbelttrykk i et mellomrom: blokken"); b=s.index("const down = (e, id, holdt)")
s=s[:a]+r"""// Marker ledige dager ved å trykke eller dra, og skriv inn oppgaven rett i tidslinjen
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
"""+s[b:]
R("$('ny-k').onclick = () => visArk(ark === 'ny' ? null : 'ny');","$('ny-k').onclick = () => { if (merk) aapneNy(); else visArk(ark === 'ny' ? null : 'ny'); };")
R('<div id="maal" aria-hidden="true" hidden></div>','<div id="maal" aria-hidden="true" hidden></div><div id="merk" class="merk" aria-hidden="true" hidden></div>')
R('<div id="toast" role="status" hidden>','<form id="nyb" hidden><input id="nyb-t" maxlength="60" autocomplete="off" enterkeyhint="done" aria-label="Navn på oppgaven" placeholder="Navn på oppgaven"></form>\n<div id="toast" role="status" hidden>')
# tegnes på nytt sammen med blokkene
R("if (scrolled !== pid && Object.keys(m.L).length) {","visMerk(); if (scrolled !== pid && Object.keys(m.L).length) {")
R("|| still.matches) return; const U = [...$('uker').children];","|| still.matches) { visMerk(); return; } visMerk(); const U = [...$('uker').children];")
# hjelp
s,n2=re.subn(r" Dobbelttrykk på et mellomrom for å tette det\.","",s); assert n2==3,n2
R("'Legg gjøremål i en oppgave,","uk() ? 'Dobbelttrykk på en ledig dag, skriv navnet og trykk Enter for å lage en oppgave der. Hold inne og dra for å merke flere dager.' : 'Dobbelttrykk på en ledig dag, skriv navnet og trykk Enter for å lage en oppgave der. Dra over flere ledige dager først for å bestemme varigheten.', 'Legg gjøremål i en oppgave,")
R("...(m.helg ? [] : ['Helger er utelatt.'])","'Fristen er datoen arbeidet må være ferdig før.', ...(m.helg ? [] : ['Helger er utelatt.'])")
CSS='''
.merk{position:absolute;z-index:2;pointer-events:none;display:flex;align-items:center;justify-content:center;overflow:hidden;background:rgba(var(--ar),.16);box-shadow:inset 0 0 0 2px var(--acc);color:var(--acc);font-size:13px;font-weight:600;white-space:nowrap}.ul .merk{top:3px;height:40px}
#nyb{position:absolute;z-index:40}#nyb-t{width:100%;height:100%;min-height:0;padding:0 10px;border:2px solid var(--acc);background:var(--flate);font-size:16px;font-weight:600;box-shadow:0 5px 14px rgba(var(--ir),.25)}#nyb-t:focus-visible{outline:0}@media print{.merk,#nyb{display:none!important}}
'''
i=s.rindex('</style>'); s=s[:i]+CSS+s[i:]
