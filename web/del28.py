# --- hjelpen ligger bak et spørsmålstegn oppe til høyre, og er skjult til man åpner den
R('<button type="button" class="b" id="hj-k" aria-expanded="false" aria-controls="hjelp">Hjelp</button>','')
R('<section id="hjelp" class="band" hidden><div id="leg" class="leg"></div><div id="hint"></div></section>\n','')
R('<div id="meny-b" hidden>','<div id="hj-b" hidden><button type="button" class="b" id="hj-k" aria-label="Hjelp" title="Hjelp" aria-expanded="false" aria-controls="hjelp">?</button><section id="hjelp" aria-label="Hjelp" hidden><div id="leg" class="leg"></div><div id="hint"></div></section></div><div id="meny-b" hidden>')
R("hjelp = !ls.get('hjelp')","hjelp = false")
R("$('hj-k').onclick = () => { hjelp = !hjelp; ls.set('hjelp', '1'); render(); };","""const visHjelp = (v) => { hjelp = v; $('hjelp').hidden = !v; $('hj-k').setAttribute('aria-expanded', v); };
$('hj-k').onclick = () => visHjelp(!hjelp);
addEventListener('pointerdown', (e) => { if (hjelp && !e.target.closest('#hj-b')) visHjelp(false); });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && hjelp) { e.preventDefault(); e.stopImmediatePropagation(); visHjelp(false); $('hj-k').focus(); } }, true);""")
R("$('hjelp').hidden = !aapen || !hjelp;","$('hj-b').hidden = !aapen; $('hj-b').classList.toggle('ene', $('meny-b').hidden); if (!aapen) hjelp = false; $('hjelp').hidden = !hjelp;")
R("  if (!p) { document.body.classList.remove('ark');","  if (!p) { hjelp = false; $('hj-b').hidden = $('hjelp').hidden = true; document.body.classList.remove('ark');")
R(".uker{margin:16px","""#hj-b{position:absolute;top:22px;right:calc(max(16px,min(40px,4vw)) + 56px);z-index:21}#hj-b.ene{right:max(16px,min(40px,4vw))}#hj-k{width:48px;min-height:48px;padding:0;font-size:20px;font-weight:700}#hj-k[aria-expanded=true]{background:var(--acc);border-color:var(--acc);color:#fff}#kode:not([hidden]){top:22px;right:calc(max(16px,min(40px,4vw)) + 112px)}#kode .b{min-height:48px}header.med>div:first-child{padding-right:0}
#hjelp{position:absolute;right:0;top:56px;width:min(560px,calc(100vw - 32px));max-height:calc(100dvh - 110px);overflow:auto;padding:18px 20px!important;border:1px solid var(--kant);border-radius:var(--r);background:#fff;box-shadow:0 6px 20px rgba(32,36,44,.14)}#hint ul{columns:1}@media(max-width:699px){#hjelp{right:-56px}.ene #hjelp{right:0}header .back{margin-bottom:14px}}
.uker{margin:16px""")
