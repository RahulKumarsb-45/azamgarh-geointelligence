"""Page 1 — Overview: KPIs, interactive map, 5-class summary, historical & 2030 status."""
from __future__ import annotations

import folium
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from utils.charts import apply_light_layout
from utils.config import (
    CLASS_IDS,
    CUTOFF_2026_UTC,
    LULC_CLASSES,
    THEME_AMBER,
    THEME_EMERALD,
    THEME_SKY,
)
from utils.data_loader import load_csv, load_lulc_overlay_png
from utils.maps import add_boundary_and_expressways, add_raster_overlay, create_base_map, render_lulc_legend

st.caption("Azamgarh District, Uttar Pradesh, India · Sentinel-2 (`COPERNICUS/S2_SR_HARMONIZED`) + Cloud Score+ · Verified Phase 1–9 outputs")

# Load core verified tables
filt_area = load_csv("data/phase7/filtered_area_comparison_km2_10m.csv")
p8_area = load_csv("data/phase8/predicted_area_stats_2027_2030.csv")
conf_df = load_csv("data/outputs/tables/lulc_confidence_summary_2019_2026_10m.csv")
inv_df = load_csv("data/inventory/yearly_scene_summary.csv")

# Top status pills row
with st.container(horizontal=True):
    st.badge("Past: 2019–2025 actual", color="green", icon=":material/check_circle:")
    st.badge(f"Present: 2026* partial thru {CUTOFF_2026_UTC}", color="orange", icon=":material/schedule:")
    st.badge("Future: 2027–2030 exploratory", color="blue", icon=":material/science:")
    st.badge("HRI audit: 0/100 pending", color="red", icon=":material/pending:")

# Top KPI cards (consistent border=True height)
k1, k2, k3, k4 = st.columns(4)
total_2026 = float(filt_area.loc[filt_area["year"] == 2026, "Total_km2"].iloc[0]) if not filt_area.empty else 0.0
scenes_tot = int(inv_df["unique_tile_date_scenes"].sum()) if not inv_df.empty else 0
conf_2025 = float(conf_df.loc[conf_df["year"] == 2025, "mean_max_prob_pct"].iloc[0]) if not conf_df.empty else 0.0
with k1:
    with st.container(border=True):
        st.metric("Study area (10 m)", f"{total_2026:,.1f} km²", delta="vs ~4,054 km² Census ref", delta_color="off")
with k2:
    with st.container(border=True):
        st.metric("Sentinel-2 scenes", f"{scenes_tot:,}", delta="GEE 3,702 · 100% CS+", delta_color="normal")
with k3:
    with st.container(border=True):
        st.metric("2021 Val OA (consensus)", "94.24%", delta="κ = 0.9280 · 0/100 HRI", delta_color="off")
with k4:
    with st.container(border=True):
        st.metric("2025 RF confidence", f"{conf_2025:.1f}%", delta="Cleanest drift year", delta_color="normal")

st.divider()

# Main Interactive Map + Right Control & Class Cards
map_col, side_col = st.columns([1.85, 1.0], gap="medium")

with side_col:
    st.subheader("Map explorer controls")
    sel_layer = st.segmented_control(
        "Product type",
        options=["Filtered", "Raw"],
        default="Filtered",
        key="ov_layer_type",
    )
    sel_year = st.selectbox(
        "Observed year",
        options=[2026, 2025, 2024, 2023, 2022, 2021, 2020, 2019],
        index=0,
        key="ov_year",
    )
    opacity = st.slider("Raster opacity", 0.2, 1.0, 0.85, 0.05, key="ov_opacity")
    show_exp = st.toggle("Show expressways (OSM)", value=True, key="ov_show_exp")
    if sel_year == 2026:
        st.warning(f"Partial-year observations strictly through **{CUTOFF_2026_UTC}**.", title="2026* coverage notice")
    elif sel_year in (2019, 2022):
        st.warning("Higher spectral drift detected vs 2021 baseline. Interpret carefully.", title=f"{sel_year} temporal drift")

    # 5 class cards for selected year
    if not filt_area.empty:
        row_df = filt_area[filt_area["year"] == sel_year]
        if not row_df.empty:
            r = row_df.iloc[0]
            tot = float(r["Total_km2"])
            st.markdown(f"**Filtered 10 m area summary ({sel_year})**")
            for cid in CLASS_IDS:
                info = LULC_CLASSES[cid]
                val = float(r[str(info["name"])])
                pct = val / tot * 100.0 if tot > 0 else 0.0
                with st.container(border=True):
                    c_a, c_b = st.columns([1.6, 1.0])
                    c_a.markdown(
                        f"<span style='display:inline-block;width:10px;height:10px;border-radius:3px;"
                        f"background:{info['color']};border:1px solid rgba(15,23,42,0.18);margin-right:6px;'></span>**{info['short']}**",
                        unsafe_allow_html=True,
                    )
                    c_b.markdown(f"**{val:,.1f} km²** (`{pct:.1f}%`)")

with map_col:
    sub_dir = "data/outputs/lulc_filtered_maps" if sel_layer == "Filtered" else "data/outputs/lulc_maps"
    prefix = "azamgarh_lulc_filt_" if sel_layer == "Filtered" else "azamgarh_lulc_"
    tif_rel = f"{sub_dir}/{prefix}{sel_year}_50m_aligned.tif"
    uri, bounds = load_lulc_overlay_png(tif_rel, tuple(CLASS_IDS), max_dim=700)
    m = create_base_map(zoom=10)
    if not add_raster_overlay(m, uri, bounds, f"{sel_layer} LULC {sel_year}", opacity=opacity):
        st.error(f"Raster export not found: `{tif_rel}`", title="Missing raster")
    add_boundary_and_expressways(m, show_boundary=True, show_expressways=show_exp)
    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, height=540, width="stretch", returned_objects=[], key="ov_map")
    render_lulc_legend()

st.divider()

# Bottom highlights: Historical trend + 2030 Exploratory Snapshot
c1, c2 = st.columns([1.4, 1.0], gap="medium")
with c1:
    st.subheader("Actual 2019–2026* class trajectories (native 10 m filtered)")
    if not filt_area.empty:
        fig = go.Figure()
        for cid in CLASS_IDS:
            info = LULC_CLASSES[cid]
            col_name = str(info["name"])
            fig.add_trace(
                go.Scatter(
                    x=filt_area["year"],
                    y=filt_area[col_name],
                    mode="lines+markers",
                    name=str(info["short"]),
                    line=dict(color=str(info["color"]), width=2.4),
                    marker=dict(size=6),
                )
            )
        fig.add_vline(x=2026, line_dash="dot", line_color=THEME_AMBER)
        apply_light_layout(fig, height=340, yaxis_title="Area (km²)", xaxis_title="Year (2026* = partial)")
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("Filtered area summary table not available.", title="No data")

with c2:
    st.subheader("Exploratory 2030 scenario range (100 m domain)")
    if not p8_area.empty:
        s30 = p8_area[(p8_area["year"] == 2030) & (p8_area["class_id"] == 4)]
        fig2 = go.Figure()
        colors = {"BAU": THEME_EMERALD, "Development": "#E11D48", "Conservation": THEME_SKY}
        for _, r in s30.iterrows():
            sc = str(r["scenario"])
            fig2.add_trace(
                go.Bar(
                    x=[sc],
                    y=[float(r["delta_vs_2026_km2"])],
                    name=sc,
                    marker_color=colors.get(sc, THEME_EMERALD),
                    text=[f"{float(r['delta_vs_2026_km2']):+.1f} km²"],
                    textposition="outside",
                    textfont=dict(color="#0F172A", size=11),
                )
            )
        apply_light_layout(fig2, height=340, title="Built-up Δ vs 2026* (km², exploratory)", yaxis_title="Δ km²", showlegend=False)
        fig2.update_yaxes(range=[0, 44])
        st.plotly_chart(fig2, width="stretch")
        st.caption("Exploratory scenarios only (Phase 8 `FoM = 2.04%–3.49%`; `Persistence` led OA/F1/κ).")
    else:
        st.info("Phase 8 scenario statistics not available.", title="No data")
