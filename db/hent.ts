// Henter en kalenderlenke for brukeren og lagrer opptatt tid og frister. Navn og rom lagres bare for undervisning og eksamen, ikke for andre avtaler
type O = Record<string, any>;
const two = (n: number) => String(n).padStart(2, "0"), DAG = 864e5;
// Alt regnes i norsk veggtid, som om den var UTC. Da virker gjentakelser riktig over sommertid
const oslo = (d: Date) => { const p = Object.fromEntries(new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Oslo", hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" }).formatToParts(d).map((x) => [x.type, x.value])); return new Date(Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute)); };
const tid = (v: string) => { const k = /^(\d{4})(\d\d)(\d\d)(?:T(\d\d)(\d\d)\d\d(Z?))?/.exec(v || ""); if (!k) return null; const d = new Date(Date.UTC(+k[1], +k[2] - 1, +k[3], +(k[4] || 0), +(k[5] || 0))); return k[6] ? oslo(d) : d; };
const KODE = "[A-ZÆØÅ]{2,6}\\d{3,4}[A-Z]?";
const iso = (d: Date) => d.toISOString().slice(0, 16), un = (s: string) => s.replace(/\\n/gi, " ").replace(/\\([\\;,])/g, "$1").trim();
export const les = (tekst: string, naa = new Date()) => {
  const f = tekst.replace(/\r?\n[ \t]/g, ""), fra = new Date(+oslo(naa) - 2 * DAG), til = new Date(+fra + 215 * DAG), opptatt: string[][] = [], frister: O[] = [], emner = new Set<string>(), eks: O[] = [];
  const alle = (b: string, k: string) => [...b.matchAll(new RegExp("^" + k + "(?:;[^:\\r\\n]*)?:(.*)$", "gm"))].map((x) => x[1].trim()), en = (b: string, k: string) => alle(b, k)[0] || "";
  const H = f.split("BEGIN:VEVENT").slice(1).map((b) => b.split("END:VEVENT")[0].split("BEGIN:VALARM")[0]), flyttet: Record<string, Set<number>> = {};
  for (const b of H) { const r = tid(en(b, "RECURRENCE-ID")); if (r) (flyttet[en(b, "UID")] ??= new Set()).add(+r); }
  // ntnu.1024.no: alt er studiet, også når brukeren har gitt emnet et eget navn
  const fra1024 = (b: string) => /^(lecture-\d+-\d{8}|exam-\d+)@ntnu\.1024\.no$/.test(en(b, "UID"));
  const legg = (a: Date, z: Date, s: string[]) => { if (z > fra && a < til && opptatt.length < 2000) opptatt.push([iso(a), iso(z), ...s]); };
  // Studiet kjennes igjen på en emnekode eller et undervisningsord
  const studie = (b: string) => { const t = un(en(b, "SUMMARY")); return fra1024(b) || /(?<![\p{L}\d])[A-ZÆØÅ]{2,6}[- ]?\d{3,4}[A-Z]?(?![\p{L}\d])/u.test(t) || /(?<!\p{L})(eksamen|exam|forelesning|lecture|øvingstime|øvingsforelesning|datalab|regneøving)/iu.test(t) ? [t.slice(0, 120), un(en(b, "LOCATION")).slice(0, 80)] : []; };
  for (const b of H) {
    if (/CANCELLED/.test(en(b, "STATUS"))) continue; const rs = en(b, "DTSTART"), a = tid(rs); if (!a) continue; const hel = !rs.includes("T"), uid = en(b, "UID");
    const w = /^P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?)?/.exec(en(b, "DURATION")), z = tid(en(b, "DTEND")) || new Date(+a + (w ? ((+w[1] || 0) * 1440 + (+w[2] || 0) * 60 + (+w[3] || 0)) * 6e4 : 0)), len = +z - +a, rr = en(b, "RRULE");
    // Eksamen kan mangle klokkeslett og varighet, og en hjemmeeksamen går over dager. Da lagres bare når den er, uten å ta opp tid
    if (fra1024(b)) { const k = new RegExp(KODE + "$").exec(un(en(b, "SUMMARY")).split(" ")[0])?.[0] || new RegExp("\\((" + KODE + ")\\)$").exec(un(en(b, "DESCRIPTION")))?.[1]; if (k) emner.add(k); }
    if (/^exam-/.test(uid) && fra1024(b)) { const n = opptatt.length, [t, r] = studie(b), e = hel || len > DAG ? z : a; legg(hel || len <= 0 || len > DAG ? e : a, hel || len <= 0 || len > DAG ? e : z, [/eksamen|\bexam/i.test(t) ? t : "Eksamen, " + t, r]); if (opptatt.length > n) eks.push({ kode: new RegExp("\\((" + KODE + ")\\)$").exec(un(en(b, "DESCRIPTION")))?.[1], rad: opptatt[n] }); continue; }
    // Innleveringer fra Canvas har «assignment» i id-en. Andre hendelser uten varighet regnes også som frister
    if (/assignment/i.test(uid) || (!hel && !len && !rr)) { if (a >= new Date(+fra + DAG) && a < til && frister.length < 300) { const t = un(en(b, "SUMMARY")), k = /\s*\[([^\]]+)\]$/.exec(t); frister.push({ u: uid.slice(0, 200), t: (k ? t.slice(0, k.index) : t).slice(0, 120) || "Uten navn", f: k ? k[1].slice(0, 60) : "", d: iso(a).slice(0, 10) }); } continue; }
    if (hel || (/TRANSPARENT/.test(en(b, "TRANSP")) && !fra1024(b)) || len <= 0) continue; const s = studie(b); if (!rr) { legg(a, z, s); continue; }
    const r = Object.fromEntries(rr.split(";").map((x) => x.split("="))), int = +r.INTERVAL || 1, slutt = r.UNTIL ? tid(r.UNTIL.includes("T") ? r.UNTIL : r.UNTIL + "T235959") : null, ex = new Set(alle(b, "EXDATE").flatMap((x) => x.split(",")).map((x) => +(tid(x) || 0))), fl = flyttet[uid], ND = ["SU", "MO", "TU", "WE", "TH", "FR", "SA"], by = r.BYDAY ? r.BYDAY.split(",").map((x: string) => ND.indexOf(x.slice(-2))) : null, uke = (d: Date) => Math.floor((Math.floor(+d / DAG) + 3) / 7); let n = 0;
    for (let i = 0; i < 4000; i++) { const x = new Date(+a + i * DAG); if (x >= til || (slutt && x > slutt) || (r.COUNT && n >= +r.COUNT)) break; const mnd = (x.getUTCFullYear() - a.getUTCFullYear()) * 12 + x.getUTCMonth() - a.getUTCMonth();
      const ok = r.FREQ === "DAILY" ? i % int === 0 && (!by || by.includes(x.getUTCDay())) : r.FREQ === "WEEKLY" ? (uke(x) - uke(a)) % int === 0 && (by || [a.getUTCDay()]).includes(x.getUTCDay()) : r.FREQ === "MONTHLY" ? !by && x.getUTCDate() === a.getUTCDate() && mnd % int === 0 : x.getUTCDate() === a.getUTCDate() && x.getUTCMonth() === a.getUTCMonth();
      if (!ok) continue; n++; if (!ex.has(+x) && !fl?.has(+x)) legg(x, new Date(+x + len), s); }
  }
  return { navn: un(en(f, "X-WR-CALNAME")).slice(0, 80), opptatt: opptatt.sort((p, q) => (p[0] < q[0] ? -1 : 1)), frister: frister.sort((p, q) => (p.d < q.d ? -1 : 1)), emner: [...emner].slice(0, 12), eks };
};
// Bare vanlige nettadresser: ikke IP-er, porter, innlogging i adressen eller interne navn
export const lovlig = (s: string) => { let x: URL; try { x = new URL(String(s).trim().replace(/^webcals?:/i, "https:")); } catch { return null; } const h = x.hostname.toLowerCase(); return x.protocol === "https:" && !x.port && !x.username && !x.password && /^[a-z0-9.-]+\.[a-z][a-z0-9-]+$/.test(h) && !/(^|\.)(localhost|local|internal|localdomain|lan|home|arpa|test|example|invalid|onion)$/.test(h) ? x : null; };
// Emnesiden til NTNU: dato, klokkeslett og varighet på ordinær eksamen, og innleveringer. Leses som tekstlinjer, så utseendet på siden ikke betyr noe
export const lesEksamen = (side: string): O[] => {
  const N: Record<string, string> = { nbsp: " ", amp: "&", aelig: "æ", AElig: "Æ", oslash: "ø", Oslash: "Ø", aring: "å", Aring: "Å" }, L = side.replace(/<(script|style)\b[\s\S]*?<\/\1>|<!--[\s\S]*?-->/gi, "").replace(/\s+/g, " ").replace(/<[^>]*>/g, "\n").replace(/&#(x?)([0-9a-f]+);/gi, (_, x, n) => String.fromCodePoint(Math.min(0x10ffff, parseInt(n, x ? 16 : 10)))).replace(/&(\w+);/g, (a, n) => N[n] ?? a).split("\n").map((x) => x.replace(/\s+/g, " ").trim()).filter(Boolean);
  const LAB = /^(Vekting|Hjelpemiddel|Hjelpemidler|Dato|Tid|Varighet|Eksamenssystem|Sted og rom.*|(Ordinær|Utsatt) eksamen.*)$/, ut: O[] = []; let ord = false;
  for (let i = 0; i < L.length && ut.length < 20; i++) { const o = /^(Ordinær|Utsatt) eksamen/.exec(L[i]); if (o) ord = o[1] === "Ordinær"; if (!ord || L[i] !== "Vekting") continue;
    const v: O = {}; let k = "Vekting"; for (let j = i + 1; j < L.length && j < i + 40 && !/^(Vekting|Sted og rom|(Ordinær|Utsatt) eksamen)/.test(L[j]); j++) if (LAB.test(L[j])) k = L[j]; else v[k] = ((v[k] || "") + " " + L[j]).trim();
    const inn = /Innlevering/.test(v.Dato || ""), siste = (x = "") => (inn ? x.slice(Math.max(0, x.lastIndexOf("Innlevering"))) : x), d = /(\d\d)\.(\d\d)\.(\d{4})/.exec(siste(v.Dato)), t = /(\d\d)[:.](\d\d)/.exec(siste(v.Tid)), h = /(\d+(?:,\d+)?) time/.exec(v.Varighet || "");
    if (d) ut.push({ t: L[i - 1].slice(0, 60), d: `${d[3]}-${d[2]}-${d[1]}`, k: t ? t[1] + ":" + t[2] : "", m: h ? Math.round(+h[1].replace(",", ".") * 60) : 0, inn }); }
  return ut;
};
// NTNU går foran datoene fra 1024. Har NTNU ingen dato for emnet, beholdes den som står
export const medEksamen = (k: O, E: Record<string, O[]>, naa = new Date()) => {
  const fra = iso(new Date(+oslo(naa) - 2 * DAG)), til = iso(new Date(+oslo(naa) + 213 * DAG));
  for (const kode of k.emner) { const e = (E[kode] || []).filter((x) => x.d >= fra.slice(0, 10) && x.d < til); if (!e.length) continue;
    const bort = new Set(k.eks.filter((x: O) => x.kode === kode).map((x: O) => x.rad)); k.opptatt = k.opptatt.filter((x: string[]) => !bort.has(x));
    for (const x of e) { if (x.inn) { k.frister.push({ u: `ntnu-${kode}-${x.t}-${e.indexOf(x)}`, t: x.t, f: kode, d: x.d }); continue; } const a = x.d + "T" + (x.k || "00:00"), len = x.k && x.m <= 1440 ? x.m : 0; k.opptatt.push([a, iso(new Date(+new Date(a + "Z") + len * 6e4)), (/eksamen/i.test(x.t) ? "" : "Eksamen, ") + x.t + " " + kode, ""]); } }
  k.opptatt.sort((p: string[], q: string[]) => (p[0] < q[0] ? -1 : 1)); k.frister.sort((p: O, q: O) => (p.d < q.d ? -1 : 1)); return k;
};
// ntnu.1024.no: lenken lagres som navnet alene, og riktig semester velges hver gang den hentes. Høsten varer til eksamenene er over 21. desember
export const navn1024 = (x: URL) => x.hostname !== "ntnu.1024.no" ? null : (/^\/\d{4}\/(?:spring|fall|var|host)\/([\w-]{1,50})(?:\/|$)/.exec(x.pathname) || /^\/(?!\d+\/?$)([\w-]{1,50})\/?$/.exec(x.pathname))?.[1] ?? null;
export const feed1024 = (n: string, naa = new Date()) => { const d = iso(oslo(naa)), aar = +d.slice(0, 4), md = d.slice(5, 10); return `https://ntnu.1024.no/${md > "12-21" ? aar + 1 : aar}/${md >= "07-01" && md <= "12-21" ? "host" : "var"}/${n}/ical/`; };
// Et vanlig navn kan peke på en intern adresse
export const intern = (ip: string) => /^(0|10|127|169\.254|192\.168|172\.(1[6-9]|2\d|3[01])|100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\./.test(ip) || /^(::1?$|f[cde]|::ffff:)/i.test(ip);
const trygg = async (h: string) => { const D = (globalThis as any).Deno; for (const t of ["A", "AAAA"]) { let l: string[] = []; try { l = await D.resolveDns(h, t); } catch { continue; } if (l.some(intern)) return false; } return true; };
const lesKropp = async (r: Response) => { const l = r.body!.getReader(), d = new TextDecoder(); let t = "", n = 0; for (;;) { const { done, value } = await l.read(); if (done) break; n += value.length; if (n > 5e6) { await l.cancel(); throw { kode: "kalender_stor" }; } t += d.decode(value, { stream: true }); } return t; };
const hentTekst = async (s: string) => {
  let x = lovlig(s); const plan = x && navn1024(x); if (plan) x = new URL(feed1024(plan)); for (let i = 0; i < 5; i++) { if (!x) throw { kode: "ugyldig_kalender" }; if (!(await trygg(x.hostname))) throw { kode: "ugyldig_kalender" };
    const r = await fetch(x, { redirect: "manual", headers: { Accept: "text/calendar, text/plain;q=0.5", "User-Agent": "Gruppeplan/1.0 (kalenderabonnement)" }, signal: AbortSignal.timeout(12000) }).catch(() => { throw { kode: "kalender_nede" }; });
    if (r.status >= 300 && r.status < 400) { const l = r.headers.get("location"); await r.body?.cancel(); x = l ? lovlig(new URL(l, x).href) : null; continue; }
    if (plan && r.status === 404) throw { kode: "plan_mangler" };
    if (!r.ok || !r.body) throw { kode: r.status === 404 || r.status === 401 || r.status === 403 || r.status === 410 ? "kalender_avvist" : "kalender_nede" };
    const t = await lesKropp(r);
    if (!/BEGIN:VCALENDAR/.test(t)) throw { kode: "ikke_kalender" }; return { t, vert: x.hostname };
  } throw { kode: "kalender_nede" };
};
if ((globalThis as any).Deno) {
  const env = (k: string) => (globalThis as any).Deno.env.get(k)!, CORS = { "Access-Control-Allow-Origin": "https://gruppeplan.vercel.app", "Access-Control-Allow-Headers": "content-type, apikey, authorization", "Vary": "Origin" };
  const svar = (j: unknown, status = 200) => new Response(JSON.stringify(j), { status, headers: { ...CORS, "Content-Type": "application/json" } });
  const rpc = async (fn: string, a: unknown) => { const n = env("SUPABASE_SERVICE_ROLE_KEY"), r = await fetch(env("SUPABASE_URL") + "/rest/v1/rpc/gp_kal_" + fn, { method: "POST", headers: { apikey: n, Authorization: "Bearer " + n, "Content-Type": "application/json" }, body: JSON.stringify(a) }); const j = await r.json().catch(() => null); if (!r.ok) throw { kode: /^[a-z_]{3,40}$/.test(j?.message) ? j.message : null, tekst: r.status + " " + j?.message }; return j; };
  // Svarer ikke NTNU, brukes datoene fra timeplanen
  const eksamener = async (koder: string[]) => { const E: Record<string, O[]> = await rpc("eksamen", { koder }); await Promise.all(koder.filter((k) => !E[k]).map(async (k) => { try { const r = await fetch("https://www.ntnu.no/studier/emner/" + encodeURIComponent(k), { headers: { Accept: "text/html", "Accept-Language": "nb", "User-Agent": "Gruppeplan/1.0 (eksamensdatoer)" }, signal: AbortSignal.timeout(8000) }); if (!r.ok && r.status !== 404) { await r.body?.cancel(); return; } const d = r.ok ? lesEksamen(await lesKropp(r)) : (await r.body?.cancel(), []); E[k] = d; await rpc("eksamen_ny", { kode: k, data: d }); } catch (e) { console.error("Eksamen", k, (e as any).tekst ?? (e as any).message ?? (e as any).kode); } })); return E; };
  (globalThis as any).Deno.serve(async (req: Request) => {
    if (req.method === "OPTIONS") return new Response("ok", { headers: CORS }); if (req.method !== "POST") return svar({ message: "ugyldig" }, 405);
    try {
      const { token, lenke, id } = await req.json(); let l: string | null = null;
      if (lenke) { const x = lovlig(lenke); if (!x) return svar({ message: "ugyldig_kalender" }, 400); const n = navn1024(x); l = n ? "https://ntnu.1024.no/" + n : x.href; } else if (!/^[0-9a-f-]{36}$/.test(id)) return svar({ message: "ugyldig" }, 400);
      const s = await rpc("start", { token: String(token ?? ""), lenke: l, id: l ? null : id }); if (!s.lenke) return svar({ ok: true });
      try { const { t, vert } = await hentTekst(s.lenke), k = les(t); if (k.emner.length) try { medEksamen(k, await eksamener(k.emner)); } catch (e) { console.error("Eksamen", (e as any).tekst ?? (e as Error).message); } await rpc("lagre", { ...s, navn: k.navn || vert, opptatt: k.opptatt, frister: k.frister, feil: null }); return svar({ ok: true, opptatt: k.opptatt.length, frister: k.frister.length }); }
      catch (e) { const kode = (e as any).kode; if (!kode) throw e; if (!l) await rpc("lagre", { ...s, navn: "", opptatt: [], frister: [], feil: kode }); return svar({ message: kode }, 400); }
    } catch (e) { const k = (e as any).kode; if (!k) console.error("Feil", (e as any).tekst ?? (e as Error).message); return svar({ message: k ?? "kalender_nede" }, 400); }
  });
}
