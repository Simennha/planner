// Fokus: hver økt blir en prikk i klyngen din. Klyngene tegnes av React-komponenten i /klynge.js
const RUNDE = 25, PAUSE = 5, KORTEST = 5;
let fkL = null, fkS = null, fkC = { len: 25, lyd: true, ...lesLs('fokus', {}) }, fkT = 0, fkSikker = false, fkValgt = null, fkHvem = null, fkNeste = null, fkGjor = '', fkSagt = '', fkRot = null, fkM = { k: '', d: [] }, lyd = null;
// React og klyngen lastes bare når noen åpner siden
const fkSkript = (u) => new Promise((f, r) => { const q = document.createElement('script'); q.src = u; q.onload = f; q.onerror = () => { q.remove(); r({ kode: 'nett' }); }; document.head.append(q); });
const fkLast = () => (fkL ??= (window.React ? Promise.resolve() : fkSkript('/react.js')).then(() => fkSkript('/klynge.js')).catch((e) => { fkL = null; throw e; }));
const fkNy = (mode) => ({ mode: mode || 'focus', phase: 'idle' }), fkGaar = () => !!fkS && ['focus', 'break', 'ready'].includes(fkS.phase), fokTom = () => { fkS = null; fkValgt = fkHvem = null; venner = []; invit = []; vKode = ''; };
const fkLagre = () => ls.set('c-okt', fkS ? JSON.stringify({ s: fkS, t: Date.now() }) : ''), fkHusk = () => ls.set('fokus', JSON.stringify({ len: fkC.len, lyd: fkC.lyd }));
const okter = () => Object.entries(stu.tre || {}).map(([id, t]) => ({ id, ...t })).sort((a, b) => a.at - b.at || (a.id < b.id ? -1 : 1));
// Samme liste så lenge ingenting er endret, så klyngen ikke legges på nytt. Pomodoroen som pågår, tegnes av klokka
const fkMine = () => { const na = fkGaar() ? 't' + fkS.sid : '', l = okter().filter((t) => t.id !== na), k = l.map((t) => t.id + '.' + t.min + '.' + t.at).join(); if (k !== fkM.k) fkM = { k, d: l.map(({ id, min, at, pomo }) => ({ id, min, at, pomo })) }; return fkM.d; };
const fkPip = (n) => { if (!fkC.lyd || !lyd) return; try { for (const [i, h] of (n === 'ferdig' ? [523, 659, 784] : [659, 523]).entries()) { const o = lyd.createOscillator(), g = lyd.createGain(), t = lyd.currentTime + i * 0.22; o.frequency.value = h; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.11, t + 0.03); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.8); o.connect(g).connect(lyd.destination); o.start(t); o.stop(t + 0.85); } } catch {} };
// Id-en kommer fra økten, så to åpne faner aldri gir to prikker. En pomodoro lagres etter hver runde og vokser
const fkPrikk = (S, min, at) => { const id = 't' + S.sid, m = Math.min(1500, Math.round(min)); if (m < KORTEST) return null; if (!(stu.tre?.[id]?.min >= m)) stLagre([['tre/' + id, { min: m, at: Math.round(at), ...(S.mode === 'pomo' ? { pomo: RUNDE } : {}) }]]); return id; };
const fkMin = () => (fkS.mode === 'pomo' ? (fkS.round - 1) * RUNDE + (fkS.phase === 'focus' ? fkS.prog / 60 : RUNDE) : fkS.prog / 60);
const fkFerdig = (at) => { const S = fkS, m = fkMin(); fkS = fkNy(S.mode); fkSikker = false; fkLagre(); document.title = 'Gruppeplan'; fkValgt = fkPrikk(S, m, at); render(); };
// Klokka følger den virkelige tiden, også når fanen sover eller er lukket
const fkGaa = () => {
  if (!fkS) return; const naa = Date.now(); let dt = Math.max(0, (naa - fkT) / 1000); fkT = naa;
  while (dt > 0) { const S = fkS; if (S.phase === 'focus' && !S.paused) {
      const d = Math.min(dt, S.len - S.prog); S.prog += d; dt -= d; if (S.prog < S.len - 0.001) break; const at = naa - dt * 1000;
      if (S.mode === 'pomo') { Object.assign(S, { phase: 'break', left: 60 * PAUSE, slutt: at }); fkSikker = false; fkPip('p'); sifra(`Runde ${S.round} er ferdig. Ta en pause.`); fkPrikk(S, fkMin(), at); } else { fkPip('ferdig'); fkFerdig(at); sifra('Økten er ferdig. Prikken ligger i klyngen din.'); return; }
    } else if (S.phase === 'break') { const d = Math.min(dt, S.left); S.left -= d; dt -= d; if (S.left > 0.001) break; S.phase = 'ready'; fkPip('p'); sifra('Pausen er over. Trykk «Fortsett» når du er klar.'); } else break; }
};
const fkStart = (len) => { try { lyd ??= new AudioContext(); lyd.resume(); } catch {} if (len) { fkC.len = len; fkHusk(); if (!fkGaar()) fkS = fkNy('focus'); } const pomo = fkS?.mode === 'pomo'; fkS = { mode: pomo ? 'pomo' : 'focus', phase: 'focus', len: 60 * (pomo ? RUNDE : fkC.len), prog: 0, round: 1, paused: false, sid: Date.now().toString(36) + Math.floor(Math.random() * 46656).toString(36) }; fkT = Date.now(); fkHvem = fkValgt = null; fkSikker = false; fkGjor = fkSagt = ''; };
const fkIgjen = () => { const S = fkS; return !fkGaar() ? 60 * (S?.mode === 'pomo' ? RUNDE : fkC.len) : S.phase === 'focus' ? S.len - S.prog : S.phase === 'break' ? S.left : 0; }, fkKl = (s) => { s = Math.ceil(Math.max(0, s) - 0.001); return (s >= 3600 ? Math.floor(s / 3600) + ':' : '') + two(Math.floor(s / 60) % 60) + ':' + two(s % 60); };
const fkOrd = () => { const S = fkS; return !fkGaar() ? '' : S.phase === 'ready' ? 'Pausen er over' : S.phase === 'break' ? 'Pause' : S.paused ? 'Satt på pause' : S.mode === 'pomo' ? `Runde ${S.round}` : ''; };
const fkSum = (d) => { const m = d.reduce((a, x) => a + x.min, 0), t = Math.round(m / 60); return `${d.length} ${d.length === 1 ? 'økt' : 'økter'}, ${m < 60 ? m + ' min' : t + (t === 1 ? ' time' : ' timer')}`; };

// Boksen i sidemenyen
const drawOkt = () => { if (!fkS) { const o = lesLs('c-okt', null); if (o?.s) { fkS = o.s; fkT = o.t; if (fkGaar()) setTimeout(() => { fkGaa(); fkLagre(); render(); }); } }
  const g = fkGaar(); $('fg-f').hidden = side === 'hjem' && under === 'fokus'; html('fg-f', `<p class="gjo"><span>Fokus</span><button type="button" class="pl-k" data-fk="side">${g ? 'Åpne' : 'Klyngen din'}</button></p>${g ? '<p class="ok-t"><b id="ok-t" role="timer"></b><span id="ok-o"></span></p>' : '<div class="row"><button type="button" class="b" data-fk="25">25 min</button><button type="button" class="b" data-fk="50">50 min</button></div>'}`); fkTall(); };
const fkTall = () => { const t = fkKl(fkIgjen()), g = fkGaar(); if ($('ok-t')) { $('ok-t').textContent = t; $('ok-o').textContent = fkOrd(); } $('fk-tid').textContent = t; if (g && fkS.phase !== 'ready') document.title = t + ' | Gruppeplan'; drawKl(); };
const drawKl = () => { if (!window.Klynge || $('fokus').hidden) return; const S = fkS, g = fkGaar(), pomo = S?.mode === 'pomo', mob = innerWidth < 700; fkRot ??= window.ReactDOM.createRoot($('fk-kl'));
  fkRot.render(window.React.createElement(window.Klynge, { dots: fkMine(), venner: fkVenner(), valgt: fkValgt, apen: g ? null : fkHvem, live: g ? { min: pomo ? S.round * RUNDE : S.len / 60, p: pomo ? (S.round - 1 + (S.phase === 'focus' ? S.prog / S.len : 1)) / S.round : S.prog / S.len, pomo: pomo ? RUNDE : 0 } : null, kant: { topp: (parseFloat($('fokus').style.getPropertyValue('--ft')) || 0) + (mob ? 86 : 70), bunn: 196 }, tekst: fkTekst,
    onVelg: (id) => { fkValgt = id; fkSagt = ''; render(); }, onApne: (id) => { fkHvem = id; fkValgt = null; fkGjor = fkSagt = ''; if (id && !venner.find((v) => v.id === id)?.dots) hentVenner(id); render(); } })); };
const fkTekst = { klynge: (navn, n, t) => `${navn ? `Klyngen til ${navn}` : 'Klyngen din'}: ${n} ${n === 1 ? 'økt' : 'økter'}, ${t} ${t === 1 ? 'time' : 'timer'}. Bruk piltastene for å gå fra økt til økt.`, apne: (navn) => `Se klyngen til ${navn}` };
const drawFokus = () => {
  if (!window.Klynge) fkLast().then(render, (e) => note(msg(e))); const ft = $('fokus').getBoundingClientRect().top + scrollY; $('fokus').style.setProperty('--ft', ft + 'px'); $('fokus').style.setProperty('--fh', innerHeight - ft + 'px');
  const S = fkS, g = fkGaar(), pomo = S?.mode === 'pomo', v = g ? null : venner.find((x) => x.id === fkHvem), D_ = v ? v.dots || [] : fkMine(), q = D_.find((t) => t.id === fkValgt), fokus = S?.phase === 'focus', G = home.filter((x) => !x.solo);
  $('fk-navn').hidden = !v; $('fk-navn').textContent = v?.navn || ''; $('fk-tid').hidden = !!v; $('fk-o').textContent = g ? fkOrd() : D_.length ? fkSum(D_) : v ? 'Ingen økter ennå' : 'Den første økten havner i midten.';
  $('fk-v').hidden = g || !!v; for (const b of $('fk-v').children) b.setAttribute('aria-pressed', (b.dataset.m === 'pomo') === pomo);
  html('fk-l', g ? '' : v ? (fkGjor !== 'pro' ? '' : G.length ? `<div class="fk-p" role="group" aria-label="Velg prosjekt">${G.map((x) => `<button type="button" class="b" data-pro="${esc(x.code)}">${esc(x.title)}</button>`).join('')}</div>` : '<p>Du er ikke med i noen gruppeprosjekter.</p>') : pomo ? '<p>25 minutter, så 5 minutter pause. Hver runde gir en ny ring.</p>' : `<div class="fk-r" role="group" aria-label="Minutter">${[25, 50, 90, 120].map((n) => `<button type="button" class="b" data-len="${n}" aria-pressed="${fkC.len === n}">${n}</button>`).join('')}<div class="fe"><label for="fk-len">Minutter</label><input id="fk-len" type="number" min="5" max="240" value="${fkC.len}"></div></div>`);
  const k = (d, t, p = '') => `<button type="button" class="b${p}" data-fk="${d}">${t}</button>`;
  html('fk-k', v ? (fkGjor ? k('tilbake', 'Tilbake') : k('pro', 'Inviter til prosjekt') + k('mote', 'Avtal møte') + k('alle', 'Vis alle')) : !g ? k('start', 'Start', ' p') : fkSikker ? k('behold', 'Fortsett', ' p') + k('slutt', 'Ja, avslutt') : (fokus ? k('pause', S.paused ? 'Fortsett' : 'Pause', ' p') : k('neste', S.phase === 'break' ? 'Hopp over pausen' : 'Fortsett', ' p')) + k('avslutt', 'Avslutt'));
  const t = fkSagt || (g && fkSikker ? (Math.round(fkMin()) < KORTEST ? 'Økter under 5 minutter gir ingen prikk.' : `Prikken blir på ${Math.round(fkMin())} minutter.`) : q && !g ? `${q.pomo ? `Pomodoro med ${Math.ceil(q.min / q.pomo)} ${q.min <= q.pomo ? 'runde' : 'runder'}, ` : ''}${q.min} min, ${kort(new Date(q.at))}` : S?.phase === 'break' ? 'Neste runde starter når du sier fra.' : '');
  html('fk-s', t ? `<span>${esc(t)}</span>` : ''); $('fk-lyd').checked = fkC.lyd; fkTall(); };
setInterval(() => { if (!user || user.gjest || !fkS) return; const S = fkS, f = S.phase; fkGaa(); if (fkS !== S || S.phase !== f) { fkLagre(); render(); } else if (fkGaar()) fkTall(); }, 500);
// En annen fane startet, pauset eller avsluttet økten
addEventListener('storage', (e) => { if (e.key !== 'gp-c-okt' || !user) return; const o = lesLs('c-okt', null); fkS = o?.s || null; fkT = o?.t || Date.now(); fkSikker = false; render(); });
addEventListener('pagehide', () => { if (fkGaar()) { fkGaa(); fkLagre(); } });
const fkTrykk = (v) => { const S = fkS; fkSagt = ''; if (v === 'side') { location.hash = 'fokus'; meny(false); return; }
  if (v === 'tilbake') fkGjor = ''; else if (v === 'pro') fkGjor = 'pro'; else if (v === 'alle') { fkHvem = fkValgt = null; } else if (v === 'mote') { afNeste = [fkHvem]; forslag('af'); location.hash = 'avtal'; return; }
  else if (v === '25' || v === '50') fkStart(+v); else if (v === 'start') fkStart(); else if (v === 'behold') fkSikker = false;
  else if (v === 'pause') { fkGaa(); if (fkS === S && S.phase === 'focus') S.paused = !S.paused; } else if (v === 'neste') { Object.assign(S, { phase: 'focus', round: S.round + 1, prog: 0, paused: false }); fkT = Date.now(); }
  else if (v === 'avslutt' && S.phase === 'focus') fkSikker = true; else if (v === 'avslutt' || v === 'slutt') { fkGaa(); if (fkS === S) fkFerdig(S.phase === 'focus' ? Date.now() : S.slutt); return; }
  if (!['tilbake', 'pro', 'alle'].includes(v)) fkLagre(); render(); };
for (const i of ['fg-f', 'fk-k']) $(i).onclick = (e) => { const v = e.target.closest('[data-fk]')?.dataset.fk; if (v) fkTrykk(v); };
$('fk-v').onclick = (e) => { const m = e.target.dataset.m; if (!m) return; fkS = fkNy(m); fkValgt = null; fkLagre(); render(); };
$('fk-l').onclick = async (e) => { const n = +e.target.dataset.len, p = e.target.closest('[data-pro]')?.dataset.pro; if (n) { fkC.len = n; fkHusk(); render(); } else if (p) { const v = venner.find((x) => x.id === fkHvem), t = home.find((x) => x.code === p)?.title; try { await rpc('inviter_prosjekt', { kode: p, venn: fkHvem }); fkSagt = `${v?.navn} er invitert til ${t}.`; fkGjor = ''; } catch (x) { fkSagt = msg(x); } render(); } };
$('fk-l').onchange = (e) => { if (e.target.id !== 'fk-len') return; fkC.len = Math.max(5, Math.min(240, Math.round(+e.target.value) || fkC.len)); e.target.value = fkC.len; fkHusk(); render(); };
$('fk-lyd').onchange = (e) => { fkC.lyd = e.target.checked; fkHusk(); try { lyd ??= new AudioContext(); } catch {} fkPip('ferdig'); };
