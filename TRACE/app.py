"""TRACE — Proof That Survives the Screenshot.   Run with:  streamlit run app.py"""
import streamlit as st

import services
from ui.components import NAV_PAGES, brand_html, footer_html, render_html
from ui.styles import inject_css
from views import check, guide, home, sign

st.set_page_config(page_title="TRACE — Proof That Survives the Screenshot", page_icon="🛡️",
                   layout="wide", initial_sidebar_state="collapsed")
inject_css()

st.session_state.setdefault("nav", "Home")

brand_col, nav_col = st.columns([1.1, 2], vertical_alignment="center")
with brand_col:
    render_html(brand_html(mode_live=not services.is_demo_mode()))
with nav_col:
    st.radio("Navigation", NAV_PAGES, key="nav", horizontal=True, label_visibility="collapsed")
render_html('<div class="nav-rule"></div>')

PAGES = {"Home": home, "Sign Image": sign, "Check Image": check, "Verdict Guide": guide}
PAGES[st.session_state["nav"]].render()

render_html(footer_html())
