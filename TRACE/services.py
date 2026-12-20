"""
services.py — the thin glue between the UI and the backend.

Views call services.sign() / services.check(); this module decides whether
to use the real backend (backend_connector) or the labelled demo data.
"""
import io

from PIL import Image

import backend_connector
import demo_data

VALID_VERDICTS = ("VERIFIED", "MODIFIED", "MISMATCH", "UNKNOWN")


def is_demo_mode() -> bool:
    return not backend_connector.BACKEND_CONNECTED


def image_to_png_bytes(image) -> bytes:
    """Accepts a PIL image or raw bytes and returns PNG/bytes for download."""
    if isinstance(image, (bytes, bytearray)):
        return bytes(image)
    if not isinstance(image, Image.Image):
        raise TypeError("Backend returned an unsupported signed_image type.")
    if image.mode not in ("RGB", "RGBA", "L", "LA", "P"):
        image = image.convert("RGB")
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def sign(image, filename: str = "image") -> dict:
    """Returns {record_id, signed_bytes, signed_at, demo_mode}."""
    if is_demo_mode():
        raw = demo_data.simulate_sign(image, filename)
    else:
        raw = backend_connector.sign_image(image)
        if not isinstance(raw, dict) or "record_id" not in raw or "signed_image" not in raw:
            raise RuntimeError("backend_connector.sign_image() returned no usable result.")
    return {
        "record_id": str(raw["record_id"]),
        "signed_bytes": image_to_png_bytes(raw["signed_image"]),
        "signed_at": raw.get("signed_at"),
        "demo_mode": bool(raw.get("demo_mode", False)),
    }


def check(image, scenario: str = demo_data.SCENARIOS[0]) -> dict:
    """Returns {verdict, record_id, signals, demo_mode}."""
    if is_demo_mode():
        raw = demo_data.simulate_check(image, scenario)
    else:
        raw = backend_connector.check_image(image)
        if not isinstance(raw, dict):
            raise RuntimeError("backend_connector.check_image() returned no usable result.")
    verdict = str(raw.get("verdict", "UNKNOWN")).upper()
    if verdict not in VALID_VERDICTS:
        verdict = "UNKNOWN"
    return {
        "verdict": verdict,
        "record_id": raw.get("record_id"),
        "signals": raw.get("signals") or [],
        "demo_mode": bool(raw.get("demo_mode", False)),
    }
