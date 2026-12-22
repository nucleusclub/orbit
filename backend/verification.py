
import json
import sqlite3
from pathlib import Path

from database import get_public_key
from crypto_core import verify_manifest
from cryptography.hazmat.primitives import serialization
from orb_matcher import orb_match_images
from watermark import extract_watermark

DB_PATH = "image_registry.db"
PHASH_THRESHOLD = 10


def hamming_distance(hash1, hash2):
    return bin(int(hash1, 16) ^ int(hash2, 16)).count("1")


def verify_signature(key_id, manifest, signature):
    try:
        stored_key = get_public_key(key_id)

        if not stored_key:
            return False

        public_key = serialization.load_pem_public_key(
            stored_key.encode("utf-8")
        )

        return verify_manifest(manifest, signature, public_key)

    except Exception:
        return False


def verify_uploaded_image(fingerprints, uploaded_path=None):

    query_sha256 = fingerprints["sha256"].lower()
    query_phash = fingerprints["phash"].lower()

    conn = sqlite3.connect(DB_PATH)

    try:
        rows = conn.execute("""
            SELECT record_id, key_id, manifest, signature, image_path
            FROM image_records
        """).fetchall()
    finally:
        conn.close()

    if not rows:
        return {
            "status": "Unknown",
            "message": "No registered images found"
        }

    valid_matches = []

    for record_id, key_id, manifest_json, signature, image_path in rows:
        try:
            manifest = json.loads(manifest_json)

            stored_sha256 = manifest.get("sha256", "").lower()
            stored_phash = manifest.get("phash", "").lower()

            if len(stored_phash) != 16:
                continue

            if not verify_signature(key_id, manifest, signature):
                continue

            distance = hamming_distance(
                query_phash,
                stored_phash
            )

            valid_matches.append({
                "record_id": record_id,
                "sha256": stored_sha256,
                "distance": distance,
                "image_path": image_path,
                "signature_valid": True
            })

        except (ValueError, TypeError, KeyError, json.JSONDecodeError):
            continue

    if not valid_matches:
        return {
            "status": "Unknown",
            "message": "No valid registered image found"
        }

    # 1. Exact SHA-256 match
    for match in valid_matches:
        if query_sha256 == match["sha256"]:
            return {
                "status": "Verified",
                "message": "Exact image match with valid digital signature",
                "record_id": match["record_id"],
                "distance": match["distance"],
                "signature_valid": True,
                "match_method": "SHA-256"
            }

    # 2. Attempt watermark extraction
    watermark_record_id = None
    watermark_found = False

    if uploaded_path is not None:
        try:
            watermark_result = extract_watermark(str(uploaded_path))

            if watermark_result.get("found"):
                watermark_found = True
                watermark_record_id = str(
                    watermark_result.get("record_id")
                )

        except Exception:
            # Failed extraction is not proof of manipulation
            pass

    # 3. Perceptual hash match
    best_match = min(
        valid_matches,
        key=lambda item: item["distance"]
    )

    if best_match["distance"] <= PHASH_THRESHOLD:
        return {
            "status": "Modified",
            "message": "Visually similar registered image; file content differs",
            "record_id": best_match["record_id"],
            "distance": best_match["distance"],
            "signature_valid": True,
            "match_method": "pHash",
            "watermark_found": watermark_found,
            "watermark_matches_record": (
                watermark_found
                and watermark_record_id == best_match["record_id"]
            )
        }

    # 4. ORB + RANSAC fallback
    if uploaded_path is not None:

        # Try the watermark-indicated record first, if registered
        ordered_matches = sorted(
            valid_matches,
            key=lambda item: (
                item["record_id"] != watermark_record_id,
                item["distance"]
            )
        )

        for match in ordered_matches:

            original_path = match["image_path"]

            if not original_path:
                continue

            original_path = Path(original_path)

            if not original_path.is_absolute():
                original_path = Path.cwd() / original_path

            if not original_path.is_file():
                continue

            try:
                orb_result = orb_match_images(
                    str(uploaded_path),
                    str(original_path)
                )
            except Exception:
                continue

            if orb_result.get("matched"):
                return {
                    "status": "Modified",
                    "message": "Geometrically transformed image matched to a registered original",
                    "record_id": match["record_id"],
                    "distance": match["distance"],
                    "signature_valid": True,
                    "match_method": "ORB + RANSAC",
                    "good_matches": orb_result["good_matches"],
                    "inliers": orb_result["inliers"],
                    "watermark_found": watermark_found,
                    "watermark_matches_record": (
                        watermark_found
                        and watermark_record_id == match["record_id"]
                    )
                }

    # 5. No reliable match
    return {
        "status": "Unknown",
        "message": "No sufficiently similar registered image found",
        "watermark_found": watermark_found
    }
