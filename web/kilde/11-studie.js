// Kort, kortstokker og fokusøkter (slaget heter «tre» i databasen) ligger på enheten, og sendes i bakgrunnen. Fag og notater fra før blir liggende i databasen, men vises ikke
const tomSt = () => ({ fag: {}, notat: {}, kort: {}, tre: {}, bunke: {} }), lesLs = (k, t) => { try { return JSON.parse(ls.get(k)) || t; } catch { return t; } };
let stu = tomSt(), stKo = {}, stKlar = false, stSender = false, stT = 0, stEn = false, rep = {}, stHentet = false;
const stLagreLokalt = () => { ls.set('c-studie', JSON.stringify(stu)); ls.set('c-stko', JSON.stringify(stKo)); };
const stLegg = (q, d) => { const [c, id] = q.split('/'); if (d) stu[c][id] = { ...d, rev: stu[c][id]?.rev || d.rev || 0, e: d.e || new Date().toISOString() }; else delete stu[c][id]; };
const stApneLokalt = () => { if (stKlar) return; stKlar = true; stu = { ...tomSt(), ...lesLs('c-studie', {}) }; stKo = { ...lesLs('c-stko', {}), ...stKo }; for (const q in stKo) stLegg(q, stKo[q]); stSend(); };
const stTom = () => { clearTimeout(stT); stu = tomSt(); stKo = {}; stKlar = false; rep = {}; kV = kOkt = kRed = bib = null; fokTom(); stHentet = false; };
// Siste utgave av hver ting ligger i køen, så et langt notat skrevet uten nett blir én endring
const stSend = async () => {
  clearTimeout(stT); if (stSender || !user || user.gjest) return; stSender = true; const tok = user.token;
  try { while (Object.keys(stKo).length && user?.token === tok) {
    const k = Object.keys(stKo).slice(0, stEn ? 1 : 200), sendt = k.map((q) => stKo[q]);
    try {
      const j = await rpc0('studie_lagre', { endringer: k.map((q, i) => ({ c: q.split('/')[0], id: q.split('/')[1], data: sendt[i] ? { ...sendt[i], rev: stu[q.split('/')[0]][q.split('/')[1]]?.rev || 0 } : null })) });
      if (user?.token !== tok) return;
      if (uteAv && !lagret.ko().length) { uteAv = false; if ($('note').textContent === UTE) note(''); toast('Du er på nett igjen. Alt er lagret.'); }
      k.forEach((q, i) => { if (stKo[q] === sendt[i]) delete stKo[q]; });
      for (const q in j.rev) { const [c, id] = q.split('/'); if (stu[c][id]) stu[c][id].rev = j.rev[q]; }
      stLagreLokalt();
    } catch (e) {
      if (e.kode === 'ingen_bruker') return;
      if (e.kode !== 'nett') { if (k.length > 1) { stEn = true; continue; } if (stKo[k[0]] === sendt[0]) delete stKo[k[0]]; stLagreLokalt(); note('Endringen ble ikke lagret. ' + msg(e)); continue; }
      uteAv = true; note(UTE); await venteNett();
    } } } finally { stSender = false; stEn = false; }
  if (side === 'hjem' && under === 'kort') render();
};
const stLagre = (l) => { stApneLokalt(); const for_ = l.map(([q]) => { const [c, id] = q.split('/'); return [q, stu[c][id] ? { ...stu[c][id] } : null]; }); for (const [q, d] of l) { stLegg(q, d); stKo[q] = d; } stLagreLokalt(); render(); stSend(); return () => stLagre(for_); };
const hentStu = async () => { stApneLokalt(); try { const t = user.token, j = await rpc0('studie', {}); if (user?.token !== t) return; stu = { ...tomSt(), ...j }; for (const q in stKo) stLegg(q, stKo[q]); stLagreLokalt(); } catch (e) { if (e.kode === 'nett') { uteAv = true; note(UTE); } else if (e.kode !== 'ingen_bruker') note(msg(e)); } if (kOkt && !kOkt.l.length && !kOkt.n) startOkt(kV); if (side === 'hjem') render(); };

// Kortene kan skrives i Markdown, med formler i LaTeX
let ktH = false; const matte = (x, d) => { if (window.katex) return window.katex.renderToString(x, { displayMode: d, output: 'mathml', throwOnError: false }); if (!ktH) { ktH = true; const q = document.createElement('script'); q.src = '/katex.js'; q.onload = () => { if (side === 'hjem' && under === 'kort') render(); }; q.onerror = () => { ktH = false; }; document.head.append(q); } return '<code>' + esc(x) + '</code>'; };
const mdT = (t) => {
  const H = [], gjem = (h) => '\u0001' + (H.push(h) - 1) + '\u0001', blk = (h) => '\n' + gjem(h) + '\n', inl = (x) => lenk(x).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/(^|[^*\w])\*([^*\s](?:[^*]*[^*\s])?)\*(?![*\w])/g, '$1<i>$2</i>');
  t = String(t).replace(/\u0001/g, '').replace(/\r\n?/g, '\n').replace(/^```[^\n]*\n([\s\S]*?)^```[ \t]*$/gm, (_, x) => blk('<pre>' + esc(x) + '</pre>')).replace(/`([^`\n]+)`/g, (_, x) => gjem('<code>' + esc(x) + '</code>')).replace(/\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]/g, (_, a, b) => blk('<div class="fm">' + matte((a || b).trim(), true) + '</div>')).replace(/(?<![\\\w$])\$(?=\S)([^$\n]*?[^\s\\$])\$(?!\d)|\\\((.+?)\\\)/g, (_, a, b) => gjem(matte(a || b, false)));
  t = t.replace(/^[ \t]*(https:\/\/\S+)[ \t]*$/gm, (x, l) => (odVis(l) ? blk('<div>' + odRamme(l, odNavn(odUrl(l))) + '<small>' + odLenke(l, 'Åpne i OneDrive') + '</small></div>') : x));
  const ut = [], L = t.split('\n'), celler = (x) => x.trim().replace(/^\||\|$/g, '').split('|').map((c) => inl(c.trim())); let i = 0;
  while (i < L.length) { const x = L[i]; let k;
    if (!x.trim()) { i++; continue; }
    if ((k = /^(#{1,4})\s+(.*)$/.exec(x))) { const n = Math.min(4, k[1].length + 2); ut.push(`<h${n}>${inl(k[2])}</h${n}>`); i++; continue; }
    if (/^\s*(?:-{3,}|\*{3,})\s*$/.test(x)) { ut.push('<hr>'); i++; continue; }
    if (x.includes('|') && /^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|?\s*$/.test(L[i + 1] || '')) { const h = celler(x), r = []; for (i += 2; i < L.length && L[i].includes('|'); i++) r.push(celler(L[i])); ut.push(`<div class="tb"><table><tr>${h.map((c) => `<th>${c}</th>`).join('')}</tr>${r.map((q) => `<tr>${h.map((_, j) => `<td>${q[j] || ''}</td>`).join('')}</tr>`).join('')}</table></div>`); continue; }
    const re = /^(\s*)(?:[-*•]|(\d{1,3})[.)])\s+(.*)$/;
    if ((k = re.exec(x))) { const tall = !!k[2], p = []; for (; i < L.length && ((k = re.exec(L[i])) || (/^\s{2,}\S/.test(L[i]) && p.length)); i++) k ? p.push([k[1].length > 1, inl(k[3])]) : (p[p.length - 1][1] += '<br>' + inl(L[i].trim())); ut.push(`<${tall ? 'ol' : 'ul'}>${p.map(([d, h]) => `<li${d ? ' class="inn"' : ''}>${h}</li>`).join('')}</${tall ? 'ol' : 'ul'}>`); continue; }
    if (/^>\s?/.test(x)) { const p = []; for (; i < L.length && /^>\s?/.test(L[i]); i++) p.push(inl(L[i].replace(/^>\s?/, ''))); ut.push('<blockquote>' + p.join('<br>') + '</blockquote>'); continue; }
    if ((k = /^\u0001\d+\u0001$/.exec(x.trim()))) { ut.push(H[+x.trim().slice(1, -1)].startsWith('<div') || H[+x.trim().slice(1, -1)].startsWith('<pre') ? x.trim() : '<p>' + x.trim() + '</p>'); i++; continue; }
    const p = [inl(x)]; for (i++; i < L.length && L[i].trim() && !/^(#{1,4}\s|>\s?|\s*(?:[-*•]|\d{1,3}[.)])\s)/.test(L[i]) && !/^\u0001\d+\u0001$/.test(L[i].trim()); i++) p.push(inl(L[i])); ut.push('<p>' + p.join('<br>') + '</p>'); }
  return ut.join('').replace(/\u0001(\d+)\u0001/g, (_, n) => H[n]);
};

const stNaa = () => { clearTimeout(stT); if (!Object.keys(stKo).length) return; stLagreLokalt(); stSend(); };

// En annen leser gjennom før det regnes som ferdig: den med minst igjen får oppgaven, og varselet kommer av seg selv
const LES = 'Les gjennom: ', lesere = (m) => m.people.filter((w) => w.tatt && w.id !== me).map((w) => ({ id: w.id, n: m.base[w.id].filter((k) => !m.T[k].done).reduce((a, k) => a + m.T[k].days, 0) })).sort((a, b) => a.n - b.n), harLes = (m, id) => Object.values(m.T).some((t) => t.title.startsWith(LES) && (t.deps || []).includes(id)), kanLes = (m, id) => !solo && !hva && !m.T[id].title.startsWith(LES) && !harLes(m, id) && lesere(m).length > 0;
const beLes = (id) => { const m = M, w = lesere(m)[0], t = m.T[id]; if (!w) return; commit([['tasks/t' + rid(), { title: (LES + t.title).slice(0, 60), days: 1, who: w.id, home: w.id, av: me, pos: lastPos(w.id), done: false, desc: '', deps: [id], sjekk: [] }]]); toast(m.name[w.id] + ' er bedt om å lese gjennom.'); }; const pip = () => { try { for (const t of [0, 0.35, 0.7]) { const o = lyd.createOscillator(), g = lyd.createGain(); g.gain.value = 0.12; o.frequency.value = 660; o.connect(g).connect(lyd.destination); o.start(lyd.currentTime + t); o.stop(lyd.currentTime + t + 0.2); } } catch {} };


// Sidemenyen på PC er den samme menyen som på mobil, med prosjektene og fokusøkten under
const stor = matchMedia('(min-width:1100px)');
const drawSide = () => { if (!user || user.gjest) return; stApneLokalt(); 
  { const P_ = [...(home.length ? home : lesLs('c-hjem', {}).plans || []).filter((x) => !(x.tasks && x.done >= x.tasks))]; if (side === 'plan' && D.plan && !lesL && !P_.some((x) => x.code === pid)) P_.unshift({ code: pid, title: D.plan.title, solo }); html('sm-p', P_.length ? '<h2>Prosjekter</h2>' + P_.map((x) => `<button type="button" data-pk="${esc(x.code)}"${pid === x.code && side === 'plan' ? ' aria-current="page"' : ''} title="${esc(x.title)}"><b>${esc(x.title)}</b>${x.solo ? '' : '<small>Gruppe</small>'}</button>`).join('') : ''); }
  $('meny-r').textContent = repAnt() || ''; drawOkt(); };
stor.onchange = () => render();

// Dagen: timeplanen, møtene og arbeidet appen foreslår i hullene. Fire ruter er en time
let dagN = 0; const dagVist = () => pluss(iDag(), dagN), dagT = () => { const d = u.iso(dagVist()); return d.toLocaleDateString(SPRAK, { weekday: 'long', day: 'numeric', month: 'long' }).replace(/^./, (c) => c.toUpperCase()); }, HT = 56;
const sporD = (l) => { const ut = []; let g = [], z = -1; const ferdig = () => { const n = Math.max(0, ...g.map((x) => x.i + 1)); ut.push(...g.map((x) => ({ ...x, n }))); g = []; }; for (const x of l.sort((a, b) => a.s - b.s || b.e - a.e)) { if (x.s >= z) { ferdig(); z = -1; } let i = 0; while (g.some((y) => y.i === i && y.e > x.s)) i++; g.push({ ...x, i }); z = Math.max(z, x.e); } ferdig(); return ut; };
const drawDag = () => {
  const d = dagVist(), l = avtalerDag(d).map(([s, e, t, r]) => ({ s, e, t: t || '', r: r || '' })); if (dagN >= 0) for (const b of planlegg().dager[d] || []) l.push({ s: b.s, e: b.e, t: b.t.t, r: b.t.p, k: b.t.k });
  $('dg-i').disabled = !dagN; $('dg-b').disabled = dagN <= -2; $('dg-n').disabled = dagN >= 60; const B = sporD(l), h0 = Math.floor(Math.min(480, ...B.map((x) => x.s)) / 60), h1 = Math.ceil(Math.max(1020, ...B.map((x) => x.e)) / 60), y = (m) => (m / 60 - h0) * HT;
  html('dg', `<div class="dgt" aria-hidden="true" style="height:${(h1 - h0) * HT}px">${Array.from({ length: h1 - h0 }, (_, i) => `<span style="top:${i * HT}px">${two(h0 + i)}</span>`).join('')}</div><div class="dgl">${B.map((x) => { const st = `top:${y(x.s)}px;height:${Math.max(24, y(x.e) - y(x.s))}px;left:calc(14px + (100% - 28px) * ${x.i / x.n});width:calc((100% - 28px) / ${x.n} - 2px)`, inn = `<b>${esc(x.t || 'Opptatt')}</b><span>${tm(x.s)} til ${tm(x.e)}${x.r ? ' ' + esc(x.r) : ''}</span>`; return x.k && !x.k.startsWith('i/') ? `<button type="button" class="dgk plan" data-dk="${esc(x.k)}" style="${st}">${inn}</button>` : `<div class="dgk${x.k ? ' plan' : ''}" style="${st}">${inn}</div>`; }).join('')}<div class="dgn" id="dg-naa" hidden><span></span></div></div>`); $('dg').dataset.h0 = h0; $('dg').dataset.h1 = h1; dagNaa();
  $('dg').classList.toggle('tom', !B.length);
  const E = kalendere.flatMap((k) => k.opptatt).filter(([a, , t]) => t && /eksamen|\bexam/i.test(t) && a.slice(0, 10) >= iDag()).sort((a, b) => (a[0] < b[0] ? -1 : 1)).slice(0, 5);
  html('dg-e', E.length ? `<p class="gjo"><span>Eksamener</span></p>${E.map(([a, , t]) => { const x = a.slice(0, 10), n = Math.round((u.iso(x) - u.iso(iDag())) / 864e5); return `<p class="nl"><span>${esc(t)}</span><small>${UD[ukedag(x)]} ${kort(u.iso(x))}</small><strong>${n < 2 ? dagnavn(x) : dg(n)}</strong></p>`; }).join('')}` : ''); $('dg-e').hidden = !E.length;
};
const dagNaa = () => { const e = $('dg-naa'); if (!e) return; const n = new Date(), m = n.getHours() * 60 + n.getMinutes(), { h0, h1 } = $('dg').dataset; e.hidden = dagN !== 0 || m < h0 * 60 || m > h1 * 60; e.style.top = (m / 60 - h0) * HT + 'px'; e.firstChild.textContent = tm(m); };
setInterval(() => { if (side === 'hjem' && !under && !document.hidden) dagNaa(); }, 30000);
$('dg-p').onclick = (e) => { const v = e.target.closest('[data-dg]')?.dataset.dg; if (!v) return; dagN = v === '0' ? 0 : dagN + +v; render(); };
$('dg').onclick = (e) => { const k = e.target.closest('[data-dk]')?.dataset.dk; if (k) hjApne(...k.split('/')); };
// Hurtigfeltet viser hvordan teksten blir lest
const drawHurt = () => { const v = $('idag-t').value.trim(); if (!v) { html('idag-p', ''); return; } const x = hurtig(v); html('idag-p', `<span>${esc(x.t)}</span>${x.d ? `<span>${x.h ? '' : 'Frist '}${esc(dagnavn(x.d))}${x.k ? ' ' + klS(x.k) : ''}</span>` : ''}${x.g ? `<span>${x.g === '2' ? 'Annenhver uke' : 'Hver uke'}</span>` : ''}`); };
$('idag-t').addEventListener('input', drawHurt);
const GRP = ['På overtid', 'I dag', 'Neste sju dager', 'Senere', 'Uten frist'], grp = (x) => (x.sen || (x.d && x.d < iDag()) ? 0 : !x.d ? 4 : x.d === iDag() ? 1 : x.d <= pluss(iDag(), 7) ? 2 : 3);

$('sm-p').addEventListener('click', (e) => { const k = e.target.closest('[data-pk]')?.dataset.pk; if (k) { meny(false); if (k !== pid) open(k); } });
// Felles: hvem som har ansvar for hva, og alt gruppa har skrevet og delt, samlet på ett sted
const drawFelles = (m) => { $('fel').hidden = fane !== 'fel'; if (fane !== 'fel') return; const kn = (k, t) => `<button type="button" class="nl" data-ft="${esc(k)}"><span>${esc(m.T[k].title)}<small${['red', 'yellow'].includes(m.kind[k]) ? ' class="sen"' : ''}>${t}</small></span></button>`, sist = (k) => 'ferdig ' + fmt(m, m.L[k].e - 1);
  html('fel-h', m.people.map((w) => { const l = (m.order[w.id] || []).filter((k) => !m.T[k].done && m.L[k]), a = l[0], b = l[1], med = Object.keys(m.L).filter((k) => !m.T[k].done && m.T[k].med?.includes(w.id)); return `<div class="gjb"><p class="gjo"><span>${navnH(w)}${w.id === me ? ' (du)' : ''}</span><span>${l.length > 2 ? 'og ' + (l.length - 2) + ' til' : ''}</span></p>${a ? kn(a, (m.T[a].fast ? 'Står fast, ' : m.L[a].s > m.now ? 'Starter ' + fmt(m, m.L[a].s) + ', ' : 'Holder på, ') + sist(a)) : '<p class="nl">Ingen åpne oppgaver.</p>'}${b ? kn(b, 'Etterpå, ' + sist(b)) : ''}${med.map((k) => kn(k, 'Er med ' + esc(m.name[m.T[k].who]))).join('')}</div>`; }).join(''));
  const K = [...kommentarer].sort((a, b) => b.id - a.id); html('fel-b', K.slice(0, 100).map((x) => { const t = m.T[x.oppgave]; return `<div class="km"><strong>${x.gjest ? '<span class="gj">' + esc(x.navn) + '</span>' : esc(x.navn)}</strong> <span class="small">${tidNaa(x.at)}${x.meg || owner ? `<button type="button" data-ks="${x.id}">Slett</button>` : ''}</span>${t ? `<button type="button" class="pl-k" data-ft="${esc(x.oppgave)}">${esc(t.title)}</button>` : ''}<p>${lenk(x.tekst)}</p></div>`; }).join('') || '<p class="small">Ingen har skrevet noe ennå.</p>'); $('fel-f').hidden = !me;
  const L = new Map(), ta = (t, fra) => { for (const a of String(t || '').match(/https?:\/\/[^\s<>"]+/g) || []) { const u2 = a.replace(/[.,;:!?)]+$/, ''); if (!L.has(u2)) L.set(u2, fra); } }; for (const x of K) ta(x.tekst, m.T[x.oppgave]?.title || x.navn); for (const t of Object.values(m.T)) ta(t.desc, t.title); for (const q of col('meetings')) ta(JSON.stringify(q), q.title);
  html('fel-l', filer.map((x) => `<div class="nl"><span>${odLenke(x.lenke, x.navn)}<small>${esc([m.T[x.oppgave]?.title, x.hvem].filter(Boolean).join(', '))}</small></span></div>`).join('') + [...L].map(([a, f]) => `<div class="nl"><span>${lenk(a)}<small>${esc(f)}</small></span></div>`).join('') || '<p class="nl">Lenker og filer dere legger i oppgaver, beskjeder og møter, samles her.</p>');
  const Q = col('meetings').filter((q) => +mslutt(q) >= Date.now()).sort((a, b) => (a.at < b.at ? -1 : 1)); html('fel-m', Q.map((q) => `<p class="nl"><span>${esc(q.title)}</span><small>${mtid(q.at)}</small></p>`).join('') || '<p class="nl">Ingen avtalte møter.</p>'); };
$('fel').onclick = (e) => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.ft) { fane = 'opp'; sel = b.dataset.ft; visArk('opp'); } else if (b.dataset.ks) $('k-l').onclick(e); else if (b.id === 'fel-mk') { fane = 'opp'; render(); $('mote-k').click(); } };
$('fel-f').onsubmit = async (e) => { e.preventDefault(); const t = $('fel-t').value.trim(); if (!t) return; $('fel-e').textContent = ''; try { await rpc('beskjed', { kode: pid, tekst: t }); $('fel-t').value = ''; await load(); } catch (x) { $('fel-e').textContent = msg(x); } };
