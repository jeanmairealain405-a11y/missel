/* Hors connexion : l'appli et ses textes sont gardés sur le téléphone. */
const V = 'missel-@@V@@';
const BASE = @@BASE@@;
self.addEventListener('install', e => e.waitUntil(caches.open(V).then(c => c.addAll(BASE.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('missel-') && x !== V).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(V), r = await c.match(e.request.mode === 'navigate' ? './' : e.request, { ignoreSearch: true });
    if (r) return r;
    const n = await fetch(e.request);
    if (n.ok) c.put(e.request, n.clone());
    return n;
  })());
});
