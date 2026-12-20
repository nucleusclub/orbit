import os, sys, csv, io
sys.path.insert(0, ".")
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
from src.fingerprint import get_phash, nearest_match

THRESHOLD = 10
names = sorted(f for f in os.listdir("photos")
               if f.lower().endswith((".jpg", ".jpeg", ".png")))
imgs = {n: Image.open(f"photos/{n}").convert("RGB") for n in names}
db = {n: get_phash(im) for n, im in imgs.items()}

def crop_70(im):
    w, h = im.size
    dx, dy = int(w * 0.35), int(h * 0.35)
    return im.crop((dx, dy, w - dx, h - dy))

def resize_10(im):
    return im.resize((max(8, im.width // 10), max(8, im.height // 10)))

def jpeg_10(im):
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=10)
    buf.seek(0)
    return Image.open(buf).convert("RGB")

EDITS = {
    "crop 70%": crop_70,
    "rotate 90": lambda im: im.rotate(90, expand=True),
    "rotate 15": lambda im: im.rotate(15, expand=True),
    "flip left-right": ImageOps.mirror,
    "resize 10%": resize_10,
    "blur": lambda im: im.filter(ImageFilter.GaussianBlur(4)),
    "grayscale": lambda im: ImageOps.grayscale(im).convert("RGB"),
    "brightness +60%": lambda im: ImageEnhance.Brightness(im).enhance(1.6),
    "jpeg quality 10": jpeg_10,
}

rows = []
print(f"{'edit':18}{'avg dist':10}{'matched':9}{'right original':16}result")
for ename, fn in EDITS.items():
    dists, matched, right = [], 0, 0
    for n in names:
        h = get_phash(fn(imgs[n]))
        d = db[n] - h
        dists.append(d)
        if d <= THRESHOLD:
            matched += 1
        res = nearest_match(h, db, THRESHOLD)
        if res and res[0] == n:
            right += 1
    avg = sum(dists) / len(dists)
    verdict = "Survives" if matched >= 8 else "Partly" if matched >= 4 else "Fails"
    rows.append([ename, round(avg, 1), matched, right, verdict])
    print(f"{ename:18}{avg:<10.1f}{matched:<9}{right:<16}{verdict}")

with open("results/failures.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["edit", "avg_distance", "matched_of_10", "right_original_of_10", "result"])
    w.writerows(rows)