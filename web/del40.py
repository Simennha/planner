# --- v16: gjøremål i hver oppgave. Blokken deles inn, og fylles grønn fra venstre
# hvor stor del som er gjort, og selve inndelingen
R("const blinfo = (t, m) =>","""const gjort = (t) => { const n = t.sjekk?.length || 0; return [t.done ? n : (t.sjekk || []).filter((x) => x.ok).length, n]; };
// Inndelingen: streker for hvert gjøremål. fra og bredde er brukt når blokken er delt over flere uker
const delt = (n, fra = 0, tot = 1) => (n > 1 ? `<i class="in" style="left:${-fra * 100}%;width:calc(${tot * 100}% + 1px);--n:${n}"></i>` : '');
const blinfo = (t, m) =>""")
R("t.sjekk.filter((x) => x.ok).length + ' av ' + t.sjekk.length","gjort(t)[0] + ' av ' + t.sjekk.length")
# tidslinjen
R("""<i class="ot"></i>'; el.onclick""","""<i class="ot"></i><span></span>'; el.onclick""")
R("el.children[3].classList.toggle('kan', t.who === me && !t.done);","el.children[3].classList.toggle('kan', t.who === me && !t.done); { const [a, n] = gjort(t); el.style.setProperty('--p', n ? a / n : 0); el.classList.toggle('dl', n > 0); const h = (l.e - l.s) * d / n > 4 ? delt(n) : ''; if (el.children[5].dataset.n !== h) { el.children[5].dataset.n = h; el.children[5].innerHTML = h; } }")
# alle prosjekter
R("""<button type="button" class="bl k-${m.kind[k]}${m.feil.has(k) ? ' feil' : ''}" data-k""","""<button type="button" class="bl k-${m.kind[k]}${m.feil.has(k) ? ' feil' : ''}${gjort(t)[1] ? ' dl' : ''}" data-k""")
R("height:${g.H}px\" aria-label=\"${esc(t.title + ', ' + r.a.x.title","height:${g.H}px;--p:${gjort(t)[1] ? gjort(t)[0] / gjort(t)[1] : 0}\" aria-label=\"${esc(t.title + ', ' + r.a.x.title")
R("<small>${blinfo(t, m)}</small></button>`; }","<small>${blinfo(t, m)}</small>${(til - fra) * g.D / gjort(t)[1] > 4 ? delt(gjort(t)[1]) : ''}</button>`; }")
R("t: t.title, k: m.kind[k], feil: m.feil.has(k), at: `data-k=","t: t.title, g: gjort(t), k: m.kind[k], feil: m.feil.has(k), at: `data-k=")
# ukevisningen
R("best = v; const st = b.s >= a0,","best = v; const [ga, gn] = b.g || [0, 0], L = len(w), F = Math.max(0, Math.max(b.s, a0) - b.s), H = b.e - b.s, pr = gn ? Math.max(0, Math.min(1, (ga / gn * H - F) / L)) : 0, st = b.s >= a0,")
R("${b.on ? ' on' : ''}\" ${b.at} aria-label=\"${esc(b.al)}\" style=\"","${b.on ? ' on' : ''}${gn ? ' dl' : ''}\" ${b.at} aria-label=\"${esc(b.al)}\" style=\"--p:${pr};")
R("${b.bo ? '' : best === w ? esc(b.t) + (b.kb ? `<i class=\"kb\">${b.kb}</i>` : '') : ''}</button>`","${b.bo ? '' : (gn && L / n * 300 / (gn * L / H) > 4 ? delt(gn, F / L, H / L) : '') + (best === w ? `<b>${esc(b.t)}</b>` + (b.kb ? `<i class=\"kb\">${b.kb}</i>` : '') : '')}</button>`")
# panelet: gjøremålene ligger rett under beskrivelsen
R("html(id, s); if (inn && f && $(f)) $(f).focus();","if (id === 'sel') $('sel').after($('sj')); html(id, s); if (id === 'sel') $('sj-h')?.append($('sj')); if (inn && f && $(f)) $(f).focus();")
R("""rows="3" maxlength="2000">${esc(t.desc)}</textarea></div>${(String""","""rows="3" maxlength="2000">${esc(t.desc)}</textarea></div><div id="sj-h"></div>${(String""")
R("""white-space:pre-line">${lenk(t.desc)}</p>` : ''}<p style="margin-top:6px">${need""","""white-space:pre-line">${lenk(t.desc)}</p>` : ''}<div id="sj-h" class="les"></div><p style="margin-top:10px">${need""")
R('<section id="sj" class="del"><h3>Sjekkliste</h3><div id="sj-l"></div><form id="sj-f"><div class="lenke"><input id="sj-t" maxlength="120" autocomplete="off" aria-label="Nytt punkt" placeholder="Nytt punkt"><button class="b">Legg til</button></div></form></section>','<section id="sj" aria-label="Gjøremål"><p id="sj-o"><span>Gjøremål</span><span id="sj-n"></span></p><div id="sj-l"></div><form id="sj-f"><div class="lenke"><input id="sj-t" maxlength="120" autocomplete="off" enterkeyhint="enter" aria-label="Nytt gjøremål" placeholder="Nytt gjøremål"><button class="b">Legg til</button></div></form></section>')
a=s.index("  html('sj-l', l.map("); b=s.index("$('sj-f').onsubmit"); c=s.index('\n',b)
s=s[:a]+r"""  $('sj-n').textContent = l.length ? gjort(t)[0] + ' av ' + l.length : '';
  html('sj-l', l.map((x, i) => `<div class="sj${x.ok ? ' ok' : ''}"><label><input type="checkbox" id="sj-${i}" data-sj="${i}"${x.ok ? ' checked' : ''}${kan ? '' : ' disabled'}><span>${lenk(x.t)}</span></label>${kan ? `<button type="button" data-sx="${i}" aria-label="Fjern ${esc(x.t)}"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>` : ''}</div>`).join('')); };
// Ett gjøremål per linje. Punkttegn, tall og avkrysningsbokser foran tas bort
const linjer = (v) => String(v).split(/\r?\n/).map((x) => { const y = x.trim().replace(/^(?:[-*•–]|\d{1,2}[.)])\s+/, ''), k = /^\[([ xX]?)\]\s*/.exec(y); return { t: (k ? y.slice(k[0].length) : y).trim().slice(0, 120), ok: !!k && /x/i.test(k[1]) }; }).filter((x) => x.t);
// Når det siste krysses av, er oppgaven ferdig. Tas et kryss bort igjen, åpnes den
const kryss = (id, i, ok) => { const t = M.T[id], l = t.sjekk.map((x, n) => (n === i ? { ...x, ok } : x)), alt = l.every((x) => x.ok), min = M.first[t.who] === id && (t.who === me || leder(M) || t.med?.includes(me)); commit([setTask(id, { sjekk: l, ...(alt && !t.done && min ? { done: true } : !ok && t.done && t.who === me ? { done: false } : {}) })]); };
const nyeSj = (v) => { const t = M.T[sel], l = t.sjekk || [], n = linjer(v).slice(0, 40 - l.length); if (n.length) commit([setTask(sel, { sjekk: [...l, ...n] })]); };
$('sj-l').onchange = (e) => { const i = e.target.dataset.sj; if (i !== undefined) kryss(sel, +i, e.target.checked); };
$('sj-l').onclick = (e) => { const i = e.target.closest('[data-sx]')?.dataset.sx; if (i !== undefined) commit([setTask(sel, { sjekk: M.T[sel].sjekk.filter((_, n) => n !== +i) })]); };
$('sj-f').onsubmit = (e) => { e.preventDefault(); const v = $('sj-t').value; $('sj-t').value = ''; nyeSj(v); $('sj-t').focus(); $('sj-f').scrollIntoView({ block: 'nearest' }); };
$('sj-t').onpaste = (e) => { const v = e.clipboardData?.getData('text') || ''; if (!/\n/.test(v.trim())) return; e.preventDefault(); nyeSj($('sj-t').value + v); $('sj-t').value = ''; };"""+s[c:]
R("return 'Sjekklisten er endret.'","return 'Gjøremålene er endret.'")
# neste gjøremål i «Du jobber med»
R("</small></button>${neste ? `<button","</small></button>${(() => { const l = (t.sjekk || []).map((x, i) => [x, i]).filter((q) => !q[0].ok); return l.length ? `<div class=\"naa-g\">${l.slice(0, 3).map(([x, i]) => `<label><input type=\"checkbox\" id=\"ng-${i}\" data-ng=\"${i}\"><span>${esc(x.t)}</span></label>`).join('')}${l.length > 3 ? `<small>og ${l.length - 3} til</small>` : ''}</div>` : ''; })()}${neste ? `<button")
R("$('naa').onclick = (e) =>","$('naa').onchange = (e) => { const i = e.target.dataset.ng; if (i !== undefined) kryss(M.first[me], +i, true); };\n$('naa').onclick = (e) =>")
# ny oppgave
R('<div class="row"><button class="b p" id="ny-ok">','<div class="fe"><label for="ny-gj">Gjøremål, ett per linje</label><textarea id="ny-gj" rows="3" maxlength="5000"></textarea></div><div class="row"><button class="b p" id="ny-ok">')
R("$('ny-krav').value = ''; commit([[TC() + '/' + id, { title: t,","const gj0 = linjer($('ny-gj').value).slice(0, 40); $('ny-gj').value = ''; $('ny-krav').value = ''; commit([[TC() + '/' + id, { title: t, sjekk: gj0,")
# CSV inn
R("txt: col('beskrivelse'),","txt: col('beskrivelse'), gj: head.findIndex((h) => /^(gj.{1,2}rem.{1,2}l|gjoremal|to-?_?dos?|sjekkliste)$/.test(h)),")
R("desc = {}, want = [],","desc = {}, gj = {}, want = [],")
R("desc[id] = g('txt');","desc[id] = g('txt'); gj[id] = linjer(g('gj').replace(/\\|/g, '\\n')).slice(0, 40);")
R("plan: errs.length ? null : { T, order, dur, home, desc,","plan: errs.length ? null : { T, order, dur, home, desc, gj,")
R("desc: (p.desc[k] || '').slice(0, 2000),","desc: (p.desc[k] || '').slice(0, 2000), sjekk: p.gj?.[k] || [],")
# malene
R("'id;oppgave;person;dager;avhengig_av;beskrivelse;frist', '1;Laster;Person 1;4;;Finn egenlast og nyttelast;', '2;Geometri;Person 2;3;;Tegn oppriss med mål;', '3;Stavkrefter;Person 1;5;1|2;Regn ut kreftene i fagverket;' +","'id;oppgave;person;dager;avhengig_av;beskrivelse;gj\\u00f8rem\\u00e5l;frist', '1;Laster;Person 1;4;;Finn lastene på brua;Egenlast|Nyttelast|Snølast;', '2;Geometri;Person 2;3;;Tegn oppriss med mål;Skisse|Oppriss|Målsetting;', '3;Stavkrefter;Person 1;5;1|2;Regn ut kreftene i fagverket;Frilegemediagram|Knutepunktsmetoden|Kontroll med snittmetoden;' +")
R("'- Ikke bruk semikolon eller linjeskift i beskrivelsen.'","'- gj\\u00f8rem\\u00e5l er 2 til 6 korte og konkrete steg i oppgaven, i den rekkefølgen de gjøres, skilt med |. De krysses av underveis, så hvert steg skal være lett å se om er gjort.', '- Ikke bruk semikolon eller linjeskift i beskrivelsen eller gjøremålene.'")
R("'- Radene til en person gjøres i den rekkefølgen de står. Den neste starter rett etter den forrige, uten pauser.',","'- Radene til en person gjøres i den rekkefølgen de står. Den neste starter rett etter den forrige, uten pauser.', '- gj\\u00f8rem\\u00e5l er stegene i oppgaven, skilt med |. [x] foran betyr at steget er gjort.',")
R("'id;oppgave;person;dager;avhengig_av;beskrivelse;ferdig;frist'","'id;oppgave;person;dager;avhengig_av;beskrivelse;gj\\u00f8rem\\u00e5l;ferdig;frist'")
R("q(t.desc), t.done ? 'ja'","q(t.desc), q((t.sjekk || []).map((x) => (x.ok ? '[x] ' : '') + x.t.replace(/\\|/g, '/')).join('|')), t.done ? 'ja'")
# eksempelet
R("sjekk: x[0] === 'f' ? [{ t: 'Frilegemediagram', ok: true }, { t: 'Knutepunktsmetoden', ok: true }, { t: 'Kontroll med snittmetoden', ok: false }] : [] };","sjekk: ({ f: [2, 'Frilegemediagram', 'Knutepunktsmetoden', 'Kontroll med snittmetoden'], g: [1, 'Oppriss', 'Snitt', 'Målsetting', 'Detaljer'], h: [3, 'Sveiser', 'Bolter', 'Knuteplater', 'Kontroll mot standarden'], j: [0, 'Regn for hånd', 'Sammenlign med programmet'], l: [0, 'Tabeller', 'Figurer', 'Forklar avvikene'] }[x[0]] || [0]).slice(1).map((t, k) => ({ t, ok: k < { f: 2, g: 1, h: 3 }[x[0]] })) };")
# hjelpeteksten
R("'Dobbelttrykk på det du holder på med når du er ferdig. Dobbelttrykk igjen for å angre.',","'Legg gjøremål i en oppgave, så deles blokken inn og fylles med grønt etter hvert som du krysser av.', 'Dobbelttrykk på det du holder på med når hele oppgaven er ferdig. Dobbelttrykk igjen for å angre.',")
CSS='''
:root{--gang:#cfe5d8;--gang-t:#20242c;--dl:#a3a8b0}@media screen and (prefers-color-scheme:dark){:root:not([data-m=light]){--gang:#2c4538;--gang-t:#e8eaee;--dl:#7d838e}}@media screen{:root[data-m=dark]{--gang:#2c4538;--gang-t:#e8eaee;--dl:#7d838e}}
@property --p{syntax:'<number>';inherits:true;initial-value:0}
.k-done{background:var(--green);color:var(--green-t)}.k-green{background:var(--gang);color:var(--gang-t)}
.bl,.ub{isolation:isolate;transition:--p .45s cubic-bezier(.2,.7,.3,1),background-color .2s,color .2s,opacity .16s!important}.dl:not(.k-done){background-image:linear-gradient(90deg,var(--green) calc(var(--p)*100%),transparent 0)}
.in{position:absolute;z-index:0;top:0;bottom:0;pointer-events:none;background:linear-gradient(90deg,transparent calc(100% - 1px),var(--dl) 0) 0 0/calc(100%/var(--n)) 100%}.k-blue .in{background-image:linear-gradient(90deg,transparent calc(100% - 1px),#86a1dc 0)}.k-done .in,.dl:not(.k-blue) .in{opacity:.75}
.bl>span{position:static}.bl{--pd:10px}.ub{--pd:6px}.ub b{display:block;position:relative;z-index:1;font-weight:600}.kb{z-index:2}
.dl:is(.k-green,.k-yellow)>b,.dl:is(.k-green,.k-yellow)>small{color:transparent;-webkit-background-clip:text;background-clip:text;background-image:linear-gradient(90deg,#fff calc(var(--p)*(100% + 2*var(--pd)) - var(--pd)),var(--tk) 0)}
#ny-gj{field-sizing:content;min-height:84px;max-height:260px}.k-green{--tk:var(--gang-t)}.k-yellow{--tk:var(--yellow-t)}
#sj{margin:0 0 -1px;border:1px solid var(--str);background:var(--flate)}#sj[hidden]{display:none}#sj-h.les{margin-top:12px}#sj-o{display:flex;justify-content:space-between;padding:6px 11px 2px;font-size:13px;line-height:17px;color:var(--dus)}
#sj .sj{align-items:stretch;gap:0;border:0;border-top:1px solid var(--lin)}#sj .sj:first-child{border-top:0}#sj .sj label{align-items:center;gap:11px;min-height:46px;padding:7px 4px 7px 11px;font-size:16px;line-height:1.3;color:var(--ink);cursor:pointer}#sj .sj label:hover{background:var(--hov)}#sj input[type=checkbox],.naa-g input{width:22px;height:22px;accent-color:var(--green)}#sj .sj.ok span{color:var(--dus)}
#sj .sj button{flex:none;width:44px;padding:0;display:grid;place-items:center;color:var(--dus);text-decoration:none}#sj .sj button:hover{color:var(--err)}#sj-f{margin:0}#sj-f input,#sj-f .b{border-width:1px 0 0;margin:0}#sj-f .b{border-left:1px solid var(--str);border-top-color:var(--str)}
.naa-g{display:flex;flex-direction:column;min-width:0;max-width:340px}.naa-g label{display:flex;align-items:center;gap:10px;min-height:34px;margin:0;font-size:15px;line-height:1.25;cursor:pointer}.naa-g small{padding-left:32px;font-size:14px;color:var(--dus)}@media(max-width:699px){.naa-g{flex:1 0 100%;max-width:none;order:2}.naa-g label{min-height:44px;font-size:16px}}
'''
i=s.rindex('</style>'); s=s[:i]+CSS+s[i:]
R("return { s: m.L[k].s, e: m.L[k].e, t: t.title,","return { s: m.L[k].s, e: m.L[k].e, t: t.title, g: gjort(t),")
R("const drawUker = () => { const m = M; html('uker',","const ukP = {}; const drawUker = () => { const m = M, for_ = Object.fromEntries([...document.querySelectorAll('#uker .dl')].map((x) => [x.dataset.u + x.closest('.uke').rowIndex + [...x.closest('.uke').parentNode.children].indexOf(x.closest('.uke')), x.style.getPropertyValue('--p')])); if (!html('uker',")
R("kb: kommentarer.filter((x) => x.oppgave === k).length }; }) })))); };","kb: kommentarer.filter((x) => x.oppgave === k).length }; }) })))) || still.matches) return; const U = [...$('uker').children]; for (const x of $('uker').querySelectorAll('.dl')) { const g = for_[x.dataset.u + undefined + U.indexOf(x.closest('.uke'))], n = x.style.getPropertyValue('--p'); if (g !== undefined && g !== n) x.animate([{ '--p': g }, { '--p': n }], { duration: 450, easing: 'ease-out' }); } };")
s=s.replace("const ukP = {}; const drawUker","const drawUker").replace("x.dataset.u + x.closest('.uke').rowIndex + [","x.dataset.u + '/' + [").replace("x.dataset.u + undefined + U","x.dataset.u + '/' + U")
