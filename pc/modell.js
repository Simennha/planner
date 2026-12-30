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
  // Planen (ps, pe) er slik den ble lagt. Prognosen (s, e) flytter det som er forsinket: ingenting ugjort kan bli ferdig før i dag
  const legg = (w, ids) => { let x = off[w] || 0, px = x, forste = true; const ut = {}; for (const id of ids) { const t = T[id]; if (!t?.days) continue; const P = et(w, id, px); let q = { ...P }, ne = P.e;
    if (!t.done) { if (forste) { q = et(w, id, Math.max(P.s, x)); if (now >= 0 && q.s < now) { ne = q.e; q.e = Math.max(q.e, now + 1); } else ne = q.e; } else { q = et(w, id, Math.max(x, now >= 0 && P.s < now ? now : 0)); ne = q.e; } forste = false; } else if (!forste) { q = et(w, id, x); ne = q.e; }
    ut[id] = { ...q, ne, ps: P.s, pe: P.e }; px = P.e; x = q.e; if (t.done && t.gjort) x = Math.max(x, Math.min(idx(u.iso(t.gjort)) + 1, Math.max(now, 0))); } return ut; };
  people.forEach((w, k) => { const q = legg(w.id, use[w.id] || []); for (const id in q) L[id] = { who: w.id, k, ...q[id] }; });
  const first = {}; for (const w of people) first[w.id] = (use[w.id] || []).find((id) => T[id] && !T[id].done);
  const kind = {}; for (const id in L) kind[id] = T[id].done ? 'done' : T[id].due && u.iso(T[id].due) <= td ? 'red' : first[L[id].who] === id ? (L[id].pe <= now ? 'yellow' : tidl[id] > Math.max(now, 0) ? 'blue' : 'green') : L[id].ps < now ? 'red' : 'blue';
  const forbi = new Set(Object.keys(L).filter((id) => !T[id].done && T[id].due && u.iso(T[id].due) <= td));
  const deps = []; for (const id in L) for (const a of T[id].deps || []) if (L[a]) deps.push([a, id]);
  const name = Object.fromEntries(people.map((w) => [w.id, vn(w)]));
  const apne = Object.keys(L).filter((id) => !T[id].done), ende = apne.length ? Math.max(...apne.map((id) => L[id].e)) : null, planE = Object.keys(L).length ? Math.max(...Object.values(L).map((l) => l.pe)) : null;
  const ut = { p, helg, forbi, legg, et, plass: (w, x, n) => { const a = inn(w, x); return { s: a, e: fram(w, a, n) }; }, borte, tidl, ende, planE, mp: (p.milepaeler || []).map((x) => ({ ...x, i: idx(u.iso(x.d)) })), mt: Object.keys(S).filter((k) => k.startsWith('meetings/')).map((k) => ({ id: k.slice(9), t: S[k].title, d: S[k].at.slice(0, 10), at: S[k].at, i: idx(u.iso(S[k].at.slice(0, 10))) })).sort((a, b) => (a.at < b.at ? -1 : 1)), off, start, people, T, order: use, base, L, now, end: f ? idx(f) + 1 : null, first, kind, deps, name, workday: helg || td.getDay() % 6 !== 0, bad: deps.filter(([a, b]) => !T[a].done && !T[b].done && L[b].s < L[a].e) };
  ut.feil = new Set([...ut.bad.map((q) => q[1]), ...sent(ut)]); return ut;
};
const tilst = (m, id) => (m.forbi.has(id) ? 'Fristen er passert' : KIND[m.kind[id]]) + (m.feil.has(id) ? ', går ikke opp' : '');
const lenkN = (a) => { const k = [[/^https:\/\/docs\.google\.com\/document/, 'Google-dokument'], [/^https:\/\/docs\.google\.com\/spreadsheets/, 'Google-regneark'], [/^https:\/\/docs\.google\.com\/presentation/, 'Google-presentasjon'], [/^https:\/\/drive\.google\.com\//, 'Google Disk'], [/^https:\/\/(www\.)?overleaf\.com\//, 'Overleaf']].find((x) => x[0].test(a)); return k ? k[1] : a; };
const lenk = (t) => String(t ?? '').split(/(https?:\/\/[^\s<>"]+)/).map((x, i) => { if (!(i % 2)) return esc(x); const h = /[.,;:!?)]+$/.exec(x)?.[0] || '', u2 = h ? x.slice(0, -h.length) : x; return `<a href="${esc(u2)}" target="_blank" rel="noopener noreferrer">${esc(lenkN(u2))}</a>${esc(h)}`; }).join('');
const iDag = () => isoS(new Date()), pluss = (d, n) => { const x = u.iso(d); return isoS(new Date(x.getFullYear(), x.getMonth(), x.getDate() + n)); };
const DAGN = [['søndag', 'sunday'], ['mandag', 'monday'], ['tirsdag', 'tuesday'], ['onsdag', 'wednesday'], ['torsdag', 'thursday'], ['fredag', 'friday'], ['lørdag', 'saturday']], MNDN = ['jan', 'feb', 'mar', 'apr', 'ma[iy]', 'jun', 'jul', 'aug', 'sep', 'o[kc]t', 'nov', 'de[sc]'];
const hurtig = (v) => {
  let t = v.trim(), d = '', g = ''; const n = u.iso(iDag()), ta = (re, f) => { if (d) return; const k = re.exec(t); if (!k) return; const x = f(k); if (!x) return; const r = (t.slice(0, k.index) + ' ' + t.slice(k.index + k[0].length)).replace(/\s+/g, ' ').trim().replace(/[\s,]+(?:innen|frist|til|på|by|due|on)?:?$/i, '').replace(/^(?:innen|frist)\s+/i, ''); if (!r) return; t = r; d = x; }, S = '(?:^|[\\s,(])', E = '(?=$|[\\s,.)!])', neste = (k) => pluss(iDag(), (k - n.getDay() + 7) % 7), kal = (a, m, y) => { let q = new Date(y ? (+y < 100 ? 2000 + +y : +y) : n.getFullYear(), m - 1, +a); if (q.getMonth() !== m - 1) return ''; if (!y && q < n) q = new Date(n.getFullYear() + 1, m - 1, +a); return isoS(q); };
  const dn = (s) => DAGN.findIndex((l) => l.includes(s.toLowerCase())), alleD = DAGN.flat().join('|');
  ta(new RegExp(S + '(hver|annenhver|every|every other)\\s+(' + alleD + '|uke|week)' + E, 'i'), (k) => { const uke = dn(k[2]); g = /annen|other/i.test(k[1]) ? '2' : '1'; return uke < 0 ? pluss(iDag(), 7) : neste(uke); });
  ta(new RegExp(S + '(i dag|today)' + E, 'i'), () => iDag()); ta(new RegExp(S + '(i morgen|tomorrow)' + E, 'i'), () => pluss(iDag(), 1));
  ta(new RegExp(S + '(?:på\\s+|on\\s+)?(' + alleD + ')' + E, 'i'), (k) => neste(dn(k[1])));
  ta(new RegExp(S + '(\\d{1,2})\\.?\\s?(' + MNDN.join('|') + ')[a-zæøå]*\\.?(?:\\s(\\d{4}))?' + E, 'i'), (k) => kal(k[1], MNDN.findIndex((m) => new RegExp('^' + m, 'i').test(k[2])) + 1, k[3]));
  ta(new RegExp(S + '(\\d{1,2})[./](\\d{1,2})(?:[./](\\d{4}|\\d{2}))?\\.?' + E), (k) => (+k[2] >= 1 && +k[2] <= 12 && +k[1] >= 1 ? kal(k[1], +k[2], k[3]) : ''));
  return { t: t.slice(0, 120), ...(d ? { d } : {}), ...(d && g ? { g } : {}) };
};
