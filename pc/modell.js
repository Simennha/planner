// Hentet fra Gruppeplan på nettet med bygg.py. Endres der, ikke her
const KIND = { done: 'Ferdig', green: 'I gang', yellow: 'I gang, over tiden', blue: 'Ikke startet', red: 'Skulle vært startet, eller fristen er passert' };
const UD = ['søn.', 'man.', 'tir.', 'ons.', 'tor.', 'fre.', 'lør.'];
const MON = ['jan.', 'feb.', 'mars', 'april', 'mai', 'juni', 'juli', 'aug.', 'sep.', 'okt.', 'nov.', 'des.'];
const u = {
iso(t) { const k = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(t.trim()) || (/^(\d{1,2})\.(\d{1,2})\.(\d{4})$/.exec(t.trim()) || []).slice().reverse(); const v = k.length === 4 ? (k[0].includes('-') ? [k[1], k[2], k[3]] : [k[0], k[1], k[2]]) : null; if (!v) return null; const d = new Date(+v[0], v[1] - 1, +v[2]); return d.getMonth() === v[1] - 1 && d.getDate() === +v[2] ? d : null; },
index(start, d) { const off = (start.getDay() + 6) % 7, mon = new Date(start.getFullYear(), start.getMonth(), start.getDate() - off), n = Math.round((d - mon) / 864e5); return Math.floor(n / 7) * 5 + Math.min(((n % 7) + 7) % 7, 5) - off; },
week(d) { const x = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 3 - (d.getDay() + 6) % 7), j = new Date(x.getFullYear(), 0, 4); return 1 + Math.round(((x - j) / 864e5 - 3 + (j.getDay() + 6) % 7) / 7); },
};
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => '&#' + c.charCodeAt(0) + ';');
const rid = () => Math.random().toString(36).slice(2, 10);
const dg = (n) => n + (n === 1 ? ' dag' : ' dager');
const isoS = (d) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const col = (c, S = D) => Object.keys(S).filter((k) => k.startsWith(c + '/')).map((k) => ({ id: k.slice(c.length + 1), ...S[k] }));
const dagnr = (start, d, helg) => (helg ? Math.round((d - start) / 864e5) : u.index(start, d));
const fristD = (t) => (t.due ? u.iso(t.due) : null), kort = (x) => x.getDate() + '. ' + MON[x.getMonth()];
const fristEtter = (m, t) => Math.min(...[fristD(t), m.p.end ? u.iso(m.p.end) : null].map((f) => (f ? dagnr(m.start, f, m.helg) : Infinity)));
const sent = (m) => Object.keys(m.L).filter((k) => !m.T[k].done && m.L[k].e > fristEtter(m, m.T[k]));
const gjort = (t) => { const n = t.sjekk?.length || 0; return [t.done ? n : (t.sjekk || []).filter((x) => x.ok).length, n]; };
const date = (m, d) => { const s = m.start; if (m.helg) return new Date(s.getFullYear(), s.getMonth(), s.getDate() + d); const off = (s.getDay() + 6) % 7, k = d + off; return new Date(s.getFullYear(), s.getMonth(), s.getDate() - off + k + 2 * Math.floor(k / 5)); };
const fmt = (m, d) => { const x = date(m, d); return x.getDate() + '. ' + MON[x.getMonth()]; };
const vn = (w) => (w.tatt ? w.name : '[' + w.name.replace(/[[\]]/g, '') + ']');
let D = {}, over = null, utenFra = null; const MC = () => 'people', TC = () => 'tasks';
const regn = (rad, T, off, et, now, gjort) => {
  const foran = {}, hvem = {}, krav = {}, brudd = [], K = []; for (const w in rad) rad[w].forEach((id, i) => { hvem[id] = w; foran[id] = i ? rad[w][i - 1] : null; });
  for (const id in hvem) if (!T[id].done) for (const a of T[id].deps || []) if (a in hvem && !T[a].done) K.push([a, id]);
  K.sort((p, q) => (p[1] < q[1] ? -1 : p[1] > q[1] ? 1 : p[0] < q[0] ? -1 : p[0] > q[0] ? 1 : 0));
  const etter = (a, b) => { const sett = new Set(), st = [a]; while (st.length) { const x = st.pop(); if (x === b) return true; if (sett.has(x)) continue; sett.add(x); if (foran[x]) st.push(foran[x]); if (krav[x]) st.push(...krav[x]); } return false; };
  for (const [a, b] of K) if (etter(a, b)) brudd.push([a, b]); else (krav[b] ??= []).push(a);
  const L = {}, S = {}, ferdig = (id) => { const st = [id]; while (st.length) { const x = st[st.length - 1]; if (S[x]) { st.pop(); continue; } const m = [foran[x], ...(krav[x] || [])].filter((y) => y && !S[y]); if (m.length) { st.push(...m); continue; } st.pop();
    const t = T[x], w = hvem[x], f = foran[x] ? S[foran[x]] : { x: off[w] || 0, px: off[w] || 0, forste: true }; let { x: fra, px, forste } = f, mp = 0, ms = 0; for (const a of krav[x] || []) { mp = Math.max(mp, L[a].pe); ms = Math.max(ms, L[a].e); }
    const P = et(w, x, Math.max(px, mp)); let q = { ...P }, ne = P.e;
    if (!t.done) { if (forste) { q = et(w, x, Math.max(P.s, fra, ms)); ne = q.e; if (now >= 0 && q.s < now) q.e = Math.max(q.e, now + 1); } else { q = et(w, x, Math.max(fra, ms, now >= 0 && P.s < now ? now : 0)); ne = q.e; } forste = false; } else if (!forste) { q = et(w, x, fra); ne = q.e; }
    L[x] = { ...q, ne, ps: P.s, pe: P.e }; fra = q.e; if (t.done && t.gjort) fra = Math.max(fra, Math.min(gjort(t) + 1, Math.max(now, 0))); S[x] = { x: fra, px: P.e, forste }; } };
  for (const id in hvem) ferdig(id); return { L, brudd };
};
const model = (S = D) => {
  const p = S.plan, helg = !!p.helg, idx = (d) => dagnr(start, d, helg), start = u.iso(p.start), today = new Date(), td = new Date(today.getFullYear(), today.getMonth(), today.getDate());
  const people = col(MC(), S).sort((a, b) => a.pos - b.pos || (a.id < b.id ? -1 : 1)), T = {}, order = {};
  for (const t of col(TC(), S)) T[t.id] = t;
  for (const w of people) order[w.id] = Object.values(T).filter((t) => t.who === w.id).sort((a, b) => a.pos - b.pos || (a.id < b.id ? -1 : 1)).map((t) => t.id);
  const base = order, use = (S === D && over) || order, L = {}, off = {}, now = idx(td), f = p.end ? u.iso(p.end) : null, borte = {}, tidl = {};
  for (const w of people) { off[w.id] = w.fra ? Math.max(0, idx(u.iso(w.fra))) : 0; const B = borte[w.id] = new Map(); for (const x of w.borte || []) { let d = u.iso(x.fra); const til = u.iso(x.til); for (let i = 0; d && til && d <= til && i < 400; i++) { if (helg || d.getDay() % 6) B.set(idx(d), x.t || 'Borte'); d = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1); } } }
  for (const id in T) tidl[id] = T[id].fra && !(S === D && utenFra === id) ? Math.max(0, idx(u.iso(T[id].fra))) : 0;
  // Når en oppgave kan ligge: ikke før tidligste start, og ikke på dager personen er borte
  const inn = (w, x) => { const B = borte[w]; while (B?.has(x)) x++; return x; }, fram = (w, x, n) => { const B = borte[w]; while (n > 0) { if (!B?.has(x)) n--; x++; } return x; };
  const et = (w, id, x) => { const a = inn(w, Math.max(x, tidl[id])); return { s: a, e: fram(w, a, T[id].days) }; };
  const gyldig = (rad) => Object.fromEntries(people.map((w) => [w.id, (rad[w.id] || []).filter((id) => T[id]?.days)])), regnUt = (rad) => regn(gyldig(rad), T, off, et, now, (t) => idx(u.iso(t.gjort))), R0 = regnUt(use), legg = (w, ids) => regnUt(Object.fromEntries(people.map((x) => [x.id, x.id === w ? ids : (use[x.id] || []).filter((id) => !ids.includes(id))]))).L;
  people.forEach((w, k) => { for (const id of use[w.id] || []) if (R0.L[id]) L[id] = { who: w.id, k, ...R0.L[id] }; });
  // Det som venter på en annen, er verken i gang eller for sent startet
  const venter = (id) => (T[id].deps || []).filter((a) => L[a] && !T[a].done && T[a].who !== T[id].who);
  const first = {}; for (const w of people) first[w.id] = (use[w.id] || []).find((id) => T[id] && !T[id].done);
  const kind = {}; for (const id in L) kind[id] = T[id].done ? 'done' : T[id].due && u.iso(T[id].due) <= td ? 'red' : venter(id).length ? 'blue' : first[L[id].who] === id ? (L[id].pe <= now ? 'yellow' : L[id].s > now ? 'blue' : 'green') : L[id].ps < now ? 'red' : 'blue';
  const forbi = new Set(Object.keys(L).filter((id) => !T[id].done && T[id].due && u.iso(T[id].due) <= td));
  const deps = []; for (const id in L) for (const a of T[id].deps || []) if (L[a]) deps.push([a, id]);
  const name = Object.fromEntries(people.map((w) => [w.id, vn(w)]));
  const apne = Object.keys(L).filter((id) => !T[id].done), ende = apne.length ? Math.max(...apne.map((id) => L[id].e)) : null, planE = Object.keys(L).length ? Math.max(...Object.values(L).map((l) => l.pe)) : null;
  const ut = { p, helg, forbi, legg, regnUt, venter, et, plass: (w, x, n) => { const a = inn(w, x); return { s: a, e: fram(w, a, n) }; }, borte, tidl, ende, planE, mp: (p.milepaeler || []).map((x) => ({ ...x, i: idx(u.iso(x.d)) })), mt: Object.keys(S).filter((k) => k.startsWith('meetings/')).map((k) => ({ id: k.slice(9), t: S[k].title, d: S[k].at.slice(0, 10), at: S[k].at, i: idx(u.iso(S[k].at.slice(0, 10))) })).sort((a, b) => (a.at < b.at ? -1 : 1)), off, start, people, T, order: use, base, L, now, end: f ? idx(f) + 1 : null, first, kind, deps, name, workday: helg || td.getDay() % 6 !== 0, bad: deps.filter(([a, b]) => !T[a].done && !T[b].done && L[b].s < L[a].e) };
  ut.feil = new Set([...ut.bad.map((q) => q[1]), ...sent(ut)]); return ut;
};
const tilst = (m, id) => (m.forbi.has(id) ? 'Fristen er passert' : KIND[m.kind[id]]) + (m.feil.has(id) ? ', går ikke opp' : '');
const lenkN = (a) => { const k = [[/^https:\/\/docs\.google\.com\/document/, 'Google-dokument'], [/^https:\/\/docs\.google\.com\/spreadsheets/, 'Google-regneark'], [/^https:\/\/docs\.google\.com\/presentation/, 'Google-presentasjon'], [/^https:\/\/drive\.google\.com\//, 'Google Disk'], [/^https:\/\/(www\.)?overleaf\.com\//, 'Overleaf']].find((x) => x[0].test(a)); return k ? k[1] : a; };
const lenk = (t) => String(t ?? '').split(/(https?:\/\/[^\s<>"]+)/).map((x, i) => { if (!(i % 2)) return esc(x); const h = /[.,;:!?)]+$/.exec(x)?.[0] || '', u2 = h ? x.slice(0, -h.length) : x; return `<a href="${esc(u2)}" target="_blank" rel="noopener noreferrer">${esc(lenkN(u2))}</a>${esc(h)}`; }).join('');
const iDag = () => isoS(new Date()), pluss = (d, n) => { const x = u.iso(d); return isoS(new Date(x.getFullYear(), x.getMonth(), x.getDate() + n)); };
const two = (n) => String(n).padStart(2, "0");
const MOTE = /^(?:møte|forelesning|veiledning|kollokvie|lab|intervju|presentasjon|eksamen|legetime|tannlege|time hos|meeting|lecture|interview|exam|appointment)(?![a-zæøå])/i, klT = (k) => +k.slice(0, 2) * 60 + +k.slice(3), klS = (k) => 'kl. ' + k.replace(':', '.');
const DAGN = [['søndag', 'sunday'], ['mandag', 'monday'], ['tirsdag', 'tuesday'], ['onsdag', 'wednesday'], ['torsdag', 'thursday'], ['fredag', 'friday'], ['lørdag', 'saturday']], MNDN = ['jan', 'feb', 'mar', 'apr', 'ma[iy]', 'jun', 'jul', 'aug', 'sep', 'o[kc]t', 'nov', 'de[sc]'];
const hurtig = (v) => {
  let t = v.trim(), d = '', g = '', kl = ''; const n = u.iso(iDag()), ta = (re, f) => { if (d) return; const k = re.exec(t); if (!k) return; const x = f(k); if (!x) return; const r = (t.slice(0, k.index) + ' ' + t.slice(k.index + k[0].length)).replace(/\s+/g, ' ').trim().replace(/[\s,]+(?:innen|frist|til|på|by|due|on)?:?$/i, '').replace(/^(?:innen|frist)\s+/i, ''); if (!r) return; t = r; d = x; }, S = '(?:^|[\\s,(])', E = '(?=$|[\\s,.)!])', neste = (k) => pluss(iDag(), (k - n.getDay() + 7) % 7), kal = (a, m, y) => { let q = new Date(y ? (+y < 100 ? 2000 + +y : +y) : n.getFullYear(), m - 1, +a); if (q.getMonth() !== m - 1) return ''; if (!y && q < n) q = new Date(n.getFullYear() + 1, m - 1, +a); return isoS(q); };
  { const k = /(?:^|[\s,(])(?:(?:innen|før|by|before)\s+)?(?:(?:kl\.?|klokka|klokken|at)\s*(\d{1,2})(?:[:.](\d{2}))?|(\d{1,2}):(\d{2}))(?=$|[\s,.)!])/i.exec(t); if (k) { const h = +(k[1] ?? k[3]), m = +(k[2] ?? k[4] ?? 0), r = (t.slice(0, k.index) + ' ' + t.slice(k.index + k[0].length)).replace(/\s+/g, ' ').trim(); if (h < 24 && m < 60 && r) { kl = two(h) + ':' + two(m); t = r; } } }
  const dn = (s) => DAGN.findIndex((l) => l.includes(s.toLowerCase())), alleD = DAGN.flat().join('|');
  ta(new RegExp(S + '(hver|annenhver|every|every other)\\s+(' + alleD + '|uke|week)' + E, 'i'), (k) => { const uke = dn(k[2]); g = /annen|other/i.test(k[1]) ? '2' : '1'; return uke < 0 ? pluss(iDag(), 7) : neste(uke); });
  ta(new RegExp(S + '(i dag|today)' + E, 'i'), () => iDag()); ta(new RegExp(S + '(i morgen|tomorrow)' + E, 'i'), () => pluss(iDag(), 1));
  ta(new RegExp(S + '(?:på\\s+|on\\s+)?(?:neste|førstkommende|next)\\s+(' + alleD + ')' + E, 'i'), (k) => { const x = neste(dn(k[1])); return x === iDag() ? pluss(x, 7) : x; });
  ta(new RegExp(S + '(?:på\\s+|on\\s+)?(' + alleD + ')' + E, 'i'), (k) => neste(dn(k[1])));
  ta(new RegExp(S + '(\\d{1,2})\\.?\\s?(' + MNDN.join('|') + ')[a-zæøå]*\\.?(?:\\s(\\d{4}))?' + E, 'i'), (k) => kal(k[1], MNDN.findIndex((m) => new RegExp('^' + m, 'i').test(k[2])) + 1, k[3]));
  ta(new RegExp(S + '(\\d{1,2})[./](\\d{1,2})(?:[./](\\d{4}|\\d{2}))?\\.?' + E), (k) => (+k[2] >= 1 && +k[2] <= 12 && +k[1] >= 1 ? kal(k[1], +k[2], k[3]) : ''));
  if (kl && !d) d = iDag();
  return { t: t.slice(0, 120), ...(d ? { d } : {}), ...(d && g ? { g } : {}), ...(kl ? { k: kl, ...(MOTE.test(t) ? { h: true } : {}) } : {}) };
};
