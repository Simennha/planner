// Modell
const dagnr = (start, d, helg) => (helg ? Math.round((d - start) / 864e5) : u.index(start, d));
let ark = null, arkT = 0, kommentarer = [], hjelp = false, toastT = 0, vissBytt = false, kalN; let trykk = {}, qfK = '', over = null, drag = null, pil = null, prk = null;
let utenFra = null;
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
// De ferdige forrest i raden ligger fast. En oppgave som er gjort ferdig før tiden, står i køen med de andre
const ferdN = (m, w) => { const l = m.base[w] || [], i = l.findIndex((k) => !m.T[k].done); return i < 0 ? l.length : i; };
const tilst = (m, id) => (m.forbi.has(id) ? 'Fristen er passert' : KIND[m.kind[id]]) + (m.feil.has(id) ? ', går ikke opp' : '');
const fristD = (t) => (t.due ? u.iso(t.due) : null), kort = (x) => x.getDate() + '. ' + MON[x.getMonth()];
const fristEtter = (m, t) => Math.min(...[fristD(t), m.p.end ? u.iso(m.p.end) : null].map((f) => (f ? dagnr(m.start, f, m.helg) : Infinity)));
const sent = (m) => Object.keys(m.L).filter((k) => !m.T[k].done && m.L[k].e > fristEtter(m, m.T[k]));
const TIL = { done: 'Ferdig', green: 'I gang', yellow: 'Over tiden', red: 'Skulle vært startet' };
const gjort = (t) => { const n = t.sjekk?.length || 0; return [t.done ? n : (t.sjekk || []).filter((x) => x.ok).length, n]; };
// Inndelingen: streker for hvert gjøremål. fra og bredde er brukt når blokken er delt over flere uker
const delt = (n, fra = 0, tot = 1) => (n > 1 ? `<i class="in" style="left:${-fra * 100}%;width:calc(${tot * 100}% + 1px);--n:${n}"></i>` : '');
const blinfo = (t, m) => (t.fast && !t.done ? 'Står fast' : m && m.forbi.has(t.id) ? 'Fristen er passert' : (m && TIL[m.kind[t.id]]) || dg(t.days)) + (t.sjekk?.length ? ', ' + gjort(t)[0] + ' av ' + t.sjekk.length : '') + (t.due ? ', frist ' + kort(fristD(t)) : '') + (m && t.med?.some((w) => m.name[w]) ? ', med ' + t.med.filter((w) => m.name[w]).map((w) => m.name[w]).join(' og ') : '');
const avvik = (m) => { if (!m.ende || !m.end) return null; let d = m.end - m.ende; return d; };
const prognose = (m) => { if (!m.ende || m.now < 0) return ''; const d = avvik(m), nar = fmt(m, m.ende - 1); return d === null ? `Trolig ferdig ${nar}` : d === 0 ? `<strong class="rodt">Trolig ferdig ${nar}, men må være ferdig dagen før fristen</strong>` : d < 0 ? `<strong class="rodt">Trolig ferdig ${nar}, ${dg(-d)} etter fristen</strong>` : `Trolig ferdig ${nar}, ${dg(d)} før fristen`; };
const date = (m, d) => { const s = m.start; if (m.helg) return new Date(s.getFullYear(), s.getMonth(), s.getDate() + d); const off = (s.getDay() + 6) % 7, k = d + off; return new Date(s.getFullYear(), s.getMonth(), s.getDate() - off + k + 2 * Math.floor(k / 5)); };
const fmt = (m, d) => { const x = date(m, d); return x.getDate() + '. ' + MON[x.getMonth()]; };
const leder = (m) => !!m.people.find((w) => w.id === me)?.leder;
const movable = (m, id) => !!me && !m.T[id].done && (leder(m) || m.T[id].who === me || m.first[m.T[id].who] !== id);

