// Klynge: én prikk per fokusøkt. Bruker React (global) og ett canvas. Ingen andre avhengigheter.
// pomo er lengden på én runde. Slike prikker er røde og har en ring per runde; alle andre er blå.
// venner=[{id,navn,dots}] tegnes på samme flate. apen er id-en til vennen som er zoomet inn, ellers null.
// kant={topp,bunn} er plassen som klokka og knappene dekker.
// <Klynge dots=[{id,min,at,pomo?}] venner live={min,p,pomo?}|null now valgt onVelg apen onApne kant tekst />
// tekst={klynge(navn, antall, timer), apne(navn)} er ordene for skjermlesere, så appen styrer språket
(function (root) {
  'use strict';
  const DAG = 864e5, GRAA = 60, LUFT = 2.2, GA = 2.39996;

  // Arealet følger minuttene, så to økter på 25 minutter dekker like mye som én på 50
  const radius = (min) => 2 * Math.sqrt(Math.max(5, Math.min(600, min)));

  // Navnet på en venn får plass i midten: prikkene legges rundt et hull på størrelse med teksten.
  // Bredden regnes av bokstavene, ikke av nettleseren, så prikkene ligger likt overalt
  const skilt = (navn) => {
    let t = navn.trim().split(/\s+/)[0]; if (t.length > 14) t = t.slice(0, 13) + '…';
    const em = [...t].reduce((a, c) => a + (/[ijlI.,'|]/.test(c) ? 0.31 : /[ftr-]/.test(c) ? 0.42 : /[mwMWÆ@…]/.test(c) ? 0.92 : /[A-ZÆØÅ]/.test(c) ? 0.68 : 0.6), 0), fs = Math.max(13, Math.min(38, 150 / em)), b = em * fs, r = fs * 0.5, n = Math.max(1, Math.ceil((b - fs * 0.6) / (r * 0.7)) + 1), hb = Math.max(0, b / 2 - fs * 0.3);
    return { t, fs, R: hb + r, hull: Array.from({ length: n }, (_, i) => ({ x: n > 1 ? -hb + (2 * hb * i) / (n - 1) : 0, y: 0, r, d: 0 })) };
  };
  // Hver prikk får plassen nærmest midten som ikke ligger innenfor de eldre. Gamle prikker flytter seg aldri.
  // En pomodoro velger retning ut fra første runde og skyves rett utover når den får flere ringer.
  const plasser = (P, r, v0 = null, hull = []) => {
    if (!P.length && !hull.length) return { x: 0, y: 0, r, d: 0 };
    const gulv = P.length ? Math.max(0, P[P.length - 1].gulv - r * 0.35) : 0, naer = [...hull, ...P.filter((q) => q.d + q.r + r + LUFT > gulv)];
    let best = null;
    for (let k = 0; k < (v0 === null ? 144 : 1); k++) {
      const v = v0 === null ? P.length * GA + (k * Math.PI) / 72 : v0, c = Math.cos(v), s = Math.sin(v), sperr = [];
      for (const q of naer) { const a = q.x * c + q.y * s, h = Math.abs(q.x * s - q.y * c), m = q.r + r + LUFT; if (h < m) { const b = Math.sqrt(m * m - h * h); if (a + b > gulv) sperr.push([a - b, a + b]); } }
      sperr.sort((a, b) => a[0] - b[0]); let d = gulv; for (const [a, b] of sperr) { if (a > d) break; if (b > d) d = b; }
      if (!best || d < best.d - 0.01) best = { x: c * d, y: s * d, d, v };
    }
    return { ...best, r };
  };
  const plass = (P, q, hull) => { const r = radius(q.min); return q.pomo && q.min > q.pomo && (P.length || hull) ? plasser(P, r, plasser(P, radius(q.pomo), null, hull).v, hull) : plasser(P, r, null, hull); };
  const legg = (dots, gammel, hull) => {
    const D = [...dots].sort((a, b) => a.at - b.at || (a.id < b.id ? -1 : 1)), P = [];
    let i = 0; if (gammel) while (i < D.length && i < gammel.length && gammel[i].id === D[i].id && gammel[i].min === D[i].min && gammel[i].pomo === D[i].pomo) P.push(gammel[i++]);
    for (; i < D.length; i++) { const p = plass(P, D[i], hull); P.push({ ...D[i], ...p, gulv: Math.max(p.d, P.length ? P[P.length - 1].gulv : 0) }); }
    return P;
  };

  // Full metning i dag, jevnt gråere, helt grå etter 60 dager. Mot mørkeblå flate trenger grått et lite drag av blått for ikke å se brunt ut. Regnes i OKLCH, så lysheten ikke hopper
  const NY = { lys: [0.5, 0.29, 264], mork: [0.64, 0.23, 262], lysP: [0.58, 0.25, 27], morkP: [0.65, 0.23, 25] }, GML = { lys: [0.8, 0], mork: [0.49, 0.028] };
  const farge = (at, now, mork, pomo) => {
    const k = Math.max(0, Math.min(1, (now - at) / (GRAA * DAG))), t = mork ? 'mork' : 'lys', [L0, C0, H] = NY[t + (pomo ? 'P' : '')], rad = (x) => x * Math.PI / 180;
    const L = L0 + (GML[t][0] - L0) * k, a = C0 * (1 - k) * Math.cos(rad(H)) + GML[t][1] * k * Math.cos(rad(264)), b = C0 * (1 - k) * Math.sin(rad(H)) + GML[t][1] * k * Math.sin(rad(264));
    const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
    return 'rgb(' + [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s]
      .map((x) => Math.round(255 * Math.max(0, Math.min(1, x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055)))).join(',') + ')';
  };

  // Jevn kameraflukt mellom to utsnitt (van Wijk og Nuij)
  const flukt = (a, b) => {
    const dx = b.x - a.x, dy = b.y - a.y, d2 = dx * dx + dy * dy, R = 1.2, R2 = R * R, d = Math.sqrt(d2);
    if (d < 1e-3) { const S = Math.log(b.w / a.w); return (t) => ({ x: a.x + dx * t, y: a.y + dy * t, w: a.w * Math.exp(S * t) }); }
    const b0 = (b.w * b.w - a.w * a.w + R2 * R2 * d2) / (2 * a.w * R2 * d), b1 = (b.w * b.w - a.w * a.w - R2 * R2 * d2) / (2 * b.w * R2 * d);
    const r0 = Math.log(Math.sqrt(b0 * b0 + 1) - b0), r1 = Math.log(Math.sqrt(b1 * b1 + 1) - b1), S = (r1 - r0) / R;
    return (t) => { const s = t * S, c0 = Math.cosh(r0), u = a.w / (R2 * d) * (c0 * Math.tanh(R * s + r0) - Math.sinh(r0)); return { x: a.x + u * dx, y: a.y + u * dy, w: a.w * c0 / Math.cosh(R * s + r0) }; };
  };
  const myk = (t) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2), ut = (t) => 1 - (1 - t) ** 3, klem = (t) => Math.max(0, Math.min(1, t));
  const ytre = (P) => Math.max(30, ...P.map((q) => q.d + q.r));

  // Prikkene som danner omrisset: den som stikker lengst ut i hver retning
  const ytterst = (P) => {
    if (!P.length) return [{ x: 0, y: 0, r: 24 }]; const U = new Set();
    for (let n = 0; n < 90; n++) { const v = (n * Math.PI) / 45, c = Math.cos(v), s = Math.sin(v); let b = null, bd = -1; for (const q of P) { const a = q.x * c + q.y * s, h = Math.abs(q.x * s - q.y * c); if (h < q.r + 1 && a > -q.r) { const d = a + Math.sqrt(Math.max(0, q.r * q.r - h * h)); if (d > bd) { bd = d; b = q; } } } if (b) U.add(b); }
    return [...U];
  };

  // Din klynge ligger i sentrum. Vennene legges rundt, de største først, så utsnittet blir lite og vekten jevnt fordelt
  const rundt = (K, form) => {
    const ut = K.map(() => null), lagt = [{ x: 0, y: 0, R: K[0].R }]; ut[0] = lagt[0];
    for (const n of K.map((_, i) => i).slice(1).sort((a, b) => K[b].R - K[a].R || (K[a].id < K[b].id ? -1 : 1))) {
      const R = K[n].R; let best = null;
      for (let a = 0; a < 120; a++) { const v = (a * Math.PI) / 60, ca = Math.cos(v), sa = Math.sin(v); let d = 0;
        for (let om = 0; om <= lagt.length; om++) for (const q of lagt) { const p = q.x * ca + q.y * sa, h = Math.abs(q.x * sa - q.y * ca), m = q.R + R + 22; if (h < m) { const b = Math.sqrt(m * m - h * h); if (d > p - b && d < p + b - 1e-6) d = p + b; } }
        const x = ca * d, y = sa * d, A = [...lagt, { x, y, R }], pris = Math.max(...A.map((q) => Math.max((Math.abs(q.x) + q.R) / form, Math.abs(q.y) + q.R))) + 0.12 * d + 0.3 * Math.hypot(...['x', 'y'].map((t) => A.reduce((a, q) => a + q[t] * q.R * q.R, 0) / A.reduce((a, q) => a + q.R * q.R, 0)));
        if (!best || pris < best.pris - 0.01) best = { x, y, R, pris }; }
      lagt.push(best); ut[n] = best;
    }
    return ut;
  };

  const erMork = () => { const t = document.documentElement.dataset; return t.m === 'dark' || t.theme === 'dark' || (t.m !== 'light' && t.theme !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches); };
  const bunn = (e) => { for (; e; e = e.parentElement) { const b = getComputedStyle(e).backgroundColor; if (b && b !== 'transparent' && !/, 0\)$/.test(b)) return b; } return '#fff'; };
  const INGEN = [], KANT = { topp: 0, bunn: 0 };

  function Klynge({ dots, venner = INGEN, live = null, now = Date.now(), valgt = null, onVelg, apen = null, onApne, kant = KANT, tekst }) {
    const { useRef, useEffect, createElement: h, Fragment } = root.React, ref = useRef(null), M = useRef(null);
    M.current ??= { K: [], cam: null, fly: null, live: null, p: 0, vis: 0, ny: null, raf: 0, sist: 0, mal: '', skygge: null };
    const S = M.current; Object.assign(S, { valgt, now, onVelg, onApne, maal: live, apen, kant });

    const flate = () => { const b = ref.current.parentElement.getBoundingClientRect(), W = b.width, H = b.height, h1 = Math.max(120, H - 2 * Math.max(S.kant.topp, S.kant.bunn)); return { W, H, h1, m: Math.min(W, h1), cy: H / 2 }; };
    // Utsnittet for hele siden, én venn eller prikken som vokser
    const utsnitt = () => {
      if (S.live) return { x: S.live.x, y: S.live.y, w: S.live.r * 4.6 };
      const F = flate(), v = S.K.find((c) => c.id === S.apen), x = v ? v.tx : 0, y = v ? v.ty : 0, A = v ? [v] : S.K;
      return { x, y, w: Math.max(90, 2.14 * Math.max(...A.map((c) => Math.max((Math.abs(c.tx - x) + c.R) * F.m / F.W, (Math.abs(c.ty - y) + c.R) * F.m / F.h1)))) };
    };
    const fly = (ms) => { const a = S.cam, maal = utsnitt(); if (!a || !ms) { S.cam = maal; S.fly = null; return; } if (Math.hypot(a.x - maal.x, a.y - maal.y) < 0.01 && Math.abs(a.w - maal.w) < 0.01) return; S.fly = { f: flukt(a, maal), til: maal, t0: performance.now(), ms }; };

    const tegn = (naa) => {
      S.raf = 0; const c = ref.current; if (!c) return;
      const rolig = matchMedia('(prefers-reduced-motion: reduce)').matches, { W, H, m: mm, cy } = flate(), dpr = Math.min(2, devicePixelRatio || 1); if (W < 10 || H < 10) return;
      if (c.width !== Math.round(W * dpr) || c.height !== Math.round(H * dpr)) { c.width = Math.round(W * dpr); c.height = Math.round(H * dpr); }
      const dt = Math.min(0.1, (naa - (S.sist || naa)) / 1000); S.sist = naa; let mer = false;
      if (S.fly) { const t = rolig ? 1 : klem((naa - S.fly.t0) / S.fly.ms); S.cam = S.fly.f(myk(t)); if (t < 1) mer = true; else { S.cam = S.fly.til; S.fly = null; } }
      const g = c.getContext('2d'), k = mm / S.cam.w, m = erMork(), cs = getComputedStyle(c), blekk = cs.color, bak = bunn(c.parentElement), X = (x) => W / 2 + (x - S.cam.x) * k, Y = (y) => cy + (y - S.cam.y) * k;
      S.X = X; S.Y = Y; S.k = k; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
      const ute = (x, y, r) => X(x) + r * k < 0 || X(x) - r * k > W || Y(y) + r * k < 0 || Y(y) - r * k > H;
      const skive = (x, y, r, f) => { if (r <= 0) return; g.fillStyle = f; g.beginPath(); g.arc(X(x), Y(y), r * k, 0, 7); g.fill(); };
      // Skillet mellom rundene er en tynn strek i bakgrunnsfargen
      const ringer = (x, y, r, q) => { if (!q.pomo) return; g.strokeStyle = bak; g.lineWidth = Math.max(0.6, Math.min(3, 0.55 * k)); for (let a = q.pomo; a < q.min - 0.5; a += q.pomo) { const s = radius(a); if (s < r - 0.2) { g.beginPath(); g.arc(X(x), Y(y), s * k, 0, 7); g.stroke(); } } };
      const vis = rolig ? 9 : (naa - S.vis) / 900; if (vis < 2) mer = true;
      S.K.forEach((K) => {
        for (const a of ['x', 'y']) { const d = K['t' + a] - K[a]; if (Math.abs(d) < 0.05 || rolig) K[a] = K['t' + a]; else { K[a] += d * Math.min(1, dt * 5); mer = true; } }
        if (ute(K.x, K.y, K.R * 1.4)) return;
        // Gul skygge som følger omrisset av din egen klynge, så den er lett å finne. Den går ut fra de ytterste prikkene,
        // så midten holder seg nesten ren og de grå prikkene synes. Hvert lag er ett samlet omriss, litt mindre enn det forrige
        // Den toner ut når en økt starter, og inn igjen når kameraet er på vei tilbake
        if (K.id === 'meg') { const sm = S.live ? 0 : 1; S.skygge ??= sm; if (rolig) S.skygge = sm; else if (S.skygge !== sm) { S.skygge = klem(S.skygge + (sm ? dt / 1.6 : -dt / 0.9)); mer = true; } }
        if (K.id === 'meg' && S.K.length > 1 && S.skygge > 0) { K.kant ??= ytterst(K.P); const LAG = 16, pad = Math.max(13, Math.min(28, K.R * 0.25)), v = ut(klem(vis)), st = (m ? 0.24 : 0.32) * myk(S.skygge); g.fillStyle = m ? 'rgb(255,204,64)' : 'rgb(255,200,20)'; g.globalAlpha = 1 - (1 - st) ** (1 / LAG);
          for (let i = 0; i < LAG; i++) { const d = pad * (1 - i / LAG) ** 1.35; g.beginPath(); for (const q of K.kant) { const r = (q.r + d) * v * k, x = X(K.x + q.x), y = Y(K.y + q.y); g.moveTo(x + r, y); g.arc(x, y, r, 0, 2 * Math.PI); } g.fill(); }
          g.globalAlpha = 1; }
        if (!K.P.length && K.id === 'meg' && !S.live) { g.strokeStyle = blekk; g.globalAlpha = 0.35; g.lineWidth = 1.5; g.setLineDash([4, 5]); g.beginPath(); g.arc(X(K.x), Y(K.y), 24 * k, 0, 7); g.stroke(); g.setLineDash([]); g.globalAlpha = 1; }
        K.P.forEach((q, i) => { let { x, y, r } = q; const v = ut(klem((vis - i / K.P.length) * 2.5)); r *= v;
          if (S.ny && K.id === 'meg' && S.ny.id === q.id) { const t = rolig ? 1 : klem((naa - S.ny.t0) / 700), e = ut(t); x = S.ny.x + (x - S.ny.x) * e; y = S.ny.y + (y - S.ny.y) * e; r = S.ny.r + (q.r - S.ny.r) * e; if (t < 1) mer = true; else S.ny = null; }
          x += K.x; y += K.y; if (ute(x, y, r)) return;
          skive(x, y, r, farge(q.at, S.now, m, q.pomo)); ringer(x, y, r, q);
          if (S.valgt === q.id) { g.strokeStyle = blekk; g.lineWidth = 2; g.beginPath(); g.arc(X(x), Y(y), r * k + 3.5, 0, 7); g.stroke(); } });
      });
      if (S.live) { const L = S.live, d = S.maal ? S.maal.p - S.p : 0; S.p = rolig || Math.abs(d) < 0.0005 ? (S.maal ? S.maal.p : S.p) : S.p + d * Math.min(1, dt * 6); if (Math.abs(d) >= 0.0005 && !rolig) mer = true;
        let { x, y, r } = L; if (L.fra) { const t = rolig ? 1 : klem((naa - L.fra.t0) / 1200), e = myk(t); x = L.fra.x + (x - L.fra.x) * e; y = L.fra.y + (y - L.fra.y) * e; r = L.fra.r + (r - L.fra.r) * e; if (t < 1) mer = true; else L.fra = null; }
        const fa = farge(S.now, S.now, m, L.pomo), R = L.r * Math.sqrt(Math.max(0.0025, S.p));
        g.strokeStyle = fa; g.globalAlpha = 0.55; g.lineWidth = 1.5; g.beginPath(); g.arc(X(x), Y(y), r * k, 0, 7); g.stroke(); g.globalAlpha = 1;
        skive(x, y, R, fa); ringer(x, y, R, L); }
      // Navnet står i hullet i midten og følger med når man zoomer
      g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = blekk; g.globalAlpha = klem(vis * 2 - 0.4);
      for (const K of S.K) if (K.skilt && !ute(K.x, K.y, K.R)) { g.font = `600 ${K.skilt.fs * k}px ${cs.fontFamily}`; g.fillText(K.skilt.t, X(K.x), Y(K.y) + K.skilt.fs * k * 0.05); }
      g.globalAlpha = 1;
      if (mer) S.raf = requestAnimationFrame(tegn); else S.sist = 0;
    };
    S.tegn = tegn; const be = () => { S.raf ||= requestAnimationFrame((t) => S.tegn(t)); };

    useEffect(() => {
      const gml = new Map(S.K.map((c) => [c.id, c])), foer = new Set((gml.get('meg')?.P || []).map((q) => q.id)), F = flate(); if (F.W < 10) return;
      S.K = [{ id: 'meg', dots }, ...venner].map((v) => { const c = gml.get(v.id); if (c && c.dots === v.dots && c.navn === v.navn) return c; const sk = v.navn ? skilt(v.navn) : null, P = legg(v.dots, c?.navn === v.navn ? c?.P : null, sk?.hull); return { id: v.id, navn: v.navn, skilt: sk, dots: v.dots, P, R: Math.max(ytre(P), sk ? sk.R : 0), x: c?.x, y: c?.y }; });
      // Din egen klynge får litt luft å vokse i, så vennene ikke flytter seg for hver økt
      rundt(S.K.map((c, i) => ({ id: c.id, R: i ? c.R : Math.ceil((c.R + 4) / 20) * 20 })), F.W / F.h1).forEach((q, i) => { const c = S.K[i]; c.tx = q.x; c.ty = q.y; c.x ??= q.x; c.y ??= q.y; });
      if (!S.vis) S.vis = performance.now();
      const meg = S.K[0].P, mal = (live ? 'L' + live.min : '') + '|' + apen + '|' + S.K.map((c) => c.id + c.P.length).join(); let ms = 700;
      if (live && !S.live) { S.live = { ...plass(meg, live), min: live.min, pomo: live.pomo }; S.p = live.p; ms = 2600; }
      else if (live && S.live.min !== live.min) { const L = S.live; S.p *= L.min / live.min; S.live = { ...plass(meg, live), min: live.min, pomo: live.pomo, fra: { x: L.x, y: L.y, r: L.r, t0: performance.now() } }; ms = 1200; }
      else if (!live && S.live) { const q = meg.findLast((x) => !foer.has(x.id)), L = S.live; if (q) S.ny = { id: q.id, x: L.x, y: L.y, r: L.r * Math.sqrt(Math.max(0.0025, S.p)), t0: performance.now() }; S.live = null; ms = 2600; }
      else if (S.sistApen !== apen) ms = 1300;
      if (mal !== S.mal) { S.mal = mal; S.sistApen = apen; fly(S.cam ? ms : 0); }
      be();
    });
    useEffect(() => { const ny = () => { const F = flate(); if (F.W < 10) return; rundt(S.K.map((c, i) => ({ id: c.id, R: i ? c.R : Math.ceil((c.R + 4) / 20) * 20 })), F.W / F.h1).forEach((q, i) => { S.K[i].tx = S.K[i].x = q.x; S.K[i].ty = S.K[i].y = q.y; }); if (!S.fly) fly(0); be(); };
      const o = new ResizeObserver(ny), q = matchMedia('(prefers-color-scheme: dark)'), mo = new MutationObserver(be); o.observe(ref.current.parentElement); q.addEventListener('change', be); mo.observe(document.documentElement, { attributes: true }); document.fonts?.ready.then(be); return () => { o.disconnect(); mo.disconnect(); q.removeEventListener('change', be); cancelAnimationFrame(S.raf); S.raf = 0; }; }, []);

    const klikk = (e) => { if (S.live) return; const b = e.currentTarget.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top, i = S.K.find((c) => Math.hypot(S.X(c.x) - x, S.Y(c.y) - y) < c.R * S.k + 8);
      if (S.apen === null && i && i.id !== 'meg') { S.onVelg?.(null); S.onApne?.(i.id); return; } if (S.apen !== null && i?.id !== S.apen) { S.onVelg?.(null); S.onApne?.(null); return; }
      let best = null, bd = 1e9; if (i) for (const q of i.P) { const d = Math.hypot(S.X(q.x + i.x) - x, S.Y(q.y + i.y) - y) - q.r * S.k; if (d < bd) { bd = d; best = q; } } S.onVelg?.(bd < 10 && best.id !== S.valgt ? best.id : null); };
    const tast = (e) => { const n = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (e.key === 'Escape') { if (S.valgt) S.onVelg?.(null); else S.onApne?.(null); return; } const P = S.K.find((c) => c.id === (S.apen ?? 'meg'))?.P; if (!n || !P?.length || S.live) return; e.preventDefault(); const i = P.findIndex((q) => q.id === S.valgt); S.onVelg?.(P[i < 0 ? P.length - 1 : Math.max(0, Math.min(P.length - 1, i + n))].id); };
    const a = venner.find((v) => v.id === apen), sum = (a ? a.dots : dots).reduce((t, q) => t + q.min, 0);
    return h(Fragment, null,
      h('canvas', { ref, tabIndex: 0, role: 'img', onClick: klikk, onKeyDown: tast, style: { position: 'absolute', inset: 0, width: '100%', height: '100%', cursor: live ? 'default' : 'pointer' }, 'aria-label': tekst.klynge(a?.navn, (a ? a.dots : dots).length, Math.round(sum / 60)) }),
      // Samme vei inn til vennene for tastatur og skjermleser
      h('div', { className: 'kl-venner' }, live ? null : venner.map((v) => h('button', { key: v.id, type: 'button', 'aria-pressed': apen === v.id, onClick: () => onApne?.(apen === v.id ? null : v.id) }, tekst.apne(v.navn)))));
  }
  Object.assign(Klynge, { legg, skilt, rundt, farge, radius }); root.Klynge = Klynge; if (typeof module !== 'undefined') module.exports = Klynge;
})(typeof window === 'undefined' ? globalThis : window);
