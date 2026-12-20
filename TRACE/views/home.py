import streamlit as st

from ui.components import H, ICON_CHECK, ICON_SIGN, go_to, render_html


def render() -> None:
    render_html("""
    <div class="hero">
      <span class="eyebrow">Image authenticity verification</span>
      <div class="big">TRACE</div>
      <div class="tag">Proof That Survives the Screenshot.</div>
      <p class="intro">Images travel fast and lose their history along the way: they get screenshotted, cropped,
      recompressed and reposted until nobody can say where they came from. TRACE lets an image be registered at the
      source, then checks later copies against that record — and tells you plainly what the evidence does and does not show.</p>
    </div>
    """)

    c1, c2 = st.columns(2, gap="large")
    with c1:
        render_html(f"""
        <div class="action"><div class="ico">{ICON_SIGN}</div>
        <h3>Sign an Image</h3>
        <p>Register an image and receive a Record ID plus a signed copy — a verifiable record that it existed in this form.</p></div>
        """)
        st.button("Sign an image  →", key="go_sign", type="primary", on_click=go_to, args=("Sign Image",))
    with c2:
        render_html(f"""
        <div class="action alt"><div class="ico">{ICON_CHECK}</div>
        <h3>Check an Image</h3>
        <p>Upload any copy — even a screenshot — and get a four-colour verdict that explains what the evidence supports.</p></div>
        """)
        st.button("Check an image  →", key="go_check", on_click=go_to, args=("Check Image",))

    render_html("""
    <div class="section-title">How it works</div>
    <p class="section-sub">Three steps, from source to verification.</p>
    <div class="steps">
      <div class="step"><div class="n">STEP 01</div><h4>Upload</h4><p>Bring the original image you want to protect.</p></div>
      <div class="step-arrow">→</div>
      <div class="step"><div class="n">STEP 02</div><h4>Sign</h4><p>TRACE registers it and issues a Record ID with a signed copy.</p></div>
      <div class="step-arrow">→</div>
      <div class="step"><div class="n">STEP 03</div><h4>Verify</h4><p>Anyone can check a copy later and read the verdict card.</p></div>
    </div>
    """)

    render_html("""
    <div class="section-title">Why image provenance matters</div>
    <p class="section-sub">A picture on its own carries no proof of where it has been.</p>
    <div class="why">
      <div class="card"><h3>Context gets stripped</h3><p>Screenshots and reposts remove metadata. Once the trail is gone, the same image can be passed off with a different story.</p></div>
      <div class="card"><h3>Looks are no longer evidence</h3><p>Editing and generative tools make convincing images easy to produce, so how an image looks says little about its history.</p></div>
      <div class="card"><h3>Trust needs a record</h3><p>A registered record gives newsrooms, platforms and people something concrete to check a copy against.</p></div>
    </div>
    <div class="note"><b>Honest by design.</b> TRACE reports evidence about an image's history. It never declares an image
    "real" or "AI-generated", and every verdict card says what it cannot prove.</div>
    """)
