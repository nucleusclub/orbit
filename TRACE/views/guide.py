import streamlit as st

from ui.components import page_header_html, render_html, verdict_card_html
from ui.verdicts import VERDICT_ORDER


def render() -> None:
    render_html(page_header_html(
        "Reference", "Verdict Guide",
        "Every TRACE result is one of four colour-coded verdicts. Each says what the evidence suggests — and what it can't prove."))

    for row in (VERDICT_ORDER[:2], VERDICT_ORDER[2:]):
        cols = st.columns(2, gap="large")
        for col, key in zip(cols, row):
            with col:
                render_html(verdict_card_html(key, signals=None, badge="REFERENCE"))
        st.write("")

    render_html("""
    <div class="note"><b>Reading a verdict.</b> A verdict describes how the submitted image relates to the available evidence.
    It is never a statement that an image is authentic, fake or AI-generated, and a different verdict can follow if more
    evidence becomes available.</div>
    """)
