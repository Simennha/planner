# --- v19: fanen «Gjøremål» på soloprosjekter: løse gjøremål, og gjøremålene fra hver oppgave
R('<section id="gru" class="band" hidden>','<section id="gjm" class="band" aria-label="Gjøremål" hidden><div class="gjk"><div class="gjb"><p class="gjo"><span>Uten oppgave</span><span id="gjm-n"></span></p><div id="gjm-l"></div><form id="gjm-f"><div class="lenke"><input id="gjm-t" maxlength="120" autocomplete="off" enterkeyhint="enter" aria-label="Nytt gjøremål" placeholder="Nytt gjøremål"><button class="b">Legg til</button></div></form></div><div class="row" id="gjm-r"><button type="button" class="b" id="gjm-x">Fjern de avkryssede</button></div></div><div class="gjk" id="gjm-o"></div></section>\n<section id="gru" class="band" hidden>')
R("const F = [['opp', 'Oppgaver'], ...(lesL ?","const F = [['opp', 'Oppgaver'], ...(solo && owner && !lesL ? [['gjm', 'Gjøremål']] : []), ...(lesL ?")
R("$('gru').hidden = fane !== 'gru';","$('gru').hidden = fane !== 'gru'; $('gjm').hidden = fane !== 'gjm';")
R("if (fane === 'gru') { drawLese(); drawHist(); }","if (fane === 'gru') { drawLese(); drawHist(); } if (fane === 'gjm') drawGjm();")
R("if (p === 'plan') return 'Prosjektet er endret.';","if (p === 'plan') return JSON.stringify(o?.gjoremal || []) !== JSON.stringify(d?.gjoremal || []) ? 'Gjøremålene er endret.' : 'Prosjektet er endret.';")
R("const drawSel = () => {","""const KRY = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
const drawGjm = () => {
  const m = M, l = m.p.gjoremal || [], id = $('gjm').contains(document.activeElement) ? document.activeElement.id : '';
  const rad = (x, i, k, fjern) => `<div class="sj${x.ok ? ' ok' : ''}"><label><input type="checkbox" id="gj-${k}-${i}" data-gk="${esc(k)}" data-gi="${i}"${x.ok ? ' checked' : ''}><span>${lenk(x.t)}</span></label>${fjern ? `<button type="button" data-gx="${i}" aria-label="Fjern ${esc(x.t)}">${KRY}</button>` : ''}</div>`;
  $('gjm-n').textContent = l.length ? l.filter((x) => x.ok).length + ' av ' + l.length : ''; $('gjm-r').hidden = !l.some((x) => x.ok); $('gjm-f').hidden = l.length >= 200;
  html('gjm-l', l.map((x, i) => rad(x, i, '', true)).join(''));
  const alle_ = Object.keys(m.L).filter((k) => m.T[k].sjekk?.length).sort((a, b) => m.L[a].s - m.L[b].s), gr = (k) => { const t = m.T[k], [a, n] = gjort(t); return `<div class="gjb"><button type="button" class="gjo" data-go="${esc(k)}"><b>${esc(t.title)}</b><span>${a} av ${n}</span></button>${t.sjekk.map((x, i) => rad(x, i, k, false)).join('')}</div>`; }, aapne = alle_.filter((k) => !m.T[k].done), ferd = alle_.filter((k) => m.T[k].done);
  const vis = !!$('gjm-o').querySelector('details')?.open; html('gjm-o', (aapne.map(gr).join('') || '<p>Gjøremål du legger inn i en oppgave, vises også her.</p>') + (ferd.length ? `<details${vis ? ' open' : ''}><summary>Ferdige oppgaver (${ferd.length})</summary>${ferd.map(gr).join('')}</details>` : ''));
  if (id && $(id) && document.activeElement !== $(id)) $(id).focus({ preventScroll: true });
};
const setGjm = (l) => commit([['plan', { ...P(), gjoremal: l }]]);
const nyeGjm = (v) => { const l = P().gjoremal || [], n = linjer(v).slice(0, 200 - l.length); if (n.length) setGjm([...l, ...n]); };
$('gjm').onchange = (e) => { const { gk: k, gi: i } = e.target.dataset; if (i === undefined) return; if (k) kryss(k, +i, e.target.checked); else setGjm(P().gjoremal.map((x, n) => (n === +i ? { ...x, ok: e.target.checked } : x))); };
$('gjm').onclick = (e) => { const x = e.target.closest('[data-gx]'), o = e.target.closest('[data-go]'); if (x) setGjm(P().gjoremal.filter((_, n) => n !== +x.dataset.gx)); else if (o) { sel = o.dataset.go; visArk('opp'); } else if (e.target.id === 'gjm-x') setGjm(P().gjoremal.filter((q) => !q.ok)); };
$('gjm-f').onsubmit = (e) => { e.preventDefault(); const v = $('gjm-t').value; $('gjm-t').value = ''; nyeGjm(v); $('gjm-t').focus(); };
$('gjm-t').onpaste = (e) => { const v = e.clipboardData?.getData('text') || ''; if (!/\\n/.test(v.trim())) return; e.preventDefault(); nyeGjm($('gjm-t').value + v); $('gjm-t').value = ''; };
const drawSel = () => {""")
CSS='''
#gjm:not([hidden]){display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 32px;align-items:start;max-width:1120px}@media(max-width:899px){#gjm:not([hidden]){grid-template-columns:minmax(0,1fr)}}
.gjk{min-width:0}.gjb{border:1px solid var(--str);background:var(--flate)}.gjb+.gjb{margin-top:14px}#gjm details{margin-top:16px}#gjm summary{min-height:44px;display:flex;align-items:center;cursor:pointer;font-weight:600}
.gjo{display:flex;justify-content:space-between;align-items:center;gap:12px;width:100%;min-height:44px;margin:0;padding:6px 11px;border:0;background:none;color:var(--dus);font:inherit;font-size:14px;text-align:left}p.gjo{font-size:16px;font-weight:600;color:var(--ink)}p.gjo span+span{font-size:14px;font-weight:400;color:var(--dus)}.gjo b{font-size:16px;color:var(--ink);overflow-wrap:anywhere}button.gjo{cursor:pointer}button.gjo:hover{background:var(--hov)}button.gjo:hover b{text-decoration:underline;text-underline-offset:3px}.gjo span{flex:none}
.gjb .sj{display:flex;align-items:stretch;gap:0;margin:0;padding:0;border:0;border-top:1px solid var(--lin)}.gjb .sj label{flex:1;min-width:0;display:flex;align-items:center;gap:11px;min-height:46px;margin:0;padding:7px 4px 7px 11px;font-size:16px;font-weight:400;line-height:1.3;color:var(--ink);cursor:pointer;overflow-wrap:anywhere}.gjb .sj label:hover{background:var(--hov)}.gjb .sj input{flex:none;width:22px;height:22px;min-height:0;margin:0;accent-color:var(--green)}.gjb .sj.ok span{color:var(--dus);text-decoration:line-through}
.gjb .sj button{flex:none;width:44px;padding:0;border:0;background:none;display:grid;place-items:center;color:var(--dus);cursor:pointer}.gjb .sj button:hover{color:var(--err)}#gjm-f{margin:0}#gjm-f input,#gjm-f .b{margin:0;border-width:1px 0 0}#gjm-f .b{border-left-width:1px}#gjm-r{margin-top:12px}
'''
i=s.rindex('</style>'); s=s[:i]+CSS+s[i:]
