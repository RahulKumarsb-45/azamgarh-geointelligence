"""Page 10 — Accuracy & Validation: Confusion matrices, metrics, drift, HRI audit, hindcast."""
from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.charts import apply_light_layout
from utils.config import THEME_AMBER, THEME_EMERALD, THEME_ROSE, THEME_SKY
from utils.data_loader import load_csv

st.error(
    "**MANUAL HUMAN HRI AUDIT PENDING: `0 / 100` VERIFIED.** "
    "All classification validation metrics below compare Random Forest against **ESA WorldCover v200 ∩ Google Dynamic World V1 consensus labels** — **NOT field-GPS ground truth**.",
    title="Mandatory ground-truth disclosure",
)

val_sum = load_csv("data/validation/validation_metrics_summary.csv")
val_pc = load_csv("data/validation/validation_metrics_per_class.csv")
cm21 = load_csv("data/validation/confusion_matrix_2021_val_gee_smilerf_10m.csv")
cm20 = load_csv("data/validation/confusion_matrix_2020_transfer_val_sklearn_rf.csv")
drift = load_csv("data/outputs/tables/lulc_confidence_summary_2019_2026_10m.csv")
hc = load_csv("data/phase8/hindcast_summary_metrics.csv")
blk = load_csv("data/phase5/spatial_block_uncertainty.csv")
hri = load_csv("data/phase5/manual_hri_audit_results.csv")

k1, k2, k3, k4 = st.columns(4)
with k1:
    with st.container(border=True):
        st.metric("2021 Val OA (10 m GEE)", "94.24%", delta="κ = 0.9280 · F1 = 0.9424", delta_color="normal")
with k2:
    with st.container(border=True):
        st.metric("2020 Transfer OA", "91.70%", delta="Barren recall: 81.5%", delta_color="off")
with k3:
    with st.container(border=True):
        st.metric("Phase 8 best FoM", "3.49%", delta="Persistence beat OA/F1/κ", delta_color="off")
with k4:
    with st.container(border=True):
        n_ver = int(hri["manual_hri_verified"].sum()) if (not hri.empty and "manual_hri_verified" in hri.columns) else 0
        st.metric("Manual HRI audit", f"{n_ver} / 100", delta="PENDING_HUMAN_AUDIT", delta_color="off")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Phase 4 classification",
    "Temporal drift & spatial uncertainty",
    "Phase 8 hindcast validation",
    "HRI audit queue",
    "97% target benchmark",
])

with tab1:
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.subheader("2021 independent spatial-block val (GEE 10 m)")
        if not cm21.empty:
            m_df = cm21.set_index(cm21.columns[0])
            m_df.index.name = "Reference"
            fig = px.imshow(m_df, text_auto=True, color_continuous_scale="Tealgrn", aspect="auto")
            apply_light_layout(fig, height=340)
            st.plotly_chart(fig, width="stretch")
    with c2:
        st.subheader("2020 cross-year transfer val (sklearn)")
        if not cm20.empty:
            m_df2 = cm20.set_index(cm20.columns[0])
            m_df2.index.name = "Reference"
            fig2 = px.imshow(m_df2, text_auto=True, color_continuous_scale="YlOrRd", aspect="auto")
            apply_light_layout(fig2, height=340)
            st.plotly_chart(fig2, width="stretch")

    if not val_sum.empty:
        st.markdown("**Validation summary table**")
        st.dataframe(val_sum, width="stretch", hide_index=True, alt="Phase 4 validation summary")
    if not val_pc.empty:
        st.markdown("**Per-class Producer's Accuracy, User's Accuracy & F1**")
        st.dataframe(val_pc, width="stretch", hide_index=True, alt="Per-class validation metrics")

with tab2:
    d1, d2 = st.columns(2, gap="medium")
    with d1:
        st.subheader("Temporal covariate drift (KS vs 2021)")
        if not drift.empty:
            colors = [THEME_ROSE if float(v) > 0.2 else (THEME_AMBER if float(v) > 0.1 else THEME_EMERALD) for v in drift["drift_ks_vs_2021"]]
            fig = go.Figure(go.Bar(x=drift["year"], y=drift["drift_ks_vs_2021"], marker_color=colors, text=[f"{v:.3f}" for v in drift["drift_ks_vs_2021"]], textposition="outside", textfont=dict(color="#0F172A", size=11)))
            fig.add_hline(y=0.20, line_dash="dot", line_color=THEME_ROSE, annotation_text="High drift (0.20)", annotation_font_color="#BE123C")
            apply_light_layout(fig, height=340, yaxis_title="KS statistic vs 2021")
            fig.update_yaxes(range=[0, 0.58])
            st.plotly_chart(fig, width="stretch")
    with d2:
        st.subheader("Validation block reliability tiers (n=62)")
        if not blk.empty:
            vc = blk["reliability_tier"].value_counts()
            fig2 = go.Figure(go.Bar(x=vc.index.tolist(), y=vc.values.tolist(), marker_color=[THEME_EMERALD, THEME_AMBER, THEME_ROSE], text=vc.values.tolist(), textposition="outside", textfont=dict(color="#0F172A", size=11)))
            apply_light_layout(fig2, height=340, yaxis_title="Spatial blocks (5×5 km)")
            st.plotly_chart(fig2, width="stretch")
    st.caption("Calibration metrics (Phase 5): 2021 ECE = `0.0378`, Brier = `0.0840`; 2020 ECE = `0.0403`, Brier = `0.1345`.")

with tab3:
    st.warning(
        "**Persistence_Null outperformed all transition models on OA, Macro-F1, and Kappa across W1, W2, and W3.** "
        "`RF_CA_NetSwap` achieved the highest FoM on all 3 windows (`2.04%–3.49%`), yet absolute FoM remains **LOW**.",
        title="Hindcast honesty verdict",
    )
    if not hc.empty:
        win = st.segmented_control("Hindcast window", options=sorted(hc["window"].unique()), default="W2_2020_2023_to_2025", key="p10_win")
        sub = hc[hc["window"] == win]
        fig = go.Figure()
        fig.add_trace(go.Bar(x=sub["model"], y=sub["figure_of_merit_pct"], name="FoM (%)", marker_color=THEME_EMERALD))
        fig.add_trace(go.Bar(x=sub["model"], y=sub["new_built_fom_pct"], name="NewBuilt FoM (%)", marker_color=THEME_AMBER))
        apply_light_layout(fig, title=f"Change allocation skill — {win}", barmode="group", height=340, yaxis_title="%")
        st.plotly_chart(fig, width="stretch")
        st.dataframe(hc, width="stretch", hide_index=True, alt="Multi-window hindcast summary")

with tab4:
    st.caption("Interactive human audit tool is archived at `reports/figures/phase5/hri_audit_workbench.html`. All 100 rows remain `PENDING_HUMAN_AUDIT`.")
    if not hri.empty:
        st.dataframe(hri[["sample_id", "lat", "lon", "block_id", "class_name", "rf_pred_name", "rf_max_prob", "audit_status"]], width="stretch", hide_index=True, alt="Pending 100-point manual HRI audit table")

with tab5:
    exp_df = load_csv("data/validation/accuracy_upgrade_experiments.csv")
    pc_up = load_csv("data/validation/accuracy_upgrade_best_per_class.csv")
    st.warning(
        "**Honest 97% target check:** Best spatially independent CV model (`SoftVote_Ensemble_Eng`, 66 engineered seasonal Sentinel-2 features) "
        "achieved **`95.52%` OA** (`κ = 0.9440`) on untouched `2021` spatial blocks (`+1.20 pp` vs baseline) and **`92.60%` OA** (`+1.40 pp`) "
        "on independent `2020` cross-year transfer — **`1.48 pp` below the 97% target** due to agroforestry/cropland mixing, bright *usar* saline soils, "
        "and absence of field-GPS polygons. **No result was hardcoded or tuned on the test set.**",
        title="97% target NOT achieved — reporting actual validated score",
    )
    if not exp_df.empty:
        fig_up = go.Figure()
        fig_up.add_trace(go.Bar(x=exp_df["model"], y=exp_df["val_2021_oa_pct"], name="VAL 2021 OA (%)", marker_color=THEME_EMERALD))
        fig_up.add_trace(go.Bar(x=exp_df["model"], y=exp_df["val_2020_transfer_oa_pct"], name="Transfer 2020 OA (%)", marker_color=THEME_SKY))
        fig_up.add_hline(y=97.0, line_dash="dash", line_color=THEME_ROSE, annotation_text="Target 97%", annotation_font_color="#BE123C")
        apply_light_layout(fig_up, title="Leak-free accuracy benchmark (GroupKFold spatial CV selection)", barmode="group", height=350, yaxis_title="Overall Accuracy (%)")
        fig_up.update_yaxes(range=[85, 100])
        st.plotly_chart(fig_up, width="stretch")
        st.dataframe(exp_df, width="stretch", hide_index=True, alt="Accuracy improvement benchmark table")
    if not pc_up.empty:
        st.markdown("**Best CV model (`SoftVote_Ensemble_Eng`) per-class Precision, Recall & F1:**")
        st.dataframe(pc_up, width="stretch", hide_index=True, alt="Per-class metrics for best ensemble model")
