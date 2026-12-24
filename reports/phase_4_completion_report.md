# Phase 4 Completion Report — AZAMGARH GEOINTELLIGENCE

**Date:** 2026-12-24  
**GEE Project:** `azamgarh-lulc`  
**Scope Executed:** **Phase 4 ONLY** (Genuine Consensus Reference Sampling, Spatial-Block Split, 35-Feature Native 10 m Random Forest Tuning, Live GEE `smileRandomForest` Verification, Independent Validation & 2020 Cross-Year Transfer Test).  
**Deferred:** Phases 5–10 (no 2019–2026 full map production, no CA-Markov / 2027–2030 predictions, no Streamlit dashboard).

---

## 1. Independent Validation Results (Zero Tuning Leakage!)

Hyperparameters tuned **strictly on the 148 `TRAIN` blocks** using 5-fold `GroupKFold(groups=block_id)` macro-F1:
- **Best params (`sklearn` / GEE parity):** `n_estimators = 300`, `max_depth = None`, `min_samples_leaf = 1`, `max_features = 'sqrt'` (`variablesPerSplit = 6` in GEE `smileRandomForest`), `seed = 42`.
- **Train Spatial-Block CV:** **`OA = 94.36% ± 1.16%`** | **`macro-F1 = 0.9434`**.

### Summary Across All 3 Independent Evaluations

| Evaluation | Samples (`n`) | OA (%) | Macro F1 | Cohen's κ\* | Quantity Disagrmt | Allocation Disagrmt |
|---|---:|---:|---:|---:|---:|---:|
| **2021 Val — GEE `smileRandomForest` @ native 10 m** | **1,250** | **94.24%** | **0.9424** | **0.9280** | **0.48%** | **5.28%** |
| **2021 Val — `scikit-learn` RF** | **1,250** | **94.24%** | **0.9424** | **0.9280** | **0.72%** | **5.04%** |
| **2020 Cross-Year Transfer** *(trained on 2021 only!)* | **1,000** | **91.70%** | **0.9160** | **0.8962** | **2.50%** | **5.80%** |

- **Live End-to-End 10 m GEE Raster Inference Parity Check:** **`100 / 100 exact match (100.0%)`** on stratified validation points classified directly over the live 2021 35-band `10 m` Sentinel-2 stack!
- *\*Kappa Interpretation Note (Pontius & Millones 2011):* Reported alongside **Quantity vs Allocation Disagreement**. In 2021, almost all error (`5.28%` of `5.76%` total disagreement) is minor *allocation* swap (adjacent/mixed pixels), **NOT** systematic class-area bias (`0.48%` quantity disagreement)!

### Per-Class Performance — 2021 GEE `smileRandomForest` @ Native 10 m

| Class ID | Class Name | Val `n` | Producer's Acc (%) | User's Acc (%) | F1-Score | Main Minor Confusion |
|---:|---|---:|---:|---:|---:|---|
| 1 | Agriculture / Cropland | 250 | 93.20% | 91.37% | **0.9228** | 9 → Veg (agroforestry, REF-06), 6 → Built |
| 2 | Vegetation | 250 | 92.40% | 92.03% | **0.9222** | 12 → Agri, 7 → Built (courtyard trees) |
| 3 | Water Bodies | 250 | 97.60% | 97.99% | **0.9780** | 4 → Barren (wet river sandbars) |
| 4 | Built-up Areas | 250 | 91.60% | 93.09% | **0.9234** | 9 → Agri, 9 → Veg (mixed village pixels) |
| 5 | Barren / Open Land | 250 | 96.40% | 96.79% | **0.9659** | 4 → Water, 4 → Built (*usar*/expressway scar) |

*(In the **2020 Cross-Year Transfer** test, **Barren recall drops `96.4% → 81.5%`** [17 → Built, 12 → Agri, 8 → Water], reflecting the documented ESA **v100 → v200** Bare/sparse definition shift plus dry-fallow confusion!)*

### Top Separating Features (35-Band Pure Sentinel-2 Stack)
`NDVI_min` (#1, Gini `0.087`), `post_NDVI` (#2), `post_B12` (#3), `MNDWI_max` (#4), `post_MNDWI` (#5), `post_B11` (#6), `post_B8` (#7), `zaid_BSI` (#8), `post_NDBI` (#9), `post_BSI` (#10), `rabi_B11` (#11).

---

## 2. Generated File Inventory

- **Scripts:**
  - `src/classification/build_reference_samples.py`
  - `src/classification/train_and_validate_rf.py`
  - `src/classification/generate_phase4_visuals.py`
- **Reference Samples & Spatial Splits (`data/reference_samples/`):**
  - `spatial_blocks_5km_epsg32644.geojson`, `spatial_blocks_5km_epsg4326.geojson`
  - `reference_train_2021.csv` (`2,500` rows), `reference_val_2021.csv` (`1,250` rows), `extracted_features_2021_10m.csv` (`3,750` rows), `reference_samples_2021.geojson`
  - `extracted_features_2020_val_transfer_10m.csv` (`1,000` rows)
  - `class_sample_distribution.csv`, `manual_hri_audit_checklist_100pts.csv` (20 pts/class for Phase 5 manual QA!)
- **Model Config & Trained Artifact (`data/models/`):**
  - `rf_model_config.json`, `rf_azamgarh_2021_10m.joblib`
- **Validation Outputs (`data/validation/`):**
  - `rf_spatial_cv_tuning.csv`, `rf_feature_importance.csv`
  - `validation_metrics_summary.csv`, `validation_metrics_per_class.csv`
  - `confusion_matrix_2021_val_gee_smilerf_10m.csv`, `confusion_matrix_2021_val_sklearn_rf.csv`, `confusion_matrix_2020_transfer_val_sklearn_rf.csv`
  - `val_predictions_2021.csv`
- **Visual Diagnostics (`reports/figures/phase4/`):**
  - `spatial_blocks_and_samples.png`, `confusion_matrices_phase4.png`, `rf_feature_importance.png`, `class_metrics_gee_10m.png`
- **Reports (`reports/`):**
  - `sampling_methodology_report.md`, `phase_4_completion_report.md`

---

## 3. Honest Limitations & Open Items for Phase 5

1. **Consensus vs Field Ground Truth:** Accuracy numbers measure **agreement with `ESA WorldCover v200 ∩ Dynamic World V1`**, NOT human field-GPS or manual HRI ground truth. Complete the **100-point manual HRI checklist** in Phase 5 to estimate true map accuracy and Olofsson area-adjusted 95% CIs!
2. **2019 & 2022–2026 Independent Reference Gap:** No independent ESA WorldCover exists outside 2020–2021. Phase 5/6 should assess temporal stability carefully before publishing 2019 & 2022–2026 class areas.
3. **Barren Spatial Concentration:** Barren / Open Land samples naturally cluster along the **Ghaghara/Saryu river sandbars** and the **2021 Purvanchal Expressway construction scar** (`60` train / `20` val blocks) — real Azamgarh geography, visually confirmed in `spatial_blocks_and_samples.png`!
4. **Edge Distance:** `1` validation point sat `31.6 m` from a training point across a shared 5 km block edge; consider a `250 m` internal block buffer in Phase 5 if stricter separation is desired.
5. **Fixed Runtime Issue:** Single-pass `stratifiedSample` over 35 S2 bands triggered GEE interactive RAM limit; cleanly solved with the two-step coordinate-first + chunked `sampleRegions(scale=10, tileScale=8)` extraction (`100%` valid rows).

**Ready for approval to begin Phase 5 (Comprehensive Accuracy Assessment, Olofsson Area-Adjusted Uncertainty & Manual HRI Audit Protocol).**
