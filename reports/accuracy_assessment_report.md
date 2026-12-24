# Accuracy Assessment & Manual HRI Audit Report (Phase 5)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Date:** 2026-12-24  
**Scope:** Independent evaluation of the Phase 4 Random Forest (`n_estimators=300`, 35 Sentinel-2 native 10 m features) **without modifying any Phase 4 reference datasets**.

---

## 1. Manual 100-Point HRI Audit Status (Strict Honesty Disclosure)

- **File:** [manual_hri_audit_results.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase5/manual_hri_audit_results.csv) (**100** stratified validation points; **20 per class**)
- **Interactive Workbench:** [hri_audit_workbench.html](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase5/hri_audit_workbench.html) (Esri World Imagery @ zoom 18 + Google Maps & Esri Wayback links + one-click CSV export)
- **Current Status:** **`PENDING_HUMAN_AUDIT` — `0 / 100` human-verified.**
  - All `human_verified_label` fields are intentionally **blank** and `manual_hri_verified = False`.
  - **Zero human labels were fabricated or guessed by automation.**
- **What Remains for Human Completion:** Open `hri_audit_workbench.html` in a browser, visually inspect each of the 100 points against 2021 high-resolution satellite imagery (prefer Esri Wayback 2021 snapshot to avoid post-2021 change mismatch!), assign labels `1–5` (or `9 = Ambiguous`), click **Export Completed Audit CSV**, and run Olofsson et al. (2014) area-adjusted accuracy & 95% confidence intervals once Phase 6 produces actual map class areas.

---

## 2. Consensus-Benchmark Validation & Probability Calibration

> **Caveat:** Metrics below measure agreement with **independent multi-product consensus (`ESA WorldCover ∩ Google Dynamic World V1`)**, **NOT** human field-verified ground truth.

| Metric | 2021 Independent Val (`n=1,250`) | 2020 Cross-Year Transfer (`n=1,000`) | Interpretation |
|---|---:|---:|---|
| **Agreement vs Consensus (OA)** | **94.24%** | **91.70%** | Strong spatial generalization (`0` block overlap) |
| **Mean Top-1 Probability** | **0.9087** | **0.8773** | Slightly less confident cross-year |
| **Normalized Shannon Entropy ($H$)** | **0.1627** | **0.2112** | Low baseline ambiguity in 2021 |
| **Top-1 − Top-2 Margin** | **0.8437** | **0.7915** | Wide class separation |
| **Low-Confidence Share (`max_prob < 0.70`)** | **11.12%** | **16.40%** | ~1 in 9 (2021) to 1 in 6 (2020) points merit caution |
| **Multi-class Brier Score** | **0.0840** | **0.1345** | Lower is better; crisp 2021 probability quality |
| **Log-Loss** | **0.1895** | **0.3337** | Clean probabilistic ranking |
| **10-Bin Expected Calibration Error (ECE)** | **0.0378** | **0.0403** | **Well-calibrated** (<4.1% mean confidence-vs-accuracy gap!) |

See [calibration_and_class_uncertainty.png](figures/phase5/calibration_and_class_uncertainty.png).
