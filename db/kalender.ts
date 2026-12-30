// Kalenderabonnement: egne oppgaver, frister og møter som iCalendar. Nøkkelen i adressen er hemmelig
type O = Record<string, any>;
const DAG = 864e5, dag = (s: string) => new Date(s + "T00:00:00Z"), ymd = (d: Date) => d.toISOString().slice(0, 10).replace(/-/g, "");
const indeks = (a: Date, d: Date) => { const off = (a.getUTCDay() + 6) % 7, n = Math.round((+d - +a) / DAG) + off; return Math.floor(n / 7) * 5 + Math.min(((n % 7) + 7) % 7, 5) - off; };
const dato = (a: Date, i: number, helg: boolean) => { if (helg) return new Date(+a + i * DAG); const off = (a.getUTCDay() + 6) % 7, k = i + off; return new Date(+a + (k - off + 2 * Math.floor(k / 5)) * DAG); };
const esc = (s: unknown) => String(s ?? "").replace(/[\\;,]/g, "\\$&").replace(/\r?\n/g, "\\n");
const brett = (s: string) => { const en = new TextEncoder(); let r = "", n = 0; for (const c of s) { const w = en.encode(c).length; if (n + w > 73) { r += "\r\n "; n = 1; } r += c; n += w; } return r; };
// Møtene er lagret i norsk tid
const utc = (at: string) => { const g = new Date(at + ":00Z"), p = Object.fromEntries(new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Oslo", hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" }).formatToParts(g).map((x) => [x.type, x.value])); return new Date(+g - (Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute) - +g)); };
const st = (d: Date) => d.toISOString().replace(/[-:]|\.\d+/g, "");
export const lag = (planer: O[], naa = new Date()) => {
  const l = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Gruppeplan//NO", "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:Gruppeplan", "REFRESH-INTERVAL;VALUE=DURATION:PT4H", "X-PUBLISHED-TTL:PT4H"];
  const hend = (uid: string, x: string[]) => l.push("BEGIN:VEVENT", "UID:" + uid + "@gruppeplan", "DTSTAMP:" + st(naa), ...x, "END:VEVENT");
  for (const p of planer) {
    const a = dag(p.start), url = "URL:https://gruppeplan.vercel.app/#" + p.kode, ix = (s: string) => p.helg ? Math.round((+dag(s) - +a) / DAG) : indeks(a, dag(s)), idag = ix(new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Oslo" }).format(naa));
    // Samme regler som i appen: tidligste start, fravær, og at forsinkede oppgaver skyver resten
    for (const who in p.personer) {
      const w = p.personer[who], B = new Set<number>(); for (const x of w.borte || []) for (let d = dag(x.fra), i = 0; d <= dag(x.til) && i < 400; i++, d = new Date(+d + DAG)) if (p.helg || d.getUTCDay() % 6) B.add(p.helg ? Math.round((+d - +a) / DAG) : indeks(a, d));
      const inn = (x: number) => { while (B.has(x)) x++; return x; }, fram = (x: number, n: number) => { while (n > 0) { if (!B.has(x)) n--; x++; } return x; };
      const o = p.oppgaver.filter((t: O) => t.who === who).sort((x: O, y: O) => x.pos - y.pos || (x.id < y.id ? -1 : 1)); let x = w.fra ? Math.max(0, ix(w.fra)) : 0, px = x, forste = true;
      for (const t of o) {
        const et = (v: number) => { const s = inn(Math.max(v, t.fra ? Math.max(0, ix(t.fra)) : 0)); return { s, e: fram(s, t.days) }; }, P = et(px); let q = P;
        if (!t.done) { if (forste) { q = et(Math.max(P.s, x)); if (idag >= 0 && q.s < idag) q.e = Math.max(q.e, idag + 1); } else q = et(Math.max(x, idag >= 0 && P.s < idag ? idag : 0)); forste = false; } else if (!forste) q = et(x);
        px = P.e; x = q.e; if (t.done && t.gjort) x = Math.max(x, Math.min(ix(t.gjort) + 1, Math.max(idag, 0)));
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
