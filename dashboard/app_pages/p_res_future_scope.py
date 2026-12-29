"""Research & Technical Insights — Future Scope (Implemented vs Proposed)."""
from __future__ import annotations

import streamlit as st

from utils.visual_diagrams import render_future_roadmap

st.caption("Clear distinction between features already implemented today and proposed future improvements.")

st.subheader("Future development roadmap")
render_future_roadmap()

c_imp, c_prop = st.columns(2, gap="medium")
with c_imp:
    st.subheader(":material/check_circle: Already implemented (v1)")
    implemented = [
        "District-wide `2019–2025` actual + `2026*` partial-year Sentinel-2 maps (`EPSG:32644`).",
        "Cloud Score+ (`cs_cdf ≥ 0.60`) masking & 35-feature seasonal spectral stack.",
        "`5×5 km` spatial-block validation (`148 TRAIN / 64 VAL`) + `2020` cross-year transfer testing.",
        "Phase 7 temporal consistency filtering & swap decomposition.",
        "Year-wise Comparison page (side-by-side, swipe, gain/loss, transition matrix, hotspots).",
        "Five dedicated Land Cover Analysis pages (Agriculture, Vegetation, Water, Built-up, Barren).",
        "Purvanchal Expressway multi-ring buffer analysis & independent optical `ΔNDBI` profile.",
        "Hindcast-tested exploratory `2027–2030` scenarios (`BAU`, `Development`, `Conservation`).",
        "Multi-model accuracy improvement benchmark (leak-free Spatial CV).",
    ]
    for item in implemented:
        with st.container(border=True):
            st.markdown(f":material/done: {item}")

with c_prop:
    st.subheader(":material/rocket_launch: Proposed future scope")
    proposed = [
        ("More field-based GPS validation", "Collect stratified RTK/smartphone GPS ground-truth points across all 22 Azamgarh blocks and complete the `100-point` manual HRI audit."),
        ("Better independent ground-truth datasets", "Partner with local KVKs, BHU/university teams, and state agencies for verified polygon labels (especially *usar* barren & brick-kiln classes)."),
        ("Crop-specific monitoring", "Combine Sentinel-1 SAR radar (cloud-proof monsoon tracking) with Sentinel-2 time series to separate paddy, wheat, sugarcane, and mustard."),
        ("Weather & soil data integration", "Integrate IMD gridded rainfall/temperature, soil moisture (SMAP), and lab soil salinity/pH maps (`REF-08`)."),
        ("Water-resource analysis", "Pair surface-water maps with CGWB piezometer groundwater levels (`REF-12`) for genuine conjunctive water assessment."),
        ("Farmer-oriented decision-support tools", "Bilingual Hindi/English mobile alerts, village-level pond monitoring summaries, and participatory map feedback workflows."),
        ("Higher-resolution imagery", "Fuse PlanetScope (`3 m`) or Cartosat imagery for narrow rural roads, small pokharis (<30 m), and parcel-level boundary audits."),
    ]
    for title, desc in proposed:
        with st.container(border=True):
            st.markdown(f"**{title}:** {desc}")
