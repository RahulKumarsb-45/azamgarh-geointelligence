"""Project Impact & Benefits — Farmer Benefits."""
from __future__ import annotations

import folium
import streamlit as st
from streamlit_folium import st_folium

from utils.data_loader import load_continuous_overlay_png, load_csv
from utils.maps import add_boundary_and_expressways, add_raster_overlay, create_base_map

st.caption("How Azamgarh Geointelligence's satellite-observed LULC data supports agricultural awareness and spatial planning")

st.error(
    "**Important scientific boundary:** LULC classification does **NOT** directly predict crop yield, soil fertility, "
    "irrigation water demand, rainfall, farmer income, market prices, or crop disease. It maps **land-cover type and extent** only.",
    title="What this project does NOT claim",
)

filt_df = load_csv("data/phase7/filtered_area_comparison_km2_10m.csv")
vuln_df = load_csv("data/phase9/cropland_vulnerability_tiers_2026.csv")

agri_20 = float(filt_df.loc[filt_df["year"] == 2020, "Agriculture / Cropland"].iloc[0]) if not filt_df.empty else 0.0
agri_25 = float(filt_df.loc[filt_df["year"] == 2025, "Agriculture / Cropland"].iloc[0]) if not filt_df.empty else 0.0
vhigh_km2 = float(vuln_df.loc[vuln_df["vulnerability_tier"].str.contains("Very High"), "cropland_2026_km2"].iloc[0]) if not vuln_df.empty else 0.0
high_km2 = float(vuln_df.loc[vuln_df["vulnerability_tier"].str.contains("^High", regex=True), "cropland_2026_km2"].iloc[0]) if not vuln_df.empty else 0.0

k1, k2, k3, k4 = st.columns(4)
with k1:
    with st.container(border=True):
        st.metric("Cropland (2025, 10 m)", f"{agri_25:,.1f} km²", delta=f"{agri_25 - agri_20:+.1f} vs 2020")
with k2:
    with st.container(border=True):
        st.metric("Cropland persistence", "94.0%", delta="2020 → 2025 stable")
with k3:
    with st.container(border=True):
        st.metric("High exposure proxy", f"{high_km2:,.1f} km²", delta="Near Built-up/Expwy")
with k4:
    with st.container(border=True):
        st.metric("Very High exposure", f"{vhigh_km2:,.1f} km²", delta="Priority monitoring")

st.divider()

BENEFITS = [
    (
        "1. Agricultural land monitoring",
        "Annual 10 m mapped extent of Agriculture / Cropland across the entire `4,214.8 km²` district (`2019–2026*`).",
        "Farmer cooperatives, Krishi Vigyan Kendras (KVKs), and panchayats can track overall cultivated area footprint in their area over time without waiting years for manual census updates.",
        "District-wide, repeatable, open Sentinel-2 monitoring with transparent quality flags (`2019/2022` drift disclosed).",
        "Cannot identify individual crop species (paddy vs wheat vs sugarcane), field boundaries (<10 m), or crop health/yield.",
        f"Between `2020` and `2025`, filtered native `10 m` cropland shifted from **`{agri_20:,.1f} km²`** to **`{agri_25:,.1f} km²`** (`94.0%` persistence).",
    ),
    (
        "2. Changes in agricultural land extent",
        "Year-wise net area changes (`km²`, `ha`, `% pts`) and side-by-side comparison maps for any two actual years (`2019–2026*`).",
        "Helps local bodies see whether total farmland is staying stable, shifting into agroforestry orchards, or facing local construction pressure.",
        "Separates real multi-year trends from single-year weather fluctuations using Phase 7 temporal filtering.",
        "Observed net shifts include small residual spectral confusion with dry fallow or agroforestry canopy.",
        "In `2020→2025` (`50 m` aligned), **`102.70 km²`** (`10,270 ha`) transitioned **Agriculture → Vegetation** (grove/agroforestry growth, consistent with `REF-06`).",
    ),
    (
        "3. Agricultural land conversion awareness",
        "Pixel-level tracking of `Agriculture → Built-up` transitions and a `0–1` spatial exposure proxy map near roads and settlements.",
        "Raises early awareness for farmers near expanding highways and town fringes before unplanned encroachment fragments farmland access or drainage.",
        "Objective spatial evidence highlighting edge zones rather than relying on hearsay.",
        "Shows **spatial association**, not land ownership, acquisition compensation, or household livelihood impact (for livelihood surveys see `REF-05`, Yadav et al. 2025, `n=330`).",
        f"The `2026*` exposure proxy flags **`{vhigh_km2:,.2f} km²` (Very High)** and **`{high_km2:,.2f} km²` (High)** cropland near Built-up/expressway edges. Inside the `0–500 m` Purvanchal Expressway ring (`2020→2025`), Built-up grew **`+7.92 pp`**.",
    ),
    (
        "4. Vegetation distribution monitoring",
        "Mapped distribution of perennial orchards, village groves, farm-boundary trees, and riparian vegetation.",
        "Supports awareness of shelterbelts, orchard expansion (mango/guava agroforestry), and shade/green cover around villages.",
        "Highlights inland agroforestry (`~90%`) separately from riparian floodplain vegetation (`~10%`).",
        "At `10 m` resolution, sparse young saplings blend spectrally with underlying cropland.",
        "Filtered `10 m` Vegetation increased **`+12.44%`** net (`2020→2025`), aligning with `REF-06` survey blocks (*Palhani, Bilariyaganj, Mehnagar, Jahanaganj*).",
    ),
    (
        "5. Water-body extent monitoring",
        "Mapped seasonal and perennial surface water (`Ghaghara`, `Tamsa`, taals, and ponds) cross-verified with `Dynamic World` and `MNDWI`.",
        "Helps village communities monitor visible surface storage in local ponds/taals across dry vs post-monsoon seasons for maintenance planning (desilting/bunding).",
        "Independent 3-source verification prevents false alarm from single-model artifacts.",
        "**Does NOT measure groundwater table depth, borewell yield, or aquifer recharge directly.** Ponds smaller than `10–30 m` may be under-detected.",
        "Observed `2020→2025` surface-water drop (`RF −45.1%`, `DW −45.6%`, `MNDWI −49.0%`) reflects a **return from the `2019–2021` wet peak to JRC's seasonal baseline (`42.17 km²`)**, not permanent drying.",
    ),
    (
        "6. Spatial information for agricultural planning",
        "Downloadable GeoTIFF rasters, CSV area tables, and buffer-zone statistics in `EPSG:32644` (UTM Zone 44N).",
        "Enables FPOs, extension officers, and agricultural planners to combine our maps with their own field soil tests, weather advisories, and local land records.",
        "Open, reproducible, GIS-ready outputs directly usable in QGIS or ArcGIS.",
        "Must be paired with local field surveys, soil chemistry (e.g., `REF-08` salinity data), and weather services before making farm-level input decisions.",
        "`88.98%` of Azamgarh's cropland lies within `500 m` of one of `9,855` dispersed Built-up patches (`mean 3.78 ha`), highlighting why rural road-access & boundary planning matters.",
    ),
]

for title, what, how, adv, lim, ex in BENEFITS:
    with st.container(border=True):
        st.markdown(f"#### {title}")
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            st.markdown(f"**1. What the project provides:** {what}")
            st.markdown(f"**2. How a farmer/planner could use it:** {how}")
            st.markdown(f"**3. Advantages:** {adv}")
        with c2:
            st.markdown(f"**4. Limitations:** {lim}")
            st.markdown(f"**5. Real Azamgarh project example:** {ex}")

st.divider()
st.subheader("Real project map: 2026* cropland spatial exposure proxy")
m = create_base_map(zoom=10)
u, b = load_continuous_overlay_png("data/phase9/cropland_vulnerability_proxy_2026_100m.tif", palette="YlOrRd", vmin=0.0, vmax=0.90, max_dim=680)
add_raster_overlay(m, u, b, "2026* Cropland Exposure Proxy", opacity=0.88)
add_boundary_and_expressways(m, show_boundary=True, show_expressways=True)
folium.LayerControl(collapsed=True).add_to(m)
st_folium(m, height=430, width="stretch", returned_objects=[], key="bf_vuln_map")
st.caption("Proxy score `0–1` derived from expressway proximity, Built-up edge distance, and local density. **Does NOT measure crop yield, soil fertility, or income.**")
