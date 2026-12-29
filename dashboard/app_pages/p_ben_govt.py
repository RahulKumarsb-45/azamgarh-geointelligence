"""Project Impact & Benefits — Government & Administration Benefits (Map + Chart)."""
from __future__ import annotations

import folium
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from utils.charts import apply_light_layout
from utils.data_loader import load_csv
from utils.maps import add_boundary_and_expressways, create_base_map

st.caption("District-scale maps and road-corridor evidence supporting administrative monitoring and evidence-based planning.")

exp_df = load_csv("data/phase7/purvanchal_expressway_buffer_analysis_10m.csv")

m_col, c_col = st.columns([1.25, 1.05], gap="medium")
with m_col:
    st.subheader("Azamgarh district & expressway corridor map")
    m = create_base_map(zoom=10)
    add_boundary_and_expressways(m, show_boundary=True, show_expressways=True, show_rings=True)
    folium.Marker(
        location=[26.0686, 83.1836],
        popup="Azamgarh City HQ",
        tooltip="Azamgarh City HQ",
        icon=folium.Icon(color="red", icon="info-sign"),
    ).add_to(m)
    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, height=400, width="stretch", returned_objects=[], key="bg_corridor_map")
    st.caption("Source: Verified `OSM ODbL` boundary (`4,214.8 km²`), Purvanchal Expressway & Gorakhpur Link buffer rings (`0–5 km`).")

with c_col:
    st.subheader("Built-up growth near Purvanchal Expressway")
    if not exp_df.empty:
        short_r = ["0–500 m", "500–1k m", "1–2 km", "2–5 km", ">5 km ctrl"]
        x_e = short_r if len(exp_df) == 5 else exp_df["ring_label"]
        fig = go.Figure(
            go.Bar(
                x=x_e,
                y=exp_df["built_net_delta_pp_20_25"],
                marker_color=["#E11D48", "#D97706", "#E6C453", "#0284C7", "#64748B"],
                text=[f"{v:+.2f} pp" for v in exp_df["built_net_delta_pp_20_25"]],
                textposition="outside",
                textfont=dict(color="#0F172A", size=11),
            )
        )
        apply_light_layout(fig, title="Built-up share change (2020→2025, native 10 m)", height=340, yaxis_title="Percentage points (pp)")
        st.plotly_chart(fig, width="stretch")
        st.caption("Shows **spatial association**, not proof of sole causation.")

st.divider()
st.subheader("How administration can use these insights")
items = [
    ("District land-use monitoring", "Unified `4,214.8 km²` annual baseline complementing periodic Revenue/Census records."),
    ("Settlement & corridor tracking", "Objective monitoring of built-up shifts around towns and the Purvanchal Expressway."),
    ("Water-body & pond oversight", "Supports seasonal pond/taal monitoring (`Minor Irrigation`, `Amrit Sarovar`)."),
    ("Evidence-based planning", "Downloadable GeoTIFFs, CSVs and transparent limitations ready for District Planning meetings."),
]
c1, c2 = st.columns(2, gap="medium")
for i, (t, d) in enumerate(items):
    with (c1 if i % 2 == 0 else c2):
        st.markdown(f"**{t}** — {d}")

with st.expander("Technical Details & Limitations", on_change="rerun"):
    st.markdown(
        "- Does **not** replace legal cadastral surveys (Khatauni/Bhulekh), field GPS verification, or formal EIAs.\n"
        "- Buffer-ring contrasts indicate **spatial association**, not sole causation."
    )
