"""Page 7 — Change Detection: Raw vs filtered, transition matrix, gain/loss/swap, change map."""
from __future__ import annotations

import folium
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from utils.charts import apply_light_layout
from utils.config import LULC_CLASSES, THEME_EMERALD, THEME_ROSE, THEME_SKY
from utils.data_loader import load_csv, load_lulc_overlay_png
from utils.maps import add_boundary_and_expressways, add_raster_overlay, create_base_map, render_lulc_legend

st.caption("Phase 7 temporal consistency filtering, swap decomposition, and verified multi-year transition analysis (native 10 m)")

rvf = load_csv("data/phase7/raw_vs_filtered_comparison.csv")
gls = load_csv("data/phase7/gain_loss_swap_2020_2025.csv")
tm = load_csv("data/phase7/transition_matrix_filt_2020_2025_km2.csv")
flips = load_csv("data/phase7/filtered_flip_qc.csv")

k1, k2, k3, k4 = st.columns(4)
with k1:
    with st.container(border=True):
        st.metric("2019→2020 turnover cut", "−83%", delta="14.67% → 2.46%", delta_color="normal")
with k2:
    with st.container(border=True):
        st.metric("2025→2026* turnover cut", "−85%", delta="10.45% → 1.61%", delta_color="normal")
with k3:
    with st.container(border=True):
        st.metric("NoData preserved", "8 / 8 yrs", delta="Raw assets untouched", delta_color="normal")
with k4:
    with st.container(border=True):
        st.metric("Swap dominance", "81–99.9%", delta="Agri/Veg/Built/Barren", delta_color="off")

st.divider()

# Side-by-side raw vs filtered interactive visual compare
st.subheader("Raw vs temporally filtered map comparison")
yr_cmp = st.select_slider("Comparison year", options=[2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026], value=2019, key="chg_yr")
left_m, right_m = st.columns(2, gap="medium")
with left_m:
    st.markdown(f"**Raw Phase 6 ({yr_cmp})**")
    u1, b1 = load_lulc_overlay_png(f"data/outputs/lulc_maps/azamgarh_lulc_{yr_cmp}_50m_aligned.tif", (1, 2, 3, 4, 5), max_dim=560)
    m1 = create_base_map(zoom=10)
    add_raster_overlay(m1, u1, b1, f"Raw {yr_cmp}", opacity=0.88)
    add_boundary_and_expressways(m1, show_boundary=True, show_expressways=True)
    st_folium(m1, height=400, width="stretch", returned_objects=[], key="chg_raw_map")
with right_m:
    st.markdown(f"**Filtered Phase 7 ({yr_cmp})**")
    u2, b2 = load_lulc_overlay_png(f"data/outputs/lulc_filtered_maps/azamgarh_lulc_filt_{yr_cmp}_50m_aligned.tif", (1, 2, 3, 4, 5), max_dim=560)
    m2 = create_base_map(zoom=10)
    add_raster_overlay(m2, u2, b2, f"Filtered {yr_cmp}", opacity=0.88)
    add_boundary_and_expressways(m2, show_boundary=True, show_expressways=True)
    st_folium(m2, height=400, width="stretch", returned_objects=[], key="chg_filt_map")
render_lulc_legend()

st.divider()

c1, c2 = st.columns([1.15, 1.0], gap="medium")
with c1:
    st.subheader("2020 → 2025 gain, loss & swap (native 10 m, km²)")
    if not gls.empty:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=gls["class_name"], y=gls["gain_km2"], name="Gross Gain", marker_color=THEME_EMERALD))
        fig.add_trace(go.Bar(x=gls["class_name"], y=-gls["loss_km2"], name="Gross Loss", marker_color=THEME_ROSE))
        fig.add_trace(go.Scatter(x=gls["class_name"], y=gls["net_change_km2"], name="Net Δ", mode="markers+lines", marker=dict(size=9, color=THEME_SKY)))
        apply_light_layout(fig, barmode="relative", height=360, yaxis_title="Area (km²)")
        st.plotly_chart(fig, width="stretch")

with c2:
    st.subheader("2020 → 2025 transition matrix (km²)")
    if not tm.empty:
        tm_idx = tm.set_index(tm.columns[0])
        fig_hm = px.imshow(tm_idx, text_auto=".1f", color_continuous_scale="YlGnBu", aspect="auto")
        apply_light_layout(fig_hm, height=360)
        st.plotly_chart(fig_hm, width="stretch")

st.info(
    "Apparent district-wide Built-up net loss (`−51.24 km²`, 2020→2025) occurs inside the `>5 km` rural-fringe control due to spectral confusion — "
    "**NOT** building demolition. Inside the `0–500 m` Purvanchal Expressway ring, Built-up grew **`+7.92 pp`** (**`+9.49 pp` DiD**).",
    title="Critical interpretation caveat",
)

t1, t2 = st.tabs(["Raw vs filtered QC", "Annual flip QC"])
with t1:
    if not rvf.empty:
        st.dataframe(rvf, width="stretch", hide_index=True, alt="Raw vs filtered comparison")
with t2:
    if not flips.empty:
        st.dataframe(flips, width="stretch", hide_index=True, alt="Filtered year-to-year flip QC")
