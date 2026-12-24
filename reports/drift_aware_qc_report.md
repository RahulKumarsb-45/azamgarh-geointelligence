# Drift-Aware Quality-Control Report — Actual Annual LULC Maps (2019–2026)

**Project:** AZAMGARH GEOINTELLIGENCE  
**GEE Project:** `azamgarh-lulc`  
**Date:** 2026-12-24  
**Assets Audited:** `projects/azamgarh-lulc/assets/lulc_10m/azamgarh_lulc_{2019..2026}_10m` (`8,010 × 8,570 px`, **`10 m` native**, `EPSG:32644`)

---

## 1. Per-Year Drift, Confidence & Integrity Audit

> **Strict Rule:** Annual accuracy percentages are **NOT** reported for 2019 or 2022–2026 (no independent `ESA WorldCover` exists outside 2020–2021). Below we report **genuine pixel-level RF confidence** (`max_prob`) across all ~42.16M pixels per year!

| Year | Drift Flag (vs 2021) | KS Stat | Mean RF Conf (%) | Pixels `<70%` | Built Conf (%) | Water Conf (%) | Coverage / Cutoff |
|---|---|---:|---:|---:|---:|---:|---|
| **2019** | **`HIGH_DRIFT`** | **0.4876** | **70.73%** *(lowest)* | **43.44%** | 61.04% | 63.26% | Full year (`thru 2019-12-30`) — **CAUTION** |
| **2020** | `LOW_DRIFT` | 0.0469 | 72.65% | 41.08% | 60.59% | 68.00% | Full year (`thru 2020-12-31`) — **Barren caveat** |
| **2021** | **`BASELINE`** | 0.0053 | **77.31%** *(highest)* | **32.88%** | **65.81%** | 69.04% | Full year (`thru 2021-12-31`) — training year |
| **2022** | **`HIGH_DRIFT`** | **0.2767** | 74.31% | 37.67% | 62.51% | 71.78% | Full year (`thru 2022-12-31`) — **CAUTION** |
| **2023** | `MODERATE_DRIFT` | 0.1355 | 73.94% | 36.79% | 61.79% | 72.75% | Full year (`thru 2023-12-31`) |
| **2024** | `MODERATE_DRIFT` | 0.1405 | 73.99% | 35.68% | 61.29% | 70.08% | Full year (`thru 2024-12-30`) |
| **2025** | `LOW_DRIFT` | 0.0663 | 74.44% | 35.23% | 62.65% | 72.53% | Full year (`thru 2025-12-30`, S2C active) |
| **2026\*** | `LOW_DRIFT` | 0.0824 | 72.57% | 38.63% | 62.40% | 70.47% | **PARTIAL-YEAR (`thru 2026-12-23 UTC`)** |

---

## 2. Root-Cause Seasonal Forensics — Why `2019` and `2022` Drifted (`drift_seasonal_forensics_2019_2022.csv`)

1. **`2019` (`KS = 0.488`, HIGH DRIFT):**
   - **Exact Culprit: `2019 Kharif` monsoon season** (only `6.21` clear obs/px!): **`ΔNDVI = −0.2338`**, `ΔB4 = +0.0582`, **`ΔNDBI = +0.1125`**, **`ΔBSI = +0.1079`** vs 2021! (`Post-Monsoon` was normal: `ΔNDVI = +0.0092`.)
   - **Direct Impact on Classification:** Because **`NDVI_min`** is our #1 RF feature, hazy Kharif depressed `NDVI_min` and raised `NDBI`/`BSI`, artificially inflating **Built-up (`529.3 km²`)** and **Barren (`105.7 km²`)**, suppressing **Vegetation (`374.6 km²`)**, and dropping district confidence to **`70.73%`** — visibly darkening the western orbit-seam in [lulc_confidence_2019_2026_grid.png](figures/phase6/lulc_confidence_2019_2026_grid.png)!
   - **Rule:** **Do NOT use raw `2019` as an unsmoothed change-detection baseline for Built-up or Vegetation without Phase 7 temporal consistency filtering!**
2. **`2022` (`KS = 0.277`, HIGH DRIFT):**
   - **Exact Culprit: `2022 Kharif` + drier `2022 Zaid`** (`Kharif ΔNDVI = −0.1266`, `ΔB11 = +0.0739`, `ΔNDBI = +0.0929`, `ΔBSI = +0.0900`; `Zaid ΔB11 = +0.0273`). Milder than 2019 (`mean conf = 74.31%`), but still flagged.
3. **`2020` (`Barren / Open Land` Caveat Preserved):**
   - Retains the documented Phase 4/5 cross-year transfer weakness (`96.4% → 81.5%` Barren recall vs `ESA v100`). Note also `2020 Kharif` had the lowest clear-obs count (`4.78` obs/px!).
4. **`2026*` (`PARTIAL-YEAR` Product):**
   - Strictly restricted to observations **`2026-01-02 → 2026-12-23 UTC`** (`357/365` days = `97.8%`). Contains **`0.017 km²` (`170` px = `0.0004%`)** genuine preserved NoData where mask criteria were unmet — **never fabricated**.

---

## 3. Raw Unsmoothed Flip Diagnostics (`lulc_unexpected_flips_qc.csv`)

| Pair | Changed (km²) | Change % | Agri → Built (km²) | Built → Agri *(unlikely!)* | Built ↔ Water *(implausible)* |
|---|---:|---:|---:|---:|---:|
| `2019→2020` | 618.6 | **14.67%** | 82.2 | **115.0** | 4.8 |
| `2020→2021` | 523.5 | 12.42% | 92.8 | 88.8 | 3.5 |
| `2021→2022` | 522.7 | 12.40% | 90.3 | 91.8 | 3.4 |
| `2022→2023` | 498.1 | 11.82% | 74.2 | 95.9 | 2.6 |
| `2023→2024` | 459.1 | 10.89% | 44.2 | **110.4** | 2.4 |
| `2024→2025` | 430.0 | **10.20%** | 80.9 | **50.1** *(lowest!)* | 1.5 |
| `2025→2026*` | 440.6 | 10.45% | 67.3 | 57.8 | 1.9 |
| `2019→2026*` | 820.4 | 19.46% | 89.2 | 130.5 | — |

### Critical Honest Findings Entering Phase 7
1. **Unlikely `Built-up → Agri` Flips (`50.1–115.0 km²/yr`):** Driven by rural Azamgarh's mixed `10 m` village-fringe pixels (`conf_built_pct` is only `60.6–65.8%` district-wide vs `87.9%` on pure consensus points!). **MUST apply & document temporal consistency filtering (e.g., 3-year majority / irreversible-built-up rule) in Phase 7 before computing net urban expansion or feeding CA-Markov in Phase 8!**
2. **Water Bodies Apparent Drop (`88–93 km²` in 2019–2020 → `46–47 km²` in 2023–2026):** **Do NOT blindly claim 47% permanent water loss!** In `2019–2021`, `conf_water_pct` was lower (`63.3–69.0%`) vs `2023–2026` (`70.1–72.8%`). Phase 7 MUST cross-check this Water change directly against independent `MNDWI` thresholds & Ghaghara/Saryu monsoon water extent!
3. **2024 Built-up Dip (`407.9 km²`):** Temporary oscillation relative to `2023 (471.6 km²)` and `2025 (433.2 km²)` — another direct motivator for Phase 7 temporal smoothing!
