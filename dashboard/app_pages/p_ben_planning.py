"""Project Impact & Benefits — Urban & Rural Planning Benefits."""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from utils.charts import apply_light_layout
from utils.data_loader import load_csv

st.caption("Settlement expansion, corridor buffer analysis, agricultural conversion awareness, and spatial planning support")

st.warning(
    "**Causality disclaimer:** Buffer-ring contrasts along the Purvanchal Expressway and Gorakhpur Link Expressway document "
    "**spatial association**, **NOT** proof of sole causation. Socio-economic livelihood impacts are sourced separately from survey literature (`REF-05`, `n=330`).",
    title="Spatial association ≠ sole causation",
)

exp_df = load_csv("data/phase7/purvanchal_expressway_buffer_analysis_10m.csv")

items = [
    ("Settlement expansion", "Monitors urban growth around Azamgarh City, tehsil headquarters, and `9,855` dispersed rural hamlets (`mean 3.78 ha`)."),
    ("Agricultural land conversion", "Flags cropland fringes experiencing conversion pressure (`68.18 km²` Very High, `422.67 km²` High exposure proxy, `2026*`)."),
    ("Spatial growth patterns", "Landscape fragmentation metrics (patch count, edge density, largest patch index `LPI = 77.64%`) quantify ribbon sprawl vs compact infill."),
    ("Development corridor analysis", "Multi-ring `0–500 m`, `500–1,000 m`, `1–2 km`, `2–5 km` vs `>5 km` control analysis using both RF classification and independent zero-ML optical `ΔNDBI`."),
    ("Planning support", "Provides transparent exploratory `2030` trade-offs (`Conservation` vs `BAU` vs `Development`) to visualize competing land-use priorities."),
]

for title, desc in items:
    with st.container(border=True):
        st.markdown(f"**{title}:** {desc}")

if not exp_df.empty:
    st.divider()
    short_r = ["0–500 m", "500–1k m", "1–2 km", "2–5 km", ">5 km ctrl"]
    x_e = short_r if len(exp_df) == 5 else exp_df["ring_label"]
    did = exp_df["built_net_delta_pp_20_25"] - exp_df["built_net_delta_pp_20_25"].iloc[-1]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=x_e, y=exp_df["built_net_delta_pp_20_25"], name="Built-up Net Δ (pp)", marker_color="#D95F59"))
    fig.add_trace(go.Bar(x=x_e, y=did, name="Difference-in-Differences (pp)", marker_color="#0D9488"))
    apply_light_layout(fig, title="Purvanchal Expressway corridor built-up association (2020 → 2025, native 10 m)", barmode="group", height=340, yaxis_title="Percentage points (pp)")
    st.plotly_chart(fig, width="stretch")
