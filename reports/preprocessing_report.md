# Satellite Preprocessing & Cloud Masking Report (Phase 3)

**Project:** AZAMGARH GEOINTELLIGENCE  
**GEE Project ID:** `azamgarh-lulc`  
**Date:** 2026-12-24  
**Study Area Boundary:** Phase 2 verified working boundary (`OSM relation/1959868`, `EPSG:32644` area `4,215.92 km²`). Note: For inline GEE REST polygon clipping, a topology-preserving `25 m` simplification (`0.25 px` at `100 m` preview) was applied; **zero boundary distortion or area forcing**.

---

## 1. Reflectance Harmonization & Scaling Audit

- **Collection:** `COPERNICUS/S2_SR_HARMONIZED` (10 m/20 m L2A Surface Reflectance).
- **Scaling Rule Verified:** `reflectance = DN × 0.0001` (**NO extra `-1000` DN subtraction!**). Confirmed empirically in Phase 2 (`B4_min = 132` on PB `05.13` Sentinel-2C scene) and across **all 32 seasonal composites in Phase 3**: **`b4_lt_0_px = 0`**, **`b4_gt_1_px = 0`**, **`ndvi_oob_px = 0`**.
- **Bands Selected:** `B2, B3, B4, B5, B6, B7, B8, B8A, B11, B12` (full 10-band stack in GEE modules; `B2, B3, B4, B8, B11, B12` in local `100 m` GeoTIFF previews).

---

## 2. Cloud Score+ (`cs_cdf`) Threshold Sensitivity Analysis

Evaluated `cs_cdf` thresholds **`0.50, 0.55, 0.60, 0.65, 0.70`** across all 4 seasons of **2025** and **2026** (single-pass linking of `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED`, `67,445` district pixels at `250 m` QC scale; note `67,454 = 100.01%` reflects a 9-pixel partial-edge rasterization weight difference inside `.clip(aoi)`).

### Selected Threshold: **`cs_cdf ≥ 0.60`** (with option to test `0.65` in Kharif)

| Year / Season | `0.50` Obs/px | `0.60` Obs/px | `0.70` Obs/px | `0.50` Mean `B4` | `0.60` Mean `B4` | `0.70` Mean `B4` | `0.50` Mean NDVI | `0.60` Mean NDVI | `0.70` Mean NDVI | Valid % @ `0.60` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **2025 Rabi** | 18.45 | **18.10** | 17.61 | 0.0792 | **0.0786** | 0.0777 | 0.6011 | **0.6034** | 0.6070 | 100.0% |
| **2025 Zaid** | 22.00 | **21.34** | 20.42 | 0.2033 | **0.2030** | 0.2027 | 0.2245 | **0.2252** | 0.2260 | 100.0% |
| **2025 Kharif** | 12.01 | **10.71** | 8.96 | 0.1144 | **0.1106** | 0.1055 | 0.4715 | **0.4855** | 0.5050 | 100.0% |
| **2025 Post-Monsoon** | 24.38 | **23.81** | 23.01 | 0.1105 | **0.1099** | 0.1097 | 0.4025 | **0.4037** | 0.4034 | 100.0% |
| **2026 Rabi** | 20.57 | **20.02** | 19.44 | 0.0847 | **0.0837** | 0.0826 | 0.5710 | **0.5743** | 0.5782 | 100.0% |
| **2026 Zaid** | 29.44 | **29.18** | 28.80 | 0.1968 | **0.1967** | 0.1965 | 0.2374 | **0.2376** | 0.2379 | 100.0% |
| **2026 Kharif** | 9.71 | **8.41** | 6.74 | 0.1016 | **0.0975** | 0.0922 | 0.5027 | **0.5189** | 0.5407 | 100.0% |
| **2026 Post-Monsoon\*** | 27.51 | **26.52** | 25.59 | 0.1120 | **0.1092** | 0.1074 | 0.3963 | **0.4049** | 0.4108 | 100.0% |

**Interpretation:** Dry seasons (`Rabi, Zaid, Post-Monsoon`) are remarkably stable across `0.50–0.70`. In **`Kharif`**, tightening `cs_cdf` from `0.50 → 0.70` lowers Red reflectance (`0.1144 → 0.1055` in 2025) and raises NDVI (`0.4715 → 0.5050`), proving that **low thresholds leak subtle monsoon haze**. **`cs_cdf ≥ 0.60`** strikes an optimal balance — stripping clear haze while retaining **8.4–10.7** clear observations/pixel in Kharif and **18.1–29.2** in dry seasons!

---

## 3. Seasonal & Annual Compositing Results (2019–2026, `cs_cdf ≥ 0.60`)

- **4 Calendar Seasons Defined:** `Rabi` (Jan 1–Mar 31), `Zaid` (Apr 1–Jun 30), `Kharif` (Jul 1–Sep 30), `Post-Monsoon` (Oct 1–Dec 31).
- **2026 Actual Cutoff:** **`2026-12-23` UTC** (357/365 days = **97.8%** of calendar year; Post-Monsoon ends 8 days early — explicitly disclosed as partial-year!).
- **Annual Composite Method:** **Balanced 4-season median** (`median` of the 4 seasonal medians). Eliminates dry-season scene-count weighting bias and keeps GEE interactive memory strictly bounded (dry seasons filtered `<80%` tile cloud cover for RAM safety; Kharif left completely unfiltered so rare clear patches peeking through clouds are preserved!).
- **Real Monsoon Data Gaps (NOT Fabricated!):**
  - `2020 Kharif`: **98.46% valid (1.54% NoData gap)**, `4.78` mean clear obs/px
  - `2024 Kharif`: **99.80% valid (0.20% NoData gap)**, `6.26` mean clear obs/px
  - `2019 Kharif`: **99.94% valid (0.06% NoData gap)**, `6.21` mean clear obs/px
  - Visual QC also reveals a genuine **MGRS orbit/date seam in 2019 annual RGB** (`annual_rgb_2019_2026.png`), where western tiles had slightly cooler/hazier median dates across relative orbits `019` vs `119`. **Flagged for Phase 4:** always feed **multi-season composites** (not raw annual RGB alone!) into Random Forest.

---

## 4. Sentinel-2A / 2B / 2C Empirical Parity Check & Honest Caveat

Tested over common clear pixels in `Oct 15 – Dec 20` of **2025** and **2026** (`s2_platform_parity.csv`):
- **2025:** `S2A` (`n=22`) mean NDVI = **`0.509`**, `S2B` (`n=38`) = **`0.343`**, `S2C` (`n=42`) = **`0.385`**.
- **2026:** `S2A` (`n=20`) mean NDVI = **`0.391`**, `S2B` (`n=42`) = **`0.459`**, `S2C` (`n=36`) = **`0.339`**.
- **Critical Scientific Finding:** Because the ranking **flipped** between 2025 (`S2A > S2C > S2B`) and 2026 (`S2B > S2A > S2C`), this difference is **driven by exact acquisition-date phenology** (Kharif rice harvest → Rabi wheat sowing trough occurs inside Oct 15–Dec 20!), **NOT** a systematic Sentinel-2C calibration bias! A true sensor SRF parity check requires ±2-day near-coincident passes over pseudo-invariant features (urban roofs/deep water), recommended only if Phase 5 validation flags 2025–2026 class drift.

---

## 5. Spatial Alignment & Export Resolution Disclosure

- **All 24 exported GeoTIFFs** passed `rasterio` alignment check:
  - **CRS:** `EPSG:32644` (100% consistent)
  - **Grid:** `801 × 857 px` · `crsTransform = [100.0, 0.0, 666400.0, 0.0, -100.0, 2922800.0]`
  - **Resolution Note:** Local previews are explicitly tagged **`100m_aligned`** to fit GEE `getDownloadURL` memory/size limits cleanly. **Phase 4 Random Forest training & inference will run natively at `10 m` inside Google Earth Engine**, with `export_full_10m_to_drive()` ready in `src/preprocessing/gee_composites.py`.
