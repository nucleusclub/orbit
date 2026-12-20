import sys
sys.path.insert(0, ".")
from src.fingerprint import get_phash, nearest_match
from src.library import load_registry, save_registry

TEST_FILE = "results/test_registry.json"

db = {}
for i, n in enumerate(["img1.jpg", "img2.jpg", "img3.jpg"], 1):
    db[f"REC{i:03d}"] = get_phash(f"photos/{n}")
save_registry(db, TEST_FILE)

db2 = load_registry(TEST_FILE)
print("saved:", len(db), "loaded:", len(db2))
print("hashes identical:", all(str(db[k]) == str(db2[k]) for k in db))
print("edited copy of img1 ->", nearest_match(get_phash("results/jpeg.jpg"), db2, 10))
print("never registered img9 ->", nearest_match(get_phash("photos/img9.jpg"), db2, 10))