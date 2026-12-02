# Wikipedia REST page/summary uzerinden afisleri indirir (originalimage). 429 gelirse yavaslat.
import json, time, urllib.request, sys
sys.path.insert(0, '/tmp/claude-0/film/scripts')
from films import FILMS
UA = {'User-Agent': 'TheBookGame/1.0 (personal quiz game)'}
out = {}
for slug, wiki, *_ in FILMS:
    for attempt in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/api/rest_v1/page/summary/' + wiki, headers=UA), timeout=20)
            d = json.load(r); src = d['originalimage']['source'].split('?')[0]
            img = urllib.request.urlopen(urllib.request.Request(src, headers=UA), timeout=30).read()
            open(f'/tmp/claude-0/film/raw/{slug}.jpg', 'wb').write(img)
            out[slug] = [src, d['originalimage']['width'], d['originalimage']['height']]
            print(slug, out[slug][1:], src.rsplit('/', 1)[-1]); break
        except Exception as e:
            print(slug, 'ERR', e); time.sleep(5)
    time.sleep(1.5)
json.dump(out, open('/tmp/claude-0/film/sources.json', 'w'), indent=1)
