"""Page 5 — Current LULC 2026*: Actual partial-year map, cutoff disclosure, confidence."""
from __future__ import annotations

import folium
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from utils.charts import apply_light_layout
from utils.config import CLASS_IDS, CUTOFF_2026_UTC, LULC_CLASSES, THEME_AMBER
from utils.data_loader import load_continuous_overlay_png, load_csv, load_lulc_overlay_png
from utils.maps import add_boundary_and_expressways, add_raster_overlay, create_base_map, render_lulc_legend

st.warning(
    f"**PARTIAL-YEAR OBSERVATION PRODUCT** — Genuine Sentinel-2 observations strictly through **`{CUTOFF_2026_UTC}`** (525 unique tile-date scenes). Do **not** describe 2026* as a full-year product.",
    title="Partial-year coverage disclosure",
)

filt_df = load_csv("data/phase7/filtered_area_comparison_km2_10m.csv")
conf_df = load_csv("data/outputs/tables/lulc_confidence_summary_2019_2026_10m.csv")

k1, k2, k3, k4 = st.columns(4)
c26 = conf_df[conf_df["year"] == 2026].iloc[0] if not conf_df.empty and (conf_df["year"] == 2026).any() else None
with k1:
    with st.container(border=True):
        st.metric("Observation cutoff", "2026-12-23", delta="Partial-year (UTC)", delta_color="off")
with k2:
    with st.container(border=True):
        st.metric("2026* classified area", "4,216.04 km²", delta="0.017 km² NoData", delta_color="off")
with k3:
    with st.container(border=True):
        val = f"{float(c26['mean_max_prob_pct']):.1f}%" if c26 is not None else "N/A"
        st.metric("Mean RF confidence", val, delta="Low KS drift = 0.082", delta_color="normal")
with k4:
    with st.container(border=True):
        lc = f"{float(c26['low_conf_lt_70_pct']):.1f}%" if c26 is not None else "N/A"
        st.metric("Pixels <70% conf.", lc, delta="Mostly mixed edges", delta_color="off")

view_mode = st.segmented_control(
    "Map layer",
    options=["Filtered LULC 2026*", "Raw LULC 2026*", "RF Confidence 2026* (%)"],
    default="Filtered LULC 2026*",
    key="c26_mode",
)

col_m, col_s = st.columns([1.75, 1.0], gap="medium")
with col_m:
    m = create_base_map(zoom=10)
    if view_mode == "Filtered LULC 2026*":
        u, b = load_lulc_overlay_png("data/outputs/lulc_filtered_maps/azamgarh_lulc_filt_2026_50m_aligned.tif", tuple(CLASS_IDS), max_dim=700)
        add_raster_overlay(m, u, b, "Filtered LULC 2026*", opacity=0.88)
    elif view_mode == "Raw LULC 2026*":
        u, b = load_lulc_overlay_png("data/outputs/lulc_maps/azamgarh_lulc_2026_50m_aligned.tif", tuple(CLASS_IDS), max_dim=700)
        add_raster_overlay(m, u, b, "Raw LULC 2026*", opacity=0.88)
    else:
        u, b = load_continuous_overlay_png("data/outputs/confidence_maps/azamgarh_conf_2026_50m_aligned.tif", palette="viridis", vmin=35.0, vmax=100.0, max_dim=700)
        add_raster_overlay(m, u, b, "RF Confidence 2026* (%)", opacity=0.88)
    add_boundary_and_expressways(m, show_boundary=True, show_expressways=True)
    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, height=490, width="stretch", returned_objects=[], key="c26_map")
    if view_mode != "RF Confidence 2026* (%)":
        render_lulc_legend()
    else:
        st.caption("Viridis color scale: dark purple = `35%` low confidence → bright yellow = `100%` high confidence.")

with col_s:
    st.subheader("2026* class distribution (10 m)")
    if not filt_df.empty:
        r26 = filt_df[filt_df["year"] == 2026].iloc[0]
        names = [str(LULC_CLASSES[c]["short"]) for c in CLASS_IDS]
        vals = [float(r26[str(LULC_CLASSES[c]["name"])]) for c in CLASS_IDS]
        cols = [str(LULC_CLASSES[c]["color"]) for c in CLASS_IDS]
        fig = go.Figure(go.Bar(x=names, y=vals, marker_color=cols, text=[f"{v:.1f}" for v in vals], textposition="outside", textfont=dict(color="#0F172A", size=11)))
        apply_light_layout(fig, height=280, yaxis_title="Area (km²)")
        fig.update_yaxes(range=[0, max(vals) * 1.18])
        st.plotly_chart(fig, width="stretch")

    if c26 is not None:
        st.subheader("Per-class RF confidence (%)")
        ckeys = [("conf_agri_pct", "Agriculture"), ("conf_veg_pct", "Vegetation"), ("conf_water_pct", "Water"), ("conf_built_pct", "Built-up"), ("conf_barren_pct", "Barren")]
        for k, lbl in ckeys:
            if k in c26:
                st.progress(min(1.0, float(c26[k]) / 100.0), text=f"{lbl}: **{float(c26[k]):.1f}%**")
