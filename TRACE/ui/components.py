"""Reusable UI pieces. HTML builders are pure functions (no Streamlit calls) so
they can be tested and previewed without a running app."""
import html as _html

import streamlit as st
from PIL import Image, ImageOps

from ui.verdicts import VERDICTS

NAV_PAGES = ["Home", "Sign Image", "Check Image", "Verdict Guide"]


def H(s: str) -> str:
    """Collapse multi-line HTML so Markdown never treats it as a code block."""
    return "".join(line.strip() for line in s.strip().splitlines())


def esc(s) -> str:
    return _html.escape(str(s), quote=True)


def render_html(s: str) -> None:
    st.markdown(H(s), unsafe_allow_html=True)


def go_to(page: str) -> None:
    """Button callback: switch the top navigation to another page."""
    st.session_state["nav"] = page


# ---------- Icons ----------
def _svg(inner: str, size: int = 26, stroke: float = 2) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>'
    )


ICON_SIGN = _svg('<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/>')
ICON_CHECK = _svg('<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/><path d="M8.5 11l1.7 1.7 3-3.2"/>')


# ---------- Branding ----------
def brand_html(mode_live: bool = False) -> str:
    mark = _svg('<path d="M4 15l5-5 4 3.5L20 6"/><circle cx="20" cy="6" r="1.4" fill="currentColor"/>', 22, 2.6)
    chip = (
        '<span class="mode-chip live">LIVE BACKEND</span>' if mode_live
        else '<span class="mode-chip">DEMO MODE</span>'
    )
    return H(f'<div class="brand"><div class="mark" style="color:#fff">{mark}</div><div class="word">TRACE</div>{chip}</div>')


def page_header_html(eyebrow: str, title: str, subtitle: str) -> str:
    return H(f'<div class="ph"><div class="eyebrow">{esc(eyebrow)}</div><h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div>')


def banner_html(kind: str, text_html: str) -> str:
    """kind: 'success' | 'demo'. text_html may contain <b>."""
    return H(f'<div class="banner {kind}"><div class="dot"></div><div class="tx">{text_html}</div></div>')


def chips_html(pairs) -> str:
    inner = "".join(f'<span class="chip">{esc(k)}: <b>{esc(v)}</b></span>' for k, v in pairs)
    return H(f'<div class="chips">{inner}</div>')


def footer_html() -> str:
    return H(
        '<div class="footer">TRACE — Proof That Survives the Screenshot.<br>'
        'A TRACE result is evidence about an image\'s history, never a declaration that it is real or AI-generated.</div>'
    )


# ---------- Verdict card ----------
_TONES = {"ok", "warn", "bad", "na"}


def verdict_card_html(verdict: str, signals=None, badge: str = "", record_id=None) -> str:
    v = VERDICTS.get(str(verdict).upper(), VERDICTS["UNKNOWN"])
    colour = v["colour"]

    badge_html = f'<div class="vc-badge"><span class="tag-demo">{esc(badge)}</span></div>' if badge else ""

    sig_html = ""
    if signals:
        rows = ""
        for s in signals:
            tone = s.get("tone", "na")
            tone = tone if tone in _TONES else "na"
            rows += f'<div class="sig sig-{tone}"><span>{esc(s.get("label", ""))}</span><b>{esc(s.get("value", ""))}</b></div>'
        sig_html = f'<div class="vc-sec"><h4>Evidence signals</h4><div class="sigs">{rows}</div></div>'

    rec_html = f'<div class="vc-rec">Matched record: <code>{esc(record_id)}</code></div>' if record_id else ""
    bullets = "".join(f"<li>{esc(t)}</li>" for t in v["not_proves"])

    return H(f"""
    <div class="vc vc-{colour}">
    {badge_html}
    <div class="vc-top">
      <div class="vc-ring"><svg viewBox="0 0 24 24">{v["icon"]}</svg></div>
      <div class="vc-head">
        <div class="vc-pill"><i></i>{v["status"]} · {v["title"]}</div>
        <div class="vc-title">{v["title"]}</div>
        <div class="vc-msg">{esc(v["message"])}</div>
      </div>
    </div>
    <div class="vc-sec"><h4>What this means</h4><p>{esc(v["meaning"])}</p></div>
    {sig_html}
    {rec_html}
    <div class="vc-limits">
      <h4>What this does not prove</h4>
      <ul>{bullets}</ul>
      <p class="lim"><b>Limitations.</b> {esc(v["limitations"])}</p>
    </div>
    </div>
    """)


# ---------- Image helpers ----------
def load_image(uploaded):
    """Return an RGB-safe PIL image from a Streamlit upload, or None if unreadable."""
    if uploaded is None:
        return None
    try:
        from io import BytesIO
        img = Image.open(BytesIO(uploaded.getvalue()))
        img = ImageOps.exif_transpose(img)
        img.load()
        return img
    except Exception:
        return None


def preview_copy(img, max_side: int = 1000):
    """Downscaled copy for on-screen preview only (the original is never altered)."""
    p = img.copy()
    if p.mode not in ("RGB", "RGBA", "L"):
        p = p.convert("RGB")
    p.thumbnail((max_side, max_side))
    return p


def file_key(uploaded) -> str:
    return f"{uploaded.name}:{uploaded.size}"


def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
