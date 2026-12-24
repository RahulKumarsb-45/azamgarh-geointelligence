# Environmental Impact Assessment — Azamgarh District (Phase 9)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Study Area:** Azamgarh District, Uttar Pradesh, India (`EPSG:32644`)  
**Observed Window:** `2019–2026*` (`2026*` = partial-year strictly through `2026-12-23 UTC`; `2019` & `2022` high spectral drift)  
**Projected Window:** `2027–2030` (**EXPLORATORY scenarios only**; Phase 8 `FoM = 2.04%–3.49%`)  
**Supporting Visuals:** [cropland_vulnerability_and_fragmentation.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase9/cropland_vulnerability_and_fragmentation.png) · [water_vegetation_dynamics.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase9/water_vegetation_dynamics.png)

> **Evidence Separation Key:** Every claim below is tagged as **[OBS]** *(genuine Sentinel-2/GEE observation)*, **[LIT]** *(verified published research/agency report)*, **[EXP]** *(exploratory 2027–2030 prediction)*, or **[INT]** *(scientific interpretation / hypothesis)*.

---

## 1. Vegetation & Green-Cover Dynamics
- **[OBS] District-wide trend (`10 m` filtered):** Vegetation increased from `489.40 km²` (`2020`) → `550.28 km²` (`2025`, `+12.44%`) → `561.9 km²` (`2026*`). In the aligned `100 m` patch analysis, total patches rose from `12,430` (`2019`, `3.00 ha` mean) to `12,893` (`2026*`, `3.60 ha` mean), and edge density rose from `23.78 → 27.59 m/ha`.
- **[OBS] Riparian vs inland split (`100 m`):** `~90%` of vegetation sits outside JRC historical water footprints (`JRC = 0%`: `361.6 → 416.3 km²`, `2020→2026*`), representing inland orchards, farm-boundary trees, and village groves; `~10%` occupies riparian/floodplain margins (`JRC > 0%`: `29.2 → 46.8 km²`).
- **[LIT] Local thermal/urban context:** Ajmal et al. (2026, `REF-03`, *Discover Cities*, DOI `10.1007/s44327-026-00315-y`) document that urban green-space distribution in **Azamgarh City** is measurably linked to NDVI and Land Surface Temperature (LST) externalities. *(City-scale only; full PDF not locally inspected.)*
- **[INT] Interpretation:** District-wide green-cover gains likely reflect a mix of agroforestry/orchard expansion (`REF-06`), natural shrub/grass colonization of exposed riverine bars after the `2019–2021` wet peak, and `Agri ↔ Veg` phenological mixing (`251.57 km²` swap in `2020→2025`).

## 2. Water-Body Changes & Seasonal Availability
- **[OBS] Independent multi-product convergence (`2020 → 2025`):** RF Filtered `85.00 → 46.65 km²` (`−45.1%`), Google Dynamic World `102.80 → 55.93 km²` (`−45.6%`), and pure optical Sentinel-2 `MNDWI > 0` `43.01 → 21.95 km²` (`−49.0%`). Water patches (`100 m`) declined from `1,843` (`2020`) to `965` (`2025`) and `986` (`2026*`).
- **[OBS] JRC historical context (1984–2021):** Permanent water (`occ ≥ 80%`) is negligible (`0.01 km²`); seasonal water (`20–79%`) averages `42.17 km²`; ephemeral floodplain/sandbars (`1–19%`) cover `125.96 km²`. Notably `37–41%` of RF water pixels lie in `JRC = 0%` (small village ponds below Landsat's 30 m limit).
- **[LIT] Surface-water stress & quality:** Rai (2022, `NEW-03`, DOI `10.33545/27068919.2022.v4.i4c.882`) and Singh & Lal (2022, `NEW-04`, DOI `10.24214/jcbps.D.12.1.02024`) document pollution pressures on the **Tamsa River**; Gautam (2024, `REF-11`, conference abstract, DOI `10.5281/zenodo.14831704`) flags anthropogenic pressure on **Norway Taal (Narwa Taal)**.
- **[INT] Critical Guardrail:** The `2020→2025` drop reflects return from an unusually wet `2019–2021` peak to normal seasonal baseline (`~47 km²` RF vs `42.2 km²` JRC seasonal), **NOT** proof of permanent district-wide drying — and **does NOT indicate groundwater depletion**.

## 3. Built-up Expansion, Land Fragmentation & Barren Transitions
- **[OBS] Corridor-concentrated built-up growth (`10 m`):** Inside the `0–500 m` Purvanchal Expressway ring (`76.86 km²`), Built-up expanded from `11.12% → 19.05%` (`+7.92 pp`, **`+9.49 pp` DiD** vs `>5 km` control), while Barren dropped from **`14.13% → 1.55%`** as excavated construction earthworks were paved.
- **[OBS] Dispersed settlement mosaic (`100 m`):** Built-up consists of **`9,855` patches** (`2026*`, mean `3.78 ha`, largest patch `16.0 km²` = Azamgarh City). `88.98%` of all cropland lies within `500 m` of a Built-up pixel (`37.81%` within `200 m`).
- **[OBS] District-wide `Built-up` caveat:** Apparent `10 m` district decline (`466.1 → 414.9 km²`, `2020→2025`) is a verified **rural-fringe spectral drift artifact** in `>5 km` control areas, NOT real demolition.
- **[OBS] Barren / Open Land (`10 m`):** Nearly flat net (`71.69 → 71.84 km²`, `2020→2025`) yet **99.9% swap** (`93.28 km²`), reflecting dynamic riverine sandbars + expressway paving + saline patches.
- **[LIT] Saline soil context:** Singh & Prasad (2020, `REF-08`, DOI `10.18811/ijpen.v6i02.07`; `n = 77` soil samples) document alkaline/saline agricultural soils (`pH 7.6–10.1`, `EC 0.76–48.3 dS/m`), explaining spectral confusion between saline *usar* patches (`Barren`) and `Built-up` / fallows.

## 4. Agricultural Land Conversion & Potential Environmental Implications
- **[OBS]** Core cropland remained stable (`3,103.8 → 3,132.4 km²` at `10 m`, `94.0%` persistence `2020→2025`), while gross `Agri→Built` was elevated inside all expressway rings (`1.34–1.81%`) relative to `>5 km` control (`1.13%`). Pure optical Sentinel-2 `ΔNDBI` (`+0.0134` to `+0.0193`) and `ΔBSI` (`+0.0156` to `+0.0188`) confirm localized impervious/soil-exposure increases in `500 m–5 km` vs control (`ΔNDBI = −0.0011`).
- **[LIT] Ambient air-quality monitoring context:** Ansari & Quaff (2025, `NEW-02`, *Theor. Appl. Climatol.*, DOI `10.1007/s00704-024-05304-y`) establish baseline hourly PM₂.₅/PM₁₀/NO₂/SO₂ modeling in Azamgarh *(station time-series; does not isolate LULC causation)*.
- **[INT] Potential Local Environmental Risks (Unmeasured Directly):** Increased impervious surfaces along corridors can amplify localized **surface runoff**, **heat-island intensity** (`REF-03` analogue), **drainage impedance near embankments**, and **edge disturbance** to adjacent fields/ponds — all requiring direct field hydrological and microclimate instrumentation to verify.

## 5. Observed Changes vs Exploratory Future Environmental Impacts (`2027–2030`)
| Dimension | **Observed (`2019–2026*`)** | **Exploratory `2030` Envelope (`100 m`, NOT Observed)** |
|---|---|---|
| Vegetation | `+60.9 km²` net (`10 m`, `2020→2025`), agroforestry + riparian | `+4.1 km²` (*Dev*) to `+28.7 km²` (*Cons*) |
| Water Bodies | Return from `2020` wet peak to `~47 km²` (`10 m`) seasonal baseline | `−2.0 km²` (*Dev*) to `+1.3 km²` (*Cons*) — monsoon variability dominates! |
| Built-up | Verified `+7.92 pp` in `0–500 m` expressway ROW; fringe drift outside | `+7.2 km²` (*Cons*) to `+36.4 km²` (*Dev*) |
| Confidence | High for optical water & `0–500 m` corridor; low for `2019/2022` drift years | **LOW spatial skill** (Phase 8 `FoM = 2.04%–3.49%`; `Persistence` beat OA/F1/κ) |

## 6. Key Limitations
- No direct LST, PM₂.₅, soil-erosion, or biodiversity field measurements were collected in this project.
- Phase 5 manual 100-point HRI audit remains **`0/100 PENDING_HUMAN_AUDIT`**.
- `2026*` represents partial-year coverage through `2026-12-23 UTC`.
