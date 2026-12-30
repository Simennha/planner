# --- avtal møte: datoer og egne tider til høyre før lenken lages
i0=s.index('<section id="avtny"'); i1=s.index('</section>',i0)
s=s[:i0]+'''<section id="avtny" class="band" hidden><form id="af"><div class="afv"><label for="af-t" style="margin-top:0">Tema</label><input id="af-t" maxlength="80" autocomplete="off"><div class="two" style="grid-template-columns:1fr 1fr"><div><label for="af-f">Fra dag</label><dato-felt id="af-f"></dato-felt></div><div><label for="af-s">Til dag</label><dato-felt id="af-s"></dato-felt></div></div></div><div id="af-r"><div class="box" id="af-b"><div id="af-c" class="cv"></div></div></div><div class="row"><button class="b p">Lag lenke</button><span class="err" id="af-e" role="alert"></span></div></form>'''+s[i1:]
R("#tid-m{touch-action:none","#af{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);grid-template-rows:auto 1fr;gap:0 56px;align-items:start}#af-r{grid-column:2;grid-row:1/3;min-width:0}#af>.row{grid-column:1}@media(max-width:899px){#af{grid-template-columns:minmax(0,1fr)}#af-r{grid-column:1;grid-row:auto;margin-top:22px}}#tid.utk{padding:18px 0 0}#tid.utk .grid{display:block}#tid.utk .grid>div+div,#tid.utk #tid-a,#tid.utk #tid-w,#tid.utk .tg>b{display:none}#tid.utk .tg{grid-template-columns:44px minmax(0,1fr);max-width:none}#tid-m{touch-action:none")
R("aktF = () => (side === 'plan' ? finn : fApen);","aktF = () => (side === 'plan' ? finn : side === 'hjem' ? utk : fApen);")
R("let ulagret = {},","let utk = null, ulagret = {},")
R("const settTider = (ch) => { const f = aktF();","const settTider = (ch) => { const f = aktF(); if (f === utk) { Object.assign(utk.svar[0].tider, ch); return; }")
R("fnokkel = ''; render(); if (d) (side === 'plan'","fnokkel = ''; render(); if (d && side !== 'hjem') (side === 'plan'")
R("finn = fApen = fdag = null;","finn = fApen = fdag = utk = null;")
R("$('tid-t').textContent = !kan ?","$('tid').classList.toggle('utk', f === utk); $('tid-t').textContent = f === utk ? 'Trykk eller dra over tidene du selv kan.' : !kan ?")
R("{ const mal = side === 'avt' ? $('avt-m') : $('plan'); if ($('tid').parentNode !== mal || (side !== 'avt' && $('box').nextElementSibling !== $('tid'))) mal.insertBefore($('tid'), side === 'avt' ? null : $('box').nextSibling); $('tid').hidden = !fdag; }",
"{ const ny = hj && under === 'avt', mal = ny ? $('af-r') : side === 'avt' ? $('avt-m') : $('plan'); if ($('tid').parentNode !== mal || (mal === $('plan') && $('box').nextElementSibling !== $('tid'))) mal.insertBefore($('tid'), mal === $('plan') ? $('box').nextSibling : null); if (ny) drawNy(); $('tid').hidden = !fdag; }")
R("// Frittstående avtale med lenke\n","""// Ny avtale: et utkast som bare finnes her til lenken lages
const drawNy = () => {
  if (!utk) { forslag('af'); utk = { id: 'utkast', dager: [], svar: [{ name: user.name, meg: true, tider: {} }], antall: 1, eier: true }; }
  const d = spenn($('af-f').value, $('af-s').value, true); utk.dager = Array.isArray(d) ? d : []; $('af-b').hidden = !utk.dager.length; if (!utk.dager.length) { fdag = null; return; } if (!utk.dager.includes(fdag)) fdag = utk.dager[0];
  const W = $('af-r').clientWidth, w = Math.max(64, W / utk.dager.length); Object.assign($('af-c').style, { width: w * utk.dager.length + 'px', height: '56px', margin: 0 });
  html('af-c', `<div class="days" style="top:0;width:100%">` + utk.dager.map((x, i) => { const q = fdagInfo(utk, x), k = u.iso(x), t = utk.svar[0].tider[x]; return `<button type="button" class="${q.k}" data-fd="${x}" aria-label="${esc(langdag(x) + (!t ? ', ikke fylt ut' : t.includes('1') ? ', du kan' : ', du kan ikke'))}" style="left:${i * w}px;width:${w}px;background-color:${q.c}"><b>${UKE[k.getDay()].slice(0, 3)}. ${k.getDate()}.</b><span>${!t ? '' : t.includes('1') ? 'Kan' : 'Kan ikke'}</span></button>`; }).join('') + '</div>');
  drawTid(utk);
};
$('af-c').onclick = (e) => { const d = e.target.closest('[data-fd]')?.dataset.fd; if (d) visDag(d); };
for (const i of ['af-f', 'af-s']) for (const h of ['input', 'change']) $(i).addEventListener(h, () => { const d = spenn($('af-f').value, $('af-s').value, true), ok = Array.isArray(d); if (ok || h === 'change') $('af-e').textContent = ok ? '' : d; if (utk && (ok || h === 'change')) render(); });
$('af-t').oninput = () => { $('af-e').textContent = ''; };
// Frittstående avtale med lenke
""")
R("spenn($('af-f').value, $('af-s').value, $('af-h').checked)","spenn($('af-f').value, $('af-s').value, true)")
R("const j = await rpc('finn_ny', { kode: null, tittel: t, dager: d }); $('af').reset(); location.hash = 'm=' + j.id;","const j = await rpc('finn_ny', { kode: null, tittel: t, dager: d }), svar = Object.fromEntries(Object.entries(utk?.svar[0].tider || {}).filter(([k]) => d.includes(k))); let feil = ''; if (Object.keys(svar).length) try { await rpc('finn_svar', { token: user.token, finn: j.id, tider: svar }); } catch (x) { feil = 'Lenken er laget, men tidene dine ble ikke lagret. Fyll dem ut på nytt.'; } $('af').reset(); location.hash = 'm=' + j.id; if (feil) setTimeout(() => note(feil), 900);")
