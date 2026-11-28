const CACHE = 'kapaksiz-56b7b10158';
const FILES = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "apple-touch-icon.png", "covers/alchemist.jpg", "covers/animalfarm.jpg", "covers/benimadim.jpg", "covers/catcher.jpg", "covers/dune.jpg", "covers/frankenstein.jpg", "covers/harrypotter.jpg", "covers/hobbit.jpg", "covers/incememed.jpg", "covers/kurkmanto.jpg", "covers/littleprince.jpg", "covers/mobydick.jpg", "covers/mockingbird.jpg", "covers/saatleri.jpg"];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(r => r || fetch(e.request).then(res => {
    if (res.ok && (new URL(e.request.url).origin === location.origin || e.request.url.includes('fonts.g'))) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
    return res;
  }).catch(() => caches.match('index.html'))));
});
