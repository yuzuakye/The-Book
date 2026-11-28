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
<meta name="apple-mobile-web-app-title" content="Kapaksız">
<style>:root{{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}} body{{margin:0}} img{{max-width:100%}}</style>
</head>
<body>
'''
sw_reg = "\n<script>if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('sw.js'));</script>\n</body>\n</html>\n"
open(P + '/index.html', 'w').write(head + body + sw_reg)
json.dump({"name": "Kapaksız", "short_name": "Kapaksız", "description": "Yazısı silinmiş kapaktan kitabı bul.",
  "lang": "tr", "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#e6e9e4", "theme_color": "#1f5c4a",
  "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]},
  open(P + '/manifest.webmanifest', 'w'), ensure_ascii=False, indent=1)
files = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png'] + ['covers/' + os.path.basename(f) for f in sorted(glob.glob(P + '/covers/*.jpg'))]
h = hashlib.sha1(b''.join(open(os.path.join(P, f if f != './' else 'index.html'), 'rb').read() for f in files)).hexdigest()[:10]
open(P + '/sw.js', 'w').write(f'''const CACHE = 'kapaksiz-{h}';
const FILES = {json.dumps(files)};
self.addEventListener('install', e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); }});
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET') return;
  e.respondWith(caches.match(e.request, {{ ignoreSearch: true }}).then(r => r || fetch(e.request).then(res => {{
    if (res.ok && (new URL(e.request.url).origin === location.origin || e.request.url.includes('fonts.g'))) {{ const copy = res.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }}
    return res;
  }}).catch(() => caches.match('index.html'))));
}});
''')
open(P + '/.nojekyll', 'w').write('')
print('built', len(files), 'files, cache', h)
