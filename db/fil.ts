// Filer på oppgaver. Databasen avgjør hvem som får gjøre hva; innholdet går rett mellom nettleseren og en lukket bøtte
const env = (k: string) => (globalThis as any).Deno.env.get(k)!, CORS = { "Access-Control-Allow-Origin": "https://gruppeplan.vercel.app", "Access-Control-Allow-Headers": "content-type, apikey, authorization", "Vary": "Origin" };
const svar = (j: unknown, status = 200) => new Response(JSON.stringify(j), { status, headers: { ...CORS, "Content-Type": "application/json" } });
const kall = async (sti: string, b: unknown, method = "POST") => {
  const n = env("SUPABASE_SERVICE_ROLE_KEY"), r = await fetch(env("SUPABASE_URL") + sti, { method, headers: { apikey: n, Authorization: "Bearer " + n, "Content-Type": "application/json" }, body: JSON.stringify(b) });
  const j = await r.json().catch(() => null); if (!r.ok) throw { kode: sti.startsWith("/rest") && /^[a-z_]{3,40}$/.test(j?.message) ? j.message : "fil_feil", tekst: r.status + " " + sti.split("?")[0] + " " + j?.message }; return j;
};
const rpc = (fn: string, a: unknown) => kall("/rest/v1/rpc/gp_fil_" + fn, a), slett = (l: string[]) => l.length ? kall("/storage/v1/object/filer", { prefixes: l }, "DELETE") : null;
(globalThis as any).Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS }); if (req.method !== "POST") return svar({ message: "ugyldig" }, 405);
  try {
    const { h, token, kode, oppgave, navn, storrelse, id } = await req.json(); const a = { token: String(token ?? ""), kode: String(kode ?? "") };
    if (h !== "ny" && !/^[0-9a-f-]{36}$/.test(id)) return svar({ message: "ugyldig" }, 400);
    if (h === "ny") {
      const f = await rpc("ny", { ...a, oppgave: String(oppgave), navn: String(navn), storrelse: Math.round(Number(storrelse)) || 0 });
      const u = await kall("/storage/v1/object/upload/sign/filer/" + f.id, {}); return svar({ id: f.id, url: env("SUPABASE_URL") + "/storage/v1" + u.url });
    }
    if (h === "klar") {
      const l = await kall("/storage/v1/object/list/filer", { prefix: "", search: id, limit: 1 }); await rpc("klar", { ...a, id, storrelse: l?.[0]?.metadata?.size ?? 0 });
      // Rydder samtidig bort filer som ikke hører til noe lenger
      try { await slett(await rpc("rydd", {})); } catch (e) { console.error("Rydding", (e as any).tekst); } return svar({ ok: true });
    }
    if (h === "hent") {
      const f = await rpc("hent", { ...a, id }), s = await kall("/storage/v1/object/sign/filer/" + id, { expiresIn: 60 }); return svar({ url: env("SUPABASE_URL") + "/storage/v1" + s.signedURL + "&download=" + encodeURIComponent(f.navn) });
    }
    if (h === "slett") { await rpc("slett", { ...a, id }); await slett([id]); return svar({ ok: true }); }
    return svar({ message: "ugyldig" }, 400);
  } catch (e) { const k = (e as any).kode; if (!k || k === "fil_feil") console.error("Feil", (e as any).tekst ?? (e as Error).message); return svar({ message: k ?? "fil_feil" }, 400); }
});
