"""Project Impact & Benefits — Environment & Water Resource Benefits."""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from utils.charts import apply_light_layout
from utils.config import THEME_AMBER, THEME_SKY, THEME_TEAL
from utils.data_loader import load_csv

st.caption("Environmental monitoring applications using multi-temporal vegetation, surface-water, barren-land, and transition records")

st.warning(
    "**Hydrological integrity rule:** Do **NOT** infer groundwater depletion, water-table decline, or permanent lake drying "
    "solely from mapped Sentinel-2 surface-water area changes. Subsurface aquifer analysis requires CGWB piezometer data (`REF-12`).",
    title="No groundwater-depletion inference",
)

water_df = load_csv("data/phase7/water_body_verification_2019_2026.csv")
veg_df = load_csv("data/phase9/vegetation_riparian_vs_inland_2019_2026.csv")

c1, c2 = st.columns(2, gap="medium")
with c1:
    with st.container(border=True):
        st.markdown("#### :material/park: Vegetation change monitoring")
        st.markdown("Separates inland agroforestry/groves (`~90%`) from riparian/floodplain margins (`~10%`). Filtered `10 m` vegetation rose **`+12.44%`** (`2020→2025`), supporting green-cover tracking.")
    with st.container(border=True):
        st.markdown("#### :material/water_drop: Water-body extent changes")
        st.markdown("Independent 3-product verification (`RF`, `Dynamic World`, `MNDWI`) separates genuine wet-peak variability (`2019–2021`) from seasonal baseline (`JRC 42.17 km²`).")
with c2:
    with st.container(border=True):
        st.markdown("#### :material/landscape: Barren land distribution")
        st.markdown("Tracks exposed riverine sandbars, alkaline/saline (*usar*) zones (`REF-08`: pH `7.6–10.1`, EC `0.76–48.3 dS/m`), and temporary construction clearings (`14.13% → 1.55%` in `0–500 m` expressway ring).")
    with st.container(border=True):
        st.markdown("#### :material/compare_arrows: Land-cover transition analysis")
        st.markdown("Quantifies class-to-class exchanges and swap noise, supporting ecological monitoring of wetland margins, village ponds (e.g., Narwa Taal, `REF-11`), and orchard belts.")

st.divider()
g1, g2 = st.columns(2, gap="medium")
with g1:
    if not water_df.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=water_df["year"], y=water_df["rf_filt_water_km2"], mode="lines+markers", name="RF Filtered (10 m)", line=dict(color="#2585D8", width=2.5)))
        fig.add_trace(go.Scatter(x=water_df["year"], y=water_df["dw_annual_mode_water_km2"], mode="lines+markers", name="Dynamic World V1", line=dict(color=THEME_SKY, dash="dash")))
        fig.add_trace(go.Scatter(x=water_df["year"], y=water_df["mndwi_med_gt0_km2"], mode="lines+markers", name="S2 MNDWI > 0", line=dict(color=THEME_TEAL, dash="dot")))
        fig.add_hline(y=42.17, line_dash="dot", line_color=THEME_AMBER, annotation_text="JRC 42.2 km²", annotation_font_color="#B45309")
        apply_light_layout(fig, title="Independent surface-water verification (2019–2026*)", height=330, yaxis_title="km²")
        st.plotly_chart(fig, width="stretch")
with g2:
    if not veg_df.empty:
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(x=veg_df["year"], y=veg_df["veg_inland_agroforestry_km2"], name="Inland agroforestry", marker_color="#238B57"))
        fig2.add_trace(go.Bar(x=veg_df["year"], y=veg_df["veg_riparian_floodplain_km2"], name="Riparian/floodplain", marker_color=THEME_TEAL))
        apply_light_layout(fig2, title="Vegetation regime breakdown (100 m)", barmode="stack", height=330, yaxis_title="km²")
        st.plotly_chart(fig2, width="stretch")
