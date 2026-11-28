"""Kitap kapaklarindaki yazilari bulup silen betik.

Adimlar:
  1. RapidOCR (PaddleOCR modelleri, ONNX) ile yazi kutularini bulur.
  2. Kutulardan bir maske cikarir, kenarlari biraz genisletir.
  3. LaMa (big-lama.pt) ile maskeli alanlari resmin geri kalanina gore doldurur.
     LaMa yoksa OpenCV inpaint'e duser.

Kullanim:
  python3 remove_text.py raw_dir out_dir [--lama big-lama.pt] [--extra extra_masks.json]

extra_masks.json (istege bagli): {"slug": [[x1,y1,x2,y2], ...]} elle eklenen kutular
(0-1 arasi oranlar), OCR'in kacirdigi yazilar icin.
"""
import argparse, json, os, glob
import cv2
import numpy as np


def detect_boxes(ocr, img):
    """Birkac olcekte OCR calistirip tum yazi poligonlarini dondurur."""
    polys = []
    h, w = img.shape[:2]
    for scale in (1.0, 2.0):
        im = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC) if scale != 1 else img
        res, _ = ocr(im, text_score=0.3, box_thresh=0.3, unclip_ratio=1.8)
        for box, txt, score in res or []:
            polys.append((np.array(box, dtype=np.float32) / scale, txt, float(score)))
    return polys


def build_mask(img, polys, extra=None, pad=0.18):
    h, w = img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    for poly, _, _ in polys:
        x1, y1 = poly.min(0)
        x2, y2 = poly.max(0)
        bh = y2 - y1
        p = max(3, int(bh * pad))
        pts = poly.copy()
        c = pts.mean(0)
        # poligonu merkezden disari dogru biraz buyut
        pts = c + (pts - c) * 1.08
        cv2.fillPoly(mask, [pts.astype(np.int32)], 255)
        cv2.rectangle(mask, (int(x1) - p, int(y1) - p), (int(x2) + p, int(y2) + p), 255, -1)
    for (fx1, fy1, fx2, fy2) in (extra or []):
        cv2.rectangle(mask, (int(fx1 * w), int(fy1 * h)), (int(fx2 * w), int(fy2 * h)), 255, -1)
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), iterations=1)
    return mask


class Lama:
    def __init__(self, path):
        import torch
        self.torch = torch
        self.model = torch.jit.load(path, map_location="cpu").eval()

    def __call__(self, img, mask):
        torch = self.torch
        h, w = img.shape[:2]
        # LaMa 8'in katlari ister
        H, W = (h + 7) // 8 * 8, (w + 7) // 8 * 8
        im = cv2.copyMakeBorder(img, 0, H - h, 0, W - w, cv2.BORDER_REFLECT)
        mk = cv2.copyMakeBorder(mask, 0, H - h, 0, W - w, cv2.BORDER_REFLECT)
        rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        t_img = torch.from_numpy(rgb).permute(2, 0, 1)[None]
        t_mask = torch.from_numpy((mk > 127).astype(np.float32))[None, None]
        with torch.no_grad():
            out = self.model(t_img, t_mask)[0].permute(1, 2, 0).numpy()
        out = np.clip(out * 255, 0, 255).astype(np.uint8)
        out = cv2.cvtColor(out, cv2.COLOR_RGB2BGR)[:h, :w]
        # maske disini orijinal birak
        m = (mask > 127)[..., None]
        return np.where(m, out, img)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--lama", default=None)
    ap.add_argument("--extra", default=None)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--passes", type=int, default=2, help="kalan yazi icin tekrar sayisi")
    a = ap.parse_args()

    from rapidocr_onnxruntime import RapidOCR
    ocr = RapidOCR()
    lama = Lama(a.lama) if a.lama else None
    extra = json.load(open(a.extra)) if a.extra else {}
    os.makedirs(a.out_dir, exist_ok=True)
    report = {}
    for f in sorted(glob.glob(os.path.join(a.raw_dir, "*.jpg"))):
        slug = os.path.splitext(os.path.basename(f))[0]
        if a.only and slug not in a.only:
            continue
        img = cv2.imread(f)
        # kucuk kapaklari 2x buyut: hem OCR hem LaMa daha iyi calisir
        if img.shape[1] < 500:
            img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        total = np.zeros(img.shape[:2], np.uint8)
        found = []
        cur = img
        for i in range(a.passes):
            polys = detect_boxes(ocr, cur)
            if not polys and i > 0:
                break
            mask = build_mask(cur, polys, extra.get(slug) if i == 0 else None)
            if mask.max() == 0:
                break
            total |= mask
            found += [t for _, t, _ in polys]
            cur = lama(cur, mask) if lama else cv2.inpaint(cur, mask, 7, cv2.INPAINT_TELEA)
        cv2.imwrite(os.path.join(a.out_dir, slug + ".jpg"), cur, [cv2.IMWRITE_JPEG_QUALITY, 88])
        cv2.imwrite(os.path.join(a.out_dir, slug + "_mask.png"), total)
        report[slug] = found
        print(slug, "->", found)
    json.dump(report, open(os.path.join(a.out_dir, "ocr_report.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
