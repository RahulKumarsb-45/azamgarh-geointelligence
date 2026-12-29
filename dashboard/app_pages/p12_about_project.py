"""Page 12 — About Project: Methodology, stack, data sources, classes, disclosures."""
from __future__ import annotations

import streamlit as st

from utils.config import (
    CLASS_IDS,
    CUTOFF_2026_UTC,
    GEE_FILT_ASSET_PREFIX,
    GEE_PROJECT_ID,
    GEE_RAW_ASSET_PREFIX,
    LULC_CLASSES,
    SCIENTIFIC_DISCLOSURES,
)

st.caption("AZAMGARH GEOINTELLIGENCE — End-to-end Sentinel-2 LULC analysis, literature audit, and exploratory scenario platform")

st.subheader("Locked 5-class LULC schema & colour palette")
for cid in CLASS_IDS:
    info = LULC_CLASSES[cid]
    with st.container(border=True):
        c1, c2 = st.columns([1.2, 3.0])
        c1.markdown(
            f"<span style='display:inline-block;width:12px;height:12px;border-radius:3px;"
            f"background:{info['color']};border:1px solid rgba(15,23,42,0.18);margin-right:8px;'></span>**{cid}. {info['name']}** (`{info['color']}`)",
            unsafe_allow_html=True,
        )
        c2.markdown(str(info["desc"]))

st.divider()

c_m, c_t = st.columns(2, gap="medium")
with c_m:
    st.subheader("Data sources & GEE assets")
    st.markdown(
        f"- **Study area:** Azamgarh District, UP (`OSM ODbL relation/1959868`, `EPSG:32644`)\n"
        f"- **Optical imagery:** `COPERNICUS/S2_SR_HARMONIZED` (2019-01-01 → `{CUTOFF_2026_UTC}`)\n"
        f"- **Cloud masking:** `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` (`cs_cdf ≥ 0.60`)\n"
        f"- **Consensus labels (Phase 4):** `ESA/WorldCover/v200/2021` ∩ `GOOGLE/DYNAMICWORLD/V1`\n"
        f"- **Auxiliary drivers:** `USGS/SRTMGL1_003` · `JRC/GSW1_4/GlobalSurfaceWater` · OSM Expressways\n"
        f"- **GEE Project ID:** `{GEE_PROJECT_ID}`\n"
        f"- **Raw 10 m assets:** `{GEE_RAW_ASSET_PREFIX}{{2019..2026}}_10m`\n"
        f"- **Filtered 10 m assets:** `{GEE_FILT_ASSET_PREFIX}{{2019..2026}}_10m`"
    )

with c_t:
    st.subheader("Technology stack & pipeline")
    st.markdown(
        "- **Core runtime:** Python 3.12 · Google Earth Engine API · `rasterio` · `geopandas`\n"
        "- **ML & modeling:** `scikit-learn` (300-tree 10 m RF; `RF_CA_NetSwap` 14-driver CA)\n"
        "- **Visualization:** Streamlit `1.66` · Plotly · Folium / `streamlit-folium` · Matplotlib\n"
        "- **Phases completed:** 1 (Literature) → 2 (Boundary & S2) → 3 (Cloud/Indices) → "
        "4 (RF 10 m) → 5 (Uncertainty) → 6 (2019–2026\\* Maps) → 7 (Filtering & Expressway) → "
        "8 (Hindcast & 2027–2030) → 9 (Impact Synthesis) → 10 (Dashboard)"
    )

st.divider()
st.subheader("Mandatory scientific disclosures & limitations")
for item in SCIENTIFIC_DISCLOSURES:
    st.markdown(f"- {item}")

st.caption("© 2026 Azamgarh Geointelligence Platform · Data licenses: Copernicus Sentinel-2 (free/open), ESA WorldCover (CC BY 4.0), OpenStreetMap (ODbL 1.0).")
