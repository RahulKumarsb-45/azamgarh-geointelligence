"""
Interactive Folium map builders for AZAMGARH GEOINTELLIGENCE.
Uses key-free basemaps (Esri World Dark Gray, Esri World Imagery, OpenStreetMap).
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
    height_tiles: str = "Esri Dark Gray",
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
    # Key-free, reliable basemaps
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
        attr="Esri World Dark Gray",
        name="Dark Gray Canvas",
        overlay=False,
        control=True,
        show=(height_tiles == "Esri Dark Gray"),
    ).add_to(m)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri World Imagery",
        name="Satellite Imagery",
        overlay=False,
        control=True,
        show=(height_tiles == "Satellite"),
    ).add_to(m)
    folium.TileLayer(
        tiles="OpenStreetMap",
        name="OpenStreetMap",
        overlay=False,
        control=True,
        show=(height_tiles == "OSM"),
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
            ring_cols = {"0_500m": "#F43F5E", "500_1000m": "#F59E0B", "1000_2000m": "#EAB308", "2000_5000m": "#38BDF8"}
            def _ring_style(feat):
                rid = feat.get("properties", {}).get("ring_id", "")
                c = ring_cols.get(rid, "#64748B")
                return {"fillColor": c, "color": c, "weight": 1.0, "fillOpacity": 0.22}
            folium.GeoJson(
                rings,
                name="Expressway Buffer Rings",
                style_function=_ring_style,
                tooltip=folium.GeoJsonTooltip(fields=["ring_label"], aliases=["Buffer ring:"]),
            ).add_to(m)

    if show_boundary:
        bnd = load_geojson_dict("azamgarh_verified_boundary_epsg4326.geojson")
        if bnd:
            folium.GeoJson(
                bnd,
                name="Azamgarh District Boundary",
                style_function=lambda _: {"fillOpacity": 0.0, "color": "#E2E8F0", "weight": 2.0},
            ).add_to(m)

    if show_expressways:
        exp = load_geojson_dict("azamgarh_expressways_epsg4326.geojson")
        if exp:
            folium.GeoJson(
                exp,
                name="Expressways (OSM)",
                style_function=lambda _: {"color": "#F8FAFC", "weight": 2.0, "dashArray": "5,4", "opacity": 0.9},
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
    """Native clean horizontal pill/swatch legend using Streamlit columns/markdown."""
    cols = st.columns(len(active_ids))
    for col, cid in zip(cols, active_ids):
        info = LULC_CLASSES[cid]
        col.markdown(
            f"<span style='display:inline-block;width:11px;height:11px;border-radius:3px;"
            f"background:{info['color']};margin-right:6px;vertical-align:middle;'></span>"
            f"<span style='font-size:0.84rem;color:#E2E8F0;'>{cid}. {info['short']}</span>",
            unsafe_allow_html=True,
        )
