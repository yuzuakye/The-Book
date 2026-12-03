"""Tablo modu: tools/art/paintings.py -> index.html (PAINTINGS + PEOPLE) ve sw.js (CACHE + FILES).
Calistir: python3 tools/art/build.py  (repo kokunden). Gorseller paintings/<slug>.jpg (Wikimedia Commons, kamu malı)."""
import json, re, os, glob, hashlib, sys, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from paintings import P, PAINTERS

def ascii_tr(s):
    s = s.translate(str.maketrans('ıİğĞüÜşŞöÖçÇâÂîÎûÛ', 'iIgGuUsSoOcCaAiIuU'))
    return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c))

items = []
for slug, title, original, painter, year, extra, museum, about in P:
    assert os.path.exists(f'paintings/{slug}.jpg'), slug
    al = []
    for a in [title, ascii_tr(title), original, *extra]:
        if a not in al: al.append(a)
    items.append({"slug": slug, "title": title, "author": painter, "year": year, "aliases": al,
                  "original": original, "museum": museum, "about": about})

html = open('index.html').read()
line = 'const PAINTINGS = ' + json.dumps(items, ensure_ascii=False) + ';'
if 'const PAINTINGS = ' in html:
    html = re.sub(r'^const PAINTINGS = .*;$', lambda m: line, html, count=1, flags=re.M)
else:
    html = re.sub(r'^(const FILMS = .*;)$', lambda m: m.group(1) + '\n' + line, html, count=1, flags=re.M)
m = re.search(r'^const PEOPLE = (.*);$', html, flags=re.M)
people = json.loads(m.group(1)); people.update(PAINTERS)
html = html[:m.start()] + 'const PEOPLE = ' + json.dumps(people, ensure_ascii=False) + ';' + html[m.end():]
open('index.html', 'w').write(html)

sw = open('sw.js').read()
files = json.loads(re.search(r'const FILES = (\[.*?\]);', sw).group(1))
files = [f for f in files if not f.startswith('paintings/')] + ['paintings/' + os.path.basename(f) for f in sorted(glob.glob('paintings/*.jpg'))]
h = hashlib.sha1(b''.join(open(f if f != './' else 'index.html', 'rb').read() for f in files)).hexdigest()[:10]
sw = re.sub(r"const CACHE = '[^']*';", f"const CACHE = 'thebook-{h}';", sw, count=1)
sw = re.sub(r'const FILES = \[.*?\];', lambda m: 'const FILES = ' + json.dumps(files) + ';', sw, count=1)
open('sw.js', 'w').write(sw)
print(len(items), 'tablo; cache', h)
