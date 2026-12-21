import datetime
from src.fingerprint import get_phash, nearest_match
from src.library import load_registry, save_registry

BACKEND_CONNECTED = True

def sign_image(image):
    db = load_registry()
    record_id = f"REC{len(db) + 1:03d}"
    db[record_id] = get_phash(image)
    save_registry(db)
    return {"record_id": record_id, "signed_image": image,
            "signed_at": datetime.datetime.now().isoformat(timespec="seconds")}

def check_image(image):
    db = load_registry()
    res = nearest_match(get_phash(image), db, 10)
    if res is None:
        return {"verdict": "UNKNOWN", "signals": [
            {"label": "Fingerprint", "value": "No registered image is close enough", "tone": "na"}]}
    rid, dist = res
    return {"verdict": "VERIFIED" if dist == 0 else "MODIFIED", "record_id": rid,
            "signals": [{"label": "Fingerprint distance", "value": f"{dist} (match if 10 or less)",
                         "tone": "ok" if dist == 0 else "warn"},
                        {"label": "Signature and watermark", "value": "Not checked yet", "tone": "na"}]}