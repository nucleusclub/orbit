
import sqlite3
import hashlib
import json
import uuid

from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel

from cryptography.hazmat.primitives import serialization

from database import (
    initialize_database,
    save_public_key,
    get_public_key,
    save_image_record,
    get_image_record
)

from crypto_core import (
    verify_manifest,
    build_manifest,
    sign_manifest,
    load_private_key,
    new_record_id,
    ALLOWED_SOURCE_TYPES
)

from image_service import process_image
from verification import verify_uploaded_image
from forensic_analysis import analyze_image


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

app = FastAPI(title="TRACE - Image Authentication Registry")

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


# ==================================================
# REQUEST MODELS
# ==================================================

class RegisterRequest(BaseModel):
    manifest: dict
    signature: str


class SearchRequest(BaseModel):
    phash: str


# ==================================================
# APPLICATION STARTUP
# ==================================================

@app.on_event("startup")
def startup():

    initialize_database()

    public_path = Path("keys/creator_public.pem")

    if public_path.exists():

        public_key = public_path.read_text()

        key_object = serialization.load_pem_public_key(
            public_key.encode("utf-8")
        )

        public_bytes = key_object.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )

        key_id = hashlib.sha256(public_bytes).hexdigest()[:16]

        if get_public_key(key_id) is None:
            save_public_key(key_id, public_key)


# ==================================================
# 1. UPLOAD AND REGISTER IMAGE
# ==================================================

@app.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    source_type: str = Form(...)
):

    # Validate source type
    if source_type not in ALLOWED_SOURCE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid source type. Choose from: {sorted(ALLOWED_SOURCE_TYPES)}"
        )

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG, PNG and WEBP images are allowed"
        )

    image_bytes = await file.read(MAX_FILE_SIZE + 1)

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty"
        )

    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must be 10 MB or smaller"
        )

    stored_filename = f"{uuid.uuid4().hex}{extension}"
    image_path = UPLOAD_DIR / stored_filename

    try:

        image_path.write_bytes(image_bytes)

        fingerprints = process_image(image_path)

        private_key = load_private_key("creator")

        public_key = private_key.public_key()

        public_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )

        key_id = hashlib.sha256(public_bytes).hexdigest()[:16]

        record_id = new_record_id()

        # Create signed provenance manifest
        manifest = build_manifest(
            record_id,
            key_id,
            source_type,
            fingerprints["phash"]
        )

        manifest["sha256"] = fingerprints["sha256"]

        # Sign complete manifest
        signature = sign_manifest(
            manifest,
            private_key
        )

        # Store registered record
        save_image_record(
            manifest,
            signature,
            image_path=image_path
        )

        return {
            "status": "success",
            "message": "Image uploaded and registered successfully",
            "record_id": record_id,
            "key_id": key_id,
            "creator_id": manifest["creator_id"],
            "source_type": manifest["source_type"],
            "timestamp": manifest["timestamp"],
            "sha256": fingerprints["sha256"],
            "phash": fingerprints["phash"],
            "signature": signature
        }

    except ValueError as error:

        image_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except sqlite3.IntegrityError:

        image_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=409,
            detail="Record already exists or creator key is invalid"
        )

    except FileNotFoundError:

        image_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Creator private key not found"
        )

    except Exception as error:

        image_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail=f"Image registration failed: {str(error)}"
        )


# ==================================================
# 2. REGISTER EXISTING SIGNED IMAGE RECORD
# ==================================================

@app.post("/register")
def register_image(request: RegisterRequest):

    manifest = request.manifest

    required = {
        "record_id",
        "key_id",
        "creator_id",
        "source_type",
        "timestamp",
        "phash",
        "sha256"
    }

    if not required.issubset(manifest):
        raise HTTPException(
            status_code=400,
            detail="Incomplete manifest"
        )

    if manifest["source_type"] not in ALLOWED_SOURCE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Invalid source type"
        )

    key_id = manifest["key_id"]

    stored_key = get_public_key(key_id)

    if stored_key is None:
        raise HTTPException(
            status_code=403,
            detail="Creator public key is not registered"
        )

    try:

        public_key = serialization.load_pem_public_key(
            stored_key.encode("utf-8")
        )

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Invalid registered public key"
        )

    valid = verify_manifest(
        manifest,
        request.signature,
        public_key
    )

    if not valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid digital signature"
        )

    try:

        save_image_record(
            manifest,
            request.signature
        )

    except sqlite3.IntegrityError:

        raise HTTPException(
            status_code=409,
            detail="Record already exists or creator key is invalid"
        )

    return {
        "status": "success",
        "message": "Image record registered successfully",
        "record_id": manifest["record_id"],
        "creator_id": manifest["creator_id"],
        "source_type": manifest["source_type"]
    }


# ==================================================
# 3. RETRIEVE REGISTERED IMAGE RECORD
# ==================================================

@app.get("/record/{record_id}")
def retrieve_record(record_id: str):

    record = get_image_record(record_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Image record not found"
        )

    return record


# ==================================================
# 4. HAMMING DISTANCE
# ==================================================

def hamming_distance(hash1, hash2):

    return bin(
        int(hash1, 16) ^ int(hash2, 16)
    ).count("1")


# ==================================================
# 5. SEARCH CLOSEST IMAGE FINGERPRINT
# ==================================================

@app.post("/search")
def search_image(request: SearchRequest):

    query_hash = request.phash.lower()

    if len(query_hash) != 16:
        raise HTTPException(
            status_code=400,
            detail="pHash must contain 16 hexadecimal characters"
        )

    try:
        int(query_hash, 16)

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid hexadecimal pHash"
        )

    conn = sqlite3.connect("image_registry.db")

    try:

        rows = conn.execute("""
            SELECT record_id, manifest
            FROM image_records
        """).fetchall()

    finally:
        conn.close()

    if not rows:
        return {
            "status": "not_found",
            "message": "No registered images available"
        }

    matches = []

    for record_id, manifest_json in rows:

        try:

            manifest = json.loads(manifest_json)
            stored_hash = manifest["phash"].lower()

            if len(stored_hash) != 16:
                continue

            distance = hamming_distance(
                query_hash,
                stored_hash
            )

            matches.append({
                "record_id": record_id,
                "distance": distance
            })

        except (ValueError, TypeError, KeyError):
            continue

    if not matches:
        return {
            "status": "not_found",
            "message": "No valid fingerprints available"
        }

    best_match = min(
        matches,
        key=lambda item: item["distance"]
    )

    return {
        "status": "success",
        "closest_match": best_match
    }


# ==================================================
# 6. VERIFY UPLOADED IMAGE
# ==================================================

@app.post("/verify")
async def verify_image(file: UploadFile = File(...)):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG, PNG and WEBP images are allowed"
        )

    image_bytes = await file.read(MAX_FILE_SIZE + 1)

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty"
        )

    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image must be 10 MB or smaller"
        )

    temp_path = UPLOAD_DIR / f"verify_{uuid.uuid4().hex}{extension}"

    try:

        temp_path.write_bytes(image_bytes)

        fingerprints = process_image(temp_path)

        result = verify_uploaded_image(
            fingerprints,
            uploaded_path=temp_path
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    finally:
        temp_path.unlink(missing_ok=True)


# ==================================================
# 7. FORENSIC IMAGE ANALYSIS
# ==================================================

@app.post("/analyze")
async def analyze_uploaded_image(file: UploadFile = File(...)):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG, PNG and WEBP images are allowed"
        )

    image_bytes = await file.read(MAX_FILE_SIZE + 1)

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty"
        )

    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image must be 10 MB or smaller"
        )

    temp_path = UPLOAD_DIR / f"analysis_{uuid.uuid4().hex}{extension}"

    try:

        temp_path.write_bytes(image_bytes)

        result = analyze_image(str(temp_path))

        return {
            "status": "success",
            "message": "Forensic analysis completed",
            "analysis": result
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Forensic analysis failed: {str(error)}"
        )

    finally:
        temp_path.unlink(missing_ok=True)
