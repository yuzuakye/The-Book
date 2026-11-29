const CACHE = 'thebook-496ce4744e';
const FILES = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "apple-touch-icon.png", "covers/1984.jpg", "covers/alchemist.jpg", "covers/alice.jpg", "covers/animalfarm.jpg", "covers/askimemnu.jpg", "covers/benimadim.jpg", "covers/beyazkale.jpg", "covers/bookthief.jpg", "covers/bravenewworld.jpg", "covers/catcher.jpg", "covers/clockwork.jpg", "covers/crimepunishment.jpg", "covers/davinci.jpg", "covers/dorian.jpg", "covers/dracula.jpg", "covers/dune.jpg", "covers/fahrenheit.jpg", "covers/frankenstein.jpg", "covers/gameofthrones.jpg", "covers/gatsby.jpg", "covers/harrypotter.jpg", "covers/hitchhiker.jpg", "covers/hobbit.jpg", "covers/hungergames.jpg", "covers/icimizdeki.jpg", "covers/incememed.jpg", "covers/janeeyre.jpg", "covers/kar.jpg", "covers/kurkmanto.jpg", "covers/kuyucakli.jpg", "covers/littleprince.jpg", "covers/lolita.jpg", "covers/lordflies.jpg", "covers/lotr.jpg", "covers/masumiyet.jpg", "covers/metamorphosis.jpg", "covers/mobydick.jpg", "covers/mockingbird.jpg", "covers/nameofrose.jpg", "covers/ofmice.jpg", "covers/oldmansea.jpg", "covers/perfume.jpg", "covers/prideprejudice.jpg", "covers/roadmccarthy.jpg", "covers/saatleri.jpg", "covers/sekerportakali.jpg", "covers/siddhartha.jpg", "covers/solitude.jpg", "covers/sophie.jpg", "covers/stranger.jpg", "covers/thehandmaid.jpg", "covers/tutunamayanlar.jpg", "covers/twilight.jpg", "covers/warpeace.jpg", "covers/wuthering.jpg"];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const isPage = req.mode === 'navigate' || url.pathname.endsWith('/') || url.pathname.endsWith('index.html');
  if (isPage) {
    // network first: an online open always shows the latest version
    e.respondWith(fetch(req).then(res => { const copy = res.clone(); caches.open(CACHE).then(c => c.put('index.html', copy)); return res; })
      .catch(() => caches.match('index.html')));
    return;
  }
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(r => r || fetch(req).then(res => {
    if (res.ok && (url.origin === location.origin || url.hostname.endsWith('gstatic.com') || url.hostname.endsWith('googleapis.com'))) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
    return res;
  })));
});
