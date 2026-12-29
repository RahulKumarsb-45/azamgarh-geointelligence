"""Research & Technical Insights — Limitations (Evidence Charts + Visual Summary)."""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from utils.charts import apply_light_layout
from utils.config import THEME_AMBER, THEME_EMERALD, THEME_ROSE, THEME_SKY
from utils.data_loader import load_csv
from utils.visual_diagrams import render_limitations_diagram

st.caption("Honest, evidence-backed summary of what this project can and cannot tell us.")

render_limitations_diagram()

drift = load_csv("data/outputs/tables/lulc_confidence_summary_2019_2026_10m.csv")
val_pc = load_csv("data/validation/validation_metrics_per_class.csv")

g1, g2 = st.columns(2, gap="medium")
with g1:
    st.subheader("Evidence 1: Spectral drift vs 2021")
    if not drift.empty:
        cols = [THEME_ROSE if float(v) > 0.2 else (THEME_AMBER if float(v) > 0.1 else THEME_EMERALD) for v in drift["drift_ks_vs_2021"]]
        fig = go.Figure(go.Bar(x=drift["year"], y=drift["drift_ks_vs_2021"], marker_color=cols, text=[f"{v:.3f}" for v in drift["drift_ks_vs_2021"]], textposition="outside", textfont=dict(color="#0F172A", size=10)))
        fig.add_hline(y=0.20, line_dash="dot", line_color=THEME_ROSE, annotation_text="High drift (0.20)", annotation_font_color="#BE123C")
        apply_light_layout(fig, height=310, yaxis_title="KS statistic vs 2021")
        fig.update_yaxes(range=[0, 0.58])
        st.plotly_chart(fig, width="stretch")
        st.caption("`2019` (`0.488`) and `2022` (`0.277`) show noticeable seasonal haze/shift.")

with g2:
    st.subheader("Evidence 2: 2021 vs 2020 F1-score drop")
    if not val_pc.empty:
        v21 = val_pc[val_pc["evaluation"] == "2021_val_sklearn_rf"].sort_values("class_id")
        v20 = val_pc[val_pc["evaluation"] == "2020_transfer_val_sklearn_rf"].sort_values("class_id")
        fig2 = go.Figure()
        short = [n.split("/")[0].strip() for n in v21["class_name"]]
        fig2.add_trace(go.Bar(x=short, y=v21["f1_score"], name="2021 Val", marker_color=THEME_EMERALD))
        fig2.add_trace(go.Bar(x=short, y=v20["f1_score"], name="2020 Transfer", marker_color=THEME_SKY))
        apply_light_layout(fig2, barmode="group", height=310, yaxis_title="F1-score")
        fig2.update_yaxes(range=[0.75, 1.02])
        st.plotly_chart(fig2, width="stretch")
        st.caption("Barren / Open Land drops sharpest (`0.966 → 0.858`) in cross-year testing.")

with st.expander("Technical Details — Full List of Scientific Disclosures", on_change="rerun"):
    st.markdown(
        "- **Manual HRI audit:** `0 / 100 PENDING_HUMAN_AUDIT` — consensus labels are not field-GPS ground truth.\n"
        "- **2026\\* cutoff:** Partial-year strictly through `2026-12-23 UTC` (`525` scenes).\n"
        "- **Future scenarios (2027–2030):** `Persistence_Null` led `OA/F1/κ`; `RF_CA_NetSwap` FoM = `2.04%–3.49%` (LOW).\n"
        "- **Resolution:** `10 m` native Sentinel-2 (local `50 m`/`100 m` exports) misses ponds `<10–30 m` and narrow roads `<5 m`.\n"
        "- **Causality & livelihoods:** Expressways show **spatial association**, not sole causation. No yield/income/groundwater claims are made.\n"
        "- **PDF inspection:** `21/22` publisher full-text PDFs are not bundled locally inside the workspace."
    )
