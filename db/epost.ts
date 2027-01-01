// Sender engangskoder på e-post via Brevo. Hemmeligheter: BREVO_API_KEY og BREVO_AVSENDER.
const NETT = "https://gruppeplan.vercel.app";
const H = { "Access-Control-Allow-Origin": NETT, "Access-Control-Allow-Headers": "content-type", "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Content-Type": "application/json", "Cache-Control": "no-store" };
const svar = (j: unknown, status = 200) => new Response(JSON.stringify(j), { status, headers: H });

const ORD = {
  nb: { passord: "Bruk koden for å velge et nytt passord:", bekreft: "Bruk koden for å bekrefte e-posten din:", slutt: "Koden varer i 30 minutter. Ba du ikke om den, kan du se bort fra denne e-posten.", emne: (k: string) => `${k} er koden din i Gruppeplan` },
  en: { passord: "Use this code to choose a new password:", bekreft: "Use this code to confirm your email:", slutt: "The code lasts for 30 minutes. If you did not ask for it, you can ignore this email.", emne: (k: string) => `${k} is your Gruppeplan code` },
};
const send = async (til: string, slag: string, kode: string, sprak: "nb" | "en") => {
  const o = ORD[sprak], hva = slag === "passord" ? o.passord : o.bekreft, slutt = o.slutt;
  const r = await fetch("https://api.brevo.com/v3/smtp/email", {
    method: "POST",
    headers: { "api-key": Deno.env.get("BREVO_API_KEY")!, "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify({
      sender: { name: "Gruppeplan", email: Deno.env.get("BREVO_AVSENDER") }, to: [{ email: til }], subject: o.emne(kode),
      textContent: `${hva}\n\n${kode}\n\n${slutt}`,
      htmlContent: `<html lang="${sprak}"><body style="margin:0;padding:32px;background:#f7fafc;color:#13233a;font:16px/1.45 Barlow,Arial,sans-serif"><h1 style="margin:0 0 16px;font-size:26px">Gruppeplan</h1><p style="margin:0 0 12px">${hva}</p><p style="margin:0 0 16px;display:inline-block;padding:10px 16px;border:1px solid #b9cade;background:#ffffff;font-size:32px;font-weight:bold;letter-spacing:6px">${kode}</p><p style="margin:0;font-size:14px">${slutt}</p></body></html>`,
    }),
  });
  if (!r.ok) console.error("Brevo svarte", r.status, (await r.text()).slice(0, 300));
  return r.ok;
};

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: H });
  const klar = !!Deno.env.get("BREVO_API_KEY") && !!Deno.env.get("BREVO_AVSENDER");
  if (req.method === "GET") return svar({ klar });
  if (req.method !== "POST") return svar({ feil: "ugyldig" }, 405);
  if (!klar) return svar({ feil: "epost_av" });
  try {
    const { slag, epost = null, token = null, sprak = "nb" } = await req.json();
    const n = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
    const r = await fetch(Deno.env.get("SUPABASE_URL") + "/rest/v1/rpc/gp_intern_kode", {
      method: "POST", headers: { apikey: n, Authorization: "Bearer " + n, "Content-Type": "application/json" },
      body: JSON.stringify({ slag, epost, token, ip: (req.headers.get("x-forwarded-for") || "").split(",")[0].trim() }),
    });
    const j = await r.json();
    if (!r.ok) { if (!["ingen_bruker", "ugyldig_epost", "ugyldig"].includes(j?.message)) console.error("Databasen svarte", r.status, j?.code, j?.message); return svar({ feil: j?.message || "ukjent" }); }
    if (j.feil) return svar(j);
    if (j.til && !(await send(j.til, slag, j.kode, sprak === "en" ? "en" : "nb"))) return svar({ feil: "epost_feilet" });
    return svar({ ok: true });
  } catch (e) { console.error("Feil", (e as Error).message); return svar({ feil: "ukjent" }, 500); }
});
