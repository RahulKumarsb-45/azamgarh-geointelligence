"""Page 2 — Study Area: Official boundary verification, OSM expressways, GIS metadata."""
from __future__ import annotations

import folium
import streamlit as st
from streamlit_folium import st_folium

from utils.data_loader import load_csv, load_json
from utils.maps import add_boundary_and_expressways, create_base_map

st.caption("Authoritative boundary verification, coordinate reference system, and expressway vector geometry")

bnd_csv = load_csv("data/boundaries/verified_boundary_files/boundary_comparison_summary.csv")
bnd_meta = load_json("data/boundaries/verified_boundary_files/boundary_comparison_metrics.json")

k1, k2, k3, k4 = st.columns(4)
with k1:
    with st.container(border=True):
        st.metric("Selected boundary", "OSM ODbL", delta="relation/1959868", delta_color="off")
with k2:
    with st.container(border=True):
        st.metric("Geodesic area", "4,214.8 km²", delta="EPSG:32644: 4,215.9 km²", delta_color="off")
with k3:
    with st.container(border=True):
        st.metric("GAUL 2025 IoU", "0.9920", delta="33.8 km² symdiff", delta_color="normal")
with k4:
    with st.container(border=True):
        st.metric("Purvanchal Expwy", "~75.7 km", delta="+17.2 km Gorakhpur Link", delta_color="off")

st.divider()

col_map, col_ctrl = st.columns([1.85, 1.0], gap="medium")
with col_ctrl:
    st.subheader("Vector layers")
    base = st.segmented_control("Basemap", ["Esri Dark Gray", "Satellite", "OSM"], default="Esri Dark Gray", key="sa_base")
    show_bnd = st.toggle("District boundary (OSM)", value=True, key="sa_bnd")
    show_exp = st.toggle("Expressway centerlines", value=True, key="sa_exp")
    show_rings = st.toggle("Purvanchal buffer rings (0–5 km)", value=True, key="sa_rings")

    with st.container(border=True):
        st.markdown("**Administrative & CRS metadata**")
        st.markdown(
            "- **District:** Azamgarh, Uttar Pradesh, India\n"
            "- **HQ Center:** `26.0686°N, 83.1836°E`\n"
            "- **Working CRS:** `EPSG:32644` (WGS 84 / UTM Zone 44N, +0.0265% area distortion)\n"
            "- **Official ref area:** `~4,054 km²` (Census 2011; boundary never artificially forced)\n"
            "- **Vertices / topology:** `6,493` vertices · valid single polygon\n"
            "- **Rejected legacy:** `FAO/GAUL/2015` (`3,896.6 km²`, IoU `0.8697`, `565.2 km²` error)"
        )

with col_map:
    m = create_base_map(zoom=10, height_tiles=base or "Esri Dark Gray")
    add_boundary_and_expressways(m, show_boundary=show_bnd, show_expressways=show_exp, show_rings=show_rings)
    folium.Marker(
        location=[26.0686, 83.1836],
        popup="Azamgarh City (District HQ)",
        tooltip="Azamgarh City",
        icon=folium.Icon(color="red", icon="info-sign"),
    ).add_to(m)
    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, height=520, width="stretch", returned_objects=[], key="sa_map")

st.divider()
st.subheader("Boundary source comparison table")
if not bnd_csv.empty:
    st.dataframe(bnd_csv, width="stretch", hide_index=True, alt="Boundary comparison metrics")
else:
    st.info("Boundary comparison CSV not found.", title="No data")

if bnd_meta:
    with st.expander("View raw boundary verification JSON", on_change="rerun"):
        st.json(bnd_meta)
