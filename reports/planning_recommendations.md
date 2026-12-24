# Evidence-Based Planning Recommendations — Azamgarh District (Phase 9)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Scope:** District-level land-use, agricultural, water, vegetation, urban, and Purvanchal Expressway corridor management (`2026–2030+`)

> **Separation Rule:** Each item below distinguishes **[EVIDENCE]** *(grounded in verified Phase 3–9 observations or cited literature)* from **[POLICY OPTION]** *(proposed institutional/planning action — requires local feasibility, legal, and budgetary review)*.

---

## 1. Sustainable Agricultural Land Management
- **[EVIDENCE]** Core cropland covers `~73–75%` of Azamgarh (`94.0%` persistence `2020→2025`), with **`68.18 km²` (`2.06%`) in `Very High` and `422.67 km²` (`12.74%`) in `High` spatial conversion exposure** (`100 m` proxy). `REF-08` confirms saline/alkaline *usar* soils (`pH 7.6–10.1`, `EC 0.76–48.3 dS/m`); `REF-06` documents farmer-managed agroforestry across 4 blocks.
- **[POLICY OPTION]**
  1. Prioritize **non-prime / degraded / saline (*usar*) parcels** for non-agricultural construction before converting multi-cropped alluvial cropland.
  2. Strengthen **soil-health & salinity reclamation** extension programs in salt-affected blocks identified in `REF-08` (gypsum/organic amendments + salt-tolerant varieties, verified with Krishi Vigyan Kendra Azamgarh).
  3. Expand **field-boundary agroforestry incentives** (`REF-06`) to diversify income and stabilize rural green cover without retiring core cereal acreage.
  4. Integrate official **UP Agriculture Dept. crop-yield statistics** to track productivity alongside physical acreage.

## 2. Water-Body Conservation & Hydrological Monitoring
- **[EVIDENCE]** Surface water is overwhelmingly **seasonal** (`JRC permanent = 0.01 km²`, `seasonal = 42.17 km²`), and **`37–41%` of `10 m` RF water pixels are small ponds (`JRC = 0%`)** invisible to 30 m Landsat archives. `NEW-03`, `NEW-04`, and `REF-11` report pollution/anthropogenic pressures on the **Tamsa River** and **Norway Taal (Narwa Taal)**; `REF-02` links poor urban WQI to land use in Azamgarh City.
- **[POLICY OPTION]**
  1. Maintain a **geo-tagged village pond (*pokhari*/*talab*) cadastre** using high-resolution imagery (`≤10 m` + drone/field checks) to detect encroachment invisible to 30 m monitoring (supporting Mission Amrit Sarovar–style rejuvenation).
  2. Enforce **seasonal wetland buffer zones** around Tamsa River margins and Norway Taal; pair with decentralized wastewater interception in urban wards flagged by `REF-02`.
  3. Align district irrigation & recharge planning strictly with **CGWB NAQUIM (`REF-12`, 2022)** piezometer/aquifer data — **never** rely on surface-water satellite maps alone to set extraction limits.

## 3. Vegetation Protection & Green-Cover Continuity
- **[EVIDENCE]** Inland agroforestry/groves form `~90%` of Vegetation (`361.6 → 416.3 km²`, `100 m`, `2020→2026*`), while riparian margins cover `~10%` (`29.2 → 46.8 km²`). `REF-03` links urban green-space loss/shifts to thermal (LST) externalities in **Azamgarh City**.
- **[POLICY OPTION]**
  1. Preserve mature **urban canopy and pocket parks** inside Azamgarh City and municipal towns to mitigate heat-island exposure (`REF-03`).
  2. Stabilize **Ghaghara/Saryu and Tamsa riparian buffers** with native grasses/trees rather than hard bank paving or encroachment.
  3. Under rapid development scenarios (`Development 2030`: Built-to-Veg ratio `8.93` vs `0.25` in `Conservation`), pair new commercial/industrial permits with **mandatory compensatory plantation & permeable green setbacks**.

## 4. Planned Urban Expansion & Settlement Infrastructure
- **[EVIDENCE]** Azamgarh exhibits **`9,855` dispersed Built-up patches** (`mean 3.78 ha`, `LPI 0.377% = 16.0 km²` Azamgarh City), with `88.98%` of cropland within `500 m` of Built-up pixels. `REF-02`, `NEW-01`, and `NEW-07` highlight urban water-quality and low-income neighborhood health vulnerabilities.
- **[POLICY OPTION]**
  1. Favor **compact infill & brownfield redevelopment** around Azamgarh City and towns (`ADA Master Plan` aligned) rather than dispersed leapfrog plots along village roads.
  2. Prioritize **stormwater drainage, piped drinking water, and fecal-sludge/sewerage upgrades** in vulnerable wards highlighted in `REF-02`/`NEW-01` before further densification.
  3. Establish **peri-urban agricultural containment edges** separating municipal expansion zones from prime rural farmland.

## 5. Purvanchal Expressway Corridor Land-Use Management
- **[EVIDENCE]** `0–500 m` ROW experienced **`+7.92 pp` net Built-up (`+9.49 pp` DiD)** and **`Barren→Built = 9.59%` (`33×` control)**; optical **`ΔNDBI` (`+0.0134` to `+0.0193`)** confirms secondary corridor pressure across `500 m–5 km`; `0–500 m` **`ΔMNDWI = −0.0370`** (`3.4×` steeper drying than control). **`REF-05`** (`n=330` survey) documents livelihood disruption, livestock loss, and inadequate long-term security from one-time compensation.
- **[POLICY OPTION]**
  1. **Node-based zoning (not ribbon sprawl):** Concentrate logistics, agro-processing, and industrial development at designated interchanges (e.g., **Salarpur** junction) with dedicated service roads, keeping intervening stretches agricultural/buffered.
  2. **Hydraulic cross-drainage audit:** Inspect culverts, embankment drainage, and localized waterlogging risk in `0–500 m` segments exhibiting steep `ΔMNDWI` drops (`−0.0370`).
  3. **Post-acquisition livelihood safeguards:** Supplement one-time monetary compensation with **skill-building, local MSME credit, livestock/fodder support, and transparent tenure verification** (including resolving *sarkari patta* grievances noted in policy context).

## 6. District-Level Monitoring & Scientific Governance
- **[EVIDENCE]** Annual satellite classification has known caveats (`2019`/`2022` Kharif drift, `100 m` resampling bias, low `2–3 yr` `FoM = 2.04–3.49%`, **`0/100` manual HRI audit still pending**).
- **[POLICY OPTION]**
  1. **Complete the 100-point manual HRI audit** (`data/phase5/manual_hri_audit_results.csv` + `hri_audit_workbench.html`) and add **field GPS ground-truth points** before using LULC layers for legal or statutory zoning.
  2. Maintain **annual Sentinel-2 monitoring updates** (full-year `2026` once `2026-12-31` closes + `2027` onward) with strict temporal consistency checks and explicit `Cloud Score+` QC logs.
  3. Re-calibrate future-prediction models only after a **≥8–10 year clean annual archive** accumulates (`2020–2030`) to test whether long-horizon `FoM` materially surpasses `Persistence_Null`.
