# --- v26: logo, forsidebilde i lyst og mørkt, frist = ferdig dagen før (også prosjektfristen), kalenderikon i valgt felt, gamle faner oppdaterer seg
LOGO=open('/home/claude/gp/web/logo.txt').read()
R('<h1 id="title">Gruppeplan</h1>','<h1 id="title">'+LOGO+'</h1>')
i=s.index("$('title').textContent = hj ?"); j=s.index("; ",i); s=s[:j]+"; if ($('title').textContent === 'Gruppeplan') $('title').innerHTML = LOGO"+s[j:]
R("const visMork = ","const LOGO = $('title').innerHTML;\nconst visMork = ")
s=s.replace(", uten å laste ned noe","")
R('<div class="row"><a class="b" href="#eksempel">Se et eksempel</a></div><dl>','<dl>')
R('<img src="/forside.png" width="1240" height="660" alt="En plan for fire personer, med oppgaver, avhengigheter og frist">','<img class="lys" src="/forside.png" loading="lazy" width="1240" height="660" alt="En plan for fire personer, med oppgaver, avhengigheter og frist"><img class="mork" src="/forside-mork.png" loading="lazy" width="1240" height="660" alt="En plan for fire personer, med oppgaver, avhengigheter og frist">')
# Alt skal være ferdig dagen før fristen, både oppgavens egen og prosjektets
R("const fristEtter = (m, t) => { const f = fristD(t); return f ? dagnr(m.start, f, m.helg) : Infinity; };","const fristEtter = (m, t) => Math.min(...[fristD(t), m.p.end ? u.iso(m.p.end) : null].map((f) => (f ? dagnr(m.start, f, m.helg) : Infinity)));")
R("men fristen er ${kort(fristD(m.T[k]))}</p>","men må være ferdig ${fmt(m, fristEtter(m, m.T[k]) - 1)}</p>")
R(", samme dag som fristen</strong>",", men må være ferdig dagen før fristen</strong>")
# Nettleseren kan ha en gammel utgave liggende i en åpen fane. Når fanen hentes fram, sjekkes det om siden er ny
R("const LOGO = ","""const SKRIPT = document.currentScript?.src; let utgave = '';
const nyUtgave = async () => { if (!SKRIPT || !navigator.onLine) return; try { const e = (await fetch(SKRIPT, { method: 'HEAD', cache: 'no-cache' })).headers.get('etag'); if (!e || e === utgave) return; if (!utgave) { utgave = e; return; } const t = document.activeElement; if (pending || drag || under || lagret.ko().length || ark === 'ny' || (t && iFelt(t))) return; location.reload(); } catch {} };
nyUtgave(); document.addEventListener('visibilitychange', () => { if (!document.hidden) nyUtgave(); }); setInterval(nyUtgave, 9e5);
const LOGO = """)
i=s.rindex('</style>'); s=s[:i]+"""
.logo{display:block;height:1.2em;width:auto;max-width:100%}.lo1{fill:#3d63b3}.lo2{fill:#2a7f55}
#vis .mork{display:none}@media screen and (prefers-color-scheme:dark){:root:not([data-m=light]){.lo1{fill:#5f86da}.lo2{fill:#3a9a6b}#vis .mork{display:block}#vis .lys{display:none}}}@media screen{:root[data-m=dark]{.lo1{fill:#5f86da}.lo2{fill:#3a9a6b}#vis .mork{display:block}#vis .lys{display:none}}}
@media(min-width:900px){#vis img{width:auto;max-width:100%;max-height:max(340px,calc(100dvh - 390px))}}
dato-felt button{z-index:2}
"""+s[i:]
