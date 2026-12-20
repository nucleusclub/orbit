import streamlit as st

import demo_data
import services
from ui.components import (banner_html, chips_html, file_key, human_size, load_image, page_header_html,
                           preview_copy, render_html, verdict_card_html)


def render() -> None:
    render_html(page_header_html(
        "Step 2 · Verify", "Check Image",
        "Upload an image — an original, a copy or a screenshot — and TRACE will report what the available evidence supports."))

    left, right = st.columns([1, 1.15], gap="large")

    with left:
        render_html('<div class="label">1 · Upload an image to verify</div>')
        up = st.file_uploader("Upload an image to verify", type=["png", "jpg", "jpeg"],
                              key="check_upload", label_visibility="collapsed")
        img = load_image(up)
        if up is not None and img is None:
            st.error("That file couldn't be read as an image. Please upload a valid PNG or JPG.")
        if img is not None:
            st.image(preview_copy(img))
            render_html(chips_html([("File", up.name), ("Size", human_size(up.size)),
                                    ("Dimensions", f"{img.width}×{img.height}px")]))

        st.write("")
        clicked = st.button("Verify Image", key="verify_btn", type="primary", disabled=img is None)
        if img is None:
            render_html('<div class="chips"><span class="chip">Upload an image to enable verification</span></div>')

        if services.is_demo_mode():
            with st.expander("Demo controls (presenter only)"):
                st.selectbox("Simulated outcome", demo_data.SCENARIOS, key="demo_scenario",
                             help="Backend not connected: pick which simulated verdict to show.")
                st.caption("Results are simulated and labelled DEMO MODE. They do not analyse the image.")

    if clicked and img is not None:
        try:
            with st.spinner("Verifying image…"):
                res = services.check(img, st.session_state.get("demo_scenario", demo_data.SCENARIOS[0]))
            st.session_state["check_result"] = {"key": file_key(up), "res": res}
        except Exception as exc:
            st.session_state.pop("check_result", None)
            st.error(f"Verification failed: {exc}")

    with right:
        stored = st.session_state.get("check_result")
        if stored and up is not None and stored["key"] == file_key(up):
            res = stored["res"]
            if res["demo_mode"]:
                render_html(banner_html("demo", '<span class="tag-demo">DEMO MODE</span> &nbsp;This verdict is <b>simulated</b> '
                                                'to demonstrate the interface. It is not a real verification.'))
            render_html(verdict_card_html(res["verdict"], res["signals"],
                                          badge="DEMO MODE" if res["demo_mode"] else "", record_id=res["record_id"]))
        else:
            render_html("""
            <div class="placeholder"><div class="big">Your verdict will appear here</div>
            Upload an image and press <b>Verify Image</b>.<br>Results are shown as one of four colour-coded verdicts.</div>
            """)
