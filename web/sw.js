// Siden virker uten nett: nettet brukes først, og siste kopi når det ikke svarer
const K = 'gp-1', FAST = ['/', '/app.js', '/react.js', '/klynge.js', '/manifest.webmanifest', '/ikon-192.png'];
self.addEventListener('install', (e) => { e.waitUntil(caches.open(K).then((c) => c.addAll(FAST)).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => { e.waitUntil(caches.keys().then((l) => Promise.all(l.filter((k) => k !== K).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const side = e.request.mode === 'navigate', n = side ? (u.pathname.startsWith('/en') ? '/en' : u.pathname === '/' ? '/' : null) : u.pathname; if (!n) return;
  e.respondWith((async () => { const c = await caches.open(K); try { const r = await fetch(e.request, side ? { signal: AbortSignal.timeout(6000) } : {}); if (r.ok && !r.redirected) e.waitUntil(c.put(n, r.clone())); return r; } catch (x) { const g = await c.match(n); if (g) return g; throw x; } })());
});
