# --- v14: kvarter i tidsvalget, grå områder går tilbake til planen, møter på Oppgaver-fanen
# 1. Kvarter. Svarene er alltid lagret som 48 kvarter per dag; nå er rutene det også
R("const TH = 40, THO = 12 * TH + 14;","const TH = matchMedia('(hover: hover)').matches ? 56 : 80, THO = 12 * TH + 14; document.documentElement.style.setProperty('--th', TH + 'px');")
R("const time = (t, h) => !!t && t.slice(h * 4, h * 4 + 4) === '1111';","const kvart = (t, i) => t?.[i] === '1';")
R("""${Array.from({ length: 12 }, (_, h) => `<button type="button" class="th" data-h="${h}" tabindex="${n || h ? -1 : 0}" aria-label="${esc(langdag(k.d))}, kl. ${8 + h} til ${9 + h}\"""","""${Array.from({ length: 48 }, (_, h) => `<button type="button" class="th${h % 4 ? ' kv' : ''}" data-h="${h}" tabindex="${n || h ? -1 : 0}" aria-label="${esc(langdag(k.d))}, kl. ${kl(h)} til ${kl(h + 1)}\"""")
R("""`<div class="tx" style="left:${k.x}px;width:${k.w}px"></div>`""","""`<div class="tx" title="Tilbake til oppgavene" style="left:${k.x}px;width:${k.w}px"></div>`""")
R("for (let h = 0; h < 12; h++) { const q = el.children[h], ja = time(t[d], h), k = Math.min(...c.slice(h * 4, h * 4 + 4));","for (let h = 0; h < 48; h++) { const q = el.children[h], ja = kvart(t[d], h), k = c[h];")
R("s.textContent = k || '';","s.textContent = k && (!h || c[h - 1] !== k) ? k : '';")
R("Tallet i ruten er hvor mange som kan. Pek på en time for å se hvem.","Hver rute er et kvarter. Tallet er hvor mange som kan. Pek på en rute for å se hvem.")
R("[[30, '30 minutter'],","[[15, '15 minutter'], [30, '30 minutter'],")
R("filter((x) => time(x.tider[d], h)).map((x) => x.name), nei = f.svar.filter((x) => x.tider[d] && !time(x.tider[d], h))","filter((x) => kvart(x.tider[d], h)).map((x) => x.name), nei = f.svar.filter((x) => x.tider[d] && !kvart(x.tider[d], h))")
R("' kl. ' + (8 + h) + ' til ' + (9 + h) + ': '","' kl. ' + kl(h) + ' til ' + kl(h + 1) + ': '")
R("Math.min(11, Math.floor((e.clientY - T[0].getBoundingClientRect().top) / TH))","Math.min(47, Math.floor((e.clientY - T[0].getBoundingClientRect().top) / (TH / 4)))")
R("t[d] = x.slice(0, i * 4) + v.repeat((j - i + 1) * 4) + x.slice((j + 1) * 4); }","t[d] = x.slice(0, i) + v.repeat(j - i + 1) + x.slice(j + 1); }")
R("hvem(dager[k], h); tegn(); };","hvem(dager[k], h); tegn(); visValg(k, i, j); };\n// Klokkeslettene for det du drar over, rett ved ruten\nconst visValg = (k, i, j) => { if (!maler) return; const { host } = maler, td = host.querySelectorAll('.td')[k]; let e = host.querySelector('.tv'); if (!e) { e = document.createElement('div'); e.className = 'tv'; e.setAttribute('aria-hidden', 'true'); host.append(e); } e.textContent = kl(i) + ' til ' + kl(j + 1); e.style.left = td.offsetLeft + td.offsetWidth / 2 + 'px'; e.style.top = (i * TH / 4 > 26 ? i * TH / 4 - 28 : (j + 1) * TH / 4 + 4) + 'px'; };")
R("v: time(t[dager[k0]], h0) ? '0' : '1' }","v: kvart(t[dager[k0]], h0) ? '0' : '1' }")
R("t = megT(f); maler = null;","t = megT(f); maler.host.querySelector('.tv')?.remove(); maler = null;")
R("Array.from({ length: 12 }, (_, h) => { const a = new Date(o.getFullYear(), o.getMonth(), o.getDate(), 8 + h), z = new Date(+a + 36e5); return (l.some(([p, q]) => p < z && q > a) ? '0' : '1').repeat(4); })","Array.from({ length: 48 }, (_, h) => { const a = new Date(o.getFullYear(), o.getMonth(), o.getDate(), 8, h * 15), z = new Date(+a + 9e5); return l.some(([p, q]) => p < z && q > a) ? '0' : '1'; })")
R("Trykk eller dra over timene du kan, gjerne over flere dager.","Dra over tidene du kan, gjerne over flere dager. Hver rute er et kvarter.")
R("Når kan du selv? Trykk eller dra over timene.","Når kan du selv? Dra over tidene. Hver rute er et kvarter.")
R("Timene er fylt ut fra kalenderen din.","Tidene er fylt ut fra kalenderen din.")
# 2. Trykk utenfor dagene man kan velge, går tilbake til planen. Et drag som slutter der, teller ikke
R("$('days').onclick = (e) => {","""let uteNed = false; $('cv').addEventListener('pointerdown', (e) => { uteNed = !!fdag && !e.target.closest('.td,.fd'); });
$('cv').addEventListener('click', (e) => { if (fdag && side === 'plan' && uteNed && !e.target.closest('.td,.fd')) visTid(false); uteNed = false; });
$('days').onclick = (e) => {""")
# 3. Møter i panelet på Oppgaver
i=s.index('<section id="mo" class="band" hidden>'); j=s.index('</section>',i)+10; s=s[:i]+s[j:]
R('<section id="sel" aria-label="Valgt oppgave"></section>','''<section id="mo" hidden><h2>Møter</h2><div class="row" style="margin-top:0"><button type="button" class="b" id="mn-v" aria-expanded="false" aria-controls="m-n">Velg tid selv</button><button type="button" class="b" id="kf-a" aria-expanded="false" aria-controls="kf">Finn tid sammen</button></div>
<form id="m-n" hidden><h3>Nytt møte</h3><label for="mn-t">Tema</label><input id="mn-t" maxlength="80" autocomplete="off"><div class="two"><div><label for="mn-a">Dato og klokkeslett</label><tid-felt id="mn-a" ></tid-felt></div><div><label for="mn-m">Minutter</label><input id="mn-m" type="number" min="5" max="1440" value="60"></div></div><label for="mn-p">Sted eller møtelenke</label><input id="mn-p" maxlength="200" autocomplete="off"><div class="row"><button class="b p">Legg til møtet</button><span class="err" id="mn-e" role="alert"></span></div></form>
<div id="kf-v"><form id="kf" hidden><h3>Finn tid sammen</h3><p class="small">Gruppa merker når de kan, og du får forslag til beste tid.</p><label for="kf-t">Tema</label><input id="kf-t" maxlength="80" autocomplete="off"><div class="two" style="grid-template-columns:1fr 1fr"><div><label for="kf-f">Fra dag</label><dato-felt id="kf-f" ></dato-felt></div><div><label for="kf-s">Til dag</label><dato-felt id="kf-s" ></dato-felt></div></div><div class="row"><button class="b p">Spør gruppa</button><span class="err" id="kf-e" role="alert"></span></div></form></div>
<div id="m-l"></div><div id="m-v"></div><div id="m-i"></div></section><section id="sel" aria-label="Valgt oppgave"></section>''')
R('<button type="button" class="b p" id="ny-k">','<button type="button" class="b" id="mote-k">Sett opp møte</button><button type="button" class="b p" id="ny-k">')
R("...(solo || lesL ? [] : [['mote', 'Møter']]), ","")
R("$('mo').hidden = fane !== 'mote';","")
R("const tl = fane === 'opp' || (fane === 'mote' && !!finn), aapen","const tl = fane === 'opp', aapen")
R("if (ark === 'opp' && !D['tasks/' + sel]) ark = null;","if ((ark === 'opp' && !D['tasks/' + sel]) || (ark === 'mote' && (solo || lesL))) ark = null;")
R("$('sok').hidden = a !== 'sok';","$('sok').hidden = a !== 'sok'; $('mo').hidden = a !== 'mote'; $('mote-k').hidden = solo || !!lesL; $('mote-k').textContent = col('meetings').length ? 'Møter' : 'Sett opp møte'; $('ark').setAttribute('aria-label', a === 'mote' ? 'Møter' : a === 'sok' ? 'Søk' : 'Oppgave');")
R("if (fane !== 'opp' && fane !== 'mote') $('fin').hidden = true;","if (fane !== 'opp') $('fin').hidden = true;")
R("const visArk = (v) => { clearTimeout(arkT);","const visArk = (v) => { clearTimeout(arkT); if (ark === 'mote') nlagre();")
R("else if (v === 'sok') $('sok-t').focus({ preventScroll: true });","else if (v === 'mote') { if (msel) $('m-v').scrollIntoView({ block: 'nearest' }); } else if (v === 'sok') $('sok-t').focus({ preventScroll: true });")
R("$('mn-v').onclick = () => { const v = $('m-n').hidden;","$('mote-k').onclick = () => { if (ark === 'mote') { visArk(null); return; } msel = null; inv = null; mdel = false; const tomt = !col('meetings').length && !finn; for (const [f, k] of [['m-n', 'mn-v'], ['kf', 'kf-a']]) { $(f).hidden = true; $(k).setAttribute('aria-expanded', 'false'); } visArk('mote'); if (tomt) $('kf-a').focus({ preventScroll: true }); };\nconst visMote = (id) => { if (!D['meetings/' + id]) return; nlagre(); msel = id; inv = null; mdel = false; visArk('mote'); $('m-v').scrollIntoView({ block: 'start' }); };\n$('mn-v').onclick = () => { const v = $('m-n').hidden; $('kf').hidden = true; $('kf-a').setAttribute('aria-expanded', 'false');")
R("$('kf-a').onclick = () => { const v = $('kf').hidden;","$('kf-a').onclick = () => { const v = $('kf').hidden; $('m-n').hidden = true; $('mn-v').setAttribute('aria-expanded', 'false');")
R("$('kf').reset(); $('kf').hidden = true; await load();","$('kf').reset(); $('kf').hidden = true; $('kf-a').setAttribute('aria-expanded', 'false'); ark = null; await load();")
R("inv = null; fane = 'mote'; setMeet(","inv = null; fane = 'opp'; ark = 'mote'; setMeet(")
R("""`Trykk på en gul dag i datolinjen og merk når du kan. ${igjen""","""`${uk() ? 'Merk når du kan.' : 'Trykk på en gul dag i datolinjen og merk når du kan.'} ${igjen""")
R("'<p>Trykk på et møte for å skrive referat eller invitere.</p>'","''")
R("'<p style=\"margin-bottom:22px\">Ingen møter ennå.</p>'","'<p style=\"margin-top:16px\">Ingen møter ennå.</p>'")
# Møtene i tidslinjen, ukevisningen og «akkurat nå»
R("mp: (p.milepaeler || []).map((x) => ({ ...x, i: idx(u.iso(x.d)) })),","mp: (p.milepaeler || []).map((x) => ({ ...x, i: idx(u.iso(x.d)) })), mt: Object.keys(S).filter((k) => k.startsWith('meetings/')).map((k) => ({ id: k.slice(9), t: S[k].title, d: S[k].at.slice(0, 10), at: S[k].at, i: idx(u.iso(S[k].at.slice(0, 10))) })).sort((a, b) => (a.at < b.at ? -1 : 1)),")
R("const mp = fdag ? [] : m.mp.filter((x) => x.i >= 0 && x.i < 400);","const mp = fdag ? [] : [...m.mp.map((x) => ({ ...x, p: x.i + 1 })), ...(solo ? [] : m.mt.map((x) => ({ ...x, p: x.i + 0.5 })))].filter((x) => x.i >= 0 && x.i < 400).sort((a, b) => a.p - b.p);")
R("const v = pad + (x.i + 1) * d, n = mp[i + 1]; return `<div","const v = pad + x.p * d, n = mp[i + 1]; if (x.id) return `<button type=\"button\" class=\"mt\" data-mt=\"${esc(x.id)}\" style=\"left:${v - 7}px;max-width:${n ? Math.max(18, (n.p - x.p) * d - 6) : Math.max(60, W - v - 8)}px\" aria-label=\"Møte: ${esc(x.t)}, ${mtid(x)}\" title=\"${esc(x.t)}, ${mtid(x)}\"><i></i><b>${esc(x.t)}</b></button>`; return `<div")
R("Math.max(20, (n.i - x.i) * d - 18)","Math.max(20, (n.p - x.p) * d - 18)")
R("#bort\">","#bort\">") if s.count("#bort\">")==1 else None
R("    { const q = (m.mp || []).filter((x) => x.i >= a0 && x.i < a0 + n);","    { const q = (solo ? [] : m.mt || []).filter((x) => x.i >= a0 && x.i < a0 + n); if (q.length) s += `<div class=\"un\">Møte</div><div class=\"um\">${q.map((x) => `<button type=\"button\" data-mt=\"${esc(x.id)}\">${esc(x.t)}, ${mtid(x)}</button>`).join('')}</div>`; }\n    { const q = (m.mp || []).filter((x) => x.i >= a0 && x.i < a0 + n);")
R("${nesteMp(m)}","${nesteMp(m)}${nesteMt()}")
R("nesteMp = (m) => {","nesteMt = () => { const x = solo ? null : col('meetings').filter((q) => +mslutt(q) >= Date.now()).sort((a, b) => (a.at < b.at ? -1 : 1))[0]; return x ? `<p><strong>Neste møte</strong> <button type=\"button\" class=\"lk\" data-mt=\"${esc(x.id)}\">${esc(x.title)}</button>, ${mtid(x)}</p>` : ''; }, nesteMp = (m) => {")
R("// Søk og filter\n","document.addEventListener('click', (e) => { const k = e.target.closest?.('[data-mt]')?.dataset.mt; if (k && side === 'plan') visMote(k); });\n// Søk og filter\n")
css="""
.tim{height:calc(var(--th)*12 + 14px)}.tx,.td{height:calc(var(--th)*12)}.tl{height:calc(var(--th)*12)}.tl>div{height:calc(var(--th)*12 + 12px)}.tx{cursor:pointer}.th{height:calc(var(--th)/4);border-top:2px solid var(--bg)}.th.kv{border-top:1px solid rgba(var(--ir),.13)}.th i{line-height:calc(var(--th)/4 - 1px);font-size:11px}.th.ja.kv{border-top-color:rgba(255,255,255,.35)}
.tv{position:absolute;z-index:5;transform:translateX(-50%);padding:0 8px;border-radius:var(--r);background:var(--ink);color:var(--bg);font-size:14px;font-weight:600;line-height:24px;white-space:nowrap;pointer-events:none}
.cv.bare .days,.cv.bare{cursor:pointer}.cv.bare .td{cursor:auto}
#bort{pointer-events:none}.mt{position:absolute;top:58px;z-index:4;display:flex;gap:5px;align-items:center;height:24px;padding:0;border:0;background:none;color:var(--ink);cursor:pointer;pointer-events:auto}.mt i{flex:none;width:14px;height:14px;border:3px solid var(--acc);border-radius:50%;background:var(--flate)}.mt b{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:14px;font-weight:600}.mt:hover b{text-decoration:underline}
.um button{display:block;padding:2px 0;min-height:26px;border:0;background:none;color:var(--acc);font:inherit;font-weight:600;text-align:left;text-decoration:underline;cursor:pointer}
#mo form{margin-top:18px;padding-bottom:18px;border-bottom:1px solid var(--lin)}#mo .ml{margin:18px 0 22px}#mo .ml button{padding:9px 12px 10px}#mo .ml b{font-size:16px}#mo .ml span{font-size:14px}#m-v:not(:empty){padding-top:14px;border-top:1px solid var(--lin)}
"""
i=s.rindex('</style>'); s=s[:i]+css+s[i:]
