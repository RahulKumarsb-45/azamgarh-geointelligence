# Water Bodies & Vegetation Assessment — Azamgarh District (Phase 9)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Visual:** [water_vegetation_dynamics.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase9/water_vegetation_dynamics.png)  
**Data Tables:** [water_body_verification_2019_2026.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase7/water_body_verification_2019_2026.csv) · [jrc_water_regimes.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase7/jrc_water_regimes.csv) · [vegetation_riparian_vs_inland_2019_2026.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase9/vegetation_riparian_vs_inland_2019_2026.csv)

> **Hydrological Integrity Rule:** **Do NOT infer groundwater availability, water-table depth, or aquifer depletion from Sentinel-2 surface-water classification.** Optical satellites measure open-water reflectance only.

---

## 1. Permanent, Seasonal & Ephemeral Surface-Water Distribution **[OBS]**
Using **JRC Global Surface Water v1.4 (`1984–2021`, 30 m Landsat)** overlaid on Azamgarh District:
- **Permanent Water (`occurrence 80–100%`):** **`0.01 km²`** — virtually zero 30 m pixels maintain year-round open water across 38 years, emphasizing extreme monsoonal seasonality.
- **Seasonal Inundation (`occurrence 20–79%`):** **`42.17 km²`** — active river channels (Ghaghara/Saryu northern boundary, Tamsa/Tons) and larger perennial/semi-perennial *taals* & wetlands.
- **Ephemeral Floodplain & Sandbars (`occurrence 1–19%`):** **`125.96 km²`** — braided northern floodplain shifting seasonally between water, wet mud, vegetation, and bright sandbars.
- **Small Village Ponds Below Landsat Limit (`JRC = 0%`):** **`37.0%–40.7%`** of our `10 m` RF Water Body pixels fall inside `JRC = 0%`, highlighting the ecological and irrigation importance of small scattered ponds (*pokharis*/*talabs*) invisible to 30 m archives.

## 2. Independent Verification of Surface-Water Change (`2019–2026*`) **[OBS]**
| Period / Metric | RF Filtered (`10 m`) | Google Dynamic World V1 | Optical S2 `MNDWI > 0` | Consensus Finding |
|---|---:|---:|---:|---|
| **`2020` (Wet Peak)** | `85.00 km²` | `102.80 km²` | `43.01 km²` | High pre-monsoon & annual inundation (`DW dry-season = 69.2 km²`). |
| **`2025` (Post-Peak)** | `46.65 km²` | `55.93 km²` | `21.95 km²` | Close to JRC 38-yr seasonal baseline (`42.17 km²`). |
| **`2020 → 2025` Δ (%)** | **`−45.1%`** | **`−45.6%`** | **`−49.0%`** | **Real hydro-climatic return**, NOT a Random Forest error! |
| **`2026*` (thru Dec 23)** | `47.69 km²` | `61.61 km²` | `25.24 km²` | Stable seasonal equilibrium (`MNDWI_max = 240.4 km²`). |

- **Fragmentation check (`100 m`):** Water patches dropped from **`1,843`** (`2020`, `LPI = 0.639%`) to **`965`** (`2025`, `LPI = 0.241%`) and **`986`** (`2026*`, `LPI = 0.251%`). Small ephemeral depression pools vanished after the wet `2019–2021` spike, while main seasonal rivers/taals persisted.
- **2019 drift note:** Only `2019` diverged (`RF 83.5` vs `DW 63.3` vs `MNDWI 36.3 km²`), confirming Phase 6's `2019 Kharif` haze/shadow drift (`KS = 0.488`).

## 3. Water Quality & Groundwater Context (External Verified Literature) **[LIT]**
- **Groundwater Management Plan (official agency report):** CGWB **Azamgarh Groundwater Management Plan (NAQUIM, 2022)** (`REF-12`, [cgwb.gov.in](https://cgwb.gov.in/cgwbpnm/publication-detail/880)) maps the district's alluvial aquifers (*Bhangar* / *Kachhar*) and serves as the authoritative reference for groundwater recharge & extraction status *(full PDF not locally inspected — exact block-wise stage percentages intentionally withheld until PDF verified)*.
- **Urban & Municipal Drinking Water:** Ajmal & Jamal (2023, `REF-02`, Springer book chapter, DOI `10.1007/978-3-031-21587-2_25`) link poor WQI (`5/9` samples in Bazbahadur, Harbanshpur, Paharpur, Sarfuddeenpur) with urban LULC in Azamgarh City; Alauddin & Yadav (2019, `REF-10`, *IJRSR Case Report*, DOI `10.24327/ijrsr.2019.1001.3073`) report elevated TDS and moderate hardness in Bilariyaganj Nagar Panchayat.
- **Surface-Water Quality:** Rai (2022, `NEW-03`) & Singh & Lal (2022, `NEW-04`) document pollution indicators along the **Tamsa River**; Gautam (2024, `REF-11`, conference abstract) documents anthropogenic stress on **Norway Taal (Narwa Taal)**.
- **Arsenic note (requires verification):** Asthana & Dwivedi (2021, `NEW-05`, *IJCRT*, non-Scopus) flag arsenic screening concerns — cited strictly as a verification lead, **not** confirmed prevalence.

## 4. Vegetation Gain, Loss & Ecological Structure **[OBS + LIT]**
- **Net trajectory (`2020 → 2025 → 2026*`):**
  - Native `10 m` filtered: `489.40 → 550.28 → 561.9 km²` (**`+12.44%`**, `2020→2025`, with `251.57 km²` swap).
  - `100 m` domain: `391.26 → 452.46 → 463.60 km²` (inland `JRC = 0%` rose `361.6 → 416.3 km²` = **`90%` share**; riparian/floodplain `JRC > 0%` rose `29.2 → 46.8 km²` = **`10%` share**).
- **Patch fragmentation (`100 m`):** Patch count rose modestly (`12,430` in `2019` → `12,893` in `2026*`), mean patch size `3.00 → 3.60 ha`, edge density `23.78 → 27.59 m/ha`.
- **Agroforestry evidence (`REF-06`, Kaushal et al. 2023):** Farmer-managed farm-boundary trees & orchards across Palhani, Bilariyaganj, Mehnagar, and Jahanaganj support **inland green cover** while creating optical `Agri ↔ Veg` spectral mixing.

## 5. Potential Implications for Irrigation & Local Ecosystems **[INT]**
- Lower seasonal open-water surface area (`~47 km²` vs `85 km²` peak) reduces **direct surface-water availability** from ephemeral depressions/ponds during drier years, potentially increasing seasonal reliance on **canal/tubewell irrigation** *(hypothesis — check UP Irrigation & CGWB pumpage records!)*.
- Loss of small village ponds (`JRC = 0%`) weakens **localized micro-recharge, livestock watering, and aquatic biodiversity refugia**, even when district-wide river channels remain intact.
- Expanding riparian vegetation on post-2020 sandbars stabilizes bank sediments locally, while inland agroforestry strengthens **habitat connectivity, microclimate buffering, and farm-income resilience** (though exact ecosystem-service values are unquantified here).
- **Exploratory 2030 note:** Under Phase 8 zero-ratchet scenarios, Water stays near seasonal equilibrium (`34.8–38.1 km²` `100 m`), while Vegetation ranges `+4.1 km²` (*Dev*) to `+28.7 km²` (*Cons*). **Inter-annual monsoon variability easily dwarfs these ±2 km² modeled Water shifts.**
