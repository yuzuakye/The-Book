# Afis yazilarini siler: OCR + LaMa (../remove_text.py), alt jenerik bandi + poster_masks.json elle kutular.
# Yollar ilk calistirildigi ortama gore; kullanmadan once duzenle.
import sys, os, glob, json, cv2, numpy as np
sys.path.insert(0, '/mnt/project-files/kitap-oyunu')
from remove_text import detect_boxes, build_mask, Lama
from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR(); lama = Lama('/mnt/project-files/kitap-oyunu/models/big-lama.pt')
extra = json.load(open('/tmp/claude-0/film/extra.json'))
only = sys.argv[1:]
MANUAL = {'matrix'}
for f in sorted(glob.glob('/tmp/claude-0/film/norm/*.jpg')):
    slug = os.path.basename(f)[:-4]
    if only and slug not in only: continue
    img = cv2.imread(f)
    if img.shape[1] < 500: img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    h, w = img.shape[:2]; cur = img
    for i in range(3):
        polys = [] if slug in MANUAL else detect_boxes(ocr, cur)
        if slug in MANUAL and i > 0: break
        mask = build_mask(cur, polys, extra.get(slug) if i == 0 else None)
        # billing block: text in the bottom 40% -> mask the whole band across the poster width
        low = [p for p, _, _ in polys if p[:, 1].mean() > 0.6 * h]
        if low:
            y1 = min(p[:, 1].min() for p in low); y2 = max(p[:, 1].max() for p in low)
            x1 = min(p[:, 0].min() for p in low); x2 = max(p[:, 0].max() for p in low)
            if y1 > 0.72 * h or (y2 - y1) < 0.2 * h:
                cv2.rectangle(mask, (int(x1) - 6, int(y1) - 6), (int(x2) + 6, int(y2) + 6), 255, -1)
        if mask.max() == 0: break
        cur = lama(cur, mask)
    cv2.imwrite(f'/tmp/claude-0/film/out2/{slug}.jpg', cur, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(slug, flush=True)
