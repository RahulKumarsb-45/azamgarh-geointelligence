# Phase 8 Completion Report — Hindcast-Validated Future LULC Prediction (2027–2030)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Study Area:** Azamgarh District, Uttar Pradesh, India (`EPSG:32644`)  
**Modeling Grid:** Aligned `100 m` (`801 × 857 px`, **`4,240.97 km²`** common valid pixels; see Section 5 for native `10 m` reconciliation)  
**Baseline Anchor:** Actual filtered `2026*` (**partial-year strictly through `2026-12-23 UTC`**)  
**Forecast Status:** **`PREDICTED (EXPLORATORY SCENARIOS) — NOT ACTUAL OBSERVATIONS`**  
**Date Completed:** `2026-12-24`

---

## 1. Executive Summary & Scientific Honesty Verdict

Phase 8 evaluated **5 models** (`Persistence_Null`, `CA_Markov`, `RF_CA_Unconstrained`, `RF_CA_Constrained_Gross*`, and `RF_CA_NetSwap`) across **3 strictly leak-free historical hindcast windows** (`W1: 2020→2022→2024`, `W2: 2020→2023→2025`, `W3: 2021→2023→2025`), with **zero parameter tuning on the final evaluation window** and **zero temporal feature leakage** (`RF` fits strictly on `X(y_tr0) → y_tr1` and predicts suitability on `X(y_tr1)`).

### Headline Verdict
1. **Relative model winner on change allocation:** **`RF_CA_NetSwap`** (PLUS-style 14-driver Random Forest + Pontius symmetric-swap-removed Markov matrix) achieved the **highest `Figure of Merit (FoM)` across ALL 3 windows**: `W1 = 2.65%`, `W2 = 2.04%`, `W3 = 3.49%` — consistently outperforming `CA-Markov` (`1.91%`, `1.32%`, `2.39%`) and `Persistence` (`0.00%`).
2. **Absolute predictive-skill honesty check (critical):** **`Persistence_Null` outperformed every transition model on `OA` (`92.16%–92.48%`), `Macro-F1` (`0.7463–0.7546`), and `Kappa` (`0.7894–0.7965`) across all 3 windows**, and absolute `FoM` (`2.04%–3.49%`) is **LOW** relative to typical decadal urban CA-Markov benchmarks (`~10–30%`). This occurs because ~92% of the district is static over 2-year windows while observed `7.5–7.8%` change is dominated by rural-fringe `Agri↔Built` and agroforestry `Agri↔Veg` spectral swaps.
3. **Decision taken:** Rather than presenting low-FoM outputs as high-confidence deterministic forecasts—or propagating a naive gross-rate urban ratchet (`+85.6 km²` / `+23%` Built-up in 4 yrs!)—Phase 8 produces **clearly labeled, zero-ratchet *Exploratory Scenario Projections (`2027–2030`)*** anchored on verified `2020–2025` net flows (`BAU`, `Development`, `Conservation`), paired with `N = 20` Monte-Carlo spatial uncertainty maps and explicit warnings.

---

## 2. Multi-Window Historical Hindcast Results (Unadjusted Empirical Truth)

Source: [hindcast_summary_metrics.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase8/hindcast_summary_metrics.csv) · Visual: [hindcast_model_comparison.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase8/hindcast_model_comparison.png)

| Window | Model | OA (%) | Macro-F1 | Kappa (κ) | Q Dis. (%) | A Dis. (%) | Obs Δ (km²) | Pred Δ (km²) | Hits (km²) | **FoM (%)** | NewBuilt FoM (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **W1** `20→22→24` | `Persistence_Null` | **92.16** | **0.7463** | **0.7894** | 1.75 | 6.09 | 332.61 | 0.00 | 0.00 | 0.00 | 0.00 |
| **W1** `20→22→24` | `CA_Markov` | 91.47 | 0.7251 | 0.7736 | 2.51 | 6.02 | 332.61 | 48.07 | 7.04 | 1.91 | 0.00 |
| **W1** `20→22→24` | `RF_CA_Unconstrained` | 91.55 | 0.7296 | 0.7757 | 2.51 | 5.94 | 332.61 | 48.07 | 7.64 | 2.09 | 0.00 |
| **W1** `20→22→24` | `RF_CA_Constrained_Gross*` | 90.47 | 0.7158 | 0.7529 | 4.00 | 5.53 | 332.61 | 97.09 | 9.66 | 2.33 | **5.51** |
| **W1** `20→22→24` | **`RF_CA_NetSwap`** | 91.33 | 0.7205 | 0.7705 | 2.77 | 5.90 | 332.61 | 64.82 | 10.00 | **2.65** | 0.00 |
| **W2** `20→23→25` *(primary)* | `Persistence_Null` | **92.48** | **0.7546** | **0.7965** | 0.55 | 6.97 | 318.77 | 0.00 | 0.00 | 0.00 | 0.00 |
| **W2** `20→23→25` *(primary)* | `CA_Markov` | 92.25 | 0.7384 | 0.7902 | 0.67 | 7.08 | 318.77 | 23.19 | 4.38 | 1.32 | 0.00 |
| **W2** `20→23→25` *(primary)* | `RF_CA_Unconstrained` | 92.32 | 0.7429 | 0.7920 | 0.67 | 7.01 | 318.77 | 23.19 | 4.77 | 1.44 | 0.00 |
| **W2** `20→23→25` *(primary)* | `RF_CA_Constrained_Gross*` | 91.47 | 0.7331 | 0.7736 | 1.77 | 6.76 | 318.77 | 61.87 | 7.14 | 1.94 | **4.92** |
| **W2** `20→23→25` *(primary)* | **`RF_CA_NetSwap`** | 92.15 | 0.7292 | 0.7878 | 1.02 | 6.83 | 318.77 | 35.96 | 6.92 | **2.04** | 0.00 |
| **W3** `21→23→25` | `Persistence_Null` | **92.48** | **0.7546** | **0.7965** | 0.55 | 6.97 | 318.77 | 0.00 | 0.00 | 0.00 | 0.00 |
| **W3** `21→23→25` | `CA_Markov` | 92.19 | 0.7311 | 0.7858 | 0.30 | 7.52 | 318.77 | 32.28 | 8.12 | 2.39 | 0.00 |
| **W3** `21→23→25` | `RF_CA_Unconstrained` | 92.29 | 0.7353 | 0.7887 | 0.30 | 7.41 | 318.77 | 32.28 | 10.39 | 3.08 | 0.00 |
| **W3** `21→23→25` | `RF_CA_Constrained_Gross*` | 91.44 | 0.7256 | 0.7712 | 2.00 | 6.56 | 318.77 | 71.73 | 9.36 | 2.51 | **5.89** |
| **W3** `21→23→25` | **`RF_CA_NetSwap`** | 92.22 | 0.7238 | 0.7863 | 0.48 | 7.30 | 318.77 | 39.62 | 11.93 | **3.49** | 0.00 |

*(Full Wrong-Gain, Misses, and False Alarms columns are recorded in `hindcast_summary_metrics.csv`; per-class PA/UA/F1 metrics are in [hindcast_per_class_metrics.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase8/hindcast_per_class_metrics.csv).)*

**Key Diagnostic Finding — The Urban Ratchet Artifact:**  
Initially testing `RF_CA_Constrained_Gross*` revealed that locking `P[3,3] = 1.0` while keeping unadjusted gross `Agri→Built` (`0.36%/yr`) and `Veg→Built` (`1.47%/yr`) off-diagonals converts symmetric rural-fringe classification noise into a **one-way urban ratchet**: W2 `Q` rose from `0.67% → 1.77%`, `W1 Q` surged to `4.00%`, and a naive `BAU 2030` projection exploded Built-up by **`+85.6 km²` (`+23%` in just 4 years!)**. Diagnostic flow decomposition confirmed that `2022→2025` had net-negative `Agri→Built` (`35.17 − 60.48 = −25.31 km²`) and `Veg→Built` (`20.43 − 32.42 = −11.99 km²`), while **`Barren → Built` was genuinely net positive (`+12.42 − 4.77 = +7.65 km²`, concentrated along the Purvanchal Expressway `0–500 m` buffer)**. Removing the ratchet fixed this artifact completely.

### W2 Primary Confusion Matrix — `RF_CA_NetSwap` vs Observed `2025` (km²)
Saved separately in [hindcast_cm_W2_RF_CA_NetSwap.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase8/hindcast_cm_W2_RF_CA_NetSwap.csv) and [hindcast_cm_W2_RF_CA_Constrained_Gross.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase8/hindcast_cm_W2_RF_CA_Constrained_Gross.csv). Top RF spatial drivers ([rf_ca_driver_importance.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase8/rf_ca_driver_importance.csv), `2022→2025`): `dist_built_m` (`0.1835`), `dist_veg_m` (`0.1795`), `nb5_barren` (`0.1042`), `dist_water_m` (`0.0895`), `jrc_occ` (`0.0762`), `nb5_agri` (`0.0607`), `nb5_water` (`0.0485`), `dist_purv_m` (`0.0462`), `nb5_veg` (`0.0434`), `dist_glink_m` (`0.0419`), `nb5_built` (`0.0404`), `dist_city_m` (`0.0389`), `elev_m` (`0.0242`), `slope_deg` (`0.0231`).

---

## 3. Exploratory Scenario Projections (`2027–2030`, Zero-Ratchet)

Source: [predicted_area_stats_2027_2030.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase8/predicted_area_stats_2027_2030.csv) · Visuals: [predicted_lulc_bau_2027_2030.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase8/predicted_lulc_bau_2027_2030.png), [scenario_comparison_2030.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase8/scenario_comparison_2030.png), [future_area_trajectory_2019_2030.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase8/future_area_trajectory_2019_2030.png)

### Actual `2026*` Baseline vs `2030` Scenarios (`100 m` Aligned Modeling Domain, `4,240.97 km²`)

| Class | Actual `2026*` (`100 m`) | **BAU 2030** (Δ vs `2026*`) [P10–P90] | **Development 2030** (Δ vs `2026*`) [P10–P90] | **Conservation 2030** (Δ vs `2026*`) [P10–P90] |
|---|---:|---:|---:|---:|
| **1. Agriculture / Cropland** | 3,316.97 | **3,293.08** (`−23.89`) [3290.8–3295.0] | **3,289.27** (`−27.70`) [3286.7–3291.5] | **3,289.53** (`−27.44`) [3286.9–3291.7] |
| **2. Vegetation** | 463.60 | **481.08** (`+17.48`) [479.7–482.7] | **467.68** (`+4.08`) [467.4–468.1] | **492.29** (`+28.69`) [490.0–495.0] |
| **3. Water Bodies** | 36.77 | **35.32** (`−1.45`) [35.2–35.4] | **34.75** (`−2.02`) [34.6–34.9] | **38.06** (`+1.29`) [38.0–38.2] |
| **4. Built-up Areas** | 372.49 | **387.02** (`+14.53`, **+0.96%/yr**) [385.9–388.4] | **408.93** (`+36.44`, **+2.36%/yr**) [406.1–412.3] | **379.67** (`+7.18`, **+0.48%/yr**) [379.1–380.3] |
| **5. Barren / Open Land** | 51.14 | **44.47** (`−6.67`) [43.9–45.0] | **40.34** (`−10.80`) [39.4–41.1] | **41.42** (`−9.72`) [40.6–42.1] |
| **Total** | **4,240.97** | **4,240.97** | **4,240.97** | **4,240.97** |

*(Derived delta-anchored **native 10 m equivalent** areas for `2030` — computed strictly as `native10m_2026 + delta_100m`, NOT direct 10 m inference — are included in `predicted_area_stats_2027_2030.csv`: e.g., **BAU 2030** ≈ Agri `3,100.7`, Veg `579.4`, Water `46.3`, Built `427.4`, Barren `62.2 km²`.)*

### Exact `100 m` BAU Year-by-Year Progression (`2027 → 2030`)

| Year | Agri (km²) | Veg (km²) | Water (km²) | Built-up (km²) | Barren (km²) | Tag |
|---:|---:|---:|---:|---:|---:|---|
| `2026*` *(actual)* | 3,316.97 | 463.60 | 36.77 | 372.49 | 51.14 | **ACTUAL (partial thru 2026-12-23 UTC)** |
| `2027` | 3,311.01 | 468.00 | 36.40 | 376.22 | 49.34 | `PREDICTED_EXPLORATORY_SCENARIO` |
| `2028` | 3,305.04 | 472.38 | 36.04 | 379.88 | 47.63 | `PREDICTED_EXPLORATORY_SCENARIO` |
| `2029` | 3,299.06 | 476.74 | 35.68 | 383.48 | 46.01 | `PREDICTED_EXPLORATORY_SCENARIO` |
| `2030` | 3,293.08 | 481.08 | 35.32 | 387.02 | 44.47 | `PREDICTED_EXPLORATORY_SCENARIO` |

---

## 4. Accumulated Prediction Uncertainty (`N = 20` Monte-Carlo Ensemble)

Source: [prediction_uncertainty_summary_2027_2030.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase8/prediction_uncertainty_summary_2027_2030.csv) · Visual: [prediction_uncertainty_2027_2030.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase8/prediction_uncertainty_2027_2030.png)

| Horizon | Year | **BAU** Mean H / `<80%` km² | **Development** Mean H / `<80%` km² | **Conservation** Mean H / `<80%` km² |
|---:|---:|---:|---:|---:|
| +1 yr | `2027` | `0.00253` / `9.45 km²` (0.22%) | `0.00269` / `12.17 km²` (0.29%) | `0.00209` / `11.57 km²` (0.27%) |
| +2 yr | `2028` | `0.00401` / `14.37 km²` (0.34%) | `0.00434` / `21.20 km²` (0.50%) | `0.00294` / `14.76 km²` (0.35%) |
| +3 yr | `2029` | `0.00521` / `18.41 km²` (0.43%) | `0.00574` / `28.50 km²` (0.67%) | `0.00373` / `18.96 km²` (0.45%) |
| +4 yr | `2030` | `0.00639` / `23.72 km²` (0.56%) | `0.00712` / `34.98 km²` (0.82%) | `0.00460` / `23.95 km²` (0.56%) |

**Uncertainty grows `2.2–2.9×` monotonically from 2027 to 2030**, concentrated along the **northeastern Ghaghara riverine belt**, **expressway corridor edges**, and **peri-urban fringes**.  
> **Critical Caveat:** The Monte-Carlo ensemble quantifies **stochastic allocation + `±12%/yr` transition-rate jitter ONLY**. It does **not** capture epistemic uncertainty from (i) upstream Sentinel-2 classification error, (ii) unmodeled climate/monsoon variability, (iii) policy or land-acquisition shocks, or (iv) the low historical hindcast `FoM` (`2.04%–3.49%`). True predictive uncertainty is substantially wider than the plotted `P10–P90` bands.

---

## 5. Key Limitations & Data Discrepancies Disclosed

1. **`100 m` Resampling Offset vs Native `10 m` Phase 7 Area:** Majority/nearest aggregation from `10 m → 100 m` increases total aligned pixel area from `4,216.05 → 4,240.97 km²` (`+0.59%`) and shifts narrow/fragmented features into Agriculture (`2026*`: Agri `+192.4`, Veg `−98.3`, Water `−10.9`, Built `−40.4`, Barren `−17.8 km²`). **Never concatenate raw `10 m` historical areas directly with `100 m` predicted areas**; `future_area_trajectory_2019_2030.png` strictly uses `100 m` across all years `2019–2030`.
2. **Low Hindcast `FoM` (`2.04%–3.49%`):** Confirms high short-horizon swap noise; predictions are **exploratory spatial scenarios**, not pixel-exact forecasts.
3. **`2026*` Partial-Year Anchor:** Observations extend only through **`2026-12-23 UTC`**.
4. **`2019` & `2022` Spectral Drift Excluded from Trend Anchoring:** `2019` (`KS = 0.488`) was strictly excluded from all hindcast and forecast training.
5. **Human HRI Audit Still Pending:** The Phase 5 100-point manual high-resolution imagery audit remains **`0/100 PENDING_HUMAN_AUDIT`**; upstream classification accuracies derive from ESA WorldCover ∩ Dynamic World consensus labels.

---

## 6. Generated Phase 8 File Inventory

- **Scripts:**
  - [build_spatial_drivers.py](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/src/prediction/build_spatial_drivers.py)
  - [run_phase8_hindcast_and_predict.py](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/src/prediction/run_phase8_hindcast_and_predict.py)
  - [generate_phase8_visuals.py](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/src/prediction/generate_phase8_visuals.py)
- **Spatial Drivers (`data/phase8/drivers/`):** 6 aligned `100 m` GeoTIFFs (`elevation`, `slope`, `jrc_water_occ`, `dist_purvanchal`, `dist_gorakhpur_link`, `dist_azamgarh_city`).
- **Predicted Scenario Maps (`data/outputs/predicted_lulc_maps/`):** 12 GeoTIFFs (`BAU`, `Development`, `Conservation` × `2027, 2028, 2029, 2030`, `uint8`, `100 m`, `EPSG:32644`).
- **Uncertainty Maps (`data/outputs/prediction_uncertainty/`):** 8 GeoTIFFs (`entropy` + `agree_pct` for `BAU 2027–2030`, `float32`, `100 m`).
- **Tables & Matrices (`data/phase8/`):** `hindcast_summary_metrics.csv`, `hindcast_per_class_metrics.csv`, `hindcast_cm_W2_RF_CA_NetSwap.csv`, `hindcast_cm_W2_RF_CA_Constrained_Gross.csv`, `transition_matrix_1yr_empirical_2022_2025.csv`, `transition_matrix_1yr_netswap_2020_2025.csv`, `transition_matrix_1yr_{BAU,Development,Conservation}.csv`, `rf_ca_driver_importance.csv`, `predicted_area_stats_2027_2030.csv`, `prediction_uncertainty_summary_2027_2030.csv`.
- **Visualizations (`reports/figures/phase8/`):** `hindcast_model_comparison.png`, `predicted_lulc_bau_2027_2030.png`, `scenario_comparison_2030.png`, `prediction_uncertainty_2027_2030.png`, `future_area_trajectory_2019_2030.png`.
- **Reports (`reports/`):** `prediction_methodology_review.md`, `phase_8_completion_report.md`.
- **Phase 3–7 Protection:** Verified untouched — zero modifications to prior raw, filtered, reference, or validation assets.

---

## 7. Next Steps (Awaiting Explicit Approval for Phase 9)

Phase 8 is complete. **Stopped before Phase 9** (Environmental & Socio-Economic Impact Synthesis) and **Streamlit dashboard not started/modified** (Phase 10). Upon approval, Phase 9 will synthesize satellite observations (`2019–2026*`), Purvanchal Expressway corridor results, Phase 8 exploratory scenarios (`2027–2030`), and verified Phase 1 Azamgarh literature (`REF-01`–`REF-12` + newly discovered papers), strictly separating (1) satellite observations, (2) published research findings, (3) survey evidence, and (4) interpretation/hypotheses.
