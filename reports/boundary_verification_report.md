# Azamgarh District Boundary Verification Report (Phase 2)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Verification Date:** 2026-12-24  
**Official Reference Area (Census 2011 / `azamgarh.nic.in`):** **4,054.0 km²** (8 tehsils, 22 blocks, Census 2011 code `191`, UP state code `09`, LGD district code `123`)

---

## 1. Sources Evaluated & Preservation Rule

All original downloaded boundary files were saved **unmodified** in `data/boundaries/original_boundary_files/`. **No geometry was edited, smoothed, or warped to match 4,054 km².**

| Source Key | Dataset Vintage / License | Vertices | Valid (`4326`/`32644`) | Geodesic Area (WGS84, km²) | `EPSG:32644` Area (km²) | UTM44N Distortion | Diff vs 4,054 km² | Status |
|---|---|---:|:---:|---:|---:|---:|---:|---|
| **`OpenStreetMap_Nominatim_ODbL`** (`relation/1959868`) | Live OSM / ODbL 1.0 | **6,493** | True / True | **4,214.801** | **4,215.917** | **+0.0265%** | +160.801 (+3.97%) | **Selected Working Boundary** |
| **`India_Maps_Data_UP_Districts_SOI_Census_mirror`** (`dt_code=191`) | Census 2011 mirror (`year=2011_c`) | 159 | True / True | 4,218.761 | 4,219.876 | +0.0264% | +164.761 (+4.06%) | Comparison (too generalized) |
| **`geoBoundaries_gbOpen_IND_ADM2`** (`lgdirectory.gov.in` / Pathways Data) | 2021 (updated Jan 2023) / ODbL 1.0 | 2,750 | True / True | 4,370.685 | 4,371.899 | +0.0278% | +316.685 (+7.81%) | Comparison (check eastern river border) |
| **`GADM_via_geohacker_india_district`** | Legacy pre-2015 | 796 | True / True | 3,896.629 | 3,897.555 | +0.0238% | −157.371 (−3.88%) | **Rejected (misaligned)** |
| **Survey of India ABDB** (`onlinemaps.surveyofindia.gov.in`) | Official GoI vector | — | — | — | — | — | — | **Pending manual login download** |
| **GEE `FAO/GAUL/2015/level2` & `FAO/GAUL/2025/level2`** | 2015 & 2025 (schema `GAUL2_NAME`) | — | — | — | — | — | — | **Pending GEE Project ID** (script ready: `src/gee/inventory_gee.py`) |

---

## 2. Pairwise Spatial Overlap Analysis (`EPSG:32644`)

| Source A | Source B | IoU | Intersection (km²) | Symmetric Diff (km²) |
|---|---|---:|---:|---:|
| **OSM Relation 1959868** | **Census-2011 Mirror (`dt_code=191`)** | **0.98236** | 4,180.367 | **75.059** |
| **OSM Relation 1959868** | **geoBoundaries LGD (2021)** | **0.94752** | 4,178.192 | 231.432 |
| Census-2011 Mirror | geoBoundaries LGD (2021) | 0.94442 | 4,173.094 | 245.586 |
| **OSM Relation 1959868** | Legacy GADM (`geohacker`) | 0.86974 | 3,774.117 | **565.238** |
| Census-2011 Mirror | Legacy GADM (`geohacker`) | 0.87019 | 3,777.010 | 563.410 |
| geoBoundaries LGD (2021) | Legacy GADM (`geohacker`) | 0.83674 | 3,767.216 | **735.022** |

---

## 3. Selection Justification (Why OSM, NOT Closest-to-4,054)

- **Why Legacy GADM was REJECTED despite being numerically closer (−3.88% vs +3.97%):** GADM's spatial overlap (IoU **0.837–0.870**) exhibits **563–735 km² of geometric disagreement** with all three modern/authoritative-derived boundaries. Choosing it purely for closeness to 4,054 km² would severely corrupt border-block LULC statistics!
- **Why `OpenStreetMap_Nominatim_ODbL` (`relation/1959868`) was selected as the Phase 2 working boundary:**
  1. **Highest boundary fidelity** (**6,493 vertices** vs 159 in the generalized Census mirror and 2,750 in geoBoundaries).
  2. **Strongest cross-source consensus** (**IoU = 0.98236** with the UP Census 2011 mirror `dt_code=191`, **IoU = 0.94752** with geoBoundaries LGD).
  3. **Clean topology** (`is_valid=True` in `EPSG:4326`, `EPSG:32644`, and `EPSG:6933`).
  4. **Zero artificial edits** — exact original polygon preserved.
- **Discrepancy Analysis (+160.8 km² / +3.97% vs official 4,054 km²):** The ~+4% offset between *all* modern vector boundaries (`4,215–4,371 km²`) and the tabular Census 2011 / `azamgarh.nic.in` figure (`4,054 km²`) reflects well-known differences between **cadastral/revenue village-summed tabular areas** (excluding certain active riverbeds/unmeasured tracts) and **full outer polygon delineation**, plus river-bank/administrative alignment differences along the northern Ghaghara/Saryu margin and eastern border (note `geoBoundaries` extends east to `83.510°E` vs OSM `83.468°E`).
- **Pending Authoritative Cross-Check:** Once you manually download the official **Survey of India ABDB** district shapefile (`onlinemaps.surveyofindia.gov.in`, free registration required) and provide a registered **GEE Project ID** (to export `FAO/GAUL/2015/level2` and `FAO/GAUL/2025/level2`), run the comparison again before locking the final publication polygon.

---

## 4. Coordinate Reference System (CRS) Suitability Audit

- **District Longitude Extent:** `82.66486°E – 83.46829°E` (strictly inside UTM Zone 44N: `78°E – 84°E`; central meridian `81°E`).
- **District Latitude Extent:** `25.63586°N – 26.41176°N`.
- **Empirical Distortion Verification:**
  - Exact ellipsoidal WGS84 geodesic area: **4,214.801 km²**
  - Equal-area `EPSG:6933` area: **4,214.801 km²** (`0.0000%` diff)
  - Metric `EPSG:32644` (UTM Zone 44N) area: **4,215.917 km²** (**+0.0265%**, i.e., **+1.12 km²** over the entire district!)
- **Conclusion:** **`EPSG:32644` is fully verified and suitable** for 10 m Sentinel-2 raster alignment (matching native Sentinel-2 MGRS `44R` tile projection!), spatial buffers, and hectare/km² area calculations.

---

## 5. Saved Boundary Artifacts & Previews
- Original preserved files: `data/boundaries/original_boundary_files/` (4 sources + raw JSON metadata)
- Verified working files: `azamgarh_verified_boundary_epsg4326.geojson`, `azamgarh_verified_boundary_epsg32644.geojson`, `azamgarh_verified_boundary_epsg32644.gpkg`
- Static comparison map: [boundary_comparison_map.png](figures/boundary_comparison_map.png)
- Interactive web preview map: [azamgarh_boundary_preview.html](figures/azamgarh_boundary_preview.html)
