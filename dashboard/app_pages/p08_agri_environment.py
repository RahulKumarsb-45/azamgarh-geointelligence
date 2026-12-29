"""Page 8 — Agriculture & Environment: Fragmentation, vulnerability, water, veg, expressway."""
from __future__ import annotations

import folium
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from utils.charts import apply_light_layout
from utils.config import THEME_AMBER, THEME_EMERALD, THEME_ROSE, THEME_SKY, THEME_TEAL
from utils.data_loader import load_continuous_overlay_png, load_csv
from utils.maps import add_boundary_and_expressways, add_raster_overlay, create_base_map

st.caption("Phase 7 & 9 verified indicators: cropland vulnerability proxy, water verification, vegetation regimes, and expressway corridor evidence")

vuln_t = load_csv("data/phase9/cropland_vulnerability_tiers_2026.csv")
water_df = load_csv("data/phase7/water_body_verification_2019_2026.csv")
veg_df = load_csv("data/phase9/vegetation_riparian_vs_inland_2019_2026.csv")
spec_df = load_csv("data/phase9/expressway_spectral_profile_2020_2025.csv")
exp_df = load_csv("data/phase7/purvanchal_expressway_buffer_analysis_10m.csv")
frag_df = load_csv("data/phase9/landscape_fragmentation_2019_2026_100m.csv")

tab_a, tab_w, tab_e, tab_f = st.tabs([
    "Cropland exposure",
    "Water & vegetation",
    "Expressway corridor",
    "Fragmentation",
])

with tab_a:
    st.warning(
        "Spatial exposure proxy (`0–1`: expressway proximity + Built-up edge proximity + local density). "
        "**Does NOT measure crop yield, soil fertility, or farm income.**",
        title="Proxy disclaimer",
    )
    mc, sc = st.columns([1.45, 1.0], gap="medium")
    with mc:
        m = create_base_map(zoom=10)
        u, b = load_continuous_overlay_png("data/phase9/cropland_vulnerability_proxy_2026_100m.tif", palette="YlOrRd", vmin=0.0, vmax=0.90, max_dim=650)
        add_raster_overlay(m, u, b, "2026* Cropland Exposure Proxy", opacity=0.88)
        add_boundary_and_expressways(m, show_boundary=True, show_expressways=True)
        folium.LayerControl(collapsed=True).add_to(m)
        st_folium(m, height=450, width="stretch", returned_objects=[], key="ae_vuln_map")
        st.caption("Yellow = Low exposure (`<0.25`) → Deep red = Very High (`≥0.70`, expressway & peri-urban edges).")
    with sc:
        if not vuln_t.empty:
            fig = go.Figure(
                go.Bar(
                    x=vuln_t["vulnerability_tier"],
                    y=vuln_t["cropland_2026_km2"],
                    marker_color=["#238B57", "#E6C453", "#F59E0B", "#D95F59"],
                    text=[f"{v:.0f} km²" for v in vuln_t["cropland_2026_km2"]],
                    textposition="outside",
                    textfont=dict(color="#0F172A", size=11),
                )
            )
            apply_light_layout(fig, title="2026* cropland by exposure tier (100 m)", height=310, yaxis_title="Area (km²)")
            fig.update_yaxes(range=[0, 2650])
            st.plotly_chart(fig, width="stretch")
            st.dataframe(vuln_t, width="stretch", hide_index=True, alt="Cropland exposure tiers")

with tab_w:
    st.info(
        "Surface-water dynamics reflect hydro-climatic inundation **ONLY**. Do **not** infer groundwater availability or aquifer depletion from Sentinel-2 surface water.",
        title="Hydrological rule",
    )
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        if not water_df.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=water_df["year"], y=water_df["rf_filt_water_km2"], mode="lines+markers", name="RF Filtered (10 m)", line=dict(color="#2585D8", width=2.5)))
            fig.add_trace(go.Scatter(x=water_df["year"], y=water_df["dw_annual_mode_water_km2"], mode="lines+markers", name="Dynamic World V1", line=dict(color=THEME_SKY, dash="dash")))
            fig.add_trace(go.Scatter(x=water_df["year"], y=water_df["mndwi_med_gt0_km2"], mode="lines+markers", name="S2 MNDWI > 0", line=dict(color=THEME_TEAL, dash="dot")))
            fig.add_hline(y=42.17, line_dash="dot", line_color=THEME_AMBER, annotation_text="JRC Seasonal 42.2 km²", annotation_font_color="#B45309")
            apply_light_layout(fig, title="Independent water verification (2019–2026*)", height=360, yaxis_title="Area (km²)")
            st.plotly_chart(fig, width="stretch")
    with c2:
        if not veg_df.empty:
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(x=veg_df["year"], y=veg_df["veg_inland_agroforestry_km2"], name="Inland agroforestry (JRC=0%)", marker_color="#238B57"))
            fig2.add_trace(go.Bar(x=veg_df["year"], y=veg_df["veg_riparian_floodplain_km2"], name="Riparian/floodplain (JRC>0%)", marker_color=THEME_TEAL))
            apply_light_layout(fig2, title="Riparian vs inland vegetation (100 m)", barmode="stack", height=360, yaxis_title="Area (km²)")
            st.plotly_chart(fig2, width="stretch")

with tab_e:
    st.warning(
        "Buffer-ring contrasts document **spatial association**, **NOT proof of sole causation**. Socio-economic livelihood impacts come from survey literature (**REF-05**, n=330), not satellite indices.",
        title="Causality disclaimer",
    )
    e1, e2 = st.columns(2, gap="medium")
    with e1:
        if not spec_df.empty:
            short_rings = ["0–500 m", "500–1k m", "1–2 km", "2–5 km", ">5 km ctrl"]
            x_r = short_rings if len(spec_df) == 5 else spec_df["ring"]
            fig = go.Figure()
            for col, lbl, clr in [("d_NDVI", "ΔNDVI", "#238B57"), ("d_MNDWI", "ΔMNDWI", "#2585D8"), ("d_NDBI", "ΔNDBI", "#D95F59"), ("d_BSI", "ΔBSI", "#C7A27C")]:
                fig.add_trace(go.Bar(x=x_r, y=spec_df[col], name=lbl, marker_color=clr))
            apply_light_layout(fig, title="Pure optical S2 index change (2020→2025, zero ML)", barmode="group", height=360, yaxis_title="Δ Index")
            st.plotly_chart(fig, width="stretch")
    with e2:
        if not exp_df.empty:
            short_r2 = ["0–500 m", "500–1k m", "1–2 km", "2–5 km", ">5 km ctrl"]
            x_e = short_r2 if len(exp_df) == 5 else exp_df["ring_label"]
            did = exp_df["built_net_delta_pp_20_25"] - exp_df["built_net_delta_pp_20_25"].iloc[-1]
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(x=x_e, y=exp_df["barren_to_built_rate_pct"], name="Barren→Built (%)", marker_color="#C7A27C"))
            fig2.add_trace(go.Bar(x=x_e, y=exp_df["agri_to_built_rate_pct"], name="Agri→Built (%)", marker_color="#E6C453"))
            fig2.add_trace(go.Bar(x=x_e, y=did, name="Net Built DiD (pp)", marker_color="#D95F59"))
            apply_light_layout(fig2, title="Native 10 m corridor conversion rates (2020→2025)", barmode="group", height=360, yaxis_title="% / pp")
            st.plotly_chart(fig2, width="stretch")
    if not exp_df.empty:
        st.dataframe(exp_df[["ring_label", "ring_area_km2", "built_2020_pct", "built_2025_pct", "built_net_delta_pp_20_25", "barren_to_built_rate_pct", "agri_to_built_rate_pct"]], width="stretch", hide_index=True, alt="Expressway buffer ring statistics")

with tab_f:
    if not frag_df.empty:
        f_cls = st.selectbox("Select class for patch metrics", options=sorted(frag_df["class_name"].unique()), key="ae_frag_cls")
        sub = frag_df[frag_df["class_name"] == f_cls]
        fc1, fc2 = st.columns(2, gap="medium")
        with fc1:
            fig = go.Figure(go.Scatter(x=sub["year"], y=sub["n_patches"], mode="lines+markers", line=dict(color=THEME_EMERALD, width=2.4)))
            apply_light_layout(fig, title=f"{f_cls} — patch count (8-conn., 100 m)", height=310, yaxis_title="Patches")
            st.plotly_chart(fig, width="stretch")
        with fc2:
            fig2 = go.Figure(go.Scatter(x=sub["year"], y=sub["edge_density_m_per_ha"], mode="lines+markers", line=dict(color=THEME_SKY, width=2.4)))
            apply_light_layout(fig2, title=f"{f_cls} — edge density (m/ha)", height=310, yaxis_title="m/ha")
            st.plotly_chart(fig2, width="stretch")
        st.dataframe(sub, width="stretch", hide_index=True, alt="Fragmentation metrics table")
