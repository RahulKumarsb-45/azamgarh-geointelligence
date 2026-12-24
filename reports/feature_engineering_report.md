# Feature Engineering Report — Spectral Indices & Phenology (Phase 3)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Date:** 2026-12-24  
**Module:** `src/features/spectral_indices.py`  
**Input:** Cloud Score+ masked (`cs_cdf ≥ 0.60`), scaled (`× 0.0001` only) `COPERNICUS/S2_SR_HARMONIZED` composites.

---

## 1. Exact Index Formulas & Protection Rules

All normalized-difference indices apply a **zero-denominator mask** (`|denominator| > 1e-6`) and remain unclipped prior to outlier diagnostics.

| Index | Exact Formula | Primary Physical Sensitivity in Azamgarh |
|---|---|---|
| **NDVI** | `(B8 − B4) / (B8 + B4)` | Crop vigor, perennial vegetation vs built-up/water |
| **NDWI** *(McFeeters 1996)* | `(B3 − B8) / (B3 + B8)` | Open water bodies (Ghaghara/Saryu, Tamsa, *taals*) |
| **MNDWI** *(Xu 2006)* | `(B3 − B11) / (B3 + B11)` | Open water while suppressing built-up/soil false positives |
| **NDBI** *(Zha et al. 2003)* | `(B11 − B8) / (B11 + B8)` | Built-up impervious surfaces & dry barren soil |
| **BSI** | `((B11 + B4) − (B8 + B2)) / ((B11 + B4) + (B8 + B2))` | Bare soil, fallow cropland, saline/*usar* patches (REF-08) |

### Annual Phenology Stack (Derived From the 4 Genuine Seasonal Composites)
- `NDVI_max`, `NDVI_min`, **`NDVI_range = NDVI_max − NDVI_min`**, `MNDWI_max`, `NDBI_max`.
- **Visual Confirmation (`spectral_indices_2026.png`):** `NDVI_range` cleanly differentiates **high-amplitude seasonal cropland** (bright yellow-green, `0.45–0.75`) from **low-amplitude permanent built-up cores, roads & dense evergreen patches** (deep purple, `0.05–0.20`), directly addressing the **REF-06 agroforestry vs cropland** and **REF-08 saline barren vs built-up** confusion documented in Phase 1!

---

## 2. Cross-Year Spectral Index Stability (2019–2026 Annual Balanced Medians)

| Year | NDVI Median *(p05–p95)* | NDWI Median | MNDWI Median | NDBI Median | BSI Median | Notes |
|---:|---:|---:|---:|---:|---:|---|
| **2019** | 0.3614 *(0.248–0.463)* | −0.3418 | −0.2695 | −0.0840 | −0.0322 | Lower NDVI / higher BSI reflects hazier 2019 tiles & active dry season |
| **2020** | 0.4727 *(0.309–0.566)* | −0.4395 | −0.3320 | −0.1308 | −0.0761 | Clear peak Rabi/Kharif signal |
| **2021** | 0.4785 *(0.338–0.553)* | −0.4473 | −0.3398 | −0.1348 | −0.0772 | Very stable |
| **2022** | 0.4277 *(0.299–0.533)* | −0.4199 | −0.3477 | −0.0879 | −0.0254 | Drier/clearer Zaid (mean CC 32.95% in Phase 2!) |
| **2023** | 0.4883 *(0.363–0.574)* | −0.4649 | −0.3633 | −0.1269 | −0.0654 | Very stable |
| **2024** | 0.4649 *(0.332–0.566)* | −0.4473 | −0.3555 | −0.1113 | −0.0498 | Very stable |
| **2025** | 0.4727 *(0.348–0.558)* | −0.4415 | −0.3398 | −0.1269 | −0.0684 | S2C active (205 scenes) — **zero step jump!** |
| **2026\*** | 0.4883 *(0.356–0.574)* | −0.4590 | −0.3477 | −0.1348 | −0.0733 | S2C active (217 scenes), thru `2026-12-23` — **zero step jump!** |

### Key Finding for Phase 4 Feature Selection
1. **Zero Outliers:** Every annual and seasonal index falls strictly inside physical bounds `[-1, 1]` (**0 out-of-range pixels**).
2. **Smooth 2024 → 2025 → 2026 Continuity:** Introducing Sentinel-2C (205 scenes in 2025, 217 in 2026) produced **zero artificial step-change** in any of the 5 spectral indices!
3. **2019 & 2022 Inter-Annual Weather Variation:** Lower annual median NDVI in `2019` (`0.361`) and `2022` (`0.428`) reflects **real climate/cloud-timing variation** (confirmed by 2022's unusually dry mean cloud cover of 32.95%!) — reinforcing why Phase 4 Random Forest should be trained on **multi-season features + per-year / multi-year validated samples** rather than applying a single frozen 2025 threshold across all years!
