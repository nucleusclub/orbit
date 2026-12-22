from pathlib import Path
import hashlib
import json
import base64
import secrets
from datetime import datetime, timezone

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

KEY_DIR = Path("keys")
KEY_DIR.mkdir(exist_ok=True)

ALLOWED_SOURCE_TYPES = {
    "camera_captured",
    "ai_generated",
    "edited",
    "unspecified"
}


def generate_keypair(name):
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )

    key_id = hashlib.sha256(public_bytes).hexdigest()[:16]

    with open(KEY_DIR / f"{name}_private.pem", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))

    with open(KEY_DIR / f"{name}_public.pem", "wb") as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))

    return key_id


def load_private_key(name):
    with open(KEY_DIR / f"{name}_private.pem", "rb") as f:
        return serialization.load_pem_private_key(
            f.read(),
            password=None
        )


def load_public_key(name):
    with open(KEY_DIR / f"{name}_public.pem", "rb") as f:
        return serialization.load_pem_public_key(f.read())


def new_record_id():
    return secrets.token_hex(4)


def pseudonymous_creator_id(key_id):
    return "creator_" + key_id[:12]


def build_manifest(
    record_id,
    key_id,
    source_type,
    phash,
    creator_id=None
):
    if source_type not in ALLOWED_SOURCE_TYPES:
        raise ValueError(
            f"Invalid source type. Choose from: {sorted(ALLOWED_SOURCE_TYPES)}"
        )

    if creator_id is None:
        creator_id = pseudonymous_creator_id(key_id)

    return {
        "record_id": record_id,
        "key_id": key_id,
        "creator_id": creator_id,
        "source_type": source_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "phash": phash
    }


def serialize_manifest(manifest):
    return json.dumps(
        manifest,
        sort_keys=True,
        separators=(",", ":")
    ).encode("utf-8")


def sign_manifest(manifest, private_key):
    data = serialize_manifest(manifest)
    signature = private_key.sign(data)
    return base64.b64encode(signature).decode("utf-8")


def verify_manifest(manifest, signature, public_key):
    try:
        data = serialize_manifest(manifest)
        signature_bytes = base64.b64decode(
            signature,
            validate=True
        )
        public_key.verify(signature_bytes, data)
        return True
    except Exception:
        return False


if __name__ == "__main__":
    private_path = KEY_DIR / "creator_private.pem"
    public_path = KEY_DIR / "creator_public.pem"

    if not private_path.exists() or not public_path.exists():
        key_id = generate_keypair("creator")
        print("Key pair generated successfully!")
    else:
        public_key = load_public_key("creator")
        public_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )
        key_id = hashlib.sha256(public_bytes).hexdigest()[:16]

    private_key = load_private_key("creator")
    public_key = load_public_key("creator")

    print("Creator Key ID:", key_id)

    manifest = build_manifest(
        new_record_id(),
        key_id,
        "camera_captured",
        "e3c1a4b2f09d7716"
    )

    signature = sign_manifest(manifest, private_key)

    print("\nManifest:")
    print(json.dumps(manifest, indent=2))

    print("\nValid signature:",
          verify_manifest(manifest, signature, public_key))

    modified = manifest.copy()
    modified["source_type"] = "ai_generated"

    print("Tampered source type:",
          verify_manifest(modified, signature, public_key))

    modified_creator = manifest.copy()
    modified_creator["creator_id"] = "creator_fake123"

    print("Tampered creator identity:",
          verify_manifest(modified_creator, signature, public_key))

    wrong_private = Ed25519PrivateKey.generate()
    print("Wrong key:",
          verify_manifest(manifest, signature, wrong_private.public_key()))
