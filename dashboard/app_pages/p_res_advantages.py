"""Research & Technical Insights — Project Advantages (Visual Chart + Clean Grid)."""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from utils.charts import apply_light_layout
from utils.data_loader import list_downloadable_files

st.caption("What AZAMGARH GEOINTELLIGENCE delivers in practice — verified open outputs and who benefits.")

catalog = list_downloadable_files()
counts = {
    "CSV Tables": len(catalog.get("CSV Tables", [])),
    "GeoTIFF Rasters": len(catalog.get("GeoTIFF Rasters", [])),
    "Markdown Reports": len(catalog.get("Markdown Reports", [])),
    "Visual Figures": len(catalog.get("Visual Figures", [])),
    "Dashboard Pages": 27,
    "Verified Refs": 26,
}

fig = go.Figure(
    go.Bar(
        x=list(counts.keys()),
        y=list(counts.values()),
        marker_color=["#0D9488", "#2585D8", "#238B57", "#E6C453", "#D95F59", "#64748B"],
        text=[str(v) for v in counts.values()],
        textposition="outside",
        textfont=dict(color="#0F172A", size=12),
    )
)
apply_light_layout(fig, title="Verified reproducible assets included in this platform", height=320, yaxis_title="Count")
fig.update_yaxes(range=[0, max(counts.values()) * 1.18])
st.plotly_chart(fig, width="stretch")

st.divider()
st.subheader("Core strengths at a glance")
pts = [
    ("Multi-year whole-district view", "7 full years (`2019–2025`) + partial `2026*` across `4,214.8 km²` — not just a city snapshot."),
    ("Standardized 5-class palette", "Same consistent colors for Agriculture, Vegetation, Water, Built-up and Barren on every page."),
    ("Real side-by-side & swipe comparison", "Compare any two actual observed years with verified common valid-pixel accounting."),
    ("Pixel-level transitions & hotspots", "Exact `km²`/`ha` transition matrices + edge-safe change hotspot density maps."),
    ("Honest accuracy & validation", "Spatial-block testing, cross-year transfer (`2020`), drift checks & `0/100` HRI disclosure."),
    ("Exploratory 2027–2030 scenarios", "3 zero-ratchet 'what-if' paths kept strictly separate from actual satellite maps."),
]
c1, c2 = st.columns(2, gap="medium")
for i, (t, d) in enumerate(pts):
    with (c1 if i % 2 == 0 else c2):
        st.markdown(f"**{t}** — {d}")
