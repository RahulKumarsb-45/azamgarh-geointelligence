"""Page 4 — Historical LULC (2019–2025): Year selector, class filter, trends, composition."""
from __future__ import annotations

import folium
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from utils.charts import apply_light_layout
from utils.config import CLASS_IDS, HISTORICAL_YEARS, LULC_CLASSES, THEME_AMBER
from utils.data_loader import load_csv, load_lulc_overlay_png
from utils.maps import add_boundary_and_expressways, add_raster_overlay, create_base_map, render_lulc_legend

st.caption("Seven verified actual annual LULC maps (2019–2025) · Native 10 m GEE assets exported to aligned 50 m/100 m GeoTIFFs")

filt_df = load_csv("data/phase7/filtered_area_comparison_km2_10m.csv")
raw_df = load_csv("data/outputs/tables/lulc_area_comparison_km2_10m.csv")

# Controls bar
c_y, c_t, c_o = st.columns([1.2, 1.0, 1.0], vertical_alignment="bottom")
with c_y:
    year = st.select_slider("Select historical year", options=HISTORICAL_YEARS, value=2025, key="hist_year")
with c_t:
    product = st.segmented_control("Map version", ["Filtered (Phase 7)", "Raw (Phase 6)"], default="Filtered (Phase 7)", key="hist_prod")
with c_o:
    opacity = st.slider("Overlay opacity", 0.2, 1.0, 0.85, 0.05, key="hist_op")

cls_filter = st.pills(
    "Filter visible LULC classes",
    options=CLASS_IDS,
    default=CLASS_IDS,
    format_func=lambda cid: f"{cid}. {LULC_CLASSES[cid]['short']}",
    selection_mode="multi",
    key="hist_cls_filter",
)
active_ids = tuple(sorted(cls_filter)) if cls_filter else tuple(CLASS_IDS)

if year in (2019, 2022):
    st.warning(
        f"**{year}** exhibits elevated temporal covariate drift vs 2021 (**{'KS = 0.488 (2019 Kharif haze)' if year == 2019 else 'KS = 0.277 (2022 Kharif)'}**). Do not claim 2021 model accuracy for {year}.",
        title=f"Temporal drift advisory ({year})",
    )

map_c, stat_c = st.columns([1.75, 1.0], gap="medium")
with map_c:
    is_filt = product == "Filtered (Phase 7)"
    tif_rel = (
        f"data/outputs/lulc_filtered_maps/azamgarh_lulc_filt_{year}_50m_aligned.tif"
        if is_filt
        else f"data/outputs/lulc_maps/azamgarh_lulc_{year}_50m_aligned.tif"
    )
    uri, bounds = load_lulc_overlay_png(tif_rel, active_ids, max_dim=700)
    m = create_base_map(zoom=10)
    add_raster_overlay(m, uri, bounds, f"{year} {product}", opacity=opacity)
    add_boundary_and_expressways(m, show_boundary=True, show_expressways=True)
    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, height=490, width="stretch", returned_objects=[], key="hist_map")
    render_lulc_legend(active_ids)

with stat_c:
    df_use = filt_df if is_filt else raw_df
    tot_col = "Total_km2" if is_filt else "Total_Classified_km2"
    st.subheader(f"{year} class breakdown")
    if not df_use.empty:
        sub = df_use[df_use["year"] == year]
        if not sub.empty:
            r = sub.iloc[0]
            tot = float(r[tot_col])
            vals = [float(r[str(LULC_CLASSES[cid]["name"])]) for cid in CLASS_IDS]
            fig_pie = go.Figure(
                go.Pie(
                    labels=[str(LULC_CLASSES[cid]["short"]) for cid in CLASS_IDS],
                    values=vals,
                    hole=0.55,
                    marker=dict(colors=[str(LULC_CLASSES[cid]["color"]) for cid in CLASS_IDS]),
                    textinfo="none",
                    hovertemplate="<b>%{label}</b><br>%{value:,.2f} km² (%{percent})<extra></extra>",
                )
            )
            apply_light_layout(fig_pie, height=270, margin=dict(l=18, r=18, t=18, b=18))
            st.plotly_chart(fig_pie, width="stretch")
            for cid, v in zip(CLASS_IDS, vals):
                st.markdown(f"- **{LULC_CLASSES[cid]['name']}:** `{v:,.2f} km²` (`{v/tot*100:.2f}%`)")

st.divider()
st.subheader("Annual area trends (2019–2025, native 10 m)")
if not filt_df.empty:
    h_df = (filt_df if is_filt else raw_df)
    h_df = h_df[h_df["year"] <= 2025]
    fig = go.Figure()
    for cid in CLASS_IDS:
        info = LULC_CLASSES[cid]
        fig.add_trace(
            go.Bar(
                x=h_df["year"],
                y=h_df[str(info["name"])],
                name=str(info["short"]),
                marker_color=str(info["color"]),
            )
        )
    apply_light_layout(fig, barmode="stack", height=360, yaxis_title="Area (km²)", xaxis_title="Year")
    st.plotly_chart(fig, width="stretch")
    st.dataframe(h_df, width="stretch", hide_index=True, alt="Historical LULC area table 2019-2025")
