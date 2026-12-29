"""
AZAMGARH GEOINTELLIGENCE — Main Streamlit Entry Point (Upgraded Light-Mode Dashboard).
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

# Clean, modern light-mode CSS (inspired by azamgarh-lulc-ai sidebar clarity + locked light config.toml)
st.html(
    """
    <style>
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
        min-width: 292px !important;
        max-width: 310px !important;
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

      /* KPI cards */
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

      /* Sidebar section headers & nav links (polished spacing, active teal highlight) */
      [data-testid="stNavSectionHeader"] {
        font-size: 0.67rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.03em !important;
        text-transform: uppercase !important;
        color: #64748B !important;
        margin-top: 0.42rem !important;
        white-space: nowrap !important;
      }
      [data-testid="stSidebarNavLink"] {
        border-radius: 8px;
        padding: 0.22rem 0.55rem !important;
        font-size: 0.86rem !important;
        transition: background-color 0.15s ease, color 0.15s ease;
      }
      [data-testid="stSidebarNavLink"]:hover {
        background-color: #F1F5F9;
        color: #0F172A;
      }
      [data-testid="stSidebarNavLink"][aria-current="page"] {
        background-color: rgba(13, 148, 136, 0.11) !important;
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

      /* Plotly charts & Folium maps framed cleanly */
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

      /* Dataframes, tabs, expanders, tooltips, inline code */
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

# Preserved full sidebar + ONE new standalone section: Research Papers & Scientific Evidence
pages = {
    "College Project Demonstration": [
        st.Page("app_pages/p01_overview.py", title="Main Overview", icon=":material/dashboard:", default=True),
    ],
    "Land Cover Analysis": [
        st.Page("app_pages/p_lc_agriculture.py", title="Agriculture Analysis", icon=":material/agriculture:"),
        st.Page("app_pages/p_lc_vegetation.py", title="Vegetation Analysis", icon=":material/park:"),
        st.Page("app_pages/p_lc_water.py", title="Water Bodies Analysis", icon=":material/water_drop:"),
        st.Page("app_pages/p_lc_builtup.py", title="Built-up Area Analysis", icon=":material/location_city:"),
        st.Page("app_pages/p_lc_barren.py", title="Barren / Open Land Analysis", icon=":material/landscape:"),
    ],
    "Project Features": [
        st.Page("app_pages/p04_historical_lulc.py", title="Historical LULC (2019–2025)", icon=":material/history:"),
        st.Page("app_pages/p05_current_2026.py", title="Current LULC 2026", icon=":material/schedule:"),
        st.Page("app_pages/p13_yearwise_comparison.py", title="Year-wise Comparison", icon=":material/compare_arrows:"),
        st.Page("app_pages/p06_future_prediction.py", title="Future Prediction (2027–2030)", icon=":material/trending_up:"),
        st.Page("app_pages/p07_change_detection.py", title="Change Detection", icon=":material/compare:"),
        st.Page("app_pages/p08_agri_environment.py", title="Agriculture & Environment", icon=":material/eco:"),
    ],
    "Research Papers & Scientific Evidence": [
        st.Page("app_pages/p_research_evidence.py", title="Research Papers & Scientific Evidence", icon=":material/fact_check:"),
    ],
    "Project Impact & Benefits": [
        st.Page("app_pages/p_ben_farmer.py", title="Farmer Benefits", icon=":material/grass:"),
        st.Page("app_pages/p_ben_govt.py", title="Government & Administration Benefits", icon=":material/account_balance:"),
        st.Page("app_pages/p_ben_environment.py", title="Environment & Water Resource Benefits", icon=":material/water:"),
        st.Page("app_pages/p_ben_planning.py", title="Urban & Rural Planning Benefits", icon=":material/domain:"),
        st.Page("app_pages/p_ben_research.py", title="Research & Academic Benefits", icon=":material/school:"),
    ],
    "Study Area, Data & Validation": [
        st.Page("app_pages/p09_research_library.py", title="Research Papers & Data Sources", icon=":material/menu_book:"),
        st.Page("app_pages/p02_study_area.py", title="Study Area", icon=":material/map:"),
        st.Page("app_pages/p03_satellite_data.py", title="Satellite Data", icon=":material/satellite_alt:"),
        st.Page("app_pages/p10_accuracy_validation.py", title="Accuracy & Validation", icon=":material/verified:"),
    ],
    "Research & Technical Insights": [
        st.Page("app_pages/p_res_methodology.py", title="Research Paper Methodology", icon=":material/science:"),
        st.Page("app_pages/p_res_advantages.py", title="Project Advantages", icon=":material/thumb_up:"),
        st.Page("app_pages/p_res_limitations.py", title="Limitations", icon=":material/warning:"),
        st.Page("app_pages/p_res_future_scope.py", title="Future Scope", icon=":material/rocket_launch:"),
    ],
    "Platform": [
        st.Page("app_pages/p11_reports_downloads.py", title="Reports & Downloads", icon=":material/download:"),
        st.Page("app_pages/p12_about_project.py", title="About Project", icon=":material/info:"),
    ],
}

current_page = st.navigation(pages, position="sidebar", expanded=True)

with st.sidebar:
    st.html(
        """
        <div style="background:#F0FDFA;border:1px solid #99F6E4;border-radius:10px;padding:10px 12px;margin-bottom:8px;">
          <div style="font-size:0.95rem;font-weight:700;color:#0F172A;">Azamgarh Geointelligence</div>
          <div style="font-size:0.75rem;color:#0F766E;font-weight:500;margin-top:2px;">Sentinel-2 LULC · 2019–2030</div>
        </div>
        """
    )
    st.caption(":material/cloud_done: **GEE Project:** `azamgarh-lulc`")
    st.caption(":material/calendar_today: **2026\\* cutoff:** `2026-12-23 UTC`")
    st.caption(":material/grid_on: **CRS:** `EPSG:32644` (UTM 44N)")
    st.caption(":material/pending: **HRI audit:** `0/100 pending`")

# Shared top header managed centrally
st.title(current_page.title, icon=current_page.icon)

current_page.run()
