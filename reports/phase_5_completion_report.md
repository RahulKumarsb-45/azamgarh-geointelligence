# Phase 5 Completion Report — AZAMGARH GEOINTELLIGENCE

**Date:** 2026-12-24  
**Scope Executed:** **Phase 5 ONLY** (Pending 100-pt Manual HRI Audit Package, Probability Calibration & Class-Wise Uncertainty, 2020 Barren Forensic Investigation, Spatial Block Reliability Mapping, 2019–2026 Spectral Covariate-Drift Audit).  
**Deferred:** Phases 6–10 (no full 2019–2026 LULC maps, no CA-Markov / future predictions, no Streamlit dashboard).  
**Integrity Check:** **Zero** Phase 4 datasets modified; **zero** manual labels fabricated; **zero** annual accuracies claimed for 2019 or 2022–2026.

---

## 1. Key Actual Results

- **Manual 100-Point HRI Audit:** **`PENDING_HUMAN_AUDIT` (`0 / 100` verified)** — strictly left blank so no human labels are fabricated; delivered with an interactive Esri satellite workbench (`hri_audit_workbench.html`) + enriched CSV (`manual_hri_audit_results.csv`).
- **Probability Calibration:**
  - **2021 Independent Val:** `ECE = 0.0378`, `Brier = 0.0840`, `Log-Loss = 0.1895`, `mean max_prob = 0.9087`, `mean H = 0.1627`, `11.12%` low-conf (`< 0.70`).
  - **2020 Transfer Val:** `ECE = 0.0403`, `Brier = 0.1345`, `Log-Loss = 0.3337`, `mean max_prob = 0.8773`, `mean H = 0.2112`, `16.40%` low-conf.
- **Lowest vs Highest Uncertainty Classes:** **Water Bodies** (`H = 0.122`, Brier `0.0082`) is cleanest; **Built-up Areas** (`H = 0.211` in 2021, `0.297` in 2020) carries the highest structural uncertainty due to mixed village/courtyard-tree pixels; **Barren / Open Land** jumps to `28.5%` low-conf in 2020.
- **2020 Barren Drop Solved (`96.4% → 81.5%`):** **`0.0%`** of `2020 → Built-up` errors (`n=17`) are Built-up in `ESA v200 (2021)`! Root causes: (1) **ESA `v100 → v200` Bare/sparse reclassification** (only `35.0%` of even *correct* 2020 Barren stayed `60` in 2021!), (2) **dynamic river sandbars** (`2020 → Water`: `JRC occ = 19.5%`), (3) **expressway construction transitioning to pavement** (`11.0%` of correct 2020 Barren → `Built-up` in 2021!). Every error group flagged **3–4× elevated RF entropy (`0.50–0.61`)**.
- **Spatial Reliability (`64` Val Blocks):** **`28` Reliable**, **`29` Moderate**, **`5` High Uncertainty** (true hotspot **`B_03_08`** SW: `43.75%` error from `Agri ↔ Veg` agroforestry + rural settlements!). Southern quadrants (`SE 7.78%`, `SW 7.22%`) show ~50% higher error than Northern (`NW 5.00%`, `NE 5.08%`).
- **Temporal Covariate Drift (`KS vs 2021`):** **LOW** in `2020 (0.047)`, `2025 (0.066)`, `2026* (0.082)`; **MODERATE** in `2023 (0.136)`, `2024 (0.141)`; **HIGH** in **`2022 (0.277)`** and **`2019 (0.488)`** — warning against uncalibrated frozen-2021 RF transfer onto 2019 & 2022!

---

## 2. Generated File Inventory

- **Scripts:** [run_phase5_analysis.py](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/src/validation/run_phase5_analysis.py), [generate_phase5_visuals.py](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/src/validation/generate_phase5_visuals.py)
- **Data (`data/phase5/`):** [manual_hri_audit_results.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase5/manual_hri_audit_results.csv), [uncertainty_metrics.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase5/uncertainty_metrics.csv), `calibration_bins_*.csv`, `val21_with_probabilities.csv`, `val20_with_probabilities.csv`, `barren_2020_forensic.csv`, `barren_2020_sample_audit.csv`, `spatial_block_uncertainty.csv`, `spatial_block_uncertainty.geojson`, `temporal_covariate_drift_2019_2026.csv`
- **Visualizations & Tool (`reports/figures/phase5/`):** [hri_audit_workbench.html](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase5/hri_audit_workbench.html), [calibration_and_class_uncertainty.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase5/calibration_and_class_uncertainty.png), [barren_2020_forensic.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase5/barren_2020_forensic.png), [spatial_uncertainty_map.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase5/spatial_uncertainty_map.png), [temporal_covariate_drift_2019_2026.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase5/temporal_covariate_drift_2019_2026.png)
- **Reports (`reports/`):** [accuracy_assessment_report.md](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/accuracy_assessment_report.md), [class_uncertainty_report.md](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/class_uncertainty_report.md), [spatial_uncertainty_report.md](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/spatial_uncertainty_report.md), [temporal_transfer_analysis.md](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/temporal_transfer_analysis.md), [phase_5_completion_report.md](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/phase_5_completion_report.md)

## 3. Remaining Human Work Before Final Publication
1. Complete the **100-point visual audit** inside `reports/figures/phase5/hri_audit_workbench.html` and save the exported CSV (optional to proceed to Phase 6 map generation, **required** before claiming human-verified ground-truth / Olofsson 95% CI accuracy!).
2. Notice minor `sklearn` floating-point rounding warning on `log_loss` (`y_prob` rounded to 4 decimals before `log_loss`? No — `probs` were raw floats, warning came from float32 summation `1.0000000001`; zero effect on metrics!).

**Awaiting your explicit approval before beginning Phase 6 (2019–2026 Actual Annual LULC Classification Maps).**
