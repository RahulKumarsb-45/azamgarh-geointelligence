"""
AZAMGARH GEOINTELLIGENCE — Main Streamlit Entry Point (12-Page SaaS Dashboard).
Run from project root:
    streamlit run dashboard/streamlit_app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

DASH_DIR = Path(__file__).resolve().parent
if str(DASH_DIR) not in sys.path:
    sys.path.insert(0, str(DASH_DIR))

import streamlit as st

st.set_page_config(
    page_title="Azamgarh Geointelligence — LULC Platform",
    page_icon=":material/public:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Register exactly 12 pages using modern st.navigation + st.Page API
pages = {
    "Core Intelligence": [
        st.Page("app_pages/p01_overview.py", title="Overview", icon=":material/dashboard:", default=True),
        st.Page("app_pages/p02_study_area.py", title="Study area", icon=":material/map:"),
        st.Page("app_pages/p03_satellite_data.py", title="Satellite data", icon=":material/satellite_alt:"),
    ],
    "LULC Mapping & Forecast": [
        st.Page("app_pages/p04_historical_lulc.py", title="Historical LULC (2019–2025)", icon=":material/history:"),
        st.Page("app_pages/p05_current_2026.py", title="Current LULC 2026", icon=":material/schedule:"),
        st.Page("app_pages/p06_future_prediction.py", title="Future prediction (2027–2030)", icon=":material/trending_up:"),
        st.Page("app_pages/p07_change_detection.py", title="Change detection", icon=":material/compare:"),
    ],
    "Impact & Evidence": [
        st.Page("app_pages/p08_agri_environment.py", title="Agriculture & environment", icon=":material/eco:"),
        st.Page("app_pages/p09_research_library.py", title="Research library", icon=":material/menu_book:"),
        st.Page("app_pages/p10_accuracy_validation.py", title="Accuracy & validation", icon=":material/verified:"),
    ],
    "Platform": [
        st.Page("app_pages/p11_reports_downloads.py", title="Reports & downloads", icon=":material/download:"),
        st.Page("app_pages/p12_about_project.py", title="About project", icon=":material/info:"),
    ],
}

current_page = st.navigation(pages, position="sidebar")

with st.sidebar:
    st.markdown("### :material/public: Azamgarh Geointelligence")
    st.caption("Land use & land cover analysis · 2019–2030")
    st.divider()
    st.caption(":material/cloud_done: **GEE Project:** `azamgarh-lulc`")
    st.caption(":material/calendar_today: **2026\\* cutoff:** `2026-12-23 UTC`")
    st.caption(":material/grid_on: **CRS:** `EPSG:32644` (UTM 44N)")
    st.caption(":material/pending: **HRI audit:** `0/100 pending`")

# Shared top header managed centrally
st.title(current_page.title, icon=current_page.icon)

current_page.run()
