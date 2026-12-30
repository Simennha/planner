{
const $ = (i) => document.getElementById(i), URL_ = 'https://uvzfpmkpmbllqqbctvzh.supabase.co', KEY = 'sb_publishable_Km0tAFdIlRIyI-mO8ntrCg_RBc4jrGk';
const minne = { les: () => { try { return localStorage.getItem('gp-token') || ''; } catch { return ''; } }, sett: (v) => { try { v ? localStorage.setItem('gp-token', v) : localStorage.removeItem('gp-token'); } catch {} } };
const FEIL = { feil_innlogging: 'Feil e-post eller passord.', for_mange: 'For mange forsøk. Vent en time og prøv igjen.', ingen_bruker: 'Du er logget ut. Logg inn på nytt.', bare_bruker: 'Dette krever en egen bruker.', nett: 'Får ikke kontakt med Gruppeplan. Sjekk nettet.', tilgang: 'Appen fikk ikke tilgang til å hente planen. Bruk gruppeplan.vercel.app/pc i stedet.', oppgave_slettet: 'Oppgaven er slettet på nettsiden.', bare_egne: 'Du kan bare endre dine egne oppgaver.' };
let desk = null, win = true, token = minne.les(), data = null, valgt = '', venter = 0, angre = null, toT = 0, eksempel = true, rullet = false, sist = null, henter = false;

// Siden kan ikke hente fra nettet selv. Den installerte appen bruker curl, og sender alt gjennom stdin så ingenting vises i prosesslisten
const NETT = location.hostname === 'gruppeplan.vercel.app';
const direkte = async (fn, a) => { let r, j; try { r = await fetch(URL_ + '/rest/v1/rpc/gp_' + fn, { method: 'POST', headers: { apikey: KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(a) }); const x = await r.text(); j = x ? JSON.parse(x) : null; } catch { throw { kode: 'nett' }; } if (!r.ok || j?.feil) throw { kode: j?.feil || j?.message }; return j; };
const kall = (fn, a) => NETT ? direkte(fn, a) : new Promise((ok, nei) => {
  if (!desk?.childProcess) { nei({ kode: 'tilgang' }); return; }
  const c = desk.childProcess.spawn(win ? 'curl.exe' : 'curl', ['-sS', '--max-time', '20', '-X', 'POST', URL_ + '/rest/v1/rpc/gp_' + fn, '-H', 'apikey: ' + KEY, '-H', 'Content-Type: application/json', '--data-binary', '@-', '-w', ' %{http_code}']); let ut = '';
  c.stdout.on('data', (x) => { ut += x; }); c.on('error', (e) => nei({ kode: /^(EPERM|ENOSYS|ENOTSUP)/.test(e.message) ? 'tilgang' : 'nett' }));
  c.on('close', () => { const k = /^([\s\S]*) (\d{3})$/.exec(ut); let j = null; try { j = k && k[1].trim() ? JSON.parse(k[1]) : null; } catch { nei({ kode: 'nett' }); return; } if (!k || k[2] === '000') nei({ kode: 'nett' }); else if (+k[2] >= 400 || j?.feil) nei({ kode: j?.feil || j?.message }); else ok(j); });
  c.stdin.write(JSON.stringify(a).replace(/[^\x20-\x7e]/g, (x) => '\\u' + x.charCodeAt(0).toString(16).padStart(4, '0'))).then(() => c.stdin.end()).catch(() => {});
});
const rpc = (fn, a) => kall(fn, { token, ...a });
const msg = (e) => FEIL[e.kode] || 'Noe gikk galt. Prøv igjen.';

const prosj = () => data.plans.filter((x) => x.oppgaver && x.me).map((x) => { const S = { plan: { title: x.title, helg: x.helg, start: x.start, end: x.end || '' } }; for (const k in x.personer) S['people/' + k] = x.personer[k]; for (const k in x.oppgaver) S['tasks/' + k] = x.oppgaver[k]; return { x, m: model(S) }; }).filter((a) => a.m.name[a.x.me]);
const dagn = (d) => (d === iDag() ? 'i dag' : d === pluss(iDag(), 1) ? 'i morgen' : UD[u.iso(d).getDay()] + ' ' + kort(u.iso(d))), stor = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const fristAv = (t, x) => [t.due, x.end].filter(Boolean).sort()[0] || '';

const tegn = () => {
  if (!data) return; const P = prosj(), L = [];
  const [vk, vo] = valgt.split('/'), V = P.find((a) => a.x.code === vk), vt = V?.m.T[vo]; if (!vt) valgt = '';
  $('gj-o').textContent = vt ? vt.title : 'Gjøremål'; $('alle').hidden = $('gj-u').hidden = !vt; $('ny').hidden = !!vt; tidslinje(P.filter((a) => a.x.done < a.x.tasks || a === V));
  // Et trykk på en blokk viser gjøremålene i den oppgaven
  if (vt) { const [g, h] = gjort(vt), q = V.m.L[vo], rad = (t, gj, ok) => `<div class="sj${ok ? ' ok' : ''}"><label><input type="checkbox" data-k="${esc(valgt)}" data-gj="${esc(gj)}"${ok ? ' checked' : ''}><span>${t}</span></label></div>`; $('gj-u').textContent = [V.x.title, tilst(V.m, vo).toLowerCase(), q ? fmt(V.m, q.s) + ' til ' + fmt(V.m, q.e - 1) : '', h ? g + ' av ' + h + ' gjøremål' : ''].filter(Boolean).join(', '); $('gj').innerHTML = (vt.sjekk || []).map((y) => rad(lenk(y.t), y.t, y.ok)).join('') + rad('<b>Hele oppgaven er ferdig</b>', '', vt.done); return; }
  for (const { x, m } of P) { const id = m.first[x.me], l = m.L[id]; if (!id || l.s > Math.max(m.now, 0) + 1) continue; const t = m.T[id], q = (t.sjekk || []).find((y) => !y.ok); L.push({ k: x.code + '/' + id, gj: q?.t || '', t: q?.t || t.title, u: q ? t.title + ', ' + x.title : x.title, d: fristAv(t, x) }); }
  for (const x of data.innboks || []) L.push({ k: x.id, los: true, t: x.t, u: x.g ? (x.g === '2' ? 'annenhver uke' : 'hver uke') : '', d: x.d || '' });
  L.sort((a, b) => ((a.d || '9') < (b.d || '9') ? -1 : (a.d || '9') > (b.d || '9') ? 1 : 0));
  $('gj').innerHTML = L.map((x) => { const s = [x.u, x.d ? 'frist ' + dagn(x.d) + (x.d < iDag() ? ', passert' : '') : ''].filter(Boolean).join(', '); return `<div class="sj"><label><input type="checkbox" data-k="${esc(x.k)}" data-gj="${esc(x.gj || '')}"><span>${lenk(x.t)}${s ? `<small${x.d && x.d < iDag() ? ' class="err"' : ''}>${esc(stor(s))}</small>` : ''}</span></label>${x.los ? `<button data-x="${esc(x.k)}" aria-label="Fjern ${esc(x.t)}">×</button>` : ''}</div>`; }).join('') || '<p class="dus" style="padding:0 12px 14px">Ingenting å gjøre akkurat nå.</p>';
 
};
const tidslinje = (A) => {
  const tl = $('tl'), b = $('tb'); if (!A.length) { tl.innerHTML = '<p class="dus" style="padding:14px 12px">Ingen prosjekter er i gang.</p>'; tl.style.cssText = ''; return; }
  const n = new Date(), td = new Date(n.getFullYear(), n.getMonth(), n.getDate()), hg = A.some((a) => a.m.helg), f0 = A.reduce((s, a) => (a.m.start < s ? a.m.start : s), td), bak = new Date(td.getFullYear(), td.getMonth(), td.getDate() - 28); let s0 = f0 < bak ? bak : f0; s0 = new Date(s0.getFullYear(), s0.getMonth(), s0.getDate() - (s0.getDay() + 6) % 7);
  const F = { start: s0, helg: hg }, nr = (d) => dagnr(s0, d, hg), x1 = (m, e) => nr(date(m, e - 1)) + 1, nu = nr(td), W = hg ? 7 : 5, R = A.map((a) => ({ ...a, l: a.m.order[a.x.me].filter((k) => a.m.L[k]) })), slutt = Math.min(400, Math.ceil(Math.max(nu + 2, ...R.flatMap((r) => [r.m.end ? x1(r.m, r.m.end) : 0, ...r.l.map((k) => x1(r.m, r.m.L[k].e))])) / W) * W), D_ = Math.max(30, Math.floor((b.clientWidth || 700) / slutt)), H = 74; let s = '';
  for (let i = 0; i < slutt; i += W) s += `<div class="uk${i / W % 2 ? '' : ' o'}" style="left:${i * D_}px;width:${W * D_}px"><b>Uke ${u.week(date(F, i))}</b></div>`; for (let i = 0; i < slutt; i++) s += `<div class="dg${i === nu && (hg || td.getDay() % 6) ? ' t' : ''}" style="left:${i * D_}px;width:${D_}px">${date(F, i).getDate()}</div>`;
  R.forEach((r, i) => { const y = 54 + i * H, m = r.m; s += `<div class="nr" style="top:${y}px"><div class="nv" style="padding-left:6px"><b>${esc(r.x.title)}</b>${m.end ? ', frist ' + fmt(m, m.end - 1) : ''}</div></div>`; if (m.end && x1(m, m.end) > 0) s += `<div class="fr" style="left:${(x1(m, m.end) - 1) * D_}px;top:${y}px;height:${H - 6}px"></div>`;
    for (const k of r.l) { const l = m.L[k], t = m.T[k], a = Math.max(0, nr(date(m, l.s))), z = Math.min(slutt, x1(m, l.e)), [g, h] = gjort(t); if (z <= a) continue; const id = r.x.code + '/' + k; s += `<button class="bl k-${m.kind[k]}${valgt === id ? ' on' : ''}" data-v="${esc(id)}" style="left:${a * D_ + 1}px;top:${y + 21}px;width:${(z - a) * D_ - 2}px" title="${esc(t.title + ', ' + tilst(m, k))}"><b>${esc(t.title)}</b><span>${esc(t.done ? 'Ferdig' : h ? g + ' av ' + h : dg(t.days))}</span>${h && !t.done ? `<i style="width:${100 * g / h}%"></i>` : ''}</button>`; } });
  const h = 54 + R.length * H + 6; s += `<div class="naa" style="left:${nu * D_ - 1}px;top:48px;height:${h - 48}px"></div>`; tl.innerHTML = s; tl.style.cssText = `width:${slutt * D_}px;height:${h}px`; tl.dataset.n = nu * D_; if (!rullet && b.clientWidth) { rullet = true; tilNaa(); }
};
const tilNaa = () => { $('tb').scrollLeft = Math.max(0, +$('tl').dataset.n - $('tb').clientWidth * 0.3); };
const status = (t, f) => { $('st').textContent = t; $('st').className = f ? 'err' : ''; };
const hent = async () => { if (eksempel || !token || venter || henter) return; henter = true; try { const j = await rpc('hjem'); if (!venter) { data = j; tegn(); } sist = new Date(); status('Oppdatert kl. ' + String(sist.getHours()).padStart(2, '0') + '.' + String(sist.getMinutes()).padStart(2, '0')); } catch (e) { if (e.kode === 'ingen_bruker') loggUt(msg(e)); else status(msg(e), true); } henter = false; };
const lagre = async (fn, a) => { if (eksempel) return; venter++; try { await rpc(fn, a); } catch (e) { status('Ikke lagret. ' + msg(e), true); } venter--; if (!venter) hent(); };
const toast = (t, f) => { angre = f || null; clearTimeout(toT); $('to').hidden = !t; $('to-t').textContent = t; $('to-k').hidden = !f; if (t) toT = setTimeout(() => toast(''), 7000); };
const kryss = (id, gj, paa) => { const [kode, k] = id.split('/'), x = data.plans.find((p) => p.code === kode), t = x?.oppgaver?.[k]; if (!t) return; t.sjekk = (t.sjekk || []).map((q) => (gj && q.t === gj ? { ...q, ok: paa } : q)); const f = gj ? t.sjekk.every((q) => q.ok) : paa; t.done = f; t.gjort = f ? iDag() : ''; x.done = Object.values(x.oppgaver).filter((q) => q.done).length; tegn(); toast(!paa ? 'Åpnet igjen.' : f ? `«${t.title}» er ferdig.` : 'Krysset av.', () => kryss(id, gj, !paa)); lagre('kryss', { kode, oppgave: k, gjoremal: gj || null, ok: paa, dato: iDag() }); };
const innb = (id, ny) => { const l = data.innboks ??= [], i = l.findIndex((x) => x.id === id), g = i < 0 ? null : { ...l[i] }; if (ny && i < 0) l.push({ ...ny, id }); else if (ny) l[i] = { ...ny, id }; else if (i >= 0) l.splice(i, 1); tegn(); lagre('innboks', { endringer: [{ id, data: ny }] }); return () => innb(id, g); };

document.addEventListener('change', (e) => { const { k, gj } = e.target.dataset; if (!k) return; if (k.includes('/')) { kryss(k, gj, e.target.checked); return; } const x = data.innboks.find((q) => q.id === k); if (!x) return; let d = ''; if (x.g) { d = pluss(x.d, 7 * x.g); while (d < iDag()) d = pluss(d, 7 * x.g); } toast(d ? 'Krysset av. Neste er ' + dagn(d) : 'Krysset av.', innb(k, d ? { ...x, d } : null)); });
document.addEventListener('click', (e) => { const b = e.target.closest('[data-x],[data-v]'); if (!b) return; if (b.dataset.x) toast('Gjøremålet er fjernet.', innb(b.dataset.x, null)); else { valgt = valgt === b.dataset.v ? '' : b.dataset.v; tegn(); } });
$('alle').onclick = () => { valgt = ''; tegn(); };
$('ny').onsubmit = (e) => { e.preventDefault(); const v = $('ny-t').value.trim(); if (!v || !data) return; $('ny-t').value = ''; const x = hurtig(v); innb('i' + rid(), x); toast(x.d ? 'Lagt til med frist ' + dagn(x.d) : 'Lagt til.'); };
$('to-k').onclick = () => { const f = angre; toast(''); f?.(); }; $('naa').onclick = tilNaa; new ResizeObserver(() => data && tegn()).observe($('tb'));

$('inn-c').hidden = NETT;
const vis = (hva) => { $('inn').hidden = hva !== 'inn'; $('app').hidden = hva === 'inn'; $('ut').hidden = eksempel || hva === 'inn'; };
const boks = (t, k, f) => { $('av').hidden = !t; $('av-t').textContent = t || ''; $('av-k').hidden = !k; $('av-k').textContent = k || ''; $('av-k').onclick = f || null; };
const loggUt = (t) => { token = ''; minne.sett(''); data = null; eksempel = true; toast(''); status(''); boks(''); vis('inn'); $('inn-f').textContent = t || ''; };
const start = () => { eksempel = false; data = null; rullet = false; valgt = ''; $('gj').innerHTML = $('tl').innerHTML = ''; status('Henter …'); boks(''); vis('app'); hent(); };
$('ut').onclick = () => { rpc('logg_ut').catch(() => {}); loggUt(); };
$('inn').onsubmit = async (e) => { e.preventDefault(); const k = $('inn').querySelector('button'); k.disabled = true; $('inn-f').textContent = ''; try { const j = await kall('logg_inn', { epost: $('e').value.trim(), passord: $('p').value }); token = j.token; minne.sett(token); start(); } catch (x) { $('inn-f').textContent = msg(x); if (x.kode === 'tilgang' && (await desk?.permissions?.state('full-access').catch(() => '')) === 'denied') boks(msg(x), 'Endre tilgang', () => desk.permissions.manage().catch(() => {})); } $('p').value = ''; k.disabled = false; };
setInterval(() => { if (!document.hidden) hent(); }, 60000); document.addEventListener('visibilitychange', () => { if (!document.hidden) hent(); }); addEventListener('focus', () => { if (!sist || Date.now() - sist > 10000) hent(); });

// Eksempelet vises til appen er installert
const eks = () => { const d = (n) => pluss(iDag(), n), s = (...l) => l.map((t, i) => ({ t: t.replace('*', ''), ok: t.startsWith('*') })), o = (title, days, pos, x) => ({ title, days, pos, who: 'a', done: false, deps: [], sjekk: [], ...x }); return { innboks: [{ id: 'i1', t: 'Kjøpe batterier' }, { id: 'i2', t: 'Øving 5', d: d(3), g: '1' }], plans: [{ code: 'BROEN', title: 'Fagverksbro', start: d(-9), end: d(16), helg: true, me: 'a', tasks: 4, done: 1, personer: { a: { name: 'Ida', tatt: true, pos: 0 } }, oppgaver: { t1: o('Laster', 5, 0, { done: true, gjort: d(-4) }), t2: o('Stavkrefter', 7, 1, { sjekk: s('*Frilegemediagram', 'Knutepunktsmetoden', 'Kontroll') }), t3: o('Nedbøyning', 4, 2), t4: o('Gjennomlesning', 2, 3) } }, { code: 'LABEN', title: 'Labrapport', start: d(-2), end: d(9), helg: true, me: 'a', tasks: 2, done: 0, personer: { a: { name: 'Ida', tatt: true, pos: 0 } }, oppgaver: { t1: o('Måledata', 3, 0, { sjekk: s('*Rydde tallene', 'Usikkerhet') }), t2: o('Skrive', 5, 1) } }] }; };
data = eks(); vis('app'); tegn(); status('Eksempel');
const ikon = () => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#20242c'; g.fillRect(0, 0, 256, 256); for (const [f, x, y, w] of [['#c6cad2', 40, 56, 96], ['#2a7f55', 88, 108, 128], ['#3d63b3', 136, 160, 80]]) { g.fillStyle = f; g.fillRect(x, y, w, 40); } return c.toDataURL('image/png'); };
(async () => {
  if (NETT) { data = null; if (token) start(); else { status(''); loggUt(); } return; }
  desk = await window.claude?.use?.('desktop').catch(() => null);
  if (!desk?.childProcess) { const s = await desk?.install?.state().catch(() => '') || ''; boks(s === 'installed' ? 'Dette er et eksempel. Planen din vises i appen.' : 'Dette er et eksempel. Installer appen fra Claude på PC-en, så vises planen din.', s === 'installed' && desk.install.open ? 'Åpne appen' : s === 'available' ? 'Installer appen' : '', () => (s === 'installed' ? desk.install.open() : desk.install.request()).catch(() => {})); return; }
  desk.app.dock.setIcon(ikon()).catch(() => {}); win = (await desk.os.platform().catch(() => 'win32')) === 'win32'; desk.window.setOptions({ width: 940, height: 720, minWidth: 380, minHeight: 480 }).catch(() => {});
  if (!token) { status(''); loggUt(); } else if (await desk.permissions.state('full-access').catch(() => '') === 'granted') start(); else { status(''); vis('app'); boks('Appen må få tilgang på nytt før den kan hente planen din.', 'Hent planen', start); }
})();
}
