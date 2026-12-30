# --- datobåndet over blokkene, og alle møtedagene side om side med timer
# 1. båndet øverst
R("G = mal(last, bw); const pad = G.pad, d = G.D;","G = mal(last, bw); G.top += 56; if (fdag) { G.D = Math.max(G.D, 58); if (innerWidth < 700) G.pad = 44; } const pad = G.pad, d = G.D;")
R("h = fdag ? 0 : m.people.length * G.pitch + 22","h = fdag ? THO : m.people.length * G.pitch + 22")
R("Object.assign($('days').style, { top: px(h), width: px(W) });","Object.assign($('days').style, { top: 0, width: px(W) });")
R("{ left: px(pad + m.now * d - 1), height: px(h) }","{ left: px(pad + m.now * d - 1), top: '56px', height: px(h) }")
R("{ left: px(pad + (m.end || 0) * d), height: px(h) }","{ left: px(pad + (m.end || 0) * d), top: '56px', height: px(h) }")
R("ferdigInfo(m, w.id), k * G.pitch + 10, W, pad)","ferdigInfo(m, w.id), k * G.pitch + 66, W, pad)")
R("$('cv').classList.toggle('bare', !!fdag);","$('cv').classList.toggle('bare', !!fdag); if (fdag && finn) drawTim(finn, 'tim-p', Array.from({ length: last }, (_, i) => ({ x: pad + i * d, w: d, d: isoS(date(m, i)) })));")
R("let y = 0, s = ''; for (const r of rader) {","let y = 56, s = ''; for (const r of rader) {")
R('height:${y}px"></div><div class="days" style="top:${y}px;width:${W}px">','top:56px;height:${y - 56}px"></div><div class="days" style="top:0;width:${W}px">')
R("(rader.length ? y + 56 : 0) + 'px'","(rader.length ? y : 0) + 'px'")
R('<div id="days" class="days"></div>','<div id="days" class="days"></div><div id="tim-p" class="tim"></div>')
R(".cv.bare>:not(.days){display:none}",".cv.bare>:not(.days):not(.tim),.cv:not(.bare)>#tim-p{display:none}")
# 2. farger etter rang
a=s.index("const farge = (t) =>"); b=s.index("\n",a)
s=s[:a]+"const GRA = '#cdb4bb', gronn = (t) => { const a = [226, 246, 223], b = [44, 168, 78]; return 'rgb(' + a.map((x, i) => Math.round(x + (b[i] - x) * t)).join(',') + ')'; };"+s[b:]
a=s.index("// Fargen på en dag:"); b=s.index("const beste = (f)",a)
s=s[:a]+"""// Dagene rangeres: først hvor mange som kan samtidig, så hvor mye. Plass x av n (dager noen kan) får x/n av veien fra lys til mørk grønn
const poeng = (f, d) => { const c = teller(f, d), mx = Math.max(...c); return mx * 1e4 + c.reduce((a, b) => a + b, 0); };
// Lengste sammenhengende tid der flest kan. Gir først mening når minst to har merket noe
const topp = (f) => { if (f.svar.filter((x) => Object.values(x.tider).some((t) => t.includes('1'))).length < 2) return null; let v = null; for (const d of f.dager) { const c = teller(f, d), n = Math.max(...c), sum = c.reduce((a, b) => a + b, 0); if (n < 2) continue; let i = 0, l = 0; for (let k = 0, s = -1; k <= 48; k++) { if (c[k] === n) { if (s < 0) s = k; } else if (s >= 0) { if (k - s > l) { l = k - s; i = s; } s = -1; } } if (!v || n > v.n || (n === v.n && (l > v.l || (l === v.l && sum > v.sum)))) v = { d, n, i, l, sum }; } return v; };
const fdagInfo = (f, d) => { if (!f.dager.includes(d)) return null; const ps = f.dager.map((x) => poeng(f, x)).filter(Boolean), p = poeng(f, d), n = nF(f), har = svarte(f, d), mx = Math.max(...teller(f, d)), best = topp(f)?.d === d; return { k: 'fd' + (har || f.valgt ? '' : ' pul') + (best ? ' best' : ''), c: p ? gronn(ps.filter((x) => x <= p).length / ps.length) : GRA, t: mx + '/' + n, l: langdag(d) + ', ' + mx + ' av ' + n + ' kan samtidig' + (best ? ', mest overlapp' : '') + (har ? '' : ', du har ikke svart') + (fdag ? '. Trykk for hele dagen' : '') }; };
"""+s[b:]
# 3. timene
a=s.index("const visDag = (d) =>"); b=s.index("// I prosjektet\n",a)
s=s[:a]+"""const TH = 40, THO = 12 * TH + 14;
const visTid = (pa) => { lagreF(); fdag = pa || null; if (pa && side === 'plan') scrolled = 'tid'; render(); if (side === 'plan') { const b = $('box'); if (pa) { const el = document.querySelector('#tim-p .td'); if (el && b.scrollWidth > b.clientWidth) b.scrollLeft = el.offsetLeft - 48; } } };
const kanF = (f) => !!f && !f.valgt && (f === utk || !!fTok());
const megT = (f) => { let x = megF(f); if (!x) f.svar.push(x = { name: user?.name || 'Du', meg: true, tider: {} }); return x.tider; };
const tegn = () => { if (side === 'plan') { drawTime(); drawFin(); drawTid(finn); } else if (side === 'avt') drawAvt(); else drawNy(); };
const time = (t, h) => !!t && t.slice(h * 4, h * 4 + 4) === '1111';
// Rutene bygges én gang per oppsett og oppdateres etterpå, så et drag med fingeren ikke mister ruten sin
const drawTim = (f, id, kol) => {
  const host = $(id), kan = kanF(f), alene = f === utk, ok = kol.filter((k) => f.dager.includes(k.d)), key = JSON.stringify([f.id, kan, kol]); if (!ok.length) { host.innerHTML = ''; host.k = ''; return; }
  if (host.k !== key) { host.k = key; const x0 = ok[0].x, x1 = ok[ok.length - 1].x + ok[ok.length - 1].w;
    host.innerHTML = kol.filter((k) => !f.dager.includes(k.d)).map((k) => `<div class="tx" style="left:${k.x}px;width:${k.w}px"></div>`).join('') + ok.map((k, n) => `<div class="td${alene ? ' en' : ''}" data-d="${k.d}" role="group" aria-label="${esc(langdag(k.d))}" style="left:${k.x}px;width:${k.w}px">${Array.from({ length: 12 }, (_, h) => `<button type="button" class="th" data-h="${h}" tabindex="${n || h ? -1 : 0}" aria-label="${esc(langdag(k.d))}, kl. ${8 + h} til ${9 + h}"${kan ? '' : ' disabled'}><i></i></button>`).join('')}<div class="to" hidden></div></div>`).join('') + `<div class="tl" style="left:${x0 - 40}px;width:${x1 - x0 + 40}px"><div>${Array.from({ length: 13 }, (_, h) => `<span style="top:${h * TH}px">${two(8 + h)}</span>`).join('')}</div></div>`; }
  const t = megF(f)?.tider || {}, n = nF(f), b = topp(f);
  for (const el of host.querySelectorAll('.td')) { const d = el.dataset.d, c = teller(f, d), her = b?.d === d, o = el.lastElementChild; el.classList.toggle('best', her); o.hidden = !her; if (her) { o.style.top = b.i * TH / 4 + 'px'; o.style.height = b.l * TH / 4 + 'px'; }
    for (let h = 0; h < 12; h++) { const q = el.children[h], ja = time(t[d], h), k = Math.min(...c.slice(h * 4, h * 4 + 4)); q.classList.toggle('ja', ja); q.setAttribute('aria-pressed', ja); if (!alene) { const s = q.firstElementChild; s.textContent = k || ''; s.style.background = k ? gronn(k / n) : ''; } } }
};
const drawTid = (f) => { if (!f || !fdag || f === utk) return; const key = f.id + f.eier + kanF(f);
  if (fnokkel !== key) { fnokkel = key; $('tid').innerHTML = `<p id="tid-w" class="small" role="status" style="min-height:22px"></p><div id="tid-f"></div><h2 style="margin-top:14px">Beste tider</h2><label for="tid-l">Hvor lenge varer møtet?</label><select id="tid-l" style="max-width:220px">${[[30, '30 minutter'], [45, '45 minutter'], [60, '1 time'], [90, '1,5 timer'], [120, '2 timer'], [180, '3 timer']].map(([v, t]) => `<option value="${v}"${v === fmin ? ' selected' : ''}>${t}</option>`).join('')}</select><div id="tid-b" style="margin-top:12px;max-width:520px"></div>`; delete memo['tid-b']; delete memo['tid-f']; }
  const n = nF(f), B = beste(f), igjen = f.dager.some((d) => !svarte(f, d)); if (!$('tid-w').textContent) $('tid-w').textContent = 'Tallet i ruten er hvor mange som kan. Pek på en time for å se hvem.';
  html('tid-f', !f.prosjekt && kanF(f) && igjen ? '<div class="row"><button type="button" class="b p" data-t="ferdig">Ferdig</button></div><p class="small" style="margin-top:4px">Dager du lar stå tomme, teller da som at du ikke kan.</p>' : '');
  html('tid-b', B.length ? B.map((x) => `<div class="prow"><div><strong style="font-size:16px">${langdag(x.d)}</strong><br>${kl(x.i)} til ${kl(x.i + fmin / 15)}, ${x.n} av ${n} kan</div>${f.eier || owner ? `<button type="button" class="b" data-v="${x.d}|${x.i}">Velg</button>` : ''}</div>`).join('') : '<p>Ingen felles tid av denne lengden ennå.</p>');
};
const hvem = (d, h) => { const f = aktF(); if (!$('tid-w') || !f || f === utk) return; const ja = f.svar.filter((x) => time(x.tider[d], h)).map((x) => x.name), nei = f.svar.filter((x) => x.tider[d] && !time(x.tider[d], h)).map((x) => x.name); $('tid-w').textContent = langdag(d) + ' kl. ' + (8 + h) + ' til ' + (9 + h) + ': ' + (ja.length ? ja.join(', ') + ' kan.' : 'ingen kan.') + (nei.length ? ' Kan ikke: ' + nei.join(', ') + '.' : ''); };
const heleDag = (d) => { const f = aktF(); if (!kanF(f)) return; const t = megT(f); settTider({ [d]: (t[d] === '1'.repeat(48) ? '0' : '1').repeat(48) }); render(); };
const ferdigF = async () => { const f = aktF(), t = megT(f), ch = Object.fromEntries(f.dager.filter((d) => !t[d]).map((d) => [d, TOM])); if (Object.keys(ch).length) settTider(ch); await lagreF(); };
// Mal et rektangel over timer og dager. Med finger: trykk på en time, eller hold og dra. Ellers ruller siden
let vent = null;
const rute = (e) => { const T = [...maler.host.querySelectorAll('.td')]; let k = T.findIndex((x) => e.clientX < x.getBoundingClientRect().right); if (k < 0) k = T.length - 1; return [k, Math.max(0, Math.min(11, Math.floor((e.clientY - T[0].getBoundingClientRect().top) / TH)))]; };
const malTil = (k, h) => { const { f, k0, h0, v, forh, dager } = maler, t = megT(f), [a, b] = [Math.min(k, k0), Math.max(k, k0)], [i, j] = [Math.min(h, h0), Math.max(h, h0)]; if (maler.sist === k + '/' + h) return; maler.sist = k + '/' + h; dager.forEach((d, n) => { if (n >= a && n <= b) { const x = forh[d] || TOM; t[d] = x.slice(0, i * 4) + v.repeat((j - i + 1) * 4) + x.slice((j + 1) * 4); } else if (forh[d]) t[d] = forh[d]; else delete t[d]; }); hvem(dager[k], h); tegn(); };
const malStart = (th, pt) => { const f = aktF(); if (!kanF(f)) return; const host = th.closest('.tim'), T = [...host.querySelectorAll('.td')], k0 = T.indexOf(th.parentNode), h0 = +th.dataset.h, dager = T.map((x) => x.dataset.d), t = megT(f); maler = { host, f, k0, h0, dager, pt, forh: { ...t }, v: time(t[dager[k0]], h0) ? '0' : '1' }; malTil(k0, h0); };
const malSlutt = (ok) => { const { f, forh, dager } = maler, t = megT(f); maler = null; if (!ok) { for (const d of dager) if (forh[d]) t[d] = forh[d]; else delete t[d]; } else { const ch = Object.fromEntries(dager.filter((d) => t[d] && t[d] !== forh[d]).map((d) => [d, t[d]])); if (Object.keys(ch).length) settTider(ch); } render(); if (stale && side === 'plan') refresh(); };
addEventListener('pointerdown', (e) => { const th = e.target.closest?.('.th'); if (!th || e.button || th.disabled || maler) return; if (e.pointerType === 'touch') { clearTimeout(vent?.t); vent = { th, pt: e.pointerId, x: e.clientX, y: e.clientY, t: setTimeout(() => { vent = null; malStart(th, e.pointerId); }, 230) }; } else { e.preventDefault(); th.focus({ preventScroll: true }); malStart(th, e.pointerId); } });
addEventListener('pointermove', (e) => { if (vent && e.pointerId === vent.pt && Math.hypot(e.clientX - vent.x, e.clientY - vent.y) > 9) { clearTimeout(vent.t); vent = null; } if (maler && e.pointerId === maler.pt) { const b = maler.host.closest('.box'), r = b.getBoundingClientRect(); if (e.clientX > r.right - 24) b.scrollLeft += 10; else if (e.clientX < r.left + 24) b.scrollLeft -= 10; malTil(...rute(e)); } else if (!maler && e.pointerType === 'mouse') { const th = e.target.closest?.('.th'); if (th) hvem(th.parentNode.dataset.d, +th.dataset.h); } });
addEventListener('pointerup', (e) => { if (vent && e.pointerId === vent.pt) { clearTimeout(vent.t); const th = vent.th; vent = null; malStart(th, e.pointerId); } if (maler && e.pointerId === maler.pt) malSlutt(true); });
addEventListener('pointercancel', (e) => { if (vent) { clearTimeout(vent.t); vent = null; } if (maler && e.pointerId === maler.pt) malSlutt(false); });
addEventListener('touchmove', (e) => { if (maler) e.preventDefault(); }, { passive: false }); addEventListener('contextmenu', (e) => { if (e.target.closest?.('.tim')) e.preventDefault(); });
addEventListener('keydown', (e) => { const th = e.target.closest?.('.th'); if (!th) return; const td = th.parentNode, g = { ArrowDown: [0, 1], ArrowUp: [0, -1], ArrowRight: [1, 0], ArrowLeft: [-1, 0] }[e.key]; if (g) { e.preventDefault(); const T = [...td.parentNode.querySelectorAll('.td')], x = T[T.indexOf(td) + g[0]]?.querySelector(`[data-h="${+th.dataset.h + g[1]}"]`); if (x) { x.focus(); hvem(x.parentNode.dataset.d, +x.dataset.h); } } else if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); malStart(th, -1); if (maler) malSlutt(true); } });
$('tid').onchange = (e) => { if (e.target.id === 'tid-l') { fmin = +e.target.value; drawTid(aktF()); } };
$('tid').onclick = async (e) => { const v = e.target.closest('[data-v]')?.dataset.v, f = aktF(); if (e.target.dataset.t === 'ferdig') { await ferdigF(); render(); if (!Object.keys(ulagret).length) note('Svaret ditt er lagret.'); return; } if (!v) return;
  const [d, i] = v.split('|'), at = d + 'T' + kl(+i).replace('.', ':'); try { await lagreF(); if (f.prosjekt) { await rpc('finn_slett', { finn: f.id }); finn = null; fdag = null; const id = 'r' + rid(); msel = id; inv = null; fane = 'mote'; setMeet(id, { title: f.title, at, mins: fmin, place: '', agenda: '', notes: '', present: [] }); note('Møtet er lagt inn. Trykk «Inviter gruppa» for å sende det til kalenderen deres.'); } else { await rpc('finn_velg', { finn: f.id, at, mins: fmin }); fdag = null; await hentAvt(); scrollTo({ top: 0 }); } } catch (x) { note(msg(x)); } };
"""+s[b:]
# prosjektet
a=s.index("  $('fin').hidden = !finn || !!fdag;"); b=s.index("$('days').onclick",a)
s=s[:a]+"""  $('fin').hidden = !finn; $('kf-v').hidden = !!finn; if (!finn) return; const igjen = finn.dager.filter((d) => !svarte(finn, d)).length, n = finn.svar.filter((x) => Object.keys(x.tider).length).length;
  const skala = `<div class="skala" style="margin-top:14px"><span><i style="background:${GRA}"></i>Ingen kan</span><span><i style="width:70px;background:linear-gradient(90deg,${gronn(0)},${gronn(1)})"></i>Dårligste til beste dag</span><span><i class="best"></i>Mest overlapp</span><span><i style="background:var(--yellow)"></i>Du har ikke svart</span></div>`;
  html('fin', fdag ? `<h2>Finn tid: ${esc(finn.title)}</h2><p>Trykk eller dra over timene du kan, gjerne over flere dager. Trykk på en dato for hele dagen. Dager du lar stå tomme, teller som at du ikke kan når du trykker «Ferdig».</p><div class="row"><button type="button" class="b p" data-t="ferdig">Ferdig</button><button type="button" class="b" data-t="lukk">Vis oppgavene</button></div>${skala}` : `<h2>Finn tid: ${esc(finn.title)}</h2><p>${igjen ? `Trykk på en gul dag i datolinjen og merk når du kan. ${igjen === 1 ? 'Én dag gjenstår.' : igjen + ' dager gjenstår.'}` : 'Du har svart på alle dagene.'} ${n} av ${nF(finn)} har svart.</p><div class="row"><button type="button" class="b p" data-t="svar">${igjen ? 'Merk når jeg kan' : 'Se beste tider'}</button>${finn.eier || owner ? '<button type="button" class="b" data-t="stopp">Avslutt uten møte</button>' : ''}</div>${skala}`);
};
$('fin').onclick = async (e) => { const t = e.target.dataset.t; if (t === 'svar') visTid(true); else if (t === 'lukk') visTid(false); else if (t === 'ferdig') { await ferdigF(); visTid(false); } else if (t === 'stopp') { try { await rpc('finn_slett', { finn: finn.id }); await load(); } catch (x) { note(msg(x)); } } };
"""+s[b:]
R("if (d) visDag(d === fdag ? null : d); };","if (!d) return; if (fdag) heleDag(d); else visTid(true); };")
R("if (pending || pil || (drag && drag.on)) {","if (pending || pil || maler || (drag && drag.on)) {")
R("drawFin(); drawTime(); drawSel(); if (fdag) drawTid(finn);","drawFin(); drawTime(); drawSel(); if (fdag) drawTid(finn);")
# frittstående avtale
R("fdag = neste(fApen) || fApen.dager[0]; fnokkel = '';","fdag = true; fnokkel = '';"); R("fdag = fApen.dager[0]; fnokkel = '';","fdag = true; fnokkel = '';")
a=s.index("  Object.assign($('avt-c').style"); b=s.index("  html('avt-b'",a)
s=s[:a]+"""  const gut = Math.max(pad, 44), kol = f.dager.map((d, i) => ({ d, w: Math.max(64, (innerWidth - gut - pad) / f.dager.length) })); kol.forEach((k, i) => { k.x = gut + i * k.w; });
  const Wa = Math.max($('avt-c').parentNode.clientWidth, gut + pad + kol.length * kol[0]?.w || 0); Object.assign($('avt-c').style, { width: Wa + 'px', height: 56 + THO + 'px', margin: 0 }); $('avt-c').parentNode.hidden = !!v; if (!v) { baand(f, 'avt-d', kol); drawTim(f, 'tim-a', kol); }
"""+s[b:]
R("v = f.valgt, w = 78, pad =","v = f.valgt, pad =")
R("if (d) { visDag(d); return; } if (!t ||","if (d) { heleDag(d); return; } if (!t ||")
R('<div id="avt-c" class="cv"></div>','<div id="avt-c" class="cv"><div class="days" id="avt-d" style="top:0;width:100%"></div><div class="tim" id="tim-a"></div></div>')
R("    html('avt-c', '');","",0) if "    html('avt-c', '');" not in s else None
s=s.replace("html('avt-c', '');","$('avt-c').parentNode.hidden = true;")
R("// Ny avtale: et utkast","""const baand = (f, id, kol) => html(id, kol.map((k) => { const q = fdagInfo(f, k.d), x = u.iso(k.d), t = f === utk ? utk.svar[0].tider[k.d] : ''; return `<button type="button" class="${q.k}" data-fd="${k.d}" aria-label="${esc(f === utk ? langdag(k.d) + (!t ? ', ikke fylt ut' : t.includes('1') ? ', du kan' : ', du kan ikke') + '. Trykk for hele dagen' : q.l)}" style="left:${k.x}px;width:${k.w}px;background-color:${q.c}"><b>${UKE[x.getDay()].slice(0, 3)}. ${x.getDate()}.</b><span>${f === utk ? (!t ? '' : t.includes('1') ? 'Kan' : 'Kan ikke') : q.t}</span></button>`; }).join(''));
// Ny avtale: et utkast""")
# utkast
a=s.index("  const d = spenn($('af-f').value, $('af-s').value, true); utk.dager ="); b=s.index("};\n$('af-c').onclick",a)
s=s[:a]+"""  const d = spenn($('af-f').value, $('af-s').value, true); utk.dager = Array.isArray(d) ? d : []; $('af-b').hidden = $('af-n').hidden = !utk.dager.length; if (!utk.dager.length) return; fdag = true;
  const W = $('af-r').clientWidth, w = Math.max(58, (W - 40) / utk.dager.length), kol = utk.dager.map((d, i) => ({ d, x: 40 + i * w, w })); Object.assign($('af-c').style, { width: 40 + w * kol.length + 'px', height: 56 + THO + 'px', margin: 0 }); baand(utk, 'af-d', kol); drawTim(utk, 'tim-u', kol);
"""+s[b:]
R("if (d) visDag(d); };\nfor (const i of ['af-f'","if (d) heleDag(d); };\nfor (const i of ['af-f'")
R('<div class="box" id="af-b"><div id="af-c" class="cv"></div></div>','<p id="af-n" style="margin-bottom:8px">Når kan du selv? Trykk eller dra over timene.</p><div class="box" id="af-b"><div id="af-c" class="cv"><div class="days" id="af-d" style="top:0;width:100%"></div><div class="tim" id="tim-u"></div></div></div>')
a=s.index("{ const ny = hj && under === 'avt', mal = ny"); b=s.index("$('mine').hidden",a)
s=s[:a]+"{ const ny = hj && under === 'avt', mal = side === 'avt' ? $('avt-m') : $('plan'); if ($('tid').parentNode !== mal || (mal === $('plan') && $('box').nextElementSibling !== $('tid'))) mal.insertBefore($('tid'), mal === $('plan') ? $('box').nextSibling : null); if (ny) drawNy(); $('tid').hidden = !fdag || hj; } "+s[b:]
# stiler
for a,b in((".tg{display:grid;grid-template-columns:44px","#tid-b .prow{"),):
    i=s.index(a); j=s.index(b,i)
    s=s[:i]+"""#af{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);grid-template-rows:auto 1fr;gap:0 56px;align-items:start}#af-r{grid-column:2;grid-row:1/3;min-width:0}#af>.row{grid-column:1}@media(max-width:899px){#af{grid-template-columns:minmax(0,1fr)}#af-r{grid-column:1;grid-row:auto;margin-top:22px}}.tim{position:absolute;top:56px;left:0;right:0;height:494px;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}.tx,.td{position:absolute;top:0;height:480px}.tx{background:#e9d3d9;border-left:1px solid var(--bg)}.td{border-left:2px solid var(--bg)}.th{position:relative;display:block;width:100%;height:40px;padding:0;border:0;border-top:1px solid var(--bg);border-radius:0;background:var(--done);cursor:pointer;touch-action:pan-x pan-y}.th:disabled{opacity:1;cursor:default}.th.ja{background:var(--green)}.th i{position:absolute;right:0;top:0;bottom:0;width:26px;border-left:2px solid var(--bg);font:700 13px/39px inherit;font-style:normal;font-family:inherit;font-weight:700;font-size:13px;line-height:39px;text-align:center;color:var(--ink)}.td.en i{display:none}.th:focus-visible{outline-offset:-3px;z-index:1}@media(hover:hover){.th:not(:disabled):hover{box-shadow:inset 0 0 0 2px var(--ink)}}.to{position:absolute;left:0;right:0;outline:4px solid var(--best);outline-offset:-2px;border-radius:4px;box-shadow:0 0 0 4px var(--bg);pointer-events:none;z-index:2}.td.best{box-shadow:0 0 0 3px var(--best);z-index:1}.fd.best,.fd.best.pul{box-shadow:inset 0 0 0 4px var(--best);animation:none}.skala i.best{background:none;border:3px solid var(--best)}.tl{position:absolute;top:0;height:480px;pointer-events:none;z-index:3}.tl>div{position:sticky;left:0;width:38px;height:492px;background:var(--bg)}.tl span{position:absolute;right:6px;font-size:13px;font-weight:700;transform:translateY(-50%)}.tl span:first-child{transform:none}@media(max-width:699px){.th i{width:18px;font-size:12px}}"""+s[j:]
R("--done:#cdb4bb;","--best:#0b6b2c;--done:#cdb4bb;")
s=re.sub(r"\.fd\.on\{[^}]*\}","",s)
