# Sentinel-2 L2A Satellite Data Inventory Report (2019–2026)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Query Date (UTC):** 2026-12-24  
**Verified Working AOI:** Azamgarh District (`OSM relation/1959868`, 4,215.92 km² in `EPSG:32644`)  
**Archive Queried:** **Official ESA Copernicus Data Space Ecosystem (CDSE) OData v1** — Collection `SENTINEL-2`, `productType = S2MSI2A` (exact upstream product feeding Google Earth Engine `COPERNICUS/S2_SR_HARMONIZED`).

> **Important Transparency Notice:** Google Earth Engine authentication has saved OAuth credentials but **no registered Cloud Project ID**, so **`GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` (`cs_cdf`)** pixel-level cloud scores and GEE-internal collection parity could **not** yet be queried. **No `cs_cdf` values or GEE counts have been fabricated.** All scene counts, dates, processing baselines, cloud-cover percentages, and platform breakdowns below come **100% live from ESA Copernicus CDSE**.

---

## 1. Spatial Tiling & Orbit Geometry

- **Exact MGRS Tiles Intersecting Azamgarh:** **`44RPP`**, **`44RPQ`**, **`44RQP`**, **`44RQQ`** (4 tiles, all in **UTM Zone 44N / `EPSG:32644`**).
- **Relative Orbits:** **`019`**, **`119`**.
- **Spatial Coverage:** Full district coverage across all 8 years; zero months with missing acquisitions (`NO_DATA = 0`).

---

## 2. Year-by-Year Sentinel-2 L2A Inventory (2019–2026)

*(Counts below reflect **deduplicated unique `tile + date + platform` observations** after removing 35 reprocessed/duplicate catalog records; raw catalog total = **3,705** records, unique = **3,670** scenes.)*

| Year | Unique Scenes | Dup/Reproc | Unique Dates | First Date | Latest Date | CC < 20% | CC < 30% | CC < 50% | Mean CC % | S2A | S2B | S2C | Full Year? |
|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **2019** | 438 | 2 | 146 | 2019-01-01 | 2019-12-30 | 204 | 225 | 253 | 41.95% | 222 | 216 | 0 | YES (4/4 seasons) |
| **2020** | 442 | 1 | 147 | 2020-01-01 | 2020-12-31 | 178 | 198 | 237 | 46.30% | 220 | 222 | 0 | YES (4/4 seasons) |
| **2021** | 434 | 7 | 144 | 2021-01-03 | 2021-12-31 | 185 | 200 | 232 | 44.42% | 216 | 218 | 0 | YES (4/4 seasons) |
| **2022** | 438 | 3 | 146 | 2022-01-03 | 2022-12-31 | 238 | 258 | 293 | 32.95% | 220 | 218 | 0 | YES (4/4 seasons) |
| **2023** | 438 | 2 | 146 | 2023-01-03 | 2023-12-31 | 198 | 215 | 258 | 41.99% | 218 | 220 | 0 | YES (4/4 seasons) |
| **2024** | 438 | 10 | 144 | 2024-01-03 | 2024-12-30 | 189 | 209 | 247 | 43.01% | 220 | 212 | **6** | YES (4/4 seasons) |
| **2025** | **518** | 9 | **158** | 2025-01-02 | 2025-12-30 | 220 | 236 | 276 | 44.88% | 94 | 220 | **204** | YES (4/4 seasons) |
| **2026\*** | **524** | 1 | **159** | 2026-01-02 | **2026-12-23** | **258** | **282** | **323** | 38.57% | 100 | 208 | **216** | **PARTIAL-YEAR (thru Dec 23)** |
| **Total** | **3,670** | **35** | — | — | — | **1,670** | **1,823** | **2,119** | — | **1,510** | **1,734** | **426** | — |

*\*2026 Cutoff Disclosure:* Latest available ESA Copernicus L2A observation intersecting Azamgarh is **`2026-12-23` UTC** (357 of 365 calendar days elapsed = **97.8% of year**; final 8 days of December 2026 pending acquisition/ingestion).

---

## 3. Seasonal Clear-Scene Availability (`CC < 30%`, Tile Metadata Proxy)

| Year | Rabi / Winter (Jan–Mar) | Zaid / Pre-Monsoon (Apr–Jun) | Monsoon / Kharif (Jul–Sep) | Post-Monsoon (Oct–Dec) |
|---:|---:|---:|---:|---:|
| 2019 | 79 *(108)* | 83 *(112)* | **5** *(108)* | 58 *(110)* |
| 2020 | 51 *(112)* | 51 *(108)* | **8** *(110)* | 88 *(112)* |
| 2021 | 74 *(108)* | 41 *(108)* | **8** *(110)* | 77 *(108)* |
| 2022 | 76 *(108)* | 86 *(108)* | **7** *(110)* | 89 *(112)* |
| 2023 | 61 *(108)* | 69 *(108)* | **11** *(110)* | 74 *(112)* |
| 2024 | 57 *(108)* | 59 *(108)* | **3** *(108)* | 90 *(114)* |
| 2025 | 75 *(106)* | 59 *(138)* | **13** *(136)* | 89 *(138)* |
| 2026* | 71 *(122)* | 102 *(138)* | **9** *(134)* | 100 *(130)* |

*(Parentheses show total intersecting scenes.)*

### Key Empirical Insight — Monsoon Cloud Gap
- **Months with ZERO clear scenes (`CC < 30%`):** **`2019-08`, `2019-09`, `2021-08`, `2023-07`, `2024-07`** (5 monsoon months across 8 years).
- **Implication for Phase 3:** Do **not** build a standalone July–September optical composite. Use **3 high-clarity composite windows** every year:
  1. **Rabi / Winter (`Jan 1 – Mar 31`)**: 51–79 clear scenes/year
  2. **Zaid / Pre-Monsoon (`Apr 1 – Jun 30`)**: 41–102 clear scenes/year
  3. **Post-Monsoon (`Oct 1 – Dec 31`)**: 58–100 clear scenes/year
  - Optional: Monsoon scenes masked aggressively by **Cloud Score+ `cs_cdf`** can contribute **annual `NDVI_max` / `MNDWI_max`** only where valid clear pixels exist!

---

## 4. Processing Baseline & Sentinel-2C Quality Audit

### Processing Baselines Observed (Unique Scenes)
| Processing Baseline | Unique Scenes | Share | Harmonization Note |
|---|---:|---:|---|
| `03.01` | 4 | 0.1% | Pre-offset baseline (Jan 2022) |
| `04.00` | 4 | 0.1% | Transition baseline (+1000 DN offset) |
| `05.00` | 1,314 | 35.8% | Retroactively reprocessed Collection-1 era (+1000 DN offset) |
| `05.10` | 1,108 | 30.2% | Collection-1 (+1000 DN offset) |
| `05.11` | 760 | 20.7% | Collection-1 (+1000 DN offset) |
| `05.12` | 336 | 9.2% | Collection-1 (+1000 DN offset) |
| `05.13` | 144 | 3.9% | Latest observed baseline (+1000 DN offset) |

- **Critical Technical Finding:** Because ESA retroactively reprocessed 2019–2021 archives to **PB `05.00`**, **3,666 / 3,670 unique scenes (99.89%)** belong to the **PB ≥ 04.00 offset era**! In Google Earth Engine, **`COPERNICUS/S2_SR_HARMONIZED` automatically removes the +1000 DN offset** — **never subtract 1000 manually** when using `_HARMONIZED` (divide by `10000.0` only).

### Sentinel-2C Contribution (2024–2026)
- **2024:** 6 early commissioning scenes
- **2025:** **204 scenes (39.4% of 2025 total!)** alongside S2B (220) and extended S2A (94) → lifted annual availability from ~438 to **518 unique scenes (+18.3%)**
- **2026:** **216 scenes (41.2% of 2026 total!)** alongside S2B (208) and S2A (100) → **524 unique scenes**
- **Implication (Evidence-Based, No Alarmism):** More observations meaningfully *improve* cloud-free compositing opportunities in 2025–2026. Because Sentinel-2C's MSI exhibits slight published spectral-response-function (SRF) differences vs S2A/S2B (notably red-edge `B5`), Phase 3 will run a quick **same-season S2B vs S2C reflectance parity check** on stable pseudo-invariant features (urban roofs / deep water) rather than assuming a bias exists.

### Other Quality Checks (`data_quality_report.csv`)
- Exact duplicate UUIDs: **0** (PASS)
- Reprocessed tile+date+platform duplicates: **35** (flagged & deduplicated by latest PB)
- Invalid scene footprint geometries: **0** (PASS)
- Missing/zero file size flags: **0** (PASS)
- Band-level GEE check & Cloud Score+ (`cs_cdf`) pixel check: **PENDING** (run `src/gee/inventory_gee.py --project <PROJECT_ID>` once GEE Project ID is configured!)

---

## 5. Inventory Figures
- [sentinel2_monthly_heatmap.png](figures/sentinel2_monthly_heatmap.png)
- [sentinel2_yearly_platforms.png](figures/sentinel2_yearly_platforms.png)
- [sentinel2_seasonal_coverage.png](figures/sentinel2_seasonal_coverage.png)
