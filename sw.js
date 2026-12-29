/* Hors connexion : l'appli et ses textes sont gardés sur le téléphone. */
const V = 'missel-156cc06dd8';
const BASE = ["./", "app.css", "app.js", "vigne.svg", "manifest.webmanifest", "data/calendrier.json", "data/commun.json", "data/lecture-avent.json", "data/lecture-catechisme.json", "data/lecture-liturgie.json", "data/lecture-magistere.json", "data/lecture-marie.json", "data/lecture-philosophie.json", "data/lecture-spirituel.json", "data/lecture-theologie.json", "data/lectures.json", "data/prieres.json", "fonts/al-latin-400-italic.woff2", "fonts/al-latin-400-normal.woff2", "fonts/al-latin-500-normal.woff2", "fonts/al-latin-700-normal.woff2", "fonts/al-latin-ext-400-italic.woff2", "fonts/al-latin-ext-400-normal.woff2", "fonts/al-latin-ext-500-normal.woff2", "fonts/al-latin-ext-700-normal.woff2", "fonts/sy.woff2", "fonts/uc.woff2", "icones/icone-192.png", "icones/icone-512.png", "icones/icone-masque-512.png"];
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
