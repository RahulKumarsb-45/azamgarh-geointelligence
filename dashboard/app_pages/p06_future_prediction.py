"""Page 6 — Future Prediction (2027–2030): Scenarios, uncertainty maps, trajectories."""
from __future__ import annotations

import folium
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from utils.charts import apply_light_layout
from utils.config import CLASS_IDS, FUTURE_YEARS, LULC_CLASSES, SCENARIOS, THEME_AMBER, THEME_EMERALD, THEME_ROSE, THEME_SKY
from utils.data_loader import load_continuous_overlay_png, load_csv, load_lulc_overlay_png
from utils.maps import add_boundary_and_expressways, add_raster_overlay, create_base_map, render_lulc_legend

st.warning(
    "**EXPLORATORY PREDICTED SCENARIOS — NOT ACTUAL SATELLITE OBSERVATIONS.** "
    "Phase 8 hindcasting showed `Persistence_Null` outperformed all transition models on **OA, Macro-F1, and Kappa**; "
    "`RF_CA_NetSwap` won **FoM** across all 3 windows, yet absolute FoM remained **LOW (`2.04%–3.49%`)**. "
    "Use these maps strictly for directional planning comparison.",
    title="Exploratory forecast disclaimer",
)

p8_df = load_csv("data/phase8/predicted_area_stats_2027_2030.csv")
u_df = load_csv("data/phase8/prediction_uncertainty_summary_2027_2030.csv")
t_df = load_csv("data/phase9/scenario_tradeoffs_2030.csv")

c1, c2, c3 = st.columns([1.2, 1.0, 1.1], vertical_alignment="bottom")
with c1:
    scen = st.segmented_control("Scenario", options=SCENARIOS, default="BAU", key="p6_scen")
with c2:
    yr = st.select_slider("Target year", options=FUTURE_YEARS, value=2030, key="p6_yr")
with c3:
    view = st.segmented_control("Map layer", options=["Predicted LULC", "Ensemble Entropy (BAU)"], default="Predicted LULC", key="p6_view")

mcol, scol = st.columns([1.75, 1.0], gap="medium")
with mcol:
    m = create_base_map(zoom=10)
    if view == "Predicted LULC":
        tif = f"data/outputs/predicted_lulc_maps/azamgarh_PREDICTED_{scen}_{yr}_100m_aligned.tif"
        u, b = load_lulc_overlay_png(tif, tuple(CLASS_IDS), max_dim=700)
        add_raster_overlay(m, u, b, f"PREDICTED {scen} {yr}", opacity=0.88)
    else:
        tif = f"data/outputs/prediction_uncertainty/azamgarh_pred_entropy_{yr}_100m_aligned.tif"
        u, b = load_continuous_overlay_png(tif, palette="inferno", vmin=0.0, vmax=0.45, max_dim=700)
        add_raster_overlay(m, u, b, f"BAU Entropy H ({yr})", opacity=0.90)
    add_boundary_and_expressways(m, show_boundary=True, show_expressways=True)
    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, height=480, width="stretch", returned_objects=[], key="p6_map")
    if view == "Predicted LULC":
        render_lulc_legend()
    else:
        st.caption("Inferno color scale: black = `0.0` complete ensemble agreement → yellow = `0.45+` frontier uncertainty.")

with scol:
    st.subheader(f"{scen} {yr} areas (100 m)")
    if not p8_df.empty:
        sub = p8_df[(p8_df["scenario"] == scen) & (p8_df["year"] == yr)].sort_values("class_id")
        for _, r in sub.iterrows():
            cid = int(r["class_id"])
            info = LULC_CLASSES[cid]
            with st.container(border=True):
                st.markdown(
                    f"<span style='display:inline-block;width:10px;height:10px;border-radius:3px;"
                    f"background:{info['color']};border:1px solid rgba(15,23,42,0.18);margin-right:6px;'></span>"
                    f"**{info['short']}:** `{float(r['predicted_100m_km2']):,.1f} km²` (`{float(r['delta_vs_2026_km2']):+.1f}` vs 2026\\*)",
                    unsafe_allow_html=True,
                )
                st.caption(f"P10–P90: {float(r['ens_p10_km2']):.1f}–{float(r['ens_p90_km2']):.1f} km² · 10 m equiv: ~{float(r['native10m_equiv_km2']):.1f} km²")

st.divider()
g1, g2 = st.columns(2, gap="medium")
with g1:
    st.subheader("Accumulated ensemble entropy (2027 → 2030)")
    if not u_df.empty:
        fig = go.Figure()
        for sc, clr in [("BAU", THEME_EMERALD), ("Development", THEME_ROSE), ("Conservation", THEME_SKY)]:
            s = u_df[u_df["scenario"] == sc]
            fig.add_trace(go.Scatter(x=s["year"], y=s["mean_ensemble_entropy"], mode="lines+markers", name=sc, line=dict(color=clr, width=2.4)))
        apply_light_layout(fig, height=330, yaxis_title="Mean normalized entropy (H)", xaxis_title="Forecast year")
        st.plotly_chart(fig, width="stretch")

with g2:
    st.subheader("2030 scenario trade-offs (Δ vs 2026*, 100 m)")
    if not t_df.empty:
        fig2 = go.Figure()
        mets = [("agri_delta_km2", "Agri"), ("veg_delta_km2", "Veg"), ("water_delta_km2", "Water"), ("built_delta_km2", "Built-up"), ("barren_delta_km2", "Barren")]
        for sc, clr in [("BAU", THEME_EMERALD), ("Development", THEME_ROSE), ("Conservation", THEME_SKY)]:
            r = t_df[t_df["scenario"] == sc].iloc[0]
            fig2.add_trace(go.Bar(x=[m[1] for m in mets], y=[float(r[m[0]]) for m in mets], name=sc, marker_color=clr))
        apply_light_layout(fig2, barmode="group", height=330, yaxis_title="Δ km² vs 2026*")
        st.plotly_chart(fig2, width="stretch")

st.caption("Consistent `100 m` aligned modeling domain (`4,240.97 km²`). Ensemble measures stochastic allocation + `±12%/yr` rate jitter only; epistemic uncertainty is substantially wider.")
