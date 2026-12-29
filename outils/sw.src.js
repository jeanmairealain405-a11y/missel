/* Hors connexion : l'appli, ses textes et ses images sont gardés sur le téléphone.
   À chaque mise à jour, seuls les fichiers modifiés sont téléchargés ; les autres sont repris de la version précédente. */
const V = 'missel-@@V@@';
const F = @@F@@; // fichier -> empreinte
const DIFFERE = /^(data\/20|images\/)/; // chargés après l'ouverture, par l'appli
const FIXES = @@FIXES@@; // mois inchangés depuis les versions sans empreintes
const plein = u => new URL(u, registration.scope).href;
async function prepare() {
  const c = await caches.open(V), vieux = (await caches.keys()).filter(k => k.startsWith('missel-') && k !== V), sources = [];
  for (const k of vieux) { const a = await caches.open(k), r = await a.match(plein('__empreintes')); sources.push([a, r ? await r.json() : FIXES]); }
  const garde = async u => { // reprend le fichier s'il n'a pas changé
    for (const [a, h] of sources) if (h[u] === F[u]) { const r = await a.match(plein(u)); if (r) { await c.put(plein(u), r); return true; } }
    return false;
  };
  const tous = Object.keys(F), manque = [];
  for (let i = 0; i < tous.length; i += 12) await Promise.all(tous.slice(i, i + 12).map(async u => { if (!await garde(u) && !DIFFERE.test(u)) manque.push(u); }));
  await c.addAll(manque.map(u => new Request(plein(u), { cache: 'reload' })));
  await c.put(plein('__empreintes'), new Response(JSON.stringify(F)));
}
self.addEventListener('install', e => e.waitUntil(prepare().then(() => self.skipWaiting())));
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
