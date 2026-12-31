# --- v30: Én studieplass for hver enkelt, der gruppeprosjekter er noe man kobler på. Fanen «Felles» viser ansvar, beskjeder, lenker og møter
R('<button type="button" data-s="0" aria-pressed="true">For en gruppe</button><button type="button" data-s="1" aria-pressed="false">Bare for meg</button>','<button type="button" data-s="1" aria-pressed="true">Bare for meg</button><button type="button" data-s="0" aria-pressed="false">For en gruppe</button>')
R("$('helg').checked = true; setType(false);","$('helg').checked = true; typeV = false; setType(true);")
R("setType(false); setInn(","setType(true); setInn(")
R("const b = e.target.closest('[data-s]'); if (b) setType(","const b = e.target.closest('[data-s]'); if (b) typeV = true; if (b) setType(")
# Har filen flere personer, er det et gruppeprosjekt. Da slipper man å velge
R("const read = (t) => { raa = t; imp = null;","let typeV = false; const read = (t) => { raa = t; imp = null; if (alene && !typeV && t.trim() && !erListe(t)) { const q = u.parse(t, false).plan; if (q && Object.keys(q.order).length > 1) { setType(false); return; } }")
R("'Planlegg gruppeoppgaver sammen.'","'Alt studiearbeidet ditt på ett sted.'")
R('<meta name="description" content="Planlegg gruppeoppgaver sammen. Hver person har en tidslinje med oppgaver som klosser.">','<meta name="description" content="Alt studiearbeidet ditt på ett sted: timeplan, oppgaver, notater og repetisjon. Gruppeprosjekter gjør dere sammen.">')
R('<meta property="og:description" content="Planlegg gruppeoppgaver sammen.">','<meta property="og:description" content="Alt studiearbeidet ditt på ett sted.">')
R('<dt>Alle ser hvem som venter på hvem</dt><dd>Pilene viser hva som må være ferdig først, og hva som ikke går opp.</dd>','<dt>Fagene samler alt</dt><dd>Timeplan, oppgaver, notater og repetisjon finner hverandre på emnekoden.</dd>')
R('<dd>Blir noe forsinket, ser dere med en gang når alt trolig er ferdig.</dd>','<dd>Blir noe forsinket, ser du med en gang når alt trolig er ferdig.</dd>')
R('<dt>Gruppa blir med via en lenke</dt><dd>De andre trenger ikke lage bruker.</dd>','<dt>Gruppeoppgaver gjør dere sammen</dt><dd>Send en lenke. De andre trenger ikke lage bruker, og din del ligger sammen med resten av studiet ditt.</dd>')
# Oppgavepanelet
R("else if (location.hash === '#' + n) scrollTo({ top: 0 });","else if (location.hash === '#' + n) { if (n.startsWith('fag')) route(); }")
R("${lesL ? '' : slakkT(m, sel)}`;","${lesL ? '' : slakkT(m, sel)}`;")
R("${solo ? '' : B('fast', t.fast ? 'Kommet videre' : 'Jeg står fast')}","${solo ? '' : B('fast', t.fast ? 'Kommet videre' : 'Jeg står fast')}${kanLes(m, sel) ? B('les', 'Be om gjennomlesing') : ''}")
R("else if (a === 'fast') commit(","else if (a === 'les') beLes(sel); else if (a === 'fast') commit(")
R("${lesL ? '' : slakkT(m, sel)}`;","${lesL ? '' : slakkT(m, sel)}`;")
# Felles erstatter sammenligningen av hvor mye hver har igjen
R("const F = [['opp', 'Oppgaver'],","const F = [['opp', 'Oppgaver'], ...(solo || lesL ? [] : [['fel', 'Felles']]),")
R("$('gjm').hidden = fane !== 'gjm';","$('gjm').hidden = fane !== 'gjm'; $('fel').hidden = fane !== 'fel';")
R("drawHva(m); if (fane === 'gjm') drawGjm();","drawHva(m); if (fane === 'gjm') drawGjm(); drawFelles(m);")
a=s.index("const drawFord = (m) =>"); b=s.index("\n",a)
s=s[:a]+"""const drawFord = (m) => { $('ford').hidden = solo; if (solo) return; html('ford-v', `<div class="row" style="margin-top:22px">${leder(m) && !lesL ? '<button type="button" class="b" data-fo="ford">Fordel på nytt</button>' : ''}<button type="button" class="b" data-fo="kopi">Kopier status</button><button type="button" class="b" data-fo="bid">Bidragsoversikt</button><span role="status" id="fo-s" class="small"></span></div>`); };"""+s[b:]
R("${f.length} av ${l.length} oppgaver ferdig, ${dg(n)} planlagt arbeid i de ferdige.","${f.length} av ${l.length} oppgaver ferdig.")
R('<section id="gru" class="band" hidden>','<section id="fel" class="band" aria-label="Felles" hidden><div class="grid"><div><h2>Beskjeder</h2><form id="fel-f"><div class="fe"><label for="fel-t">Til hele gruppa</label><textarea id="fel-t" rows="3" maxlength="1000"></textarea></div><div class="row"><button class="b p">Send</button><span class="err" id="fel-e" role="alert"></span></div></form><div id="fel-b"></div></div><div><h2>Hvem gjør hva</h2><div id="fel-h"></div><h2>Møter</h2><div class="gjb"><div id="fel-m"></div><button type="button" class="nl" id="fel-mk">Sett opp eller åpne møter</button></div><h2>Lenker og filer</h2><div class="gjb" id="fel-l"></div></div></div></section>\n<section id="gru" class="band" hidden>')
# Sidemenyen har prosjektene, og fagsiden kan starte et nytt
R('aria-label="Fag"></div><button type="button" data-n="nytt">','aria-label="Fag"></div><div id="sm-p" role="group" aria-label="Prosjekter"></div><button type="button" data-n="nytt">')
R('<div id="fg-ol"></div></div>','<div id="fg-ol"></div><button type="button" class="nl" id="fg-np">Nytt prosjekt i faget</button></div>')
R("!gjest ? 'Alle prosjekter' :","!gjest ? 'I dag' :")
R('id="hjem" hidden>Alle prosjekter</button>','id="hjem" hidden>I dag</button>')
CSS='''
.sm #meny,.sm #meny[hidden]{box-shadow:none}.sm #meny #sm-o .b{border:1px solid var(--str);background:var(--flate);min-height:42px;justify-content:center}.dgk{display:flex;flex-direction:column;justify-content:flex-start}#dg-e[hidden]+.gjb{margin-top:0}#fel-l a{color:inherit;text-underline-offset:3px}@media(hover:hover){.b.p:hover,.b.p#qf:hover{background:var(--ink);border-color:var(--ink);color:var(--bg);opacity:.88}}
#sm-p h2{margin:14px 0 2px;padding:0 10px;font-size:16px}#sm-p button{display:flex;align-items:center;gap:8px}#sm-p b{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:500}#sm-p small{flex:none;font-size:13px;font-weight:400;color:var(--dus)}#fel h2:not(:first-child){margin-top:28px}#fel-b{margin-top:18px}#fel .km{padding:12px 0;border-top:1px solid var(--lin)}#fel .km .pl-k{display:block;padding:2px 0;border:0;background:none;color:var(--dus);font:inherit;font-size:15px;text-decoration:underline;text-underline-offset:3px;cursor:pointer}#fel .gjb>.nl:first-child,#fel .gjb>div:first-child>.nl:first-child{border-top:0}#fel .lk{text-align:left}#fel-mk,#fg-np{text-decoration:underline;text-underline-offset:3px}
@media(max-width:1099px){#sm-p{display:none}}@media screen and (min-width:1100px){.sm #meny button{flex:none;min-height:42px;padding:0 10px}.sm #sm-p{margin-bottom:10px}}
'''
i=s.rindex('</style>'); s=s[:i]+CSS+s[i:]
