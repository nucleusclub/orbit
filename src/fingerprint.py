import io
from PIL import Image
import imagehash

def load_image(src):
    if isinstance(src, Image.Image):
        return src.convert("RGB")
    if isinstance(src, (bytes, bytearray)):
        return Image.open(io.BytesIO(src)).convert("RGB")
    if hasattr(src, "read"):
        data = src.read()
        try:
            src.seek(0)
        except Exception:
            pass
        return Image.open(io.BytesIO(data)).convert("RGB")
    return Image.open(src).convert("RGB")

def get_phash(src):
    return imagehash.phash(load_image(src))

def hash_to_str(h):
    return str(h)

def str_to_hash(s):
    return imagehash.hex_to_hash(s)

def nearest_match(query_hash, db, max_dist=10):
    if not db:
        return None
    best_id, best_hash = min(db.items(), key=lambda kv: query_hash - kv[1])
    dist = query_hash - best_hash
    if dist <= max_dist:
        return (best_id, dist)
    return None