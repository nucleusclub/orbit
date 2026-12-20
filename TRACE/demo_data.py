"""
demo_data.py — simulated results used ONLY while backend_connector.BACKEND_CONNECTED
is False. Everything returned here carries demo_mode=True and is labelled
"DEMO MODE" in the UI. None of it is a real verification.
"""
import secrets
import time
from datetime import datetime, timezone

SCENARIOS = [
    "Verified (green)",
    "Modified (yellow)",
    "Mismatch (red)",
    "Unknown (grey)",
    "Cycle through all four",
]
_SCENARIO_TO_VERDICT = {
    "Verified (green)": "VERIFIED",
    "Modified (yellow)": "MODIFIED",
    "Mismatch (red)": "MISMATCH",
    "Unknown (grey)": "UNKNOWN",
}
_CYCLE = ["VERIFIED", "MODIFIED", "MISMATCH", "UNKNOWN"]
_cycle_state = {"i": 0}

# Simulated evidence rows (labels only — no real analysis behind them).
DEMO_SIGNALS = {
    "VERIFIED": [
        {"label": "Registry lookup", "value": "Record found", "tone": "ok"},
        {"label": "Fingerprint comparison", "value": "Consistent", "tone": "ok"},
        {"label": "Embedded signal", "value": "Readable", "tone": "ok"},
    ],
    "MODIFIED": [
        {"label": "Registry lookup", "value": "Record found", "tone": "ok"},
        {"label": "Fingerprint comparison", "value": "Partial match", "tone": "warn"},
        {"label": "Embedded signal", "value": "Degraded", "tone": "warn"},
    ],
    "MISMATCH": [
        {"label": "Registry lookup", "value": "Candidate record", "tone": "warn"},
        {"label": "Fingerprint comparison", "value": "Inconsistent", "tone": "bad"},
        {"label": "Embedded signal", "value": "Conflicting", "tone": "bad"},
    ],
    "UNKNOWN": [
        {"label": "Registry lookup", "value": "No record found", "tone": "na"},
        {"label": "Fingerprint comparison", "value": "Inconclusive", "tone": "na"},
        {"label": "Embedded signal", "value": "Not detected", "tone": "na"},
    ],
}


def make_demo_record_id() -> str:
    return "TRC-DEMO-" + secrets.token_hex(2).upper() + "-" + secrets.token_hex(2).upper()


def simulate_sign(image, filename: str = "image") -> dict:
    time.sleep(1.2)  # lets the spinner show during a live demo
    return {
        "record_id": make_demo_record_id(),
        "signed_image": image,  # NOT actually signed — DEMO MODE
        "signed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "demo_mode": True,
    }


def simulate_check(image, scenario: str = SCENARIOS[0]) -> dict:
    time.sleep(1.8)  # lets the spinner show during a live demo
    verdict = _SCENARIO_TO_VERDICT.get(scenario)
    if verdict is None:  # "Cycle through all four"
        verdict = _CYCLE[_cycle_state["i"] % 4]
        _cycle_state["i"] += 1
    return {
        "verdict": verdict,
        "record_id": make_demo_record_id() if verdict in ("VERIFIED", "MODIFIED") else None,
        "signals": DEMO_SIGNALS[verdict],
        "demo_mode": True,
    }
