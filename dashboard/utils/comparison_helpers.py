"""
Cached Streamlit helpers for the Year-wise LULC Comparison page.
Bridges src/change_detection/yearwise_comparison.py with Folium and Plotly UI layers.
"""
from __future__ import annotations

import base64
import io
import sys
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
from PIL import Image
from rasterio.warp import Resampling, calculate_default_transform, reproject
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.change_detection.yearwise_comparison import (
    calculate_class_areas,
    calculate_gain_loss,
    compute_change_detection,
    compute_transition_matrix,
    load_and_check_alignment,
    resolve_raster_path,
)
from utils.config import LULC_CLASSES


def _reproject_array_to_wgs84(
    arr: np.ndarray,
    src_crs: Any,
    src_transform: Any,
    src_bounds: Any,
    resampling: Resampling = Resampling.nearest,
    max_dim: int = 700,
    nodata_val: float = 0.0,
) -> tuple[np.ndarray, list[list[float]]]:
    dst_crs = "EPSG:4326"
    height, width = arr.shape
    _, full_w, full_h = calculate_default_transform(src_crs, dst_crs, width, height, *src_bounds)
    scale = min(1.0, max_dim / max(full_w, full_h))
    dst_w = max(1, int(round(full_w * scale)))
    dst_h = max(1, int(round(full_h * scale)))
    dst_transform, _, _ = calculate_default_transform(
        src_crs, dst_crs, width, height, *src_bounds, dst_width=dst_w, dst_height=dst_h
    )
    dst = np.full((dst_h, dst_w), np.nan, dtype=np.float32)
    reproject(
        source=arr.astype(np.float32),
        destination=dst,
        src_transform=src_transform,
        src_crs=src_crs,
        dst_transform=dst_transform,
        dst_crs=dst_crs,
        src_nodata=nodata_val,
        dst_nodata=np.nan,
        resampling=resampling,
    )
    left = dst_transform.c
    top = dst_transform.f
    right = left + dst_transform.a * dst_w
    bottom = top + dst_transform.e * dst_h
    bounds = [[bottom, left], [top, right]]
    return dst, bounds


def _array_rgba_to_uri(rgba: np.ndarray) -> str:
    img = Image.fromarray(rgba, mode="RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def array_to_lulc_png(arr: np.ndarray, src_crs: Any, src_transform: Any, src_bounds: Any, max_dim: int = 700) -> tuple[str, list[list[float]]]:
    dst, bounds = _reproject_array_to_wgs84(arr, src_crs, src_transform, src_bounds, Resampling.nearest, max_dim=max_dim, nodata_val=0.0)
    rgba = np.zeros((*dst.shape, 4), dtype=np.uint8)
    rounded = np.where(np.isfinite(dst), np.round(dst), -1).astype(np.int32)
    for cid, info in LULC_CLASSES.items():
        mask = rounded == cid
        r, g, b = info["rgb"]  # type: ignore[misc]
        rgba[mask, :3] = (r, g, b)
        rgba[mask, 3] = 240
    return _array_rgba_to_uri(rgba), bounds


def array_to_binary_change_png(change_code: np.ndarray, src_crs: Any, src_transform: Any, src_bounds: Any, max_dim: int = 700) -> tuple[str, list[list[float]]]:
    dst, bounds = _reproject_array_to_wgs84(change_code, src_crs, src_transform, src_bounds, Resampling.nearest, max_dim=max_dim, nodata_val=0.0)
    rgba = np.zeros((*dst.shape, 4), dtype=np.uint8)
    rounded = np.where(np.isfinite(dst), np.round(dst), 0).astype(np.int32)
    # 1 = Unchanged (subtle light slate), 2 = Changed (crisp high-contrast teal/coral)
    rgba[rounded == 1] = (203, 213, 225, 190)   # #CBD5E1 unchanged
    rgba[rounded == 2] = (225, 29, 72, 235)     # #E11D48 changed
    return _array_rgba_to_uri(rgba), bounds


def array_to_hotspot_png(hotspot_pct: np.ndarray, src_crs: Any, src_transform: Any, src_bounds: Any, vmax: float = 40.0, max_dim: int = 700) -> tuple[str, list[list[float]]]:
    safe = np.where(np.isfinite(hotspot_pct), hotspot_pct, -9999.0).astype(np.float32)
    dst, bounds = _reproject_array_to_wgs84(safe, src_crs, src_transform, src_bounds, Resampling.bilinear, max_dim=max_dim, nodata_val=-9999.0)
    valid = np.isfinite(dst) & (dst >= 0)
    norm = np.clip(np.nan_to_num(dst, nan=0.0) / max(vmax, 1e-6), 0.0, 1.0)
    cmap = matplotlib.colormaps["YlOrRd"]
    rgba = (cmap(norm) * 255).astype(np.uint8)
    rgba[~valid, 3] = 0
    rgba[valid, 3] = 225
    return _array_rgba_to_uri(rgba), bounds


@st.cache_data(ttl=1800, max_entries=16, show_spinner=False)
def run_cached_yearwise_comparison(
    year1: int,
    year2: int,
    product: str = "filtered",
    resolution: str = "50m",
    kernel_size: int = 15,
) -> dict[str, Any]:
    """Load, validate alignment, compute full stats/transitions/change maps & PNG overlays."""
    p1 = resolve_raster_path(year1, product=product, resolution=resolution, project_root=PROJECT_ROOT)
    p2 = resolve_raster_path(year2, product=product, resolution=resolution, project_root=PROJECT_ROOT)
    arr1, arr2, valid_mask, report, geo = load_and_check_alignment(p1, p2)

    # Mask arrays to common valid pixels for identical visual extent & accounting
    m1 = np.where(valid_mask, arr1, 0).astype(np.uint8)
    m2 = np.where(valid_mask, arr2, 0).astype(np.uint8)

    area1 = calculate_class_areas(arr1, valid_mask, report.pixel_area_km2)
    area2 = calculate_class_areas(arr2, valid_mask, report.pixel_area_km2)
    gain_loss = calculate_gain_loss(area1, area2, year1, year2)
    transitions = compute_transition_matrix(arr1, arr2, valid_mask, report.pixel_area_km2)
    change = compute_change_detection(arr1, arr2, valid_mask, report.pixel_area_km2, kernel_size=kernel_size)

    uri1, bounds = array_to_lulc_png(m1, geo["crs"], geo["transform"], geo["bounds"])
    uri2, _ = array_to_lulc_png(m2, geo["crs"], geo["transform"], geo["bounds"])
    uri_bin, _ = array_to_binary_change_png(change["change_code"], geo["crs"], geo["transform"], geo["bounds"])
    uri_tocls, _ = array_to_lulc_png(change["to_class_change"], geo["crs"], geo["transform"], geo["bounds"])
    hs_vmax = float(np.nanpercentile(change["hotspot_density_pct"], 98)) if np.isfinite(change["hotspot_density_pct"]).any() else 30.0
    hs_vmax = max(10.0, round(hs_vmax, 1))
    uri_hs, _ = array_to_hotspot_png(change["hotspot_density_pct"], geo["crs"], geo["transform"], geo["bounds"], vmax=hs_vmax)

    return {
        "report": report,
        "area_t1": area1,
        "area_t2": area2,
        "gain_loss": gain_loss,
        "transitions": transitions,
        "change_summary": change["summary"],
        "hotspot_vmax": hs_vmax,
        "bounds": bounds,
        "uri_y1": uri1,
        "uri_y2": uri2,
        "uri_binary_change": uri_bin,
        "uri_to_class": uri_tocls,
        "uri_hotspot": uri_hs,
    }
