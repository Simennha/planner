# --- v13: språkvalg. Den engelske utgaven lages av lag_en.mjs fra den ferdige koden
R("// Mørkt eller lyst\n","""// Språk: valget huskes, og lenker fra andre åpnes på det språket du har valgt
const SPRAK = 'nb'; { const v = ls.get('sprak'), til = v === 'en' ? '/en' : '/'; if (v && v !== SPRAK && ['/', '/en', '/en/'].includes(location.pathname)) location.replace(til + location.hash); }
for (const a of document.querySelectorAll('[data-sprak]')) { a.toggleAttribute('aria-current', a.dataset.sprak === SPRAK); a.onclick = () => ls.set('sprak', a.dataset.sprak); }
const dbT = (t) => t;
// Mørkt eller lyst
""")
SPR='<a href="/" lang="nb" hreflang="nb" data-sprak="nb">Norsk</a><a href="/en" lang="en" hreflang="en" data-sprak="en">English</a>'
R('<div class="prow"><strong id="mo-h">Utseende</strong>','<div class="prow"><strong>Språk</strong><p class="spr">'+SPR+'</p></div>\n<div class="prow"><strong id="mo-h">Utseende</strong>')
R('<div id="vis"><a href="#eksempel">','<div id="vis"><p class="spr" style="float:none">'+SPR+'</p><a href="#eksempel">')
R("${esc(x.tekst)} <span","${esc(dbT(x.tekst))} <span"); R("${esc(x.tekst)}<small>${tidNaa","${esc(dbT(x.tekst))}<small>${tidNaa"); R("<b>${esc(x.tekst)}</b>","<b>${esc(dbT(x.tekst))}</b>"); R("body: v.tekst,","body: dbT(v.tekst),")
R(".uker{margin:16px",".spr{display:flex;gap:18px;margin:0 0 10px}.spr a{padding:6px 0;color:var(--dus)}.spr a[aria-current]{color:var(--ink);font-weight:600;text-decoration:none}\n.uker{margin:16px")
