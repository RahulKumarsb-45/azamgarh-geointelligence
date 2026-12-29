"""Page 13 — Year-wise LULC Comparison (2019–2026* Actual Observations Only)."""
from __future__ import annotations

import sys
from pathlib import Path

import folium
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.change_detection.yearwise_comparison import (
    CLASS_IDS,
    CLASS_NAMES,
    CLASS_SHORT_NAMES,
    OBSERVED_YEARS,
    classify_period,
    format_year_label,
)
from utils.charts import apply_light_layout
from utils.comparison_helpers import run_cached_yearwise_comparison
from utils.config import (
    CUTOFF_2026_UTC,
    LULC_CLASSES,
    THEME_AMBER,
    THEME_EMERALD,
    THEME_ROSE,
    THEME_TEXT,
)
from utils.data_loader import load_csv
from utils.maps import add_boundary_and_expressways, add_raster_overlay, create_base_map, render_lulc_legend
from utils.visual_diagrams import render_demo_transition_concept

st.caption(
    "Pixel-by-pixel comparison of actual observed LULC maps (`2019–2026*`), "
    "class area changes, transition matrix, and spatial change hotspots"
)

# Period separation badges
with st.container(horizontal=True):
    st.badge("PAST: 2019–2025 (Actual)", color="green", icon=":material/history:")
    st.badge(f"PRESENT: 2026* (Actual · thru {CUTOFF_2026_UTC})", color="orange", icon=":material/schedule:")
    st.badge("FUTURE: 2027–2030 (Separate — predicted only)", color="blue", icon=":material/science:")

# Interactive controls bar
c_y1, c_y2, c_prod, c_res = st.columns([1.2, 1.2, 1.15, 0.9], vertical_alignment="bottom")
with c_y1:
    y1 = st.selectbox(
        "First year (baseline)",
        options=list(OBSERVED_YEARS),
        index=1,  # 2020
        format_func=format_year_label,
        key="yc_y1",
    )
with c_y2:
    y2 = st.selectbox(
        "Second year (comparison)",
        options=list(OBSERVED_YEARS),
        index=6,  # 2025
        format_func=format_year_label,
        key="yc_y2",
    )
with c_prod:
    prod_label = st.segmented_control(
        "Product",
        options=["Filtered (Phase 7)", "Raw (Phase 6)"],
        default="Filtered (Phase 7)",
        key="yc_prod",
    )
with c_res:
    resolution = st.segmented_control(
        "Grid",
        options=["50m", "100m"],
        default="50m",
        key="yc_res",
    )

product = "filtered" if prod_label == "Filtered (Phase 7)" else "raw"

if y1 == y2:
    st.warning("Please select **two different years** to run the year-wise comparison.", title="Identical years selected")
    st.stop()

if 2026 in (y1, y2):
    st.warning(
        f"**2026\\*** contains **partial-year** Sentinel-2 observations strictly through **`{CUTOFF_2026_UTC}`** "
        "(not a full calendar year). Compare against full years (`2019–2025`) with care.",
        title="2026* partial-year coverage notice",
    )

if any(y in (2019, 2022) for y in (y1, y2)):
    drift_yrs = ", ".join(str(y) for y in (y1, y2) if y in (2019, 2022))
    st.info(
        f"**{drift_yrs}** showed higher temporal spectral drift vs 2021 (`2019 KS = 0.488`, `2022 KS = 0.277`). "
        "Prefer Phase 7 Filtered maps and interpret minor edge flips cautiously.",
        title="Temporal drift advisory",
    )

c_mode, c_op, c_exp = st.columns([1.4, 1.0, 0.9], vertical_alignment="bottom")
with c_mode:
    compare_view = st.segmented_control(
        "Comparison display mode",
        options=["Side-by-side maps", "Swipe comparison"],
        default="Side-by-side maps",
        key="yc_view_mode",
    )
with c_op:
    opacity = st.slider("Map opacity", 0.2, 1.0, 0.88, 0.05, key="yc_opacity")
with c_exp:
    show_exp = st.toggle("Show expressways (OSM)", value=True, key="yc_show_exp")

# Run aligned raster comparison
try:
    with st.spinner(f"Aligning & comparing {y1} vs {y2} ({resolution}, {product})..."):
        res = run_cached_yearwise_comparison(
            year1=int(y1),
            year2=int(y2),
            product=product,
            resolution=resolution or "50m",
            kernel_size=15,
        )
except Exception as exc:
    st.error(f"Comparison failed: {exc}", title="Raster validation error")
    st.stop()

rpt = res["report"]
gl_df = res["gain_loss"]
chg_sum = res["change_summary"]
tr = res["transitions"]

# Top KPI summary strip
st.divider()
k1, k2, k3, k4 = st.columns(4)
with k1:
    with st.container(border=True):
        st.metric("Common valid area", f"{rpt.common_valid_km2:,.2f} km²", delta=f"{rpt.common_valid_pixels:,} px ({resolution})", delta_color="off")
with k2:
    with st.container(border=True):
        st.metric(f"Changed ({y1} → {y2})", f"{chg_sum['changed_km2']:,.2f} km²", delta=f"{chg_sum['changed_pct']:.2f}% of valid pixels", delta_color="off")
with k3:
    with st.container(border=True):
        st.metric("Unchanged area", f"{chg_sum['unchanged_pct']:.2f}%", delta=f"{chg_sum['unchanged_pixels']:,} px stable", delta_color="normal")
with k4:
    with st.container(border=True):
        top_row = gl_df.iloc[gl_df["net_change_km2"].abs().argmax()]
        st.metric(
            "Largest net shift",
            f"{top_row['class_short']}",
            delta=f"{float(top_row['net_change_km2']):+.2f} km² ({float(top_row['pct_pt_change']):+.2f} pp)",
            delta_color="normal" if float(top_row["net_change_km2"]) >= 0 else "inverse",
        )

st.caption(
    f":material/verified: **Alignment check passed:** CRS `{rpt.crs}` · Grid `{rpt.shape[0]}×{rpt.shape[1]}` · "
    f"Pixel `{rpt.res_m[0]:.0f}×{rpt.res_m[1]:.0f} m` (`{rpt.pixel_area_ha:.2f} ha/px`) · "
    f"Asymmetric nodata excluded: `{rpt.excluded_asymmetric_pixels:,}` px "
    f"(NoData `{y1}`: `{rpt.nodata_y1:,}`, `{y2}`: `{rpt.nodata_y2:,}`).  "
    f"Periods: `{classify_period(y1)}` vs `{classify_period(y2)}`."
)

# ---------------------------------------------------------------------------
# Section 1: Two-Year Map Comparison (Side-by-Side or Swipe)
# ---------------------------------------------------------------------------
st.subheader(f"Two-year map comparison: {y1} vs {y2}")

if compare_view == "Side-by-side maps":
    col_l, col_r = st.columns(2, gap="medium")
    with col_l:
        st.markdown(f"**{format_year_label(y1)}** · `{product}` (`{resolution}`)")
        m1 = create_base_map(zoom=10)
        add_raster_overlay(m1, res["uri_y1"], res["bounds"], f"LULC {y1}", opacity=opacity)
        add_boundary_and_expressways(m1, show_boundary=True, show_expressways=show_exp)
        folium.LayerControl(collapsed=True).add_to(m1)
        st_folium(m1, height=440, width="stretch", returned_objects=[], key=f"yc_map1_{y1}_{y2}_{product}_{resolution}")
    with col_r:
        st.markdown(f"**{format_year_label(y2)}** · `{product}` (`{resolution}`)")
        m2 = create_base_map(zoom=10)
        add_raster_overlay(m2, res["uri_y2"], res["bounds"], f"LULC {y2}", opacity=opacity)
        add_boundary_and_expressways(m2, show_boundary=True, show_expressways=show_exp)
        folium.LayerControl(collapsed=True).add_to(m2)
        st_folium(m2, height=440, width="stretch", returned_objects=[], key=f"yc_map2_{y1}_{y2}_{product}_{resolution}")
else:
    split_pct = st.slider(
        f"Swipe position (left: {y1} | right: {y2})",
        min_value=0,
        max_value=100,
        value=50,
        step=1,
        key="yc_swipe_pct",
    )
    st.html(
        f"""
        <div style="position:relative;width:100%;max-width:760px;margin:0 auto;aspect-ratio:1/1.02;
                    background:#FFFFFF;border:1px solid #E2E8F0;border-radius:10px;overflow:hidden;
                    box-shadow:0 1px 3px rgba(15,23,42,0.06);">
          <img src="{res['uri_y2']}" alt="LULC {y2}"
               style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;padding:12px;opacity:{opacity};" />
          <div style="position:absolute;inset:0;clip-path:inset(0 {100 - split_pct}% 0 0);">
            <img src="{res['uri_y1']}" alt="LULC {y1}"
                 style="width:100%;height:100%;object-fit:contain;padding:12px;opacity:{opacity};" />
          </div>
          <div style="position:absolute;top:0;bottom:0;left:{split_pct}%;width:2px;background:#0D9488;
                      box-shadow:0 0 0 1px rgba(255,255,255,0.9);pointer-events:none;"></div>
          <span style="position:absolute;top:12px;left:12px;background:rgba(255,255,255,0.92);color:#0F172A;
                       border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:600;">
            {y1}{' *' if y1 == 2026 else ''}
          </span>
          <span style="position:absolute;top:12px;right:12px;background:rgba(255,255,255,0.92);color:#0F172A;
                       border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:600;">
            {y2}{' *' if y2 == 2026 else ''}
          </span>
        </div>
        """
    )

render_lulc_legend()

st.divider()

# ---------------------------------------------------------------------------
# Section 2: Gain & Loss Bar Chart + Class-wise Area Comparison Table
# ---------------------------------------------------------------------------
g_col, t_col = st.columns([1.05, 1.35], gap="medium")

with g_col:
    st.subheader(f"Net gain & loss ({y1} → {y2})")
    bar_colors = [THEME_EMERALD if v >= 0 else THEME_ROSE for v in gl_df["net_change_km2"]]
    fig_gl = go.Figure(
        go.Bar(
            x=gl_df["class_short"],
            y=gl_df["net_change_km2"],
            marker_color=bar_colors,
            text=[f"{v:+.1f}" for v in gl_df["net_change_km2"]],
            textposition="outside",
            textfont=dict(color=THEME_TEXT, size=11),
            customdata=gl_df[["net_change_ha", "pct_pt_change", "status"]].values,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Net change: %{y:+.2f} km²<br>"
                "Hectares: %{customdata[0]:+,.1f} ha<br>"
                "Share change: %{customdata[1]:+.2f} pp<br>"
                "Status: %{customdata[2]}<extra></extra>"
            ),
        )
    )
    max_abs = max(float(gl_df["net_change_km2"].abs().max()), 5.0)
    fig_gl.add_hline(y=0, line_color="#64748B", line_width=1)
    apply_light_layout(
        fig_gl,
        title=f"Net area change by class ({y1} → {y2}, km²)",
        height=370,
        yaxis_title="Net change (km²)",
    )
    fig_gl.update_yaxes(range=[-max_abs * 1.28, max_abs * 1.28])
    st.plotly_chart(fig_gl, width="stretch")

with t_col:
    st.subheader("Class-wise area comparison")
    disp_cols = [
        "class_name",
        f"area_km2_{y1}",
        f"area_ha_{y1}",
        f"percentage_{y1}",
        f"area_km2_{y2}",
        f"area_ha_{y2}",
        f"percentage_{y2}",
        "net_change_km2",
        "net_change_ha",
        "pct_pt_change",
        "status",
    ]
    rename_map = {
        "class_name": "Class",
        f"area_km2_{y1}": f"{y1} (km²)",
        f"area_ha_{y1}": f"{y1} (ha)",
        f"percentage_{y1}": f"{y1} (%)",
        f"area_km2_{y2}": f"{y2} (km²)",
        f"area_ha_{y2}": f"{y2} (ha)",
        f"percentage_{y2}": f"{y2} (%)",
        "net_change_km2": "Net Δ (km²)",
        "net_change_ha": "Net Δ (ha)",
        "pct_pt_change": "Δ (pp)",
        "status": "Status",
    }
    st.dataframe(
        gl_df[disp_cols].rename(columns=rename_map),
        width="stretch",
        hide_index=True,
        alt=f"Class-wise area comparison between {y1} and {y2}",
    )
    st.download_button(
        label=f"Download area comparison CSV ({y1}_{y2})",
        data=gl_df[disp_cols].rename(columns=rename_map).to_csv(index=False).encode("utf-8"),
        file_name=f"azamgarh_lulc_comparison_{y1}_vs_{y2}_{product}_{resolution}.csv",
        mime="text/csv",
        icon=":material/download:",
    )

st.divider()

# ---------------------------------------------------------------------------
# Section 3: Year-wise Trend Analysis (2019–2026* Actual Native 10 m CSV)
# ---------------------------------------------------------------------------
st.subheader("Year-wise trend analysis (2019–2026* actual annual statistics)")
st.caption("Uses verified native `10 m` annual summary tables — zero interpolation or fabricated values.")

trend_csv = (
    "data/phase7/filtered_area_comparison_km2_10m.csv"
    if product == "filtered"
    else "data/outputs/tables/lulc_area_comparison_km2_10m.csv"
)
trend_df = load_csv(trend_csv)

if not trend_df.empty:
    sel_classes = st.pills(
        "Select classes to display",
        options=list(CLASS_IDS),
        default=list(CLASS_IDS),
        format_func=lambda c: f"{c}. {CLASS_SHORT_NAMES[c]}",
        selection_mode="multi",
        key="yc_trend_cls",
    )
    chosen_ids = list(sel_classes) if sel_classes else list(CLASS_IDS)

    fig_tr = go.Figure()
    for cid in chosen_ids:
        info = LULC_CLASSES[cid]
        col = str(info["name"])
        if col in trend_df.columns:
            fig_tr.add_trace(
                go.Scatter(
                    x=trend_df["year"],
                    y=trend_df[col],
                    mode="lines+markers",
                    name=str(info["short"]),
                    line=dict(color=str(info["color"]), width=2.6),
                    marker=dict(size=7, line=dict(color="#FFFFFF", width=1)),
                    hovertemplate=f"<b>{info['name']}</b><br>Year: %{{x}}<br>Area: %{{y:,.2f}} km²<extra></extra>",
                )
            )
    fig_tr.add_vline(
        x=2026,
        line_dash="dot",
        line_color=THEME_AMBER,
        annotation_text="2026* partial",
        annotation_font_color="#B45309",
    )
    apply_light_layout(
        fig_tr,
        title=f"Annual LULC area trends (2019–2026*, {product}, native 10 m)",
        height=350,
        yaxis_title="Area (km²)",
        xaxis_title="Observed year (2026* = partial thru 2026-12-23 UTC)",
    )
    fig_tr.update_xaxes(dtick=1)
    st.plotly_chart(fig_tr, width="stretch")
else:
    st.info("Annual 10 m summary CSV not found.", title="Missing trend data")

st.divider()

# ---------------------------------------------------------------------------
# Section 4: Land-Cover Transition Analysis
# ---------------------------------------------------------------------------
st.subheader(f"Land-cover transition analysis ({y1} → {y2})")

tr_tabs = st.tabs(["Transition matrix (km²)", "Transition matrix (ha)", "Transition probabilities", "Ranked conversions"])
with tr_tabs[0]:
    fig_tm = px.imshow(
        tr["area_km2"],
        text_auto=".1f",
        color_continuous_scale="YlGnBu",
        labels=dict(x=f"To ({y2})", y=f"From ({y1})", color="km²"),
        aspect="auto",
    )
    apply_light_layout(fig_tm, title=f"Pixel-wise transition matrix ({y1} → {y2}, km²)", height=360)
    st.plotly_chart(fig_tm, width="stretch")
with tr_tabs[1]:
    st.dataframe(tr["area_ha"], width="stretch", alt=f"Transition matrix in hectares from {y1} to {y2}")
with tr_tabs[2]:
    st.dataframe(tr["probabilities"], width="stretch", alt=f"Transition probability matrix from {y1} to {y2}")
with tr_tabs[3]:
    ranked = tr["ranked_changes"]
    st.dataframe(
        ranked[["transition_label", "pixel_count", "area_km2", "area_ha", "pct_of_valid"]].rename(
            columns={
                "transition_label": "Conversion path",
                "pixel_count": "Pixels",
                "area_km2": "Area (km²)",
                "area_ha": "Area (ha)",
                "pct_of_valid": "% of valid area",
            }
        ),
        width="stretch",
        hide_index=True,
        alt=f"Ranked land-cover conversions from {y1} to {y2}",
    )
    st.download_button(
        label=f"Download ranked conversions CSV ({y1}_{y2})",
        data=ranked.to_csv(index=False).encode("utf-8"),
        file_name=f"azamgarh_transitions_{y1}_to_{y2}_{product}_{resolution}.csv",
        mime="text/csv",
        icon=":material/download:",
    )

# Key highlight conversions
key_paths = [
    (1, 4, "Agriculture → Built-up"),
    (1, 2, "Agriculture → Vegetation"),
    (2, 4, "Vegetation → Built-up"),
    (5, 4, "Barren → Built-up"),
    (3, 1, "Water → Agriculture"),
]
all_tr = tr["all_transitions"]
st.markdown("**Key pathway spotlight (observed pixel-by-pixel shifts):**")
kp_cols = st.columns(5)
for col, (f_id, t_id, lbl) in zip(kp_cols, key_paths):
    row = all_tr[(all_tr["from_code"] == f_id) & (all_tr["to_code"] == t_id)].iloc[0]
    with col:
        with st.container(border=True):
            st.metric(lbl, f"{float(row['area_km2']):,.2f} km²", delta=f"{float(row['area_ha']):,.0f} ha", delta_color="off")

st.info(
    "Spatial transitions reflect **observed land-cover classification differences** between the two years — "
    "they indicate **spatial association**, not proof of sole causation (e.g., spectral confusion or wet-peak seasonality "
    "can contribute to apparent transitions such as `Water → Agriculture` or rural-fringe `Built-up → Agriculture`).",
    title="Scientific interpretation note",
)

st.divider()

# ---------------------------------------------------------------------------
# Section 5: Spatial Change Detection Map
# ---------------------------------------------------------------------------
st.subheader(f"Spatial change detection map ({y1} → {y2})")

cd_mode = st.segmented_control(
    "Change map layer",
    options=["Changed vs unchanged", "Destination class (5-class palette)", "Change hotspot density (%)"],
    default="Changed vs unchanged",
    key="yc_cd_mode",
)

mc_left, mc_right = st.columns([1.8, 1.0], gap="medium")
with mc_left:
    m_cd = create_base_map(zoom=10)
    if cd_mode == "Changed vs unchanged":
        add_raster_overlay(m_cd, res["uri_binary_change"], res["bounds"], f"Changed vs Unchanged ({y1}→{y2})", opacity=0.90)
    elif cd_mode == "Destination class (5-class palette)":
        add_raster_overlay(m_cd, res["uri_to_class"], res["bounds"], f"Converted to class ({y2})", opacity=0.92)
    else:
        add_raster_overlay(m_cd, res["uri_hotspot"], res["bounds"], f"Change hotspot density ({y1}→{y2})", opacity=0.88)
    add_boundary_and_expressways(m_cd, show_boundary=True, show_expressways=show_exp)
    folium.LayerControl(collapsed=True).add_to(m_cd)
    st_folium(m_cd, height=470, width="stretch", returned_objects=[], key=f"yc_cd_map_{y1}_{y2}_{cd_mode}_{product}_{resolution}")

with mc_right:
    with st.container(border=True):
        st.markdown("**Change detection summary**")
        st.markdown(
            f"- **Period:** `{y1}` → `{y2}` (`{abs(y2 - y1)}` yr span)\n"
            f"- **Changed pixels:** `{chg_sum['changed_pixels']:,}` (`{chg_sum['changed_km2']:,.2f} km²`, `{chg_sum['changed_ha']:,.0f} ha`)\n"
            f"- **Changed share:** `{chg_sum['changed_pct']:.2f}%`\n"
            f"- **Unchanged share:** `{chg_sum['unchanged_pct']:.2f}%`"
        )
    if cd_mode == "Changed vs unchanged":
        st.markdown(
            "<div style='display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;'>"
            "<span style='display:inline-flex;align-items:center;gap:6px;background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:4px 10px;'>"
            "<span style='width:11px;height:11px;border-radius:3px;background:#E11D48;display:inline-block;'></span>"
            "<span style='font-size:0.82rem;color:#0F172A;'>Changed pixels</span></span>"
            "<span style='display:inline-flex;align-items:center;gap:6px;background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:4px 10px;'>"
            "<span style='width:11px;height:11px;border-radius:3px;background:#CBD5E1;display:inline-block;'></span>"
            "<span style='font-size:0.82rem;color:#0F172A;'>Unchanged pixels</span></span></div>",
            unsafe_allow_html=True,
        )
    elif cd_mode == "Destination class (5-class palette)":
        st.caption("Colors indicate the **destination class** in the comparison year using the locked 5-class LULC palette:")
        render_lulc_legend()
    else:
        st.caption(
            f"15×15 pixel local neighborhood density (`YlOrRd` scale: `0%` pale yellow → `{res['hotspot_vmax']:.1f}%+` deep red). "
            "Valid-pixel normalization prevents edge nodata dilution."
        )

st.divider()
with st.expander("How does pixel-by-pixel change tracking work? (Illustrative Demo — Not Actual Satellite Data)", on_change="rerun"):
    render_demo_transition_concept()

st.caption(
    ":material/info: **Period separation guarantee:** Future exploratory predictions (`2027–2030`) are intentionally excluded "
    "from this observed comparison engine. View `BAU`, `Development`, and `Conservation` scenarios separately on the "
    "**Future prediction (2027–2030)** page."
)
