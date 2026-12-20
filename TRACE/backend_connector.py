"""
backend_connector.py — the ONLY file the backend developer needs to touch.

The Streamlit frontend never implements signing or verification. It calls the
two functions below (through services.py) and renders whatever they return.

HOW TO INTEGRATE
----------------
1. Implement sign_image() and check_image() so they return the dictionaries
   described in their docstrings.
2. Set BACKEND_CONNECTED = True.
That's it — no frontend redesign required.

While BACKEND_CONNECTED is False the app runs in DEMO MODE: services.py uses
the clearly-labelled simulated data in demo_data.py and never calls these
functions. Once BACKEND_CONNECTED is True, simulated data is NEVER used; if
a function here fails, the UI shows an error instead of inventing a result.
"""

# Flip to True once the functions below are implemented.
BACKEND_CONNECTED = False


def sign_image(image):
    """Register/sign an image.

    Parameters
    ----------
    image : PIL.Image.Image
        The uploaded image (EXIF-rotated, any mode). Convert to bytes/array
        inside your implementation if your engine needs that.

    Returns
    -------
    dict with keys:
        record_id    : str                   – ID of the registry record
        signed_image : PIL.Image.Image|bytes – the signed image (PNG/JPEG bytes
                                               or a PIL image) offered for download
        signed_at    : str (optional)        – ISO-8601 timestamp
        demo_mode    : bool (optional)       – leave out / False for real results
    """
    pass


def check_image(image):
    """Check an image against the registry.

    Parameters
    ----------
    image : PIL.Image.Image
        The uploaded image to verify.

    Returns
    -------
    dict with keys:
        verdict   : "VERIFIED" | "MODIFIED" | "MISMATCH" | "UNKNOWN"
        record_id : str (optional)  – matched record, if any
        signals   : list[dict] (optional) – evidence rows shown on the card, each
                    {"label": str, "value": str, "tone": "ok"|"warn"|"bad"|"na"}
        demo_mode : bool (optional) – leave out / False for real results

    Any unrecognised verdict is displayed as UNKNOWN.
    """
    pass
