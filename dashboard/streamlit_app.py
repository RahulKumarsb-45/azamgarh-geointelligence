"""
AZAMGARH GEOINTELLIGENCE — Main Streamlit Entry Point (12-Page Light-Mode SaaS Dashboard).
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

# Targeted light-mode polish (complements locked light .streamlit/config.toml)
st.html(
    """
    <style>
      /* App surfaces & typography */
      [data-testid="stAppViewContainer"] {
        background-color: #F8FAFC;
        color: #0F172A;
      }
      [data-testid="stHeader"] {
        background-color: rgba(248, 250, 252, 0.92);
        backdrop-filter: blur(8px);
        border-bottom: 1px solid #E2E8F0;
      }
      [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
      }
      [data-testid="stCaptionContainer"], .stCaption {
        color: #64748B !important;
      }
      h1, h2, h3, h4 {
        color: #0F172A;
        letter-spacing: -0.015em;
      }
      hr {
        border-color: #E2E8F0 !important;
      }

      /* Bordered containers & KPI cards (Streamlit 1.66 uses .st-key-* / [data-testid="stVerticalBlock"]) */
      [data-testid="stMetric"] {
        padding: 2px 0;
      }
      [data-testid="stMetricLabel"] {
        color: #64748B !important;
        font-weight: 500;
      }
      [data-testid="stMetricValue"] {
        color: #0F172A !important;
      }

      /* Sidebar navigation active & hover styling */
      [data-testid="stSidebarNavLink"] {
        border-radius: 8px;
        transition: background-color 0.15s ease, color 0.15s ease;
      }
      [data-testid="stSidebarNavLink"]:hover {
        background-color: #F1F5F9;
        color: #0F172A;
      }
      [data-testid="stSidebarNavLink"][aria-current="page"] {
        background-color: rgba(13, 148, 136, 0.10) !important;
        color: #0F766E !important;
        font-weight: 600 !important;
        border-left: 3px solid #0D9488;
      }
      [data-testid="stSidebarNavLink"][aria-current="page"] span {
        color: #0F766E !important;
      }
      [data-testid="stSidebarNavSeparator"] {
        border-color: #E2E8F0;
      }

      /* Plotly charts & Folium maps framed cleanly as light cards */
      [data-testid="stPlotlyChart"] > div {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 4px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
      }
      iframe[title="streamlit_folium.st_folium"] {
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        background-color: #FFFFFF;
      }

      /* Dataframes, tabs, expanders, tooltips */
      [data-testid="stDataFrame"] {
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        overflow: hidden;
        background-color: #FFFFFF;
      }
      [data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
      }
      [data-baseweb="tab-highlight"] {
        background-color: #0D9488 !important;
      }
      [data-baseweb="tab"][aria-selected="true"] {
        color: #0F766E !important;
        font-weight: 600 !important;
      }
      [data-baseweb="tooltip"] {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #CBD5E1 !important;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.10) !important;
      }
      [data-testid="stCodeBlock"], code {
        background-color: #F1F5F9 !important;
        color: #0F766E !important;
        border-color: #E2E8F0 !important;
      }
    </style>
    """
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
        st.Page("app_pages/p13_yearwise_comparison.py", title="Year-wise comparison", icon=":material/compare_arrows:"),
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
