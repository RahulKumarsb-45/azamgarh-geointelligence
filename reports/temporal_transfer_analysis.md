# Temporal Transfer Limitations Analysis (2019–2026) (Phase 5)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Date:** 2026-12-24  
**Data File:** `data/phase5/temporal_covariate_drift_2019_2026.csv`

> **CRITICAL SCIENTIFIC RULE:** **Do NOT claim annual accuracy percentages for 2019 or 2022–2026!** Independent `ESA WorldCover` reference data exists **only for 2020 (`v100`) and 2021 (`v200`)**. For all other years, this report quantifies **real spectral covariate drift (Kolmogorov–Smirnov statistic & Wasserstein distance vs 2021)** across `40,000` sampled pixels per index from our verified Phase 3 aligned GeoTIFFs.

---

## 1. Per-Year Temporal Transfer Risk Matrix (2019–2026 vs 2021 Training Year)

| Year | Indep. ESA Ref? | Mean KS vs 2021 | NDVI KS | NDWI KS | MNDWI KS | NDBI KS | BSI KS | Transfer Risk Flag |
|---:|:---:|---:|---:|---:|---:|---:|---:|---|
| **2019** | **NO** | **0.4876** | high | high | high | high | high | **HIGH DRIFT — DO NOT apply frozen 2021 RF blindly!** |
| **2020** | **YES** (`v100`) | **0.0469** | low | low | low | low | low | **LOW DRIFT** *(verified 91.70% transfer OA!)* |
| **2021** | **YES** (`v200`) | **0.0053** | — | — | — | — | — | **TRAINING BASELINE** *(verified 94.24% val OA)* |
| **2022** | **NO** | **0.2767** | mod–high | mod–high | mod | mod–high | mod–high | **HIGH DRIFT — Weather/dry-Zaid shift (CC=32.95%)!** |
| **2023** | **NO** | **0.1355** | mod | mod | mod | low | low | **MODERATE DRIFT** |
| **2024** | **NO** | **0.1405** | mod | mod | low | mod | mod | **MODERATE DRIFT** |
| **2025** | **NO** | **0.0663** | low | low | low | low | low | **LOW DRIFT** *(excellent transfer! S2C active)* |
| **2026\*** | **NO** | **0.0824** | low | low | low | low | low | **LOW DRIFT** *(partial-year thru `2026-12-23`)* |

*(Exact per-index KS statistics, median deltas, and Wasserstein distances are stored in `data/phase5/temporal_covariate_drift_2019_2026.csv` and visualized in [temporal_covariate_drift_2019_2026.png](figures/phase5/temporal_covariate_drift_2019_2026.png).)*

---

## 2. Actionable Recommendations for Phase 6 (2019–2026 Annual Mapping)

1. **`2020, 2021, 2025, 2026*` (Low Drift, KS `0.005–0.082`):** Strong spectral similarity to the 2021 training distribution — reliable candidates for the Phase 4 RF classifier (with **2026** transparently flagged partial-year thru `2026-12-23`).
2. **`2023, 2024` (Moderate Drift, KS `0.136–0.141`):** Acceptable with **temporal post-classification consistency checks** (preventing noisy 1-year flips like `Built → Agri → Built`).
3. **`2022` (High Drift, KS `0.277`) & `2019` (Very High Drift, KS `0.488`):** **Do NOT report uncalibrated frozen-2021 RF output as "94% accurate" for 2019 or 2022!** Mitigation for Phase 6:
   - Use **multi-year / phenology-invariant training features** (or per-year z-score/quantile check on stable pseudo-invariant features!) AND/OR
   - Apply **temporal consistency smoothing + explicit year-level confidence badges** (`HIGH` for 2020/21/25/26, `MODERATE` for 2023/24, `CAUTION — HIGH SPECTRAL DRIFT` for 2019 & 2022), while also noting that **manual HRI checks on 2019 & 2022** remain the gold standard.
