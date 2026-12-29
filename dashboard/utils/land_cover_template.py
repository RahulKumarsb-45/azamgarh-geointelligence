"""
Reusable renderer for the 5 dedicated Land Cover Analysis pages
(Agriculture, Vegetation, Water Bodies, Built-up, Barren / Open Land).

Strictly uses existing 5-class LULC schema (IDs 1..5), locked colors,
verified local GeoTIFFs, and actual annual 10 m CSV tables.
"""
from __future__ import annotations

import base64
import io
import folium
import numpy as np
import plotly.graph_objects as go
import rasterio
from PIL import Image
from rasterio.warp import Resampling, calculate_default_transform, reproject
import streamlit as st
from streamlit_folium import st_folium

from utils.charts import apply_light_layout
from utils.config import (
    ALL_OBSERVED_YEARS,
    CUTOFF_2026_UTC,
    LULC_CLASSES,
    PROJECT_ROOT,
    THEME_AMBER,
    THEME_TEXT,
)
from utils.data_loader import load_csv
from utils.maps import add_boundary_and_expressways, add_raster_overlay, create_base_map


CLASS_PROFILES: dict[int, dict[str, object]] = {
    1: {
        "icon": ":material/agriculture:",
        "spectral_indices": [
            ("NDVI (`(B8-B4)/(B8+B4)`)", "Strong seasonal rise during Rabi (Jan–Mar) and Kharif; drops sharply after harvest."),
            ("NDVI Range (`NDVI_max - NDVI_min`)", "High amplitude cleanly separates multi-crop farmland from perennial orchards/trees."),
            ("BSI & NDBI (post/zaid)", "Distinguishes dry harvested fallow soil from concrete/impervious Built-up areas."),
            ("RF Top Features", "`NDVI_min`, `post_NDVI`, `rabi_NDVI`, `rabi_B11/B12`, `zaid_BSI`."),
        ],
        "interpretation": (
            "Agriculture / Cropland forms the dominant contiguous matrix across Azamgarh's alluvial plain, "
            "persisting at **94.0%** (`2020→2025`, native 10 m). Dispersed rural hamlets and highway corridors "
            "create local edge exposure where cropland lies within `500 m` of Built-up pixels."
        ),
        "methodology": (
            "Classified using a 300-tree Random Forest trained on `ESA WorldCover v200 ∩ Google Dynamic World V1` "
            "consensus labels (`2021`, `35` seasonal Sentinel-2 features, `5×5 km` spatial-block split) with Phase 7 "
            "temporal consistency filtering."
        ),
        "limitations": [
            "Does **not** measure crop yield, soil fertility, fertilizer use, crop disease, or farm income.",
            "Agroforestry & field-boundary trees cause minor spectral mixing with **Vegetation** (`REF-06`, Kaushal et al. 2023).",
            "Post-harvest dry fallow fields can briefly resemble **Barren / Open Land** in single-date imagery.",
        ],
    },
    2: {
        "icon": ":material/park:",
        "spectral_indices": [
            ("NDVI (`post_NDVI`, `NDVI_min`)", "Perennial orchards, village groves, and tree canopies keep elevated greenness across dry seasons."),
            ("Rabi/Zaid B12 & B11 (SWIR)", "Separates moist woody canopy absorption from bare soil and senescent crops."),
            ("MNDWI & JRC Water Mask", "Distinguishes inland agroforestry/groves (`~90%`) from riparian/floodplain vegetation (`~10%`)."),
            ("RF Top Features", "`NDVI_min` (top global predictor), `post_NDVI`, `post_B12`, `zaid_NDVI`."),
        ],
        "interpretation": (
            "Vegetation includes mango/guava orchards, traditional village groves, roadside avenues, and riparian shrubs. "
            "Net area rose from `2020` to `2025` (`+12.44%`, native 10 m filtered), consistent with agroforestry expansion "
            "documented across Palhani, Bilariyaganj, Mehnagar, and Jahanaganj (`REF-06`)."
        ),
        "methodology": (
            "Same 35-feature seasonal Sentinel-2 Random Forest pipeline (`EPSG:32644`) with Phase 7 temporal filtering "
            "and `JRC/GSW1_4` occurrence cross-tabulation (Phase 9 riparian vs inland breakdown)."
        ),
        "limitations": [
            "At `10 m` Sentinel-2 resolution, sparse young orchards mix spectrally with irrigated crops.",
            "Does **not** classify individual tree species, timber volume, or biomass carbon stock directly.",
            "`2019` (`KS = 0.488`) and `2022` (`KS = 0.277`) drift can shift subtle tree-crop boundaries.",
        ],
    },
    3: {
        "icon": ":material/water_drop:",
        "spectral_indices": [
            ("MNDWI (`(B3-B11)/(B3+B11)`)", "Strongly positive over open water; suppresses Built-up noise far better than NDWI."),
            ("MNDWI Max (`MNDWI_max`)", "Captures seasonal taals, oxbow lakes, and post-monsoon inundation peaks."),
            ("JRC Global Surface Water (`occ`)", "Independent `1984–2021` occurrence benchmark (`≥20%` locked for permanent channels)."),
            ("RF Top Features", "`MNDWI_max`, `post_MNDWI`, `zaid_MNDWI`, `zaid_NDWI`."),
        ],
        "interpretation": (
            "Azamgarh's mapped surface water includes the Ghaghara (Saryu) northern boundary, Tamsa (Tons) river, "
            "seasonal wetlands/taals (e.g., Narwa Taal, `REF-11`), canals, and village ponds. Three independent sources "
            "(`RF −45.1%`, `Dynamic World −45.6%`, optical `MNDWI −49.0%`) confirm the `2020→2025` drop reflects a "
            "**return from the `2019–2021` wet peak to JRC's seasonal baseline (`42.17 km²`)**."
        ),
        "methodology": (
            "Multi-seasonal Sentinel-2 classification verified independently against `Google Dynamic World V1`, "
            "`MNDWI > 0` optical thresholding, and `JRC/GSW1_4` long-term occurrence (Phase 7)."
        ),
        "limitations": [
            "**Never** infer groundwater depletion, aquifer levels, or permanent drying solely from surface-water area.",
            "Village ponds smaller than `10–30 m` (mixed edge pixels) can be missed or underrepresented.",
            "Aquatic vegetation/algae in eutrophic ponds can confuse water with **Vegetation**.",
        ],
    },
    4: {
        "icon": ":material/location_city:",
        "spectral_indices": [
            ("NDBI (`(B11-B8)/(B11+B8)`)", "Positive over impervious concrete, brick roofs, and asphalt expressway pavements."),
            ("SWIR Bands (`B11`, `B12`)", "Strong reflectance differentiates urban cores and metal/concrete roofs from cropland."),
            ("BSI vs NDBI Contrast", "Helps separate bright dry soil/sandbars from developed settlement fabric."),
            ("Independent Optical Check", "Phase 9 `ΔNDBI` rose `+0.0193` (`500–1000 m` off Purvanchal Expressway) vs `−0.0011` control."),
        ],
        "interpretation": (
            "Built-up covers Azamgarh City, tehsil towns, dispersed rural hamlets (`purvas`), highways, and the "
            "Purvanchal & Gorakhpur Link Expressways. Inside the `0–500 m` Purvanchal Expressway ring (`2020→2025`), "
            "Built-up increased **`+7.92 pp`** (**`+9.49 pp` DiD** vs `>5 km` control), with `Barren → Built = 9.59%`."
        ),
        "methodology": (
            "Native `10 m` Sentinel-2 Random Forest + Phase 7 temporal filtering + OSM expressway buffer-ring "
            "difference-in-differences (DiD) evaluation."
        ),
        "limitations": [
            "Buffer-ring differences show **spatial association**, **not** proof of sole causation.",
            "Apparent rural-fringe net loss (`>5 km` control) reflects spectral confusion between dispersed brick hamlets and dry soil — **not** demolition.",
            "Lowest 2021 recall class (`PA = 91.2%`); bright saline (*usar*) soils can mimic Built-up brightness (`REF-08`).",
        ],
    },
    5: {
        "icon": ":material/landscape:",
        "spectral_indices": [
            ("BSI (`((B11+B4)-(B8+B2))/((B11+B4)+(B8+B2))`)", "Highlights exposed riverine sandbars, earthworks, brick kilns, and bare soil."),
            ("Visible Brightness (`B2, B3, B4`)", "High reflectance characterizes alkali/saline (*usar*) crusts documented in `REF-08`."),
            ("Low `NDVI_max`", "Separates persistently uncultivated bare patches from seasonal double-cropped farmland."),
            ("RF Top Features", "`zaid_BSI`, `post_BSI`, `post_B12`, `rabi_B11`."),
        ],
        "interpretation": (
            "Barren / Open Land represents riverine sandbars along the Ghaghara/Tamsa, saline-alkaline (*usar*) soil patches "
            "(`pH 7.6–10.1`, `EC 0.76–48.3 dS/m`, `REF-08` Singh & Prasad 2020), dry fallow, and transient construction earthworks. "
            "Along the `0–500 m` Purvanchal Expressway ring, transient construction Barren dropped from `14.13%` (`2020`) to `1.55%` (`2025`) as pavement completed."
        ),
        "methodology": (
            "Classified using seasonal Sentinel-2 spectral indices (`BSI`, `NDBI`, `NDVI`) and validated against "
            "`2021` (`PA = 97.2%`) and `2020` cross-year transfer (`PA = 81.5%`, weakest transfer class)."
        ),
        "limitations": [
            "**Weakest cross-year transfer class** in `2020` (`PA = 81.5%`, `F1 = 0.8579`) due to harvest timing & moisture shifts.",
            "Salt-affected bright *usar* patches spectrally overlap with **Built-up** concrete in single-season imagery.",
            "Does **not** measure soil chemical salinity directly — field sampling (`REF-08`) is required for soil chemistry.",
        ],
    },
}


@st.cache_data(ttl=1800, max_entries=32, show_spinner=False)
def _load_single_class_overlay(rel_path: str, class_id: int, max_dim: int = 680) -> tuple[str | None, list[list[float]] | None]:
    path = PROJECT_ROOT / rel_path
    if not path.exists():
        return None, None
    with rasterio.open(path) as src:
        dst_crs = "EPSG:4326"
        _, fw, fh = calculate_default_transform(src.crs, dst_crs, src.width, src.height, *src.bounds)
        scale = min(1.0, max_dim / max(fw, fh))
        dw, dh = max(1, int(round(fw * scale))), max(1, int(round(fh * scale)))
        dt, _, _ = calculate_default_transform(src.crs, dst_crs, src.width, src.height, *src.bounds, dst_width=dw, dst_height=dh)
        dst = np.zeros((dh, dw), dtype=np.float32)
        reproject(
            source=rasterio.band(src, 1),
            destination=dst,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=dt,
            dst_crs=dst_crs,
            src_nodata=src.nodata if src.nodata is not None else 0,
            dst_nodata=np.nan,
            resampling=Resampling.nearest,
        )
        left, top = dt.c, dt.f
        right = left + dt.a * dw
        bottom = top + dt.e * dh
        bounds = [[bottom, left], [top, right]]

    r, g, b = LULC_CLASSES[class_id]["rgb"]  # type: ignore[misc]
    rgba = np.zeros((*dst.shape, 4), dtype=np.uint8)
    valid = np.isfinite(dst) & (dst >= 1) & (dst <= 5)
    target = np.round(np.nan_to_num(dst, nan=-1)) == class_id
    # Muted neutral slate for non-target valid district pixels
    rgba[valid & ~target] = (226, 232, 240, 155)
    # Vivid locked color for target class
    rgba[target] = (r, g, b, 245)
    img = Image.fromarray(rgba, mode="RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii"), bounds


@st.cache_data(ttl=1800, max_entries=16, show_spinner=False)
def _load_class_gain_loss_overlay(class_id: int, is_filt: bool = True, max_dim: int = 600) -> tuple[str | None, list[list[float]] | None]:
    """Compute real 2020 -> 2025 gain (green), loss (red), persistence (class color) map."""
    sub = "data/outputs/lulc_filtered_maps" if is_filt else "data/outputs/lulc_maps"
    pre = "azamgarh_lulc_filt_" if is_filt else "azamgarh_lulc_"
    p20 = PROJECT_ROOT / f"{sub}/{pre}2020_50m_aligned.tif"
    p25 = PROJECT_ROOT / f"{sub}/{pre}2025_50m_aligned.tif"
    if not p20.exists() or not p25.exists():
        return None, None
    with rasterio.open(p20) as s1, rasterio.open(p25) as s2:
        a1, a2 = s1.read(1), s2.read(1)
        dst_crs = "EPSG:4326"
        _, fw, fh = calculate_default_transform(s1.crs, dst_crs, s1.width, s1.height, *s1.bounds)
        scale = min(1.0, max_dim / max(fw, fh))
        dw, dh = max(1, int(round(fw * scale))), max(1, int(round(fh * scale)))
        dt, _, _ = calculate_default_transform(s1.crs, dst_crs, s1.width, s1.height, *s1.bounds, dst_width=dw, dst_height=dh)
        d1 = np.zeros((dh, dw), dtype=np.float32)
        d2 = np.zeros((dh, dw), dtype=np.float32)
        reproject(a1.astype(np.float32), d1, src_transform=s1.transform, src_crs=s1.crs, dst_transform=dt, dst_crs=dst_crs, src_nodata=0, dst_nodata=np.nan, resampling=Resampling.nearest)
        reproject(a2.astype(np.float32), d2, src_transform=s2.transform, src_crs=s2.crs, dst_transform=dt, dst_crs=dst_crs, src_nodata=0, dst_nodata=np.nan, resampling=Resampling.nearest)
        left, top = dt.c, dt.f
        bounds = [[top + dt.e * dh, left], [top, left + dt.a * dw]]
    valid = np.isfinite(d1) & np.isfinite(d2) & (d1 >= 1) & (d2 >= 1)
    c1 = np.round(np.nan_to_num(d1, nan=-1)) == class_id
    c2 = np.round(np.nan_to_num(d2, nan=-1)) == class_id
    rgba = np.zeros((dh, dw, 4), dtype=np.uint8)
    rgba[valid & ~(c1 | c2)] = (241, 245, 249, 130)  # muted other
    rgba[valid & (c1 & c2)] = (148, 163, 184, 210)     # persistent
    rgba[valid & (~c1 & c2)] = (16, 185, 129, 245)     # gained (#10B981)
    rgba[valid & (c1 & ~c2)] = (225, 29, 72, 245)      # lost (#E11D48)
    img = Image.fromarray(rgba, mode="RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii"), bounds


def render_land_cover_page(class_id: int) -> None:
    info = LULC_CLASSES[class_id]
    prof = CLASS_PROFILES[class_id]
    cname = str(info["name"])
    cshort = str(info["short"])
    ccolor = str(info["color"])

    st.caption(
        f"Dedicated class analysis · **Class {class_id}: {cname}** (`{ccolor}`) · "
        f"{info['desc']}"
    )

    filt_df = load_csv("data/phase7/filtered_area_comparison_km2_10m.csv")
    raw_df = load_csv("data/outputs/tables/lulc_area_comparison_km2_10m.csv")
    tm_df = load_csv("data/phase7/transition_matrix_filt_2020_2025_km2.csv")

    c_yr, c_prod, c_exp = st.columns([1.2, 1.1, 0.9], vertical_alignment="bottom")
    with c_yr:
        year = st.select_slider("Observed year", options=ALL_OBSERVED_YEARS, value=2025, key=f"lc{class_id}_year")
    with c_prod:
        prod = st.segmented_control("Product", ["Filtered (Phase 7)", "Raw (Phase 6)"], default="Filtered (Phase 7)", key=f"lc{class_id}_prod")
    with c_exp:
        show_exp = st.toggle("Show expressways", value=True, key=f"lc{class_id}_exp")

    is_filt = prod == "Filtered (Phase 7)"
    df_use = filt_df if is_filt else raw_df
    tot_col = "Total_km2" if is_filt else "Total_Classified_km2"

    if year == 2026:
        st.warning(f"Showing **partial-year 2026\\*** observations strictly through **`{CUTOFF_2026_UTC}`**.", title="2026* partial coverage")
    elif year in (2019, 2022):
        st.info(f"**{year}** exhibits elevated spectral drift vs 2021 baseline (`KS = {'0.488' if year == 2019 else '0.277'}`).", title="Temporal drift note")

    # KPIs
    area_km2, area_ha, pct, delta_20_25 = 0.0, 0.0, 0.0, 0.0
    if not df_use.empty and (df_use["year"] == year).any():
        row = df_use[df_use["year"] == year].iloc[0]
        area_km2 = float(row[cname])
        area_ha = area_km2 * 100.0
        tot = float(row[tot_col])
        pct = (area_km2 / tot * 100.0) if tot > 0 else 0.0
        if (df_use["year"] == 2020).any() and (df_use["year"] == 2025).any():
            a20 = float(df_use[df_use["year"] == 2020].iloc[0][cname])
            a25 = float(df_use[df_use["year"] == 2025].iloc[0][cname])
            delta_20_25 = a25 - a20

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        with st.container(border=True):
            st.metric(f"{cshort} area ({year})", f"{area_km2:,.2f} km²")
    with k2:
        with st.container(border=True):
            st.metric("Area in hectares", f"{area_ha:,.0f} ha")
    with k3:
        with st.container(border=True):
            st.metric("Share of valid area", f"{pct:.2f}%")
    with k4:
        with st.container(border=True):
            st.metric("Net Δ (2020 → 2025)", f"{delta_20_25:+.2f} km²", delta="Filtered 10 m" if is_filt else "Raw 10 m", delta_color="normal" if delta_20_25 >= 0 else "inverse")

    st.divider()

    # Dedicated highlighted class map + historical trend
    m_col, t_col = st.columns([1.25, 1.05], gap="medium")
    with m_col:
        st.subheader(f"{cshort} distribution map ({year})")
        tif_rel = (
            f"data/outputs/lulc_filtered_maps/azamgarh_lulc_filt_{year}_50m_aligned.tif"
            if is_filt
            else f"data/outputs/lulc_maps/azamgarh_lulc_{year}_50m_aligned.tif"
        )
        uri, bounds = _load_single_class_overlay(tif_rel, class_id)
        m = create_base_map(zoom=10)
        add_raster_overlay(m, uri, bounds, f"{cshort} ({year})", opacity=0.92)
        add_boundary_and_expressways(m, show_boundary=True, show_expressways=show_exp)
        folium.LayerControl(collapsed=True).add_to(m)
        st_folium(m, height=450, width="stretch", returned_objects=[], key=f"lc{class_id}_map_{year}_{is_filt}")
        st.markdown(
            f"<div style='display:flex;gap:10px;margin-top:6px;'>"
            f"<span style='display:inline-flex;align-items:center;gap:6px;background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;'>"
            f"<span style='width:11px;height:11px;border-radius:3px;background:{ccolor};border:1px solid rgba(15,23,42,0.18);display:inline-block;'></span>"
            f"<span style='font-size:0.82rem;color:#0F172A;'>{class_id}. {cname}</span></span>"
            f"<span style='display:inline-flex;align-items:center;gap:6px;background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;'>"
            f"<span style='width:11px;height:11px;border-radius:3px;background:#E2E8F0;display:inline-block;'></span>"
            f"<span style='font-size:0.82rem;color:#64748B;'>Other classes (muted)</span></span></div>",
            unsafe_allow_html=True,
        )

    with t_col:
        st.subheader("Year-wise trend (2019–2026*)")
        if not df_use.empty and cname in df_use.columns:
            fig = go.Figure(
                go.Scatter(
                    x=df_use["year"],
                    y=df_use[cname],
                    mode="lines+markers",
                    name=cshort,
                    line=dict(color=ccolor, width=3.0),
                    marker=dict(size=8, color=ccolor, line=dict(color="#FFFFFF", width=1.5)),
                    fill="tozeroy",
                    fillcolor=f"rgba({info['rgb'][0]},{info['rgb'][1]},{info['rgb'][2]},0.14)",  # type: ignore[index]
                    hovertemplate=f"<b>{cname}</b><br>Year: %{{x}}<br>%{{y:,.2f}} km²<extra></extra>",
                )
            )
            fig.add_vline(x=2026, line_dash="dot", line_color=THEME_AMBER, annotation_text="2026* partial", annotation_font_color="#B45309")
            apply_light_layout(fig, title=f"{cshort} annual area (native 10 m)", height=310, yaxis_title="Area (km²)", xaxis_title="Year")
            fig.update_xaxes(dtick=1)
            st.plotly_chart(fig, width="stretch")

        with st.container(border=True):
            st.markdown("**Practical interpretation**")
            st.markdown(str(prof["interpretation"]))

    st.divider()

    # Observed changes map (real 2020->2025 gain/loss!) + transitions bar chart
    st.subheader(f"Where did {cshort} gain or lose? (2020 → 2025 real change map)")
    cm_col, tr_col = st.columns([1.25, 1.05], gap="medium")
    with cm_col:
        ug, bg = _load_class_gain_loss_overlay(class_id, is_filt=is_filt)
        mg = create_base_map(zoom=10)
        add_raster_overlay(mg, ug, bg, f"{cshort} Gain/Loss (2020→2025)", opacity=0.92)
        add_boundary_and_expressways(mg, show_boundary=True, show_expressways=show_exp)
        folium.LayerControl(collapsed=True).add_to(mg)
        st_folium(mg, height=400, width="stretch", returned_objects=[], key=f"lc{class_id}_chgmap_{is_filt}")
        st.markdown(
            "<div style='display:flex;flex-wrap:wrap;gap:8px;margin-top:6px;'>"
            "<span style='display:inline-flex;align-items:center;gap:5px;background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;color:#0F172A;'>"
            "<span style='width:10px;height:10px;border-radius:3px;background:#10B981;display:inline-block;'></span>Gained</span>"
            "<span style='display:inline-flex;align-items:center;gap:5px;background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;color:#0F172A;'>"
            "<span style='width:10px;height:10px;border-radius:3px;background:#E11D48;display:inline-block;'></span>Lost</span>"
            "<span style='display:inline-flex;align-items:center;gap:5px;background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;color:#0F172A;'>"
            "<span style='width:10px;height:10px;border-radius:3px;background:#94A3B8;display:inline-block;'></span>Unchanged</span></div>",
            unsafe_allow_html=True,
        )
        st.caption("Source: Real aligned 50 m Sentinel-2 classifications (`2020` vs `2025`, `EPSG:32644`).")

    with tr_col:
        if not tm_df.empty:
            idx_col = tm_df.columns[0]
            tm_idx = tm_df.set_index(idx_col)
            if cname in tm_idx.index and cname in tm_idx.columns:
                out_flows = tm_idx.loc[cname].drop(labels=[cname], errors="ignore").sort_values(ascending=False)
                in_flows = tm_idx[cname].drop(labels=[cname], errors="ignore").sort_values(ascending=False)
                labels_o = [k.split("/")[0].strip() for k in out_flows.index]
                fig_fl = go.Figure()
                fig_fl.add_trace(go.Bar(x=labels_o, y=in_flows.reindex(out_flows.index).values, name=f"Gained into {cshort}", marker_color="#10B981"))
                fig_fl.add_trace(go.Bar(x=labels_o, y=-out_flows.values, name=f"Lost from {cshort}", marker_color="#E11D48"))
                fig_fl.add_hline(y=0, line_color="#64748B", line_width=1)
                apply_light_layout(fig_fl, title=f"Class swaps with {cshort} (2020→2025, km²)", barmode="relative", height=360, yaxis_title="km² (+Gain / −Loss)")
                st.plotly_chart(fig_fl, width="stretch")
                st.caption("Source: Native 10 m filtered transition matrix (`data/phase7/transition_matrix_filt_2020_2025_km2.csv`).")

    # Technical Details cleanly tucked inside optional expander
    with st.expander("Technical Details — Spectral Indices, Methodology & Limitations", on_change="rerun"):
        c_left, c_right = st.columns(2, gap="medium")
        with c_left:
            st.markdown("**Spectral indices & RF features:**")
            for idx_name, idx_desc in prof["spectral_indices"]:  # type: ignore[attr-defined]
                st.markdown(f"- **{idx_name}:** {idx_desc}")
            st.markdown(f"**Methodology:** {prof['methodology']}")
        with c_right:
            st.markdown("**Limitations & caveats:**")
            for lim in prof["limitations"]:  # type: ignore[attr-defined]
                st.markdown(f"- {lim}")
