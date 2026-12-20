import os, sys, csv
sys.path.insert(0, ".")
from PIL import Image
from src.fingerprint import get_phash
from src.transform import crop_40, jpeg_60, resize_50, screenshot

T = {"crop40": crop_40, "jpeg60": jpeg_60,
     "resize50": resize_50, "screenshot": screenshot}
THRESHOLD = 10
rows = []

for name in sorted(os.listdir("photos")):
    if not name.lower().endswith((".jpg", ".jpeg", ".png")):
        continue
    img = Image.open(f"photos/{name}").convert("RGB")
    h0 = get_phash(img)
    for tname, fn in T.items():
        d = h0 - get_phash(fn(img))
        rows.append([name, tname, d, "YES" if d <= THRESHOLD else "NO"])

print(f"{'photo':16}{'transform':12}{'dist':6}match")
for r in rows:
    print(f"{r[0]:16}{r[1]:12}{r[2]:<6}{r[3]}")

with open("results/results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["photo", "transform", "distance", "match"])
    w.writerows(rows)