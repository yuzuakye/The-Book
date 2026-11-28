"""site/ (artifact) -> pwa/ (GitHub Pages): full HTML doc + manifest + service worker."""
import json, os, re, shutil, glob, hashlib
S, P = 'site', 'pwa'
os.makedirs(P + '/covers', exist_ok=True)
for f in glob.glob(P + '/covers/*.jpg'): os.remove(f)
for f in glob.glob(S + '/covers/*.jpg'): shutil.copy(f, P + '/covers/')
body = open(S + '/index.html').read()
title = re.search(r'<title>.*?</title>', body).group(0)
body = body.replace(title, '').replace('<meta name="claude:viewport-fit-sides" content="cover">', '')
head = f'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
{title}
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="theme-color" content="#1f5c4a">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="The Book">
<style>:root{{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}} body{{margin:0}} img{{max-width:100%}}</style>
</head>
<body>
'''
sw_reg = "\n<script>if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(r => r.update()));\nif ('serviceWorker' in navigator) { let had = !!navigator.serviceWorker.controller; navigator.serviceWorker.addEventListener('controllerchange', () => { if (had && !(typeof results !== 'undefined' && results.length)) location.reload(); had = true; }); }</script>\n</body>\n</html>\n"
open(P + '/index.html', 'w').write(head + body + sw_reg)
json.dump({"name": "The Book", "short_name": "The Book", "description": "Yazısı silinmiş kapaktan kitabı bul.",
  "lang": "tr", "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#e6e9e4", "theme_color": "#1f5c4a",
  "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]},
  open(P + '/manifest.webmanifest', 'w'), ensure_ascii=False, indent=1)
files = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png'] + ['covers/' + os.path.basename(f) for f in sorted(glob.glob(P + '/covers/*.jpg'))]
h = hashlib.sha1(b''.join(open(os.path.join(P, f if f != './' else 'index.html'), 'rb').read() for f in files)).hexdigest()[:10]
open(P + '/sw.js', 'w').write(f'''const CACHE = 'thebook-{h}';
const FILES = {json.dumps(files)};
self.addEventListener('install', e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); }});
self.addEventListener('fetch', e => {{
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const isPage = req.mode === 'navigate' || url.pathname.endsWith('/') || url.pathname.endsWith('index.html');
  if (isPage) {{
    // network first: an online open always shows the latest version
    e.respondWith(fetch(req).then(res => {{ const copy = res.clone(); caches.open(CACHE).then(c => c.put('index.html', copy)); return res; }})
      .catch(() => caches.match('index.html')));
    return;
  }}
  e.respondWith(caches.match(req, {{ ignoreSearch: true }}).then(r => r || fetch(req).then(res => {{
    if (res.ok && (url.origin === location.origin || url.hostname.endsWith('gstatic.com') || url.hostname.endsWith('googleapis.com'))) {{ const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }}
    return res;
  }})));
}});
''')
open(P + '/.nojekyll', 'w').write('')
print('built', len(files), 'files, cache', h)
