"""
Cached, memory-safe data loaders for CSV tables, GeoJSON vectors, Markdown
reports, and downsampled WGS84 raster RGBA overlays (Streamlit 1.66+).
Never fabricates missing data — returns None or empty DataFrame cleanly.
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from PIL import Image
from rasterio.warp import Resampling, calculate_default_transform, reproject
import streamlit as st

from utils.config import (
    BOUNDARIES_DIR,
    DATA_DIR,
    LULC_CLASSES,
    PROJECT_ROOT,
    REPORTS_DIR,
    RESEARCH_DIR,
)


@st.cache_data(ttl=3600, max_entries=64, show_spinner=False)
def load_csv(rel_path: str) -> pd.DataFrame:
    """Safely load a CSV relative to PROJECT_ROOT."""
    path = PROJECT_ROOT / rel_path
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=3600, max_entries=32, show_spinner=False)
def load_json(rel_path: str) -> dict[str, Any]:
    path = PROJECT_ROOT / rel_path
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


@st.cache_data(ttl=3600, max_entries=32, show_spinner=False)
def load_markdown(rel_path: str) -> str:
    path = PROJECT_ROOT / rel_path
    if not path.exists():
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return ""


@st.cache_data(ttl=3600, max_entries=16, show_spinner=False)
def load_geojson_dict(filename: str) -> dict[str, Any] | None:
    """Load a verified GeoJSON under data/boundaries/verified_boundary_files/ as dict."""
    path = BOUNDARIES_DIR / filename
    if not path.exists():
        return None
    try:
        gdf = gpd.read_file(path)
        if gdf.crs is not None and gdf.crs.to_epsg() != 4326:
            gdf = gdf.to_crs(epsg=4326)
        return json.loads(gdf.to_json())
    except Exception:
        return None


@st.cache_data(ttl=3600, max_entries=16, show_spinner=False)
def load_geojson_path_dict(rel_path: str) -> dict[str, Any] | None:
    path = PROJECT_ROOT / rel_path
    if not path.exists():
        return None
    try:
        gdf = gpd.read_file(path)
        if gdf.crs is not None and gdf.crs.to_epsg() != 4326:
            gdf = gdf.to_crs(epsg=4326)
        return json.loads(gdf.to_json())
    except Exception:
        return None


def _reproject_to_wgs84(
    path: Path,
    resampling: Resampling = Resampling.nearest,
    max_dim: int = 680,
) -> tuple[np.ndarray, list[list[float]]] | tuple[None, None]:
    """Reproject single-band raster to EPSG:4326 capped at max_dim for crisp, fast UI."""
    if not path.exists():
        return None, None
    try:
        with rasterio.open(path) as src:
            dst_crs = "EPSG:4326"
            transform, width, height = calculate_default_transform(
                src.crs, dst_crs, src.width, src.height, *src.bounds
            )
            scale = min(1.0, max_dim / max(width, height))
            dst_w = max(1, int(round(width * scale)))
            dst_h = max(1, int(round(height * scale)))
            dst_transform, _, _ = calculate_default_transform(
                src.crs, dst_crs, src.width, src.height, *src.bounds, dst_width=dst_w, dst_height=dst_h
            )
            dst_arr = np.zeros((dst_h, dst_w), dtype=np.float32)
            nodata_val = src.nodata if src.nodata is not None else 0
            reproject(
                source=rasterio.band(src, 1),
                destination=dst_arr,
                src_transform=src.transform,
                src_crs=src.crs,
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
            return dst_arr, bounds
    except Exception:
        return None, None


@st.cache_data(ttl=3600, max_entries=48, show_spinner=False)
def load_lulc_overlay_png(
    rel_path: str,
    visible_classes: tuple[int, ...] = (1, 2, 3, 4, 5),
    max_dim: int = 680,
) -> tuple[str | None, list[list[float]] | None]:
    """Return base64 RGBA PNG data URI & [[south, west], [north, east]] bounds for Folium."""
    arr, bounds = _reproject_to_wgs84(PROJECT_ROOT / rel_path, Resampling.nearest, max_dim=max_dim)
    if arr is None or bounds is None:
        return None, None
    h, w = arr.shape
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rounded = np.where(np.isfinite(arr), np.round(arr), -1).astype(np.int32)
    for cid in visible_classes:
        mask = rounded == cid
        r, g, b = LULC_CLASSES[cid]["rgb"]  # type: ignore[misc]
        rgba[mask, 0] = r
        rgba[mask, 1] = g
        rgba[mask, 2] = b
        rgba[mask, 3] = 235
    img = Image.fromarray(rgba, mode="RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    return uri, bounds


@st.cache_data(ttl=3600, max_entries=24, show_spinner=False)
def load_continuous_overlay_png(
    rel_path: str,
    palette: str = "inferno",
    vmin: float = 0.0,
    vmax: float = 1.0,
    max_dim: int = 680,
) -> tuple[str | None, list[list[float]] | None]:
    """Return base64 RGBA PNG for continuous rasters (confidence, entropy, vulnerability)."""
    import matplotlib

    arr, bounds = _reproject_to_wgs84(PROJECT_ROOT / rel_path, Resampling.bilinear, max_dim=max_dim)
    if arr is None or bounds is None:
        return None, None
    valid = np.isfinite(arr) & (arr > -9000)
    norm = np.clip((np.nan_to_num(arr, nan=vmin) - vmin) / max(vmax - vmin, 1e-9), 0.0, 1.0)
    cmap = matplotlib.colormaps[palette]
    rgba = (cmap(norm) * 255).astype(np.uint8)
    rgba[~valid, 3] = 0
    rgba[valid, 3] = 230
    img = Image.fromarray(rgba, mode="RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    return uri, bounds


@st.cache_data(ttl=3600, max_entries=8, show_spinner=False)
def load_raster_stats(rel_path: str) -> dict[str, Any]:
    path = PROJECT_ROOT / rel_path
    if not path.exists():
        return {}
    try:
        with rasterio.open(path) as ds:
            return {
                "filename": path.name,
                "width": ds.width,
                "height": ds.height,
                "crs": str(ds.crs),
                "res_m": (round(abs(ds.res[0]), 2), round(abs(ds.res[1]), 2)),
                "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
                "dtype": ds.dtypes[0],
            }
    except Exception:
        return {}


@st.cache_data(ttl=3600, max_entries=4, show_spinner=False)
def list_downloadable_files() -> dict[str, list[dict[str, Any]]]:
    """Catalog verified CSVs, GeoTIFFs, Markdown reports, and PNG figures for Page 11."""
    catalog: dict[str, list[dict[str, Any]]] = {
        "CSV Tables": [],
        "GeoTIFF Rasters": [],
        "Markdown Reports": [],
        "Visual Figures": [],
    }
    for folder in [DATA_DIR / "inventory", DATA_DIR / "validation", DATA_DIR / "phase5",
                   DATA_DIR / "outputs" / "tables", DATA_DIR / "phase7", DATA_DIR / "phase8",
                   DATA_DIR / "phase9", RESEARCH_DIR]:
        if folder.exists():
            for p in sorted(folder.glob("*.csv")):
                catalog["CSV Tables"].append({
                    "label": f"{folder.name}/{p.name}",
                    "rel_path": str(p.relative_to(PROJECT_ROOT)).replace("\\", "/"),
                    "size_kb": round(p.stat().st_size / 1024, 1),
                })
    for folder in [DATA_DIR / "outputs" / "lulc_filtered_maps", DATA_DIR / "outputs" / "lulc_maps",
                   DATA_DIR / "outputs" / "confidence_maps", DATA_DIR / "outputs" / "change_maps",
                   DATA_DIR / "outputs" / "predicted_lulc_maps", DATA_DIR / "outputs" / "prediction_uncertainty",
                   DATA_DIR / "phase9"]:
        if folder.exists():
            for p in sorted(folder.glob("*.tif")):
                catalog["GeoTIFF Rasters"].append({
                    "label": f"{folder.name}/{p.name}",
                    "rel_path": str(p.relative_to(PROJECT_ROOT)).replace("\\", "/"),
                    "size_kb": round(p.stat().st_size / 1024, 1),
                })
    for p in sorted(REPORTS_DIR.glob("*.md")):
        catalog["Markdown Reports"].append({
            "label": p.name,
            "rel_path": str(p.relative_to(PROJECT_ROOT)).replace("\\", "/"),
            "size_kb": round(p.stat().st_size / 1024, 1),
        })
    for p in sorted((REPORTS_DIR / "figures").rglob("*.png")):
        catalog["Visual Figures"].append({
            "label": str(p.relative_to(REPORTS_DIR / "figures")).replace("\\", "/"),
            "rel_path": str(p.relative_to(PROJECT_ROOT)).replace("\\", "/"),
            "size_kb": round(p.stat().st_size / 1024, 1),
        })
    return catalog
