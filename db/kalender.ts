// Kalenderabonnement: egne oppgaver, frister og møter som iCalendar. Nøkkelen i adressen er hemmelig
type O = Record<string, any>;
const DAG = 864e5, dag = (s: string) => new Date(s + "T00:00:00Z"), ymd = (d: Date) => d.toISOString().slice(0, 10).replace(/-/g, "");
const indeks = (a: Date, d: Date) => { const off = (a.getUTCDay() + 6) % 7, n = Math.round((+d - +a) / DAG) + off; return Math.floor(n / 7) * 5 + Math.min(((n % 7) + 7) % 7, 5) - off; };
const dato = (a: Date, i: number, helg: boolean) => { if (helg) return new Date(+a + i * DAG); const off = (a.getUTCDay() + 6) % 7, k = i + off; return new Date(+a + (k - off + 2 * Math.floor(k / 5)) * DAG); };
const esc = (s: unknown) => String(s ?? "").replace(/[\\;,]/g, "\\$&").replace(/\r?\n/g, "\\n");
const brett = (s: string) => { const en = new TextEncoder(); let r = "", n = 0; for (const c of s) { const w = en.encode(c).length; if (n + w > 73) { r += "\r\n "; n = 1; } r += c; n += w; } return r; };
// Samme regnestykke som regn i web/kilde/03-modell.js
export const regn = (rad: Record<string, string[]>, T: O, off: O, et: (w: string, id: string, x: number) => O, now: number, gjort: (t: O) => number) => {
  const foran: O = {}, hvem: O = {}, krav: O = {}, brudd: string[][] = [], K: string[][] = []; for (const w in rad) rad[w].forEach((id, i) => { hvem[id] = w; foran[id] = i ? rad[w][i - 1] : null; });
  for (const id in hvem) if (!T[id].done) for (const a of T[id].deps || []) if (a in hvem && !T[a].done) K.push([a, id]);
  K.sort((p, q) => (p[1] < q[1] ? -1 : p[1] > q[1] ? 1 : p[0] < q[0] ? -1 : p[0] > q[0] ? 1 : 0));
  const etter = (a: string, b: string) => { const sett = new Set<string>(), st = [a]; while (st.length) { const x = st.pop()!; if (x === b) return true; if (sett.has(x)) continue; sett.add(x); if (foran[x]) st.push(foran[x]); if (krav[x]) st.push(...krav[x]); } return false; };
  for (const [a, b] of K) if (etter(a, b)) brudd.push([a, b]); else (krav[b] ??= []).push(a);
  const L: O = {}, S: O = {}, ferdig = (id: string) => { const st = [id]; while (st.length) { const x = st[st.length - 1]; if (S[x]) { st.pop(); continue; } const m = [foran[x], ...(krav[x] || [])].filter((y) => y && !S[y]); if (m.length) { st.push(...m); continue; } st.pop();
    const t = T[x], w = hvem[x], f = foran[x] ? S[foran[x]] : { x: off[w] || 0, px: off[w] || 0, forste: true }; let { x: fra, px, forste } = f, mp = 0, ms = 0; for (const a of krav[x] || []) { mp = Math.max(mp, L[a].pe); ms = Math.max(ms, L[a].e); }
    const P = et(w, x, Math.max(px, mp)); let q = { ...P }, ne = P.e;
    if (!t.done) { if (forste) { q = et(w, x, Math.max(P.s, fra, ms)); ne = q.e; if (now >= 0 && q.s < now) q.e = Math.max(q.e, now + 1); } else { q = et(w, x, Math.max(fra, ms, now >= 0 && P.s < now ? now : 0)); ne = q.e; } forste = false; } else if (!forste) { q = et(w, x, fra); ne = q.e; }
    L[x] = { ...q, ne, ps: P.s, pe: P.e }; fra = q.e; if (t.done && t.gjort) fra = Math.max(fra, Math.min(gjort(t) + 1, Math.max(now, 0))); S[x] = { x: fra, px: P.e, forste }; } };
  for (const id in hvem) ferdig(id); return { L, brudd };
};
// Møtene er lagret i norsk tid
const utc = (at: string) => { const g = new Date(at + ":00Z"), p = Object.fromEntries(new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Oslo", hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" }).formatToParts(g).map((x) => [x.type, x.value])); return new Date(+g - (Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute) - +g)); };
const st = (d: Date) => d.toISOString().replace(/[-:]|\.\d+/g, "");
export const lag = (planer: O[], naa = new Date()) => {
  const l = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Gruppeplan//NO", "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:Gruppeplan", "REFRESH-INTERVAL;VALUE=DURATION:PT4H", "X-PUBLISHED-TTL:PT4H"];
  const hend = (uid: string, x: string[]) => l.push("BEGIN:VEVENT", "UID:" + uid + "@gruppeplan", "DTSTAMP:" + st(naa), ...x, "END:VEVENT");
  for (const p of planer) {
    const a = dag(p.start), url = "URL:https://gruppeplan.vercel.app/#" + p.kode, ix = (s: string) => p.helg ? Math.round((+dag(s) - +a) / DAG) : indeks(a, dag(s)), idag = ix(new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Oslo" }).format(naa));
    // Samme regler som i appen: tidligste start, fravær, og at forsinkede oppgaver skyver resten
    const T: O = {}, off: O = {}, B: O = {}, rad: Record<string, string[]> = {}; for (const t of p.oppgaver) T[t.id] = t;
    for (const who in p.personer) { const w = p.personer[who], b = B[who] = new Set<number>(); off[who] = w.fra ? Math.max(0, ix(w.fra)) : 0; for (const x of w.borte || []) for (let d = dag(x.fra), i = 0; d <= dag(x.til) && i < 400; i++, d = new Date(+d + DAG)) if (p.helg || d.getUTCDay() % 6) b.add(p.helg ? Math.round((+d - +a) / DAG) : indeks(a, d));
      rad[who] = p.oppgaver.filter((t: O) => t.who === who && t.days).sort((x: O, y: O) => x.pos - y.pos || (x.id < y.id ? -1 : 1)).map((t: O) => t.id); }
    const et = (w: string, id: string, v: number) => { let x = Math.max(v, T[id].fra ? Math.max(0, ix(T[id].fra)) : 0), n = T[id].days; while (B[w].has(x)) x++; const s = x; while (n > 0) { if (!B[w].has(x)) n--; x++; } return { s, e: x }; };
    const { L } = regn(rad, T, off, et, idag, (t) => ix(t.gjort));
    for (const who in rad) {
      for (const tid of rad[who]) {
        const t = T[tid], q = L[tid];
        if (who !== p.meg && !(t.med || []).includes(p.meg)) continue;
        const id = p.kode + "-" + t.id; hend(id, ["DTSTART;VALUE=DATE:" + ymd(dato(a, q.s, p.helg)), "DTEND;VALUE=DATE:" + ymd(new Date(+dato(a, q.e - 1, p.helg) + DAG)), "SUMMARY:" + esc((t.done ? "Ferdig: " : "") + t.title), "DESCRIPTION:" + esc(p.tittel + (t.desc ? "\n" + t.desc : "")), "TRANSP:TRANSPARENT", url]);
        if (t.due && !t.done) hend(id + "-frist", ["DTSTART;VALUE=DATE:" + t.due.replace(/-/g, ""), "SUMMARY:" + esc("Frist: " + t.title), "DESCRIPTION:" + esc(p.tittel), "TRANSP:TRANSPARENT", url]);
      }
    }
    (p.milepaeler || []).forEach((x: O, i: number) => hend(p.kode + "-m" + i, ["DTSTART;VALUE=DATE:" + x.d.replace(/-/g, ""), "SUMMARY:" + esc("Milepæl: " + x.t), "DESCRIPTION:" + esc(p.tittel), "TRANSP:TRANSPARENT", url]));
    if (p.slutt) hend(p.kode + "-frist", ["DTSTART;VALUE=DATE:" + p.slutt.replace(/-/g, ""), "SUMMARY:" + esc("Frist: " + p.tittel), "TRANSP:TRANSPARENT", url]);
    for (const m of p.moter) { const f = utc(m.at.slice(0, 16)); hend(p.kode + "-" + m.id, ["DTSTART:" + st(f), "DTEND:" + st(new Date(+f + m.mins * 6e4)), "SUMMARY:" + esc(m.title), ...(m.place ? ["LOCATION:" + esc(m.place)] : []), "DESCRIPTION:" + esc(p.tittel + (m.agenda ? "\n" + m.agenda : "")), url]); }
  }
  return [...l, "END:VCALENDAR"].map(brett).join("\r\n") + "\r\n";
};
if ((globalThis as any).Deno) Deno.serve(async (req: Request) => {
  const k = new URL(req.url).searchParams.get("n") || ""; if (!/^[0-9a-f]{40}$/.test(k)) return new Response("Ukjent kalender", { status: 404 });
  try {
    const n = Deno.env.get("SUPABASE_ANON_KEY")!, r = await fetch(Deno.env.get("SUPABASE_URL") + "/rest/v1/rpc/gp_kalender", { method: "POST", headers: { apikey: n, Authorization: "Bearer " + n, "Content-Type": "application/json" }, body: JSON.stringify({ nokkel: k }) });
    const j = await r.json(); if (!r.ok) throw new Error(j?.message); if (j.feil) return new Response("Ukjent kalender", { status: 404 });
    return new Response(lag(j.planer), { headers: { "Content-Type": "text/calendar; charset=utf-8", "Cache-Control": "private, max-age=900" } });
  } catch (e) { console.error("Feil", (e as Error).message); return new Response("Prøv igjen senere", { status: 500 }); }
});
