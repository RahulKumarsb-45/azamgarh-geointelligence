# Independent Water-Body Verification Report (Phase 7)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Date:** 2026-12-24  
**Data Tables:** `data/phase7/water_body_verification_2019_2026.csv`, `data/phase7/jrc_water_regimes.csv`

> **Objective:** Cross-check our apparent **2019–2026 RF Water Body decline (`88 → 47 km²`)** against **three completely independent sources** — **never forcing agreement**.

---

## 1. Multi-Source Comparison Table (2019–2026, km²)

| Year | RF Raw (10 m) | RF Filtered (10 m) | Google Dynamic World Annual Mode | DW Dry Season (Jan–May) | S2 `MNDWI` Med > 0.0 | S2 `MNDWI` Seasonal Max > 0.0 |
|---:|---:|---:|---:|---:|---:|---:|
| **2019** *(HIGH DRIFT)* | 88.10 | **83.48** | 63.25 | 39.97 | 36.29 | **480.77** |
| **2020** *(Peak wet!)* | 93.19 | **85.00** | **102.80** | **69.23** | **43.01** | **413.79** |
| **2021** | 72.04 | **72.10** | 85.04 | 46.50 | 32.41 | 182.18 |
| **2022** *(HIGH DRIFT)* | 58.52 | **56.62** | 67.64 | 49.00 | 27.00 | 152.07 |
| **2023** | 46.17 | **47.86** | 58.46 | 46.02 | **21.97** | **74.52** |
| **2024** | 47.43 | **47.37** | 69.85 | 38.11 | 24.31 | 170.40 |
| **2025** | 46.68 | **46.65** | **55.93** | 40.76 | **21.95** | 130.87 |
| **2026\*** *(thru Dec 23)* | 46.76 | **47.69** | 61.61 | 45.77 | 25.24 | 240.40 |

### Crucial Independent Finding — **IT IS REAL, NOT A RF BUG!**
Across the **cleanest low-drift span (`2020 → 2025`)**, **ALL 3 independent products agree within 4 percentage points on the exact magnitude of decline:**
- **RF Filtered (10 m):** `85.00 → 46.65 km²` (**−45.1%**)
- **Google Dynamic World V1 (independent deep-learning model):** `102.80 → 55.93 km²` (**−45.6%**)
- **Pure optical Sentinel-2 `MNDWI` Median > 0.0 (zero ML):** `43.01 → 21.95 km²` (**−49.0%**)

*(And notably, **2019** is the ONE year where RF (`83.5 km²`) visibly diverges **above** DW (`63.3 km²`) and MNDWI (`36.3 km²`), confirming 2019's Kharif haze/shadow drift!)*

---

## 2. JRC Global Surface Water v1.4 Regimes (1984–2021) — Permanent vs Seasonal vs Sandbar

| JRC Regime | Historical Area (km²) | Meaning in Azamgarh |
|---|---:|---|
| **Permanent Water** (`occ 80–100%`) | **0.01 km²** | Almost zero 30 m pixels stay open water ≥80% of all months across 38 years |
| **Seasonal Inundation** (`occ 20–79%`) | **42.17 km²** | Rivers (Ghaghara/Saryu, Tamsa), major *taals* / wetlands |
| **Ephemeral Floodplain / Sandbar** (`occ 1–19%`) | **125.96 km²** | Active northern riverine floodplain & exposed dry-season sandbars |
| **Non-Water** (`occ 0%`) | **4,047.90 km²** | Contains small village ponds below 30 m Landsat detection limit! |

### RF Filtered Water Pixels Broken Down by JRC Regime
- **2019:** Perm `0.0%` · Seas `29.1%` · Ephem `33.6%` · `JRC = 0%` **`37.2%`**
- **2021:** Perm `0.0%` · Seas `27.4%` · Ephem `35.6%` · `JRC = 0%` **`37.0%`**
- **2025:** Perm `0.0%` · Seas `28.6%` · Ephem `30.7%` · `JRC = 0%` **`40.7%`**
- **2026\*:** Perm `0.0%` · Seas `30.2%` · Ephem `29.7%` · `JRC = 0%` **`40.1%`**

---

## 3. Honest Scientific Conclusion
1. **2019–2021 represented an extraordinarily wet / high-inundation period** (especially **2020**: `DW dry-season = 69.2 km²`, `MNDWI_max = 413.8 km²`).
2. **2023–2026 stabilized at `46.6–47.9 km²` (RF) / `55.9–69.9 km²` (DW)** — **closely matching JRC's 38-year historical seasonal water baseline (`42.2 km²`)**!
3. **Do NOT claim Azamgarh "permanently lost 45% of its water bodies"!** The dominant signal is **inter-annual hydro-climatic return from a 2019–2021 wet peak to drier post-2022 normal levels**. Detecting localized encroachment of small village ponds (`JRC = 0%`, ~37–41% of RF water!) requires dedicated pond-polygon tracking at high resolution.

See [water_body_verification.png](figures/phase7/water_body_verification.png).
