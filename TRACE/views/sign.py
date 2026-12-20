import re

import streamlit as st

import services
from ui.components import (banner_html, chips_html, file_key, human_size, load_image,
                           page_header_html, preview_copy, render_html)


def render() -> None:
    render_html(page_header_html(
        "Step 1 · Register", "Sign Image",
        "Upload an image to create a verifiable record of it. Keep the Record ID — you'll need it to show where a copy came from."))

    left, right = st.columns([1.05, 1], gap="large")

    with left:
        render_html('<div class="label">1 · Upload an image</div>')
        up = st.file_uploader("Upload an image to sign", type=["png", "jpg", "jpeg"],
                              key="sign_upload", label_visibility="collapsed")
        img = load_image(up)
        if up is not None and img is None:
            st.error("That file couldn't be read as an image. Please upload a valid PNG or JPG.")
        if img is not None:
            st.image(preview_copy(img))
            render_html(chips_html([("File", up.name), ("Size", human_size(up.size)),
                                    ("Dimensions", f"{img.width}×{img.height}px"), ("Format", img.format or "—")]))

    with right:
        render_html("""
        <div class="card">
          <h3>What does signing an image mean?</h3>
          <p>Signing registers your image and creates a <b>verifiable record</b> of it. Later, anyone can check a copy
          against that record — even one that has been compressed or screenshotted — and see how well the evidence lines up.</p>
          <ul>
            <li>You receive a unique <b>Record ID</b> and a <b>signed copy</b> to share.</li>
            <li>Signing shows the image <i>existed in this form when it was signed</i>.</li>
            <li>It does not prove the image is real or unedited before signing.</li>
          </ul>
        </div>
        """)
        st.write("")
        clicked = st.button("Sign Image", key="sign_btn", type="primary", disabled=img is None)
        if img is None:
            render_html('<div class="chips"><span class="chip">Upload an image to enable signing</span></div>')

        if clicked and img is not None:
            try:
                with st.spinner("Registering image…"):
                    res = services.sign(img, up.name)
                st.session_state["sign_result"] = {"key": file_key(up), "name": up.name, "res": res}
            except Exception as exc:  # backend problems must never crash the UI
                st.session_state.pop("sign_result", None)
                st.error(f"Signing failed: {exc}")

        stored = st.session_state.get("sign_result")
        if stored and up is not None and stored["key"] == file_key(up):
            res = stored["res"]
            render_html(banner_html("success", "<b>Image signed successfully.</b> A verifiable record has been created for this image."))
            if res["demo_mode"]:
                render_html(banner_html("demo", '<span class="tag-demo">DEMO MODE</span> &nbsp;Simulated result — nothing was '
                                                'actually signed or registered, and the file below is an unsigned copy.'))
            render_html('<div class="label">Record ID</div>')
            st.code(res["record_id"], language=None)
            if res["signed_at"]:
                render_html(chips_html([("Signed at", res["signed_at"])]))
            stem = re.sub(r"[^A-Za-z0-9_-]+", "_", stored["name"].rsplit(".", 1)[0]) or "image"
            suffix = "_DEMO" if res["demo_mode"] else ""
            st.download_button("Download signed image", data=res["signed_bytes"],
                               file_name=f"{stem}_trace-signed{suffix}.png", mime="image/png",
                               key="sign_download")
            render_html('<p class="vc-foot">Signing creates a verifiable record of this image. Next, try '
                        '<b>Check Image</b> to see how a copy is verified.</p>')
