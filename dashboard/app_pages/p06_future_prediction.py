"""Page 6 — Future Land Use Prediction (2027–2030): Complete self-contained forecast hub."""
from __future__ import annotations

import folium
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import rasterio
import streamlit as st
from streamlit_folium import st_folium

from utils.charts import apply_light_layout
from utils.comparison_helpers import array_to_binary_change_png
from utils.config import (
    CLASS_IDS,
    CUTOFF_2026_UTC,
    FUTURE_YEARS,
    LULC_CLASSES,
    PROJECT_ROOT,
    SCENARIOS,
    THEME_AMBER,
    THEME_EMERALD,
    THEME_ROSE,
    THEME_SKY,
)
from utils.data_loader import load_continuous_overlay_png, load_csv, load_lulc_overlay_png
from utils.maps import add_boundary_and_expressways, add_raster_overlay, create_base_map, render_lulc_legend


@st.cache_data(ttl=1800, max_entries=12, show_spinner=False)
def _compute_predicted_transition_and_change(scenario: str, target_year: int) -> dict:
    p_base = PROJECT_ROOT / "data/outputs/lulc_filtered_maps/azamgarh_lulc_filt_2026_100m_aligned.tif"
    p_fut = PROJECT_ROOT / f"data/outputs/predicted_lulc_maps/azamgarh_PREDICTED_{scenario}_{target_year}_100m_aligned.tif"
    if not p_base.exists() or not p_fut.exists():
        return {}
    with rasterio.open(p_base) as s1, rasterio.open(p_fut) as s2:
        a1, a2 = s1.read(1), s2.read(1)
        crs, transform, bounds = s1.crs, s1.transform, s1.bounds
        px_km2 = (abs(s1.res[0]) * abs(s1.res[1])) / 1e6
    valid = np.isin(a1, CLASS_IDS) & np.isin(a2, CLASS_IDS)
    labels = [str(LULC_CLASSES[c]["short"]) for c in CLASS_IDS]
    mat = np.zeros((5, 5), dtype=np.float64)
    for i, c1 in enumerate(CLASS_IDS):
        m1 = valid & (a1 == c1)
        for j, c2 in enumerate(CLASS_IDS):
            mat[i, j] = float(np.sum(m1 & (a2 == c2))) * px_km2
    tm_df = pd.DataFrame(np.round(mat, 1), index=labels, columns=labels)
    tm_df.index.name = "From 2026*"
    chg = np.zeros(a1.shape, dtype=np.uint8)
    chg[valid & (a1 == a2)] = 1
    chg[valid & (a1 != a2)] = 2
    uri_chg, wgs_bounds = array_to_binary_change_png(chg, crs, transform, bounds, max_dim=650)
    return {
        "tm_df": tm_df,
        "uri_chg": uri_chg,
        "bounds": wgs_bounds,
        "changed_km2": round(float(np.sum(chg == 2)) * px_km2, 1),
        "changed_pct": round(float(np.sum(chg == 2)) / max(int(np.sum(valid)), 1) * 100.0, 2),
    }


st.caption("One complete page explaining **how** we explore possible 2027–2030 land-use futures for Azamgarh — strictly separated from actual 2019–2026* satellite maps.")

st.warning(
    "**EXPLORATORY SCENARIOS — NOT ACTUAL SATELLITE PHOTOS OR GUARANTEED FORECASTS.** "
    "These maps show conditional *\"what-if\"* futures (`BAU`, `Development`, `Conservation`). "
    "In historical testing, **`Persistence_Null` led OA/Macro-F1/κ**, while `RF_CA_NetSwap` achieved low absolute **`FoM` (`2.04%–3.49%`)**.",
    title="Important forecast honesty notice",
)

# Load verified Phase 8 & 9 data
p8_df = load_csv("data/phase8/predicted_area_stats_2027_2030.csv")
u_df = load_csv("data/phase8/prediction_uncertainty_summary_2027_2030.csv")
t_df = load_csv("data/phase9/scenario_tradeoffs_2030.csv")
hc_df = load_csv("data/phase8/hindcast_summary_metrics.csv")

# A. Simple Introduction + E. Scenario Selector
st.markdown(
    "**How to read this page:** We start from our latest actual `2026*` map (observations through `2026-12-23 UTC`), "
    "learn which areas tend to change near roads, towns, rivers and elevation, and then simulate three different planning paths for **2027–2030**."
)

scen_desc = {
    "BAU": "Continues recent balanced trends (conservative urban growth + agroforestry greening + locked permanent water).",
    "Conservation": "Protects farmland & wetlands, slows built-up sprawl (`×0.5`), and boosts tree/pond restoration.",
    "Development": "Expressway-led growth (`×2` infill near Purvanchal Expressway) with faster conversion around roads & towns.",
}

c_s, c_y, c_v = st.columns([1.25, 1.0, 1.2], vertical_alignment="bottom")
with c_s:
    scen = st.segmented_control("Choose future scenario", options=SCENARIOS, default="BAU", key="p6_scen")
with c_y:
    yr = st.select_slider("Focus year", options=FUTURE_YEARS, value=2030, key="p6_yr")
with c_v:
    view = st.segmented_control("Interactive map layer", options=["Predicted LULC", "Predicted change (2026*→yr)", "Uncertainty (entropy)"], default="Predicted LULC", key="p6_view")

st.info(f"**{scen} scenario:** {scen_desc[scen]}", title="Scenario assumption")

# D. FOUR SEPARATE FUTURE MAPS (2027, 2028, 2029, 2030) SIDE-BY-SIDE
st.subheader(f"Year-by-year future maps: {scen} (2027 → 2030)")
st.caption("Consistent 5-class LULC colors on aligned `100 m` grid (`4,240.97 km²`). *All four maps are exploratory model outputs.*")
mcols = st.columns(4, gap="small")
for col, fy in zip(mcols, FUTURE_YEARS):
    with col:
        st.markdown(f"**{fy} · {scen}** *(Predicted)*")
        tif_fy = f"data/outputs/predicted_lulc_maps/azamgarh_PREDICTED_{scen}_{fy}_100m_aligned.tif"
        u_fy, b_fy = load_lulc_overlay_png(tif_fy, tuple(CLASS_IDS), max_dim=420)
        mf = create_base_map(zoom=9)
        add_raster_overlay(mf, u_fy, b_fy, f"{scen} {fy}", opacity=0.90)
        add_boundary_and_expressways(mf, show_boundary=True, show_expressways=False)
        st_folium(mf, height=235, width="stretch", returned_objects=[], key=f"p6_mini_{scen}_{fy}")
render_lulc_legend()

st.divider()

# Interactive Explorer Map + Area Summary for Selected Year
pred_chg = _compute_predicted_transition_and_change(scen, yr)
mcol, scol = st.columns([1.65, 1.0], gap="medium")
with mcol:
    st.subheader(f"Detailed interactive map — {scen} {yr}")
    m = create_base_map(zoom=10)
    if view == "Predicted LULC":
        tif = f"data/outputs/predicted_lulc_maps/azamgarh_PREDICTED_{scen}_{yr}_100m_aligned.tif"
        u, b = load_lulc_overlay_png(tif, tuple(CLASS_IDS), max_dim=700)
        add_raster_overlay(m, u, b, f"PREDICTED {scen} {yr}", opacity=0.88)
        cap_txt = f"Shows predicted 5-class land cover in **{yr}** under **{scen}**. Exploratory only — anchored on partial-year `2026*`."
    elif view == "Predicted change (2026*→yr)" and pred_chg:
        add_raster_overlay(m, pred_chg["uri_chg"], pred_chg["bounds"], f"Predicted Change 2026*→{yr}", opacity=0.90)
        cap_txt = f"Red = predicted changed pixels (**{pred_chg['changed_km2']} km²**, `{pred_chg['changed_pct']}%` of valid district). Slate = unchanged."
    else:
        tif = f"data/outputs/prediction_uncertainty/azamgarh_pred_entropy_{yr}_100m_aligned.tif"
        u, b = load_continuous_overlay_png(tif, palette="inferno", vmin=0.0, vmax=0.45, max_dim=700)
        add_raster_overlay(m, u, b, f"BAU Entropy H ({yr})", opacity=0.90)
        cap_txt = "Inferno scale: dark = strong agreement across 20 runs · bright yellow = high uncertainty frontier."
    add_boundary_and_expressways(m, show_boundary=True, show_expressways=True)
    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, height=440, width="stretch", returned_objects=[], key=f"p6_main_{scen}_{yr}_{view}")
    st.caption(cap_txt)

with scol:
    st.subheader(f"{scen} {yr} summary")
    if not p8_df.empty:
        sub = p8_df[(p8_df["scenario"] == scen) & (p8_df["year"] == yr)].sort_values("class_id")
        for _, r in sub.iterrows():
            cid = int(r["class_id"])
            info = LULC_CLASSES[cid]
            st.markdown(
                f"<div style='display:flex;justify-content:space-between;align-items:center;padding:7px 10px;"
                f"margin-bottom:6px;background:#FFFFFF;border:1px solid #E2E8F0;border-left:4px solid {info['color']};border-radius:8px;'>"
                f"<span style='font-size:0.86rem;font-weight:600;color:#0F172A;'>{info['short']}</span>"
                f"<span style='font-size:0.84rem;color:#334155;'><b>{float(r['predicted_100m_km2']):,.1f} km²</b> ({float(r['delta_vs_2026_km2']):+.1f})</span>"
                f"</div>",
                unsafe_allow_html=True,
            )
    if not u_df.empty:
        u_sub = u_df[u_df["scenario"] == scen]
        fig_u = go.Figure(go.Scatter(x=u_sub["year"], y=u_sub["mean_ensemble_entropy"], mode="lines+markers", line=dict(color=THEME_AMBER, width=2.5)))
        apply_light_layout(fig_u, title=f"{scen} ensemble uncertainty (2027→2030)", height=215, yaxis_title="Entropy (H)", margin=dict(l=46, r=14, t=34, b=30))
        fig_u.update_xaxes(dtick=1)
        st.plotly_chart(fig_u, width="stretch")

st.divider()

# F. Graphs & Visual Analysis: Trend Lines, Scenario Trade-offs & Transition Matrix
g1, g2 = st.columns(2, gap="medium")
with g1:
    st.subheader(f"Class-wise trend (2027–2030, {scen})")
    if not p8_df.empty:
        fig_t = go.Figure()
        for cid in CLASS_IDS:
            info = LULC_CLASSES[cid]
            s = p8_df[(p8_df["scenario"] == scen) & (p8_df["class_id"] == cid)].sort_values("year")
            fig_t.add_trace(go.Scatter(x=s["year"], y=s["predicted_100m_km2"], mode="lines+markers", name=str(info["short"]), line=dict(color=str(info["color"]), width=2.6)))
        apply_light_layout(fig_t, height=330, yaxis_title="Predicted area (km²)", xaxis_title="Future year")
        fig_t.update_xaxes(dtick=1)
        st.plotly_chart(fig_t, width="stretch")
        st.caption("What it means: Smooth directional changes under fixed scenario rules — does not include sudden policy shocks or extreme monsoons.")

with g2:
    st.subheader("Compare all 3 scenarios (2030 Δ vs 2026*)")
    if not t_df.empty:
        fig2 = go.Figure()
        mets = [("agri_delta_km2", "Agri"), ("veg_delta_km2", "Veg"), ("water_delta_km2", "Water"), ("built_delta_km2", "Built-up"), ("barren_delta_km2", "Barren")]
        for sc, clr in [("BAU", THEME_EMERALD), ("Development", THEME_ROSE), ("Conservation", THEME_SKY)]:
            r = t_df[t_df["scenario"] == sc].iloc[0]
            fig2.add_trace(go.Bar(x=[m[1] for m in mets], y=[float(r[m[0]]) for m in mets], name=sc, marker_color=clr))
        apply_light_layout(fig2, barmode="group", height=330, yaxis_title="Δ km² vs 2026*")
        st.plotly_chart(fig2, width="stretch")
        st.caption("Why it matters: Shows trade-offs between expanding built-up areas and keeping farmland, trees and ponds.")

# Transition Matrix + I. Hindcast Validation
c_tm, c_hc = st.columns(2, gap="medium")
with c_tm:
    st.subheader(f"Predicted transition matrix (2026* → {yr}, {scen})")
    if pred_chg:
        fig_tm = px.imshow(pred_chg["tm_df"], text_auto=".1f", color_continuous_scale="YlGnBu", aspect="auto", labels=dict(color="km²"))
        apply_light_layout(fig_tm, height=330)
        st.plotly_chart(fig_tm, width="stretch")
        st.caption("Computed directly from the aligned `2026*` and predicted `100 m` GeoTIFFs (`km²`).")

with c_hc:
    st.subheader("Historical hindcast validation (honest skill test)")
    if not hc_df.empty:
        sub_hc = hc_df[hc_df["window"] == "W2_2020_2023_to_2025"]
        if sub_hc.empty:
            sub_hc = hc_df[hc_df["window"] == hc_df["window"].iloc[0]]
        fig_hc = go.Figure()
        fig_hc.add_trace(go.Bar(x=sub_hc["model"], y=sub_hc["figure_of_merit_pct"], name="FoM (%)", marker_color=THEME_EMERALD))
        fig_hc.add_trace(go.Bar(x=sub_hc["model"], y=sub_hc["new_built_fom_pct"], name="NewBuilt FoM (%)", marker_color=THEME_AMBER))
        apply_light_layout(fig_hc, title="Change skill test (W2: train 2020–2023 → test 2025)", barmode="group", height=330, yaxis_title="%")
        st.plotly_chart(fig_hc, width="stretch")
        st.caption("`RF_CA_NetSwap` won `FoM` across all 3 windows (`2.04%–3.49%`, LOW). `Persistence_Null` led OA/F1/κ because most pixels stay unchanged.")

# Technical Details (Methodology + Verified Data Sources)
with st.expander("Technical Details — Methodology & Data Sources", on_change="rerun"):
    st.markdown(
        "**Why `RF-CA (NetSwap)` was chosen:** Compared against `Persistence_Null` (`Pontius et al., 2008`), "
        "`CA-Markov` (`Singh et al., 2024`), and unconstrained/gross RF-CA (`Liang et al., 2021`). "
        "Removing symmetric classification swap noise (`F_net = max(0, F_ij − F_ji)`) eliminated a severe `+22.2 km²/yr` fake urban-ratchet artifact "
        "and cut Quantity Disagreement (`Pontius & Millones, 2011`).\n\n"
        "**14 Spatial Suitability Drivers (`100 m` aligned):** `5×5` neighborhood shares, dynamic distance to Built-up/Water/Veg, "
        "`USGS/SRTMGL1_003` elevation & slope, `JRC/GSW1_4` water occurrence (`≥20%` locked), distance to Purvanchal & Gorakhpur Link Expressways (OSM), and Azamgarh City HQ.\n\n"
        "**Verified External Data Sources:**\n"
        "- `COPERNICUS/S2_SR_HARMONIZED` (2019–2026*, thru `2026-12-23 UTC`)\n"
        "- `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` (`cs_cdf ≥ 0.60`)\n"
        "- `ESA/WorldCover v100/v200` & `GOOGLE/DYNAMICWORLD/V1` (consensus labels)\n"
        "- `JRC/GSW1_4/GlobalSurfaceWater` (`1984–2021`) & `USGS/SRTMGL1_003`\n"
        "- OpenStreetMap (ODbL) boundary & expressway centerlines\n"
        "- `CGWB NAQUIM Azamgarh (2022)` (`REF-12`) & `Kaushal et al. (2023)` (`REF-06`)"
    )
