# Spatial Uncertainty & Geographically Unreliable Zones Report (Phase 5)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Date:** 2026-12-24  
**Data Files:** `data/phase5/spatial_block_uncertainty.csv`, `data/phase5/spatial_block_uncertainty.geojson`

---

## 1. Validation Block Reliability Tiers (`64` Untouched `5 km × 5 km` Blocks)

| Reliability Tier | Criteria | Blocks | Share |
|---|---|---:|---:|
| **`RELIABLE`** | Error `< 5%` AND `mean H < 0.25` | **28** | 45.2% *(of 62 blocks with val pts)* |
| **`MODERATE_UNCERTAINTY`** | Error `5–15%` OR `mean H 0.25–0.35` | **29** | 46.8% |
| **`HIGH_UNCERTAINTY`** | Error `≥ 15%` OR `mean H ≥ 0.35` | **5** | 8.1% |

*(Note: 2 outer border validation blocks contained 0 consensus sample points.)*

---

## 2. Regional Quadrant Breakdown (North vs South Pattern!)

| Quadrant | Val Samples (`n`) | Error Rate vs Consensus | Mean Entropy ($H$) | Dominant Geographic Character |
|---|---:|---:|---:|---|
| **NW** | 300 | **5.00%** | 0.1761 | Northern alluvial plains / mixed crops |
| **NE** | 590 | **5.08%** | **0.1549** | Ghaghara/Saryu floodplain + open river sandbars (high Water/Barren contrast) |
| **SW** | 180 | **7.22%** | 0.1695 | Southern *Bhangar* tract — agroforestry & dense village fabric |
| **SE** | 180 | **7.78%** | 0.1594 | Southern rural settlements & *usar*/saline mixed plots |

**Finding:** **Southern Azamgarh (`SE 7.78%`, `SW 7.22%`)** shows **~50% higher misclassification rate** than Northern Azamgarh (`NW 5.00%`, `NE 5.08%`), aligning with Phase 1 literature (**REF-06** agroforestry & **REF-08** soil salinity).

---

## 3. All 5 Flagged `HIGH_UNCERTAINTY` Blocks

| Block ID | Quadrant | `n_val` | Errors | Error % | Mean Prob | Mean $H$ | Diagnostic Note |
|---|---|---:|---:|---:|---:|---:|---|
| **`B_03_08`** | SW | **16** | **7** | **43.75%** | 0.8285 | 0.2749 | **TRUE HOTSPOT!** 5/7 errors = **Agri ↔ Veg** swaps (agroforestry/orchards, REF-06); 2/7 = **Built → Veg/Barren** (courtyard trees at 10 m) |
| **`B_09_08`** | SE | **20** | **4** | **20.00%** | 0.8777 | 0.2060 | All 5 classes present (complex heterogeneous fringe) |
| **`B_06_04`** | SW | **12** | **2** | **16.67%** | 0.8942 | 0.1717 | All 5 classes present in southern mixed zone |
| `B_09_17` | NE | 1 | 0 | 0.00% | 0.8400 | 0.3789 | *Small-`n` edge block (`n=1`)* — not statistically unstable alone |
| `B_14_09` | NE | 2 | 1 | 50.00% | 0.8950 | 0.1940 | *Small-`n` edge block (`n=2`)* — low sample count |

See [spatial_uncertainty_map.png](figures/phase5/spatial_uncertainty_map.png).
