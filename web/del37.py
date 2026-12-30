# --- v14: bare gruppelederen bytter plasser
R("""w.id === me && m.people.some((y) => !y.tatt) ? ' <button type="button" class="b" id="p-bytt" style="float:right">Bytt person</button>' : ''""","''") if s.count("w.id === me && m.people.some((y) => !y.tatt) ? ' <button type=\"button\" class=\"b\" id=\"p-bytt\" style=\"float:right\">Bytt person</button>' : ''")==1 else None
assert 'p-bytt" style' not in s
R("$('s-g').addEventListener('click', (e) => { if (e.target.id === 'p-bytt') { choosing = true; fane = 'opp'; render(); scrollTo({ top: 0 }); } });","")
R("${ledig.length ? '<button type=\"button\" data-w=\"?\">Bytt</button>' : ''}","")
R("${kn(x) ? `<div class=\"row\" style=\"margin-top:6px\">${kn(x)}</div>` : ''}</div>`; }).join('') + members","${kn(x) || plass(x, m) ? `<div class=\"row\" style=\"margin-top:6px\">${kn(x)}${plass(x, m)}</div>` : ''}</div>`; }).join('') + members")
R("<p class=\"small\">Har ikke valgt person</p>${kn(x) ? `<div class=\"row\" style=\"margin-top:6px\">${kn(x)}</div>` : ''}</div>`","<p class=\"small\">Har ikke valgt person</p>${kn(x) || plass(x, m) ? `<div class=\"row\" style=\"margin-top:6px\">${kn(x)}${plass(x, m)}</div>` : ''}</div>`")
R("const medl = async (e) =>","""const plass = (x, m) => { const l = owner && x ? m.people.filter((w) => w.id !== x.person) : []; return l.length ? `<select class="pls" id="pl-${esc(x.id)}" data-pl="${esc(x.id)}" aria-label="Bytt plass på ${esc(x.name)}"><option value="">Bytt plass</option>${l.map((w) => `<option value="${esc(w.id)}">${w.tatt ? 'Bytt med ' + esc(w.name) : 'Flytt til ' + esc(vn(w))}</option>`).join('')}</select>` : ''; };
$('s-g').addEventListener('change', async (e) => { const id = e.target.dataset.pl, v = e.target.value; if (!id || !v) return; e.target.disabled = true; try { await chain; await rpc('plass', { kode: pid, bruker: id, person: v }); await load(); } catch (y) { note(msg(y)); } render(); });
const medl = async (e) =>""")
# --- v14: gjesten ser datolinjen og blokkene, og planen blir stående når den åpnes
R("lesL === 'eks' ? eksempel() : lesL ?","lesL === 'gj' ? gjPlan(await rpc('gjest_se', { lenke: gj.lenke })) : lesL === 'eks' ? eksempel() : lesL ?")
R("const load = async () => {","const gjPlan = (j) => { gj = { ...gj, ...j }; visGj(true); return { rev: j.rev, plan: j.plan, people: j.people, tasks: j.tasks, meetings: {}, nytt: [], finn: null, me: null, owner: false, solo: false }; };\nconst load = async () => {")
R("if (e.kode === 'ugyldig_leselenke') { lesL","if (e.kode === 'ugyldig_leselenke' || e.kode === 'ugyldig_lenke') { lesL")
R("user = null; gj = null; gjValg = null; show('gjest'); try { gj = { lenke: l, ...(await rpc('gjest_se', { lenke: l })) }; visGj(); } catch","clear(); user = null; gj = { lenke: l }; gjValg = null; show('gjest'); try { lesL = 'gj'; D = {}; pid = 'gjest'; side = 'plan'; await load(); } catch")
R("const visGj = () => {","const visGj = (stille) => {"); R("+ Ny person</button>'; render(); };\n","+ Ny person</button>'; if (!stille) render(); };\n")
R("Alle plassene er tatt. Du får en egen rad fra i dag, og kan ta over oppgaver fra de andre.","Alle plassene er tatt. Du får en egen rad.")
R("visGj(); } };\n$('gj","visGj(); } };\n$('gj") if s.count("visGj(); } };\n$('gj")==1 else None
R("$('gj-inn').onclick = () => { setInn(true); show('inn'); };","const velgRad = (w) => { if (gj.personer?.some((x) => x.id === w)) { gjValg = w; $('gj-e').textContent = ''; visGj(); } };")
R('<button type="button" class="b" id="gj-inn">Jeg har bruker</button>','')
R('<section id="gjest" class="band" hidden><form id="gj-f" style="max-width:560px"><label for="gj-n" style="margin-top:0">Hva heter du?</label><input id="gj-n" maxlength="30" autocomplete="given-name" autocapitalize="words" style="max-width:460px"><p id="gj-t" style="margin:18px 0 8px"></p>','<section id="gjest" class="band" hidden><form id="gj-f"><div><label for="gj-n" style="margin-top:0">Hva heter du?</label><input id="gj-n" maxlength="30" autocomplete="given-name" autocapitalize="words"></div><div><p id="gj-t"></p>')
R('aria-label="Personer i prosjektet"></div><div class="row"><button class="b p" id="gj-ok">','aria-label="Personer i prosjektet"></div></div><div class="row"><button class="b p" id="gj-ok">')
# Selve innmeldingen: samme side, samme blokker. Bare det rundt skifter
R("ls.set('g-' + l, JSON.stringify(user)); note(''); open(user.kode); }","ls.set('g-' + l, JSON.stringify(user)); note(''); await glidInn(user.kode); }")
R("$('gj-f').onsubmit = ","""const glidInn = async (k) => {
  const v = () => (uk() ? $('uker') : $('box')), y0 = v().getBoundingClientRect().top; lesL = null; pid = k; scrolled = k; me = gjValg === '+' ? null : gjValg; history.replaceState(null, '', '#' + k);
  try { await load(); } catch (e) { note(msg(e)); return; }
  const dy = y0 - v().getBoundingClientRect().top; if (still.matches) return; if (dy) v().animate([{ transform: `translateY(${dy}px)` }, { transform: 'none' }], { duration: 420, easing: 'cubic-bezier(.2,.7,.2,1)' });
  for (const e of [document.querySelector('.verk'), $('naa'), $('ikke'), $('fin'), $('nytt'), $('hj-b'), $('ar')]) e?.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 420, easing: 'ease-out' });
};
$('gj-f').onsubmit = """)
R("if (/person|ledig/.test(x.kode)) try { gj = { ...gj, ...(await rpc('gjest_se', { lenke: gj.lenke })) }; visGj(); } catch {}","if (/person|ledig/.test(x.kode)) refresh();")
R("$('gjest').hidden = side !== 'gjest';","const vg = p && lesL === 'gj'; $('gjest').hidden = !vg; document.body.classList.toggle('gjv', vg);")
R("$('hjem').hidden = lesL ? lesL !== 'eks' :","$('hjem').hidden = lesL ? lesL !== 'eks' && lesL !== 'gj' :"); R("$('hjem').textContent = lesL ? 'Tilbake' :","$('hjem').textContent = lesL === 'gj' ? 'Jeg har bruker' : lesL ? 'Tilbake' :")
R("note(''); if (lesL) { clear();","note(''); if (lesL === 'gj') { setInn(true); show('inn'); return; } if (lesL) { clear();")
R("  const ledig = m.people.filter((w) => !w.tatt), jeg","  if (lesL === 'gj') $('sum').textContent = 'Du er invitert til å være med i prosjektet.';\n  const ledig = m.people.filter((w) => !w.tatt), jeg")
R("const trykkBl = (id) => { if (skip) return;","const trykkBl = (id) => { if (skip) return; if (lesL === 'gj') { velgRad(M.T[id].who); return; }")
R("w = M.people[k]; if (w) lukeTrykk(","w = M.people[k]; if (w && lesL === 'gj') velgRad(w.id); else if (w) lukeTrykk(")
R("const r = l.getBoundingClientRect(); lukeTrykk(","if (lesL === 'gj') { velgRad(l.dataset.p); return; } const r = l.getBoundingClientRect(); lukeTrykk(")
R("(movable(m, id) ? ' can' : '')","(movable(m, id) ? ' can' : '') + (lesL === 'gj' && gjValg && t.who !== gjValg ? ' svak' : '')")
R("html('bort', fdag ? '' : ","html('bort', fdag ? '' : (lesL === 'gj' && gjValg && m.people.some((w) => w.id === gjValg) ? `<div class=\"vrad\" style=\"left:0;width:${W}px;top:${m.people.findIndex((w) => w.id === gjValg) * G.pitch + bh}px;height:${G.pitch}px\"></div>` : '') + ")
R("eg: w.id === me, navn: navnH(w)","eg: w.id === me || (lesL === 'gj' && w.id === gjValg), svak: lesL === 'gj' && gjValg && w.id !== gjValg, navn: navnH(w)")
R("""<div class="ul" data-p=""","""<div class="ul${r.svak ? ' svak' : ''}" data-p=""")
R("(m.mp || []).filter((x) => x.i >= a0","(m.mp || []).filter((x) => x.t && x.i >= a0")
i=s.rindex('</style>'); s=s[:i]+""".pls{width:auto;max-width:100%}#gjest{min-height:168px}@media(max-width:699px){#gjest{min-height:330px}}
#gj-f{display:grid;grid-template-columns:minmax(200px,280px) minmax(0,1fr) auto;gap:8px 28px;align-items:start}#gj-t{margin:0 0 8px;font-weight:600}#gj-p{margin:0}#gj-f .row{margin:0;align-self:end}#gj-e{grid-column:1/-1;margin:0!important}#gj-e:empty{display:none}@media(max-width:699px){#gj-f{grid-template-columns:minmax(0,1fr)}}
.gjv .verk,.gjv #hj-b,.gjv .hintb{display:none!important}.gjv .bl,.gjv .ub{cursor:pointer}#bort>div.vrad:not(.mp){background:rgba(var(--ar),.1)}.ul.svak .ub{opacity:.45}.gjv .bl.svak{opacity:.45}.gjv .bl{transition:opacity .2s}
"""+s[i:]
