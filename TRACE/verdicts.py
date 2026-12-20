"""Content for the four-colour verdict system (pure data — no Streamlit)."""

# Stroke icons (24x24 viewBox, drawn with currentColor)
_ICONS = {
    "VERIFIED": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "MODIFIED": '<path d="M12 7v6.5"/><path d="M12 17.2v.3"/>',
    "MISMATCH": '<path d="M7 7l10 10"/><path d="M17 7L7 17"/>',
    "UNKNOWN": '<path d="M9.2 9.2a2.9 2.9 0 1 1 4.1 2.6c-.8.4-1.3 1-1.3 1.9"/><path d="M12 17.3v.3"/>',
}

VERDICT_ORDER = ["VERIFIED", "MODIFIED", "MISMATCH", "UNKNOWN"]

VERDICTS = {
    "VERIFIED": {
        "colour": "green",
        "status": "GREEN",
        "title": "VERIFIED",
        "message": "The available verification evidence matches the registered image.",
        "meaning": (
            "The image you submitted lines up with a record created when it was signed. "
            "Based on the evidence available to this check, it looks consistent with the registered version."
        ),
        "not_proves": [
            "That the scene shown is real, truthful or was unedited before it was signed.",
            "That the image was not AI-generated or manipulated before it was registered.",
            "Who created it, or that the signer's claims about it are accurate.",
        ],
        "limitations": (
            "A match shows consistency with a registered record — it is evidence, not a guarantee, "
            "and is only as strong as the evidence this check could access."
        ),
        "icon": _ICONS["VERIFIED"],
    },
    "MODIFIED": {
        "colour": "yellow",
        "status": "YELLOW",
        "title": "MODIFIED",
        "message": "This image appears to have undergone changes after signing.",
        "meaning": (
            "Some evidence still points to a registered image, but the file you submitted differs from it. "
            "Cropping, resizing, recompression, screenshots and filters are common causes; deliberate editing cannot be ruled out."
        ),
        "not_proves": [
            "What was changed, how much, or whether the change was harmless.",
            "That the change was malicious — or that it was innocent.",
            "That the original registered image was authentic.",
        ],
        "limitations": (
            "Routine re-sharing alters images all the time. TRACE can flag that a change is likely; "
            "it does not interpret intent or meaning."
        ),
        "icon": _ICONS["MODIFIED"],
    },
    "MISMATCH": {
        "colour": "red",
        "status": "RED",
        "title": "MISMATCH",
        "message": "The available verification information does not match.",
        "meaning": (
            "The evidence we could gather does not agree with the registered record it was compared against. "
            "Treat this as a reason for caution and further checking."
        ),
        "not_proves": [
            "That the image is fake, AI-generated or manipulated.",
            "That the image was never signed — it may be a different image, or the evidence may be damaged or incomplete.",
            "Who is responsible for the discrepancy, or why it exists.",
        ],
        "limitations": (
            "A mismatch is one signal, not a conclusion. It should prompt further checks "
            "rather than a verdict about the image."
        ),
        "icon": _ICONS["MISMATCH"],
    },
    "UNKNOWN": {
        "colour": "grey",
        "status": "GREY",
        "title": "UNKNOWN",
        "message": "We could not establish the image's authenticity with the available evidence.",
        "meaning": (
            "No usable evidence was found to link this image to a registered record, "
            "so TRACE has no basis for a verdict either way."
        ),
        "not_proves": [
            "That the image is real — or that it is fake or AI-generated.",
            "That the image was never signed; the record may be out of reach or the evidence may have been lost.",
            "Anything about who made it or where it came from.",
        ],
        "limitations": (
            "No result is not a negative result. Many genuine images were simply never registered with TRACE."
        ),
        "icon": _ICONS["UNKNOWN"],
    },
}
