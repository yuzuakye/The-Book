"""Film modu: tools/film/films.py + people.json -> index.html (FILMS + PEOPLE) ve sw.js (CACHE + FILES).
Calistir: python3 tools/film/build.py  (repo kokunden). Afisler posters/<slug>.jpg (yazilari silinmis, 480px)."""
import json, re, os, glob, hashlib, sys, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from films import FILMS

def ascii_tr(s):
    s = s.translate(str.maketrans('ıİğĞüÜşŞöÖçÇâÂîÎûÛ', 'iIgGuUsSoOcCaAiIuU'))
    return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c))

people = json.load(open('tools/film/people.json'))
items = []
for slug, wiki, title, original, director, year, extra in FILMS:
    if not os.path.exists(f'posters/{slug}.jpg'): continue
    al = []
    for a in [title, ascii_tr(title).lower(), original, ascii_tr(original).lower(), *extra]:
        if a not in al: al.append(a)
    it = {"slug": slug, "title": title, "author": director, "year": year, "aliases": al, "original": original,
          "cast": people['cast'][slug]}
    if slug in people['notes']: it['note'] = people['notes'][slug]
    items.append(it)

html = open('index.html').read()
html = re.sub(r'^const FILMS = .*;$', lambda m: 'const FILMS = ' + json.dumps(items, ensure_ascii=False) + ';', html, count=1, flags=re.M)
m = re.search(r'^const PEOPLE = (.*);$', html, flags=re.M)
pp = json.loads(m.group(1)); pp.update(people['directors'])
html = html[:m.start()] + 'const PEOPLE = ' + json.dumps(pp, ensure_ascii=False) + ';' + html[m.end():]
open('index.html', 'w').write(html)

sw = open('sw.js').read()
files = json.loads(re.search(r'const FILES = (\[.*?\]);', sw).group(1))
posters = ['posters/' + os.path.basename(f) for f in sorted(glob.glob('posters/*.jpg'))]
files = [f for f in files if not f.startswith('posters/')]
i = next((k for k, f in enumerate(files) if f.startswith('paintings/')), len(files))
files = files[:i] + posters + files[i:]
h = hashlib.sha1(b''.join(open(f if f != './' else 'index.html', 'rb').read() for f in files)).hexdigest()[:10]
sw = re.sub(r"const CACHE = '[^']*';", f"const CACHE = 'thebook-{h}';", sw, count=1)
sw = re.sub(r'const FILES = \[.*?\];', lambda m: 'const FILES = ' + json.dumps(files) + ';', sw, count=1)
open('sw.js', 'w').write(sw)
print(len(items), 'film; cache', h)
