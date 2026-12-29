"""Page 1 — Main Overview: Map-first, visual, simple English GIS showcase (Timeline strictly LAST)."""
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
from utils.visual_diagrams import (
    render_benefit_icons_strip,
    render_five_classes_cards,
    render_hero_banner,
    render_lulc_illustration,
    render_timeline_diagram,
    render_workflow_diagram,
)

# 1. Clean Hero Introduction
render_hero_banner(
    "Azamgarh GeoIntelligence: Understanding How Land Changes Over Time",
    "This project uses satellite images, Geographic Information Systems (GIS) and Artificial Intelligence (AI) "
    "to map five land-cover types across Azamgarh District — studying actual changes (2019–2026*) and exploring "
    "possible scenarios for 2027–2030.",
)

# Load verified tables
filt_area = load_csv("data/phase7/filtered_area_comparison_km2_10m.csv")
p8_area = load_csv("data/phase8/predicted_area_stats_2027_2030.csv")
conf_df = load_csv("data/outputs/tables/lulc_confidence_summary_2019_2026_10m.csv")
inv_df = load_csv("data/inventory/yearly_scene_summary.csv")

# Verified key metrics strip
k1, k2, k3, k4 = st.columns(4)
total_2026 = float(filt_area.loc[filt_area["year"] == 2026, "Total_km2"].iloc[0]) if not filt_area.empty else 0.0
scenes_tot = int(inv_df["unique_tile_date_scenes"].sum()) if not inv_df.empty else 0
conf_2025 = float(conf_df.loc[conf_df["year"] == 2025, "mean_max_prob_pct"].iloc[0]) if not conf_df.empty else 0.0
with k1:
    with st.container(border=True):
        st.metric("Study area (10 m)", f"{total_2026:,.1f} km²", delta="Whole Azamgarh District")
with k2:
    with st.container(border=True):
        st.metric("Satellite images", f"{scenes_tot:,}", delta="Sentinel-2 · 2019–2026*")
with k3:
    with st.container(border=True):
        st.metric("2021 accuracy (consensus)", "94.24%", delta="Ensemble CV: 95.52%")
with k4:
    with st.container(border=True):
        st.metric("2025 model confidence", f"{conf_2025:.1f}%", delta="Cleanest year")

# 2. Map-First Interactive Hero (Actual Satellite Map + Live Composition Donut)
map_col, side_col = st.columns([1.65, 1.0], gap="medium")
with side_col:
    st.subheader("Explore real maps")
    sel_year = st.selectbox(
        "Observed year",
        options=[2026, 2025, 2024, 2023, 2022, 2021, 2020, 2019],
        index=0,
        key="ov_year",
    )
    c_l, c_e = st.columns([1.2, 1.0], vertical_alignment="bottom")
    with c_l:
        sel_layer = st.segmented_control("Version", options=["Filtered", "Raw"], default="Filtered", key="ov_layer_type")
    with c_e:
        show_exp = st.toggle("Expressways", value=True, key="ov_show_exp")
    opacity = st.slider("Map opacity", 0.25, 1.0, 0.88, 0.05, key="ov_opacity")

    if sel_year == 2026:
        st.warning(f"Partial-year observations through **{CUTOFF_2026_UTC}**.", title="2026* coverage")
    elif sel_year in (2019, 2022):
        st.info("Higher seasonal cloud/haze detected in this year vs 2021.", title=f"{sel_year} quality note")

    if not filt_area.empty:
        row_df = filt_area[filt_area["year"] == sel_year]
        if not row_df.empty:
            r = row_df.iloc[0]
            vals = [float(r[str(LULC_CLASSES[c]["name"])]) for c in CLASS_IDS]
            fig_d = go.Figure(
                go.Pie(
                    labels=[str(LULC_CLASSES[c]["short"]) for c in CLASS_IDS],
                    values=vals,
                    hole=0.58,
                    marker=dict(colors=[str(LULC_CLASSES[c]["color"]) for c in CLASS_IDS], line=dict(color="#FFFFFF", width=1.5)),
                    textinfo="percent",
                    textfont=dict(size=11, color="#0F172A"),
                    hovertemplate="<b>%{label}</b><br>%{value:,.1f} km² (%{percent})<extra></extra>",
                )
            )
            apply_light_layout(fig_d, title=f"Land share ({sel_year})", height=280, margin=dict(l=10, r=10, t=38, b=10))
            fig_d.update_layout(showlegend=False)
            st.plotly_chart(fig_d, width="stretch")

with map_col:
    sub_dir = "data/outputs/lulc_filtered_maps" if sel_layer == "Filtered" else "data/outputs/lulc_maps"
    prefix = "azamgarh_lulc_filt_" if sel_layer == "Filtered" else "azamgarh_lulc_"
    tif_rel = f"{sub_dir}/{prefix}{sel_year}_50m_aligned.tif"
    uri, bounds = load_lulc_overlay_png(tif_rel, tuple(CLASS_IDS), max_dim=700)
    m = create_base_map(zoom=10)
    add_raster_overlay(m, uri, bounds, f"{sel_layer} LULC {sel_year}", opacity=opacity)
    add_boundary_and_expressways(m, show_boundary=True, show_expressways=show_exp)
    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, height=470, width="stretch", returned_objects=[], key="ov_map")
    render_lulc_legend()
    st.caption("Source: Actual Sentinel-2 (`COPERNICUS/S2_SR_HARMONIZED`) + Cloud Score+ · `EPSG:32644` · Boundary: OpenStreetMap (ODbL).")

# 3. Five Land-Cover Classes (Visual Swatch Strip)
st.divider()
st.subheader("Five land-cover types we map")
render_five_classes_cards()

# 4. What is LULC? (Simple Visual Illustration)
st.subheader("What is Land Use and Land Cover (LULC)?")
render_lulc_illustration()

# 5. Why Azamgarh? + Real Historical Area Trend Chart
st.divider()
w_col, tr_col = st.columns([1.0, 1.55], gap="medium")
with w_col:
    st.subheader("Why Azamgarh District?")
    st.markdown(
        "- **Important farming district** in eastern Uttar Pradesh with fertile plains and dense villages.\n"
        "- **Changing landscape:** villages, towns, orchards, rivers and roads meet side by side.\n"
        "- **Purvanchal Expressway** gives a clear corridor context for studying nearby land-use changes.\n"
        "- **Whole-district view:** maps the entire `~4,215 km²` district rather than only a small urban area."
    )
    if not p8_area.empty:
        s30 = p8_area[(p8_area["year"] == 2030) & (p8_area["class_id"] == 4)]
        fig2 = go.Figure()
        sc_cols = {"BAU": THEME_EMERALD, "Development": "#E11D48", "Conservation": THEME_SKY}
        for _, row in s30.iterrows():
            sc = str(row["scenario"])
            fig2.add_trace(
                go.Bar(
                    x=[sc],
                    y=[float(row["delta_vs_2026_km2"])],
                    marker_color=sc_cols.get(sc, THEME_EMERALD),
                    text=[f"{float(row['delta_vs_2026_km2']):+.1f}"],
                    textposition="outside",
                    textfont=dict(color="#0F172A", size=11),
                    showlegend=False,
                )
            )
        apply_light_layout(fig2, title="Possible 2030 built-up Δ (km², exploratory)", height=215, yaxis_title="Δ km²", margin=dict(l=44, r=14, t=34, b=30))
        fig2.update_yaxes(range=[0, 44])
        st.plotly_chart(fig2, width="stretch")

with tr_col:
    st.subheader("Actual land-cover trends (2019–2026*)")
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
                    line=dict(color=str(info["color"]), width=2.6),
                    marker=dict(size=7, line=dict(color="#FFFFFF", width=1)),
                )
            )
        fig.add_vline(x=2026, line_dash="dot", line_color=THEME_AMBER, annotation_text="2026* partial", annotation_font_color="#B45309")
        apply_light_layout(fig, height=365, yaxis_title="Area (km²)", xaxis_title="Observed year (2026* = partial)")
        fig.update_xaxes(dtick=1)
        st.plotly_chart(fig, width="stretch")
        st.caption("Source: Verified native 10 m filtered annual summary (`data/phase7/filtered_area_comparison_km2_10m.csv`).")

# 6. What does this project do? (5 visual steps)
st.divider()
st.subheader("What does this project do?")
render_workflow_diagram()

# 7. Who can benefit? (Clean visual strip)
st.subheader("Who can benefit?")
render_benefit_icons_strip()

# Technical Details (tucked cleanly inside optional expander!)
with st.expander("Technical Details", on_change="rerun"):
    st.markdown(
        f"- **Satellite source:** `COPERNICUS/S2_SR_HARMONIZED` + `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` (`cs_cdf ≥ 0.60`, `×0.0001` scaling).\n"
        f"- **CRS & boundary:** `EPSG:32644` (UTM Zone 44N) · `OSM ODbL` (`4,214.8 km²` geodesic; `GAUL 2025 IoU = 0.9920`).\n"
        f"- **Classification & validation:** 35 seasonal Sentinel-2 features, `5×5 km` spatial-block split (`148 TRAIN / 64 VAL`), consensus labels (`ESA WorldCover v200 ∩ Dynamic World V1`).\n"
        f"- **Manual HRI audit:** `0 / 100 PENDING_HUMAN_AUDIT` (consensus accuracy is not field-GPS accuracy).\n"
        f"- **2027–2030 forecasting:** `RF_CA_NetSwap` exploratory scenarios (`FoM = 2.04%–3.49%`; `Persistence_Null` led OA/F1/κ)."
    )

# 8. PROJECT TIMELINE — STRICTLY THE LAST SECTION AT THE BOTTOM OF MAIN OVERVIEW
st.divider()
st.subheader("Project timeline")
render_timeline_diagram()
