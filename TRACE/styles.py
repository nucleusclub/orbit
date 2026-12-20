"""Global CSS for the TRACE dark theme."""
import streamlit as st

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root{
  --bg:#060A14; --card:#0F172B; --card2:#141F3A; --line:rgba(148,163,184,.16);
  --text:#E8ECF7; --muted:#8B96B2; --soft:#B6BFD6;
  --accent:#38BDF8; --accent2:#6366F1;
  --green:#22C55E; --yellow:#F5B301; --red:#EF4444; --grey:#94A3B8;
  --font:'Inter',-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
  --display:'Space Grotesk','Inter',-apple-system,'Segoe UI',sans-serif;
}

/* ---------- App shell ---------- */
html, body, [data-testid="stApp"], .stApp{ font-family:var(--font); color:var(--text); }
[data-testid="stApp"], .stApp{
  background:
    radial-gradient(1100px 560px at 12% -8%, rgba(99,102,241,.20), transparent 60%),
    radial-gradient(900px 520px at 100% 0%, rgba(56,189,248,.13), transparent 55%),
    var(--bg);
}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stSidebar"], [data-testid="collapsedControl"], [data-testid="stSidebarCollapsedControl"]{ display:none !important; }
[data-testid="stHeader"]{ background:transparent; height:0; }
.block-container{ max-width:1180px; padding-top:1.4rem; padding-bottom:3rem; }
h1,h2,h3,h4{ font-family:var(--display); letter-spacing:-.01em; color:var(--text); }
p, li{ color:var(--soft); }

/* ---------- Header / nav ---------- */
.brand{ display:flex; align-items:center; gap:.7rem; padding:.35rem 0; }
.brand .mark{ width:38px; height:38px; border-radius:11px; display:grid; place-items:center;
  background:linear-gradient(135deg,#38BDF8,#6366F1); box-shadow:0 8px 24px -8px rgba(99,102,241,.8); }
.brand .word{ font-family:var(--display); font-weight:700; font-size:1.45rem; letter-spacing:.18em; color:var(--text); }
.mode-chip{ margin-left:.5rem; font-size:.66rem; font-weight:700; letter-spacing:.12em; padding:.28rem .55rem;
  border-radius:999px; color:#FCD34D; background:rgba(245,179,1,.12); border:1px solid rgba(245,179,1,.4); }
.mode-chip.live{ color:#86EFAC; background:rgba(34,197,94,.12); border-color:rgba(34,197,94,.4); }

.st-key-nav [role="radiogroup"]{ display:flex; flex-wrap:wrap; justify-content:flex-end; gap:.3rem;
  background:rgba(15,23,43,.75); border:1px solid var(--line); padding:.3rem; border-radius:14px; }
.st-key-nav [role="radiogroup"] label{ padding:.5rem 1rem; border-radius:10px; cursor:pointer; margin:0; transition:all .15s ease; }
.st-key-nav [role="radiogroup"] label > div:first-child{ display:none; }
.st-key-nav [role="radiogroup"] label p{ color:var(--muted); font-weight:600; font-size:.92rem; margin:0; }
.st-key-nav [role="radiogroup"] label:hover p{ color:var(--text); }
.st-key-nav [role="radiogroup"] label:has(input:checked){ background:linear-gradient(135deg,#2563EB,#6366F1); }
.st-key-nav [role="radiogroup"] label:has(input:checked) p{ color:#fff; }
.nav-rule{ height:1px; background:linear-gradient(90deg,transparent,var(--line),transparent); margin:.9rem 0 1.4rem; }

/* ---------- Hero ---------- */
.hero{ text-align:center; padding:3rem 1rem 2.2rem; }
.hero .eyebrow{ display:inline-block; font-size:.74rem; font-weight:700; letter-spacing:.18em; text-transform:uppercase;
  color:var(--accent); background:rgba(56,189,248,.10); border:1px solid rgba(56,189,248,.28); padding:.38rem .8rem; border-radius:999px; }
.hero .big{ font-family:var(--display); font-weight:700; letter-spacing:.16em; line-height:1.05; margin:1.1rem 0 .6rem;
  font-size:clamp(3.2rem,9vw,6rem);
  background:linear-gradient(135deg,#7DD3FC 0%,#818CF8 55%,#C4B5FD 100%);
  -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; color:transparent; }
.hero .tag{ font-size:clamp(1.1rem,2.4vw,1.55rem); font-weight:500; color:#D5DBEC; }
.hero .intro{ max-width:740px; margin:1.3rem auto 0; color:var(--muted); font-size:1.03rem; line-height:1.75; }

/* ---------- Generic cards ---------- */
.card{ background:linear-gradient(180deg,rgba(20,31,58,.85),rgba(15,23,43,.9)); border:1px solid var(--line);
  border-radius:20px; padding:1.4rem 1.5rem; }
.card h3{ margin:0 0 .5rem; font-size:1.15rem; }
.card p, .card li{ font-size:.95rem; line-height:1.65; color:var(--soft); margin:.2rem 0; }
.card ul{ padding-left:1.15rem; margin:.4rem 0 0; }
.section-title{ font-family:var(--display); font-size:1.5rem; font-weight:600; margin:2.6rem 0 .3rem; }
.section-sub{ color:var(--muted); margin:0 0 1.2rem; }

.action{ border-radius:22px; padding:1.8rem; border:1px solid rgba(129,140,248,.28); min-height:210px;
  background:linear-gradient(160deg,rgba(99,102,241,.20),rgba(15,23,43,.92) 62%);
  box-shadow:0 24px 60px -30px rgba(99,102,241,.6); margin-bottom:.8rem; }
.action.alt{ border-color:rgba(56,189,248,.28); background:linear-gradient(160deg,rgba(56,189,248,.17),rgba(15,23,43,.92) 62%);
  box-shadow:0 24px 60px -30px rgba(56,189,248,.5); }
.action .ico{ width:52px; height:52px; border-radius:15px; display:grid; place-items:center; margin-bottom:1rem;
  background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12); color:#C7D2FE; }
.action.alt .ico{ color:#BAE6FD; }
.action h3{ margin:0 0 .45rem; font-size:1.4rem; }
.action p{ margin:0; color:var(--soft); line-height:1.65; }

.steps{ display:flex; gap:.9rem; align-items:stretch; }
.step{ flex:1; padding:1.3rem 1.4rem; border-radius:18px; background:rgba(15,23,43,.85); border:1px solid var(--line); }
.step .n{ font-family:var(--display); font-weight:700; font-size:.85rem; letter-spacing:.14em; color:var(--accent); }
.step h4{ margin:.35rem 0 .3rem; font-size:1.2rem; }
.step p{ margin:0; font-size:.93rem; line-height:1.6; color:var(--muted); }
.step-arrow{ align-self:center; color:var(--muted); font-size:1.5rem; }

.why{ display:grid; grid-template-columns:repeat(3,1fr); gap:.9rem; }
.why .card h3{ font-size:1.05rem; }
.note{ margin-top:1.1rem; padding:1rem 1.3rem; border-radius:16px; border:1px dashed rgba(148,163,184,.35);
  background:rgba(148,163,184,.06); color:var(--soft); font-size:.95rem; line-height:1.65; }
.note b{ color:var(--text); }

/* ---------- Page header ---------- */
.ph{ margin:.4rem 0 1.5rem; }
.ph .eyebrow{ font-size:.74rem; font-weight:700; letter-spacing:.16em; text-transform:uppercase; color:var(--accent); }
.ph h1{ margin:.35rem 0 .4rem; font-size:2.3rem; font-weight:700; }
.ph p{ margin:0; max-width:720px; color:var(--muted); line-height:1.65; }
.label{ font-size:.78rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; color:var(--muted); margin:.2rem 0 .5rem; }

/* ---------- Banners, chips ---------- */
.banner{ display:flex; gap:.8rem; align-items:flex-start; padding:1rem 1.2rem; border-radius:16px; margin:.8rem 0; line-height:1.55; }
.banner .tx{ font-size:.95rem; color:var(--soft); } .banner .tx b{ color:var(--text); }
.banner.success{ background:rgba(34,197,94,.10); border:1px solid rgba(34,197,94,.4); }
.banner.demo{ background:rgba(245,179,1,.08); border:1px solid rgba(245,179,1,.35); }
.banner .dot{ width:10px; height:10px; border-radius:50%; margin-top:.4rem; flex:none; }
.banner.success .dot{ background:var(--green); box-shadow:0 0 12px var(--green); }
.banner.demo .dot{ background:var(--yellow); box-shadow:0 0 12px var(--yellow); }
.tag-demo{ display:inline-block; font-size:.66rem; font-weight:800; letter-spacing:.14em; padding:.25rem .55rem; border-radius:6px;
  color:#FCD34D; background:rgba(245,179,1,.14); border:1px solid rgba(245,179,1,.45); }
.chips{ display:flex; flex-wrap:wrap; gap:.5rem; margin:.6rem 0 .2rem; }
.chip{ font-size:.8rem; padding:.3rem .65rem; border-radius:999px; background:rgba(148,163,184,.10); border:1px solid var(--line); color:var(--soft); }
.chip b{ color:var(--text); font-weight:600; }
.placeholder{ border:1.5px dashed rgba(148,163,184,.3); border-radius:20px; padding:3rem 1.6rem; text-align:center; color:var(--muted);
  background:rgba(15,23,43,.5); line-height:1.7; }
.placeholder .big{ font-family:var(--display); font-size:1.2rem; color:var(--soft); margin-bottom:.3rem; }

/* ---------- Streamlit widgets ---------- */
[data-testid="stFileUploaderDropzone"]{ background:rgba(15,23,43,.8); border:1.5px dashed rgba(129,140,248,.5); border-radius:16px; }
[data-testid="stFileUploaderDropzone"]:hover{ border-color:rgba(129,140,248,.9); }
[data-testid="stImage"] img{ border-radius:14px; border:1px solid var(--line); max-height:430px; object-fit:contain; background:#050810; }
[data-testid="stCode"], [data-testid="stCode"] pre{ border-radius:12px !important; }
[data-testid="stExpander"]{ border:1px solid var(--line); border-radius:14px; background:rgba(15,23,43,.6); }
[data-baseweb="select"] > div{ background:var(--card2) !important; border-color:var(--line) !important; border-radius:10px; }

.stButton > button, .stDownloadButton > button{
  width:100%; border-radius:13px; padding:.7rem 1.2rem; font-weight:700; font-size:1rem;
  border:1px solid var(--line); background:var(--card2); color:var(--text); transition:all .15s ease; }
.stButton > button:hover, .stDownloadButton > button:hover{ border-color:rgba(129,140,248,.7); transform:translateY(-1px); }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"],
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primary"]{
  background:linear-gradient(135deg,#2563EB,#6366F1 60%,#8B5CF6); border:none; color:#fff;
  box-shadow:0 14px 30px -14px rgba(99,102,241,.9); }
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover{ filter:brightness(1.1); }
.stButton > button:disabled, [data-testid="stBaseButton-primary"]:disabled{ opacity:.45; box-shadow:none; transform:none; }

/* ---------- Verdict card ---------- */
.vc{ --c:#94A3B8; --c-rgb:148,163,184; position:relative; border-radius:24px; padding:1.6rem 1.7rem;
  background:linear-gradient(160deg,rgba(var(--c-rgb),.17),rgba(12,19,38,.96) 48%);
  border:1px solid rgba(var(--c-rgb),.5);
  box-shadow:0 0 0 1px rgba(var(--c-rgb),.07), 0 30px 70px -34px rgba(var(--c-rgb),.65); }
.vc-green{ --c:#22C55E; --c-rgb:34,197,94; }
.vc-yellow{ --c:#F5B301; --c-rgb:245,179,1; }
.vc-red{ --c:#EF4444; --c-rgb:239,68,68; }
.vc-grey{ --c:#94A3B8; --c-rgb:148,163,184; }
.vc-red{ box-shadow:0 0 0 1px rgba(var(--c-rgb),.12), 0 0 44px -10px rgba(var(--c-rgb),.45), 0 30px 70px -34px rgba(var(--c-rgb),.8); }
.vc-grey{ box-shadow:none; border-style:dashed; }

.vc-top{ display:flex; gap:1.2rem; align-items:center; }
.vc-ring{ flex:none; width:88px; height:88px; border-radius:50%; display:grid; place-items:center; color:var(--c);
  background:rgba(var(--c-rgb),.12); border:4px solid var(--c); box-shadow:0 0 34px rgba(var(--c-rgb),.4); }
.vc-yellow .vc-ring{ border-style:dashed; }
.vc-red .vc-ring{ border-style:double; border-width:7px; box-shadow:0 0 44px rgba(var(--c-rgb),.55); }
.vc-grey .vc-ring{ border-style:dotted; box-shadow:none; background:rgba(var(--c-rgb),.08); }
.vc-ring svg{ width:42px; height:42px; fill:none; stroke:currentColor; stroke-width:3.2; stroke-linecap:round; stroke-linejoin:round; }
.vc-head{ flex:1; min-width:0; }
.vc-pill{ display:inline-flex; align-items:center; gap:.45rem; font-size:.7rem; font-weight:800; letter-spacing:.16em;
  color:var(--c); background:rgba(var(--c-rgb),.14); border:1px solid rgba(var(--c-rgb),.5); padding:.3rem .65rem; border-radius:999px; }
.vc-pill i{ width:8px; height:8px; border-radius:50%; background:var(--c); box-shadow:0 0 10px var(--c); display:inline-block; }
.vc-title{ font-family:var(--display); font-size:2.3rem; font-weight:700; letter-spacing:.06em; color:var(--text); margin:.45rem 0 .25rem; line-height:1.05; }
.vc-msg{ font-size:1rem; color:#D8DEEE; line-height:1.55; }
.vc-badge{ position:absolute; top:1.1rem; right:1.2rem; }
.vc-sec{ margin-top:1.3rem; }
.vc-sec h4{ margin:0 0 .45rem; font-size:.78rem; font-weight:700; letter-spacing:.14em; text-transform:uppercase; color:var(--c); }
.vc-sec p{ margin:0; font-size:.95rem; line-height:1.7; color:var(--soft); }
.vc-rec{ margin-top:.9rem; font-size:.85rem; color:var(--muted); }
.vc-rec code{ color:var(--text); background:rgba(255,255,255,.07); padding:.15rem .45rem; border-radius:6px; }
.sigs{ display:grid; gap:.4rem; }
.sig{ display:flex; justify-content:space-between; align-items:center; gap:1rem; padding:.55rem .8rem; border-radius:11px;
  background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.07); font-size:.9rem; }
.sig span{ color:var(--soft); } .sig b{ font-weight:600; }
.sig-ok b{ color:#86EFAC; } .sig-warn b{ color:#FCD34D; } .sig-bad b{ color:#FCA5A5; } .sig-na b{ color:#CBD5E1; }
.vc-limits{ margin-top:1.3rem; padding:1.1rem 1.2rem; border-radius:16px; background:rgba(2,6,16,.55); border:1px dashed rgba(var(--c-rgb),.55); }
.vc-limits h4{ margin:0 0 .5rem; font-size:1rem; font-weight:700; letter-spacing:0; text-transform:none; color:var(--text); }
.vc-limits ul{ margin:0 0 .7rem; padding-left:1.15rem; }
.vc-limits li{ font-size:.93rem; line-height:1.6; color:var(--soft); margin:.2rem 0; }
.vc-limits .lim{ margin:0; padding-top:.7rem; border-top:1px solid rgba(255,255,255,.08); font-size:.88rem; line-height:1.6; color:var(--muted); }
.vc-limits .lim b{ color:var(--soft); }
.vc-foot{ margin-top:1rem; font-size:.78rem; color:var(--muted); line-height:1.55; }

.footer{ margin-top:3.5rem; padding-top:1.2rem; border-top:1px solid var(--line); text-align:center; font-size:.82rem; color:var(--muted); line-height:1.7; }

@media (max-width:820px){
  .steps{ flex-direction:column; } .step-arrow{ transform:rotate(90deg); }
  .why{ grid-template-columns:1fr; }
  .vc-top{ flex-direction:column; align-items:flex-start; } .vc-badge{ position:static; margin-bottom:.8rem; }
}
"""


def inject_css() -> None:
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
