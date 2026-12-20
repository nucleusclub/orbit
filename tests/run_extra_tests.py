import os, sys
sys.path.insert(0, ".")
from PIL import Image
from src.fingerprint import get_phash, nearest_match
from src.transform import crop_40, jpeg_60, resize_50, screenshot

THRESHOLD = 10
names = sorted(f for f in os.listdir("photos")
               if f.lower().endswith((".jpg", ".jpeg", ".png")))
imgs = {n: Image.open(f"photos/{n}").convert("RGB") for n in names}
db = {n: get_phash(im) for n, im in imgs.items()}

# TEST 1: unknown image
print("\n=== TEST 1: unknown image ===")
ok = 0
for n in names:
    others = {k: v for k, v in db.items() if k != n}
    res = nearest_match(db[n], others, THRESHOLD)
    if res is None:
        ok += 1
        print(f"{n:12} Unknown  PASS")
    else:
        print(f"{n:12} wrongly matched {res}  FAIL")
print(f"Passed {ok} of {len(names)}")

# TEST 2: forgery (red patch pasted on the photo)
print("\n=== TEST 2: forgery ===")
for div in (4, 2):
    same = 0
    for n in names:
        im = imgs[n].copy()
        w, h = im.size
        patch = Image.new("RGB", (w // div, h // div), (255, 0, 0))
        im.paste(patch, (w // 4, h // 4))
        d = db[n] - get_phash(im)
        if d <= THRESHOLD:
            same += 1
        print(f"patch 1/{div}  {n:12} dist {d:3}")
    print(f"Patch 1/{div}: {same} of {len(names)} still look the same to pHash")

# TEST 3: edited copy finds the right original
print("\n=== TEST 3: edited copy finds its original ===")
T = {"crop40": crop_40, "jpeg60": jpeg_60,
     "resize50": resize_50, "screenshot": screenshot}
for tname, fn in T.items():
    right = 0
    for n in names:
        res = nearest_match(get_phash(fn(imgs[n])), db, THRESHOLD)
        if res and res[0] == n:
            right += 1
    print(f"{tname:12} found the right original for {right} of {len(names)}")