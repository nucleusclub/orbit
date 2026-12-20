import os, json
from src.fingerprint import str_to_hash, hash_to_str

REGISTRY_FILE = "registry.json"

def load_registry(path=REGISTRY_FILE):
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        data = json.load(f)
    return {k: str_to_hash(v) for k, v in data.items()}

def save_registry(db, path=REGISTRY_FILE):
    with open(path, "w") as f:
        json.dump({k: hash_to_str(v) for k, v in db.items()}, f, indent=2)