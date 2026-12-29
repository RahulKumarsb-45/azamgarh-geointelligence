"""Project Impact & Benefits — Research & Academic Benefits (Charts + Visuals)."""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from utils.charts import apply_light_layout
from utils.config import THEME_EMERALD, THEME_ROSE, THEME_SKY
from utils.data_loader import load_csv

st.caption("Real ML benchmarks, verified literature taxonomy and reproducible GIS workflows for students and researchers.")

exp_df = load_csv("data/validation/accuracy_upgrade_experiments.csv")
refs_df = load_csv("research/references.csv")

g1, g2 = st.columns([1.35, 1.0], gap="medium")
with g1:
    st.subheader("Real ML model comparison (leak-free benchmark)")
    if not exp_df.empty:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=exp_df["model"], y=exp_df["val_2021_oa_pct"], name="VAL 2021 OA (%)", marker_color=THEME_EMERALD))
        fig.add_trace(go.Bar(x=exp_df["model"], y=exp_df["val_2020_transfer_oa_pct"], name="Transfer 2020 OA (%)", marker_color=THEME_SKY))
        fig.add_hline(y=97.0, line_dash="dash", line_color=THEME_ROSE, annotation_text="Target 97%", annotation_font_color="#BE123C")
        apply_light_layout(fig, height=340, barmode="group", yaxis_title="Overall Accuracy (%)")
        fig.update_yaxes(range=[85, 100])
        st.plotly_chart(fig, width="stretch")
        st.caption("Source: 5-fold `GroupKFold(block_id)` spatial CV (`data/validation/accuracy_upgrade_experiments.csv`).")

with g2:
    st.subheader("Verified Azamgarh references (n=22)")
    if not refs_df.empty:
        vc = refs_df["category"].value_counts().sort_index()
        cat_labels = [f"Cat {c}" for c in vc.index]
        fig2 = go.Figure(
            go.Pie(
                labels=cat_labels,
                values=vc.values,
                hole=0.55,
                marker=dict(colors=["#238B57", "#D97706", "#2585D8", "#7C3AED", "#64748B", "#D95F59"], line=dict(color="#FFFFFF", width=1.5)),
                textinfo="label+value",
            )
        )
        apply_light_layout(fig2, height=340, margin=dict(l=14, r=14, t=20, b=14), showlegend=False)
        st.plotly_chart(fig2, width="stretch")
        st.caption("Strict A–F taxonomy (`Cat A`: verified journal · `B`: needs check · `C`: book ch. · `D`: conf. · `E`: govt. · `F`: preprint).")

st.divider()
st.subheader("Why this project is valuable for academic study")
c1, c2 = st.columns(2, gap="medium")
with c1:
    st.markdown(
        "- **Remote sensing:** Modern Sentinel-2 + `Cloud Score+` preprocessing and seasonal compositing.\n"
        "- **GIS hygiene:** Verified `OSM ODbL` district boundary, `EPSG:32644` projection, and buffer analysis.\n"
        "- **Machine learning:** Spatial-block validation preventing autocorrelation leakage."
    )
with c2:
    st.markdown(
        "- **Temporal analysis:** Spectral drift diagnostics (`KS`), filtering, and swap decomposition.\n"
        "- **Reproducibility:** Open Python scripts, `38/38` automated checks, and downloadable exports.\n"
        "- **Research honesty:** Transparent limitations, real validation metrics, and verified citations."
    )
