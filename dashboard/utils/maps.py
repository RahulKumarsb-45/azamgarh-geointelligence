"""
Interactive Folium map builders for AZAMGARH GEOINTELLIGENCE (Light Mode).
Uses key-free basemaps (Esri World Light Gray Canvas, OpenStreetMap, Esri World Imagery).
"""
from __future__ import annotations

import folium
from folium.plugins import Fullscreen
import streamlit as st

from utils.config import AZAMGARH_CENTER, LULC_CLASSES
from utils.data_loader import load_geojson_dict


# Azamgarh verified OSM bounding box (EPSG:4326) with clean padding so ALL borders stay visible!
AZAMGARH_BOUNDS = [[25.76, 82.65], [26.47, 83.62]]


def create_base_map(
    center: list[float] | None = None,
    zoom: int = 10,
    height_tiles: str = "Light Canvas",
    fit_district: bool = True,
) -> folium.Map:
    m = folium.Map(
        location=center or AZAMGARH_CENTER,
        zoom_start=zoom,
        tiles=None,
        control_scale=True,
        prefer_canvas=True,
    )
    if fit_district:
        m.fit_bounds(AZAMGARH_BOUNDS, padding=(12, 12))
    # Key-free, reliable light-mode-first basemaps (zero API keys, zero watermarks)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
        attr="Esri World Light Gray Canvas",
        name="Light Gray Canvas",
        overlay=False,
        control=True,
        show=(height_tiles in ("Light Canvas", "Esri Light Gray", "Light Gray Canvas")),
    ).add_to(m)
    folium.TileLayer(
        tiles="OpenStreetMap",
        name="OpenStreetMap",
        overlay=False,
        control=True,
        show=(height_tiles == "OSM"),
    ).add_to(m)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri World Imagery",
        name="Satellite Imagery",
        overlay=False,
        control=True,
        show=(height_tiles == "Satellite"),
    ).add_to(m)
    Fullscreen(position="topleft").add_to(m)
    return m


def add_boundary_and_expressways(
    m: folium.Map,
    show_boundary: bool = True,
    show_expressways: bool = True,
    show_rings: bool = False,
) -> None:
    if show_rings:
        rings = load_geojson_dict("purvanchal_corridor_rings_epsg4326.geojson")
        if rings:
            ring_cols = {"0_500m": "#E11D48", "500_1000m": "#D97706", "1000_2000m": "#CA8A04", "2000_5000m": "#0284C7"}
            def _ring_style(feat):
                rid = feat.get("properties", {}).get("ring_id", "")
                c = ring_cols.get(rid, "#64748B")
                return {"fillColor": c, "color": c, "weight": 1.2, "fillOpacity": 0.24}
            folium.GeoJson(
                rings,
                name="Expressway Buffer Rings",
                style_function=_ring_style,
                tooltip=folium.GeoJsonTooltip(
                    fields=["ring_label"],
                    aliases=["Buffer ring:"],
                    style="background-color:#FFFFFF;color:#0F172A;border:1px solid #CBD5E1;border-radius:6px;font-family:Inter,sans-serif;font-size:12px;padding:4px 8px;box-shadow:0 2px 6px rgba(15,23,42,0.12);",
                ),
            ).add_to(m)

    if show_boundary:
        bnd = load_geojson_dict("azamgarh_verified_boundary_epsg4326.geojson")
        if bnd:
            folium.GeoJson(
                bnd,
                name="Azamgarh District Boundary",
                style_function=lambda _: {"fillOpacity": 0.0, "color": "#0F172A", "weight": 2.2},
            ).add_to(m)

    if show_expressways:
        exp = load_geojson_dict("azamgarh_expressways_epsg4326.geojson")
        if exp:
            # Subtle white halo keeps expressway lines crisp on BOTH light canvas and LULC/satellite layers
            folium.GeoJson(
                exp,
                name="Expressways halo",
                control=False,
                style_function=lambda _: {"color": "#FFFFFF", "weight": 4.0, "opacity": 0.78},
            ).add_to(m)
            folium.GeoJson(
                exp,
                name="Expressways (OSM)",
                style_function=lambda _: {"color": "#0F172A", "weight": 2.1, "dashArray": "6,4", "opacity": 0.95},
            ).add_to(m)


def add_raster_overlay(
    m: folium.Map,
    uri: str | None,
    bounds: list[list[float]] | None,
    name: str,
    opacity: float = 0.85,
) -> bool:
    if not uri or not bounds:
        return False
    folium.raster_layers.ImageOverlay(
        image=uri,
        bounds=bounds,
        opacity=opacity,
        name=name,
        interactive=False,
        cross_origin=False,
        zindex=2,
    ).add_to(m)
    return True


def render_lulc_legend(active_ids: tuple[int, ...] = (1, 2, 3, 4, 5)) -> None:
    """Clean light-mode horizontal swatch legend with crisp contrast & bordered swatches."""
    items_html = []
    for cid in active_ids:
        info = LULC_CLASSES[cid]
        items_html.append(
            f"<span style='display:inline-flex;align-items:center;gap:6px;background:#FFFFFF;"
            f"border:1px solid #E2E8F0;border-radius:999px;padding:4px 10px;"
            f"box-shadow:0 1px 2px rgba(15,23,42,0.04);'>"
            f"<span style='display:inline-block;width:11px;height:11px;border-radius:3px;"
            f"background:{info['color']};border:1px solid rgba(15,23,42,0.18);flex-shrink:0;'></span>"
            f"<span style='font-size:0.82rem;font-weight:500;color:#0F172A;'>{cid}. {info['short']}</span>"
            f"</span>"
        )
    st.markdown(
        f"<div style='display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;margin-bottom:4px;'>{''.join(items_html)}</div>",
        unsafe_allow_html=True,
    )
