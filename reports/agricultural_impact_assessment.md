# Agricultural Impact Assessment — Azamgarh District (Phase 9)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Observed Domain:** Native `10 m` (`2019–2026*`) & Aligned `100 m` (`4,240.97 km²`) for fragmentation/vulnerability  
**Visual:** [cropland_vulnerability_and_fragmentation.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase9/cropland_vulnerability_and_fragmentation.png)  
**Data Tables:** [cropland_vulnerability_tiers_2026.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase9/cropland_vulnerability_tiers_2026.csv) · [cropland_built_interface_2019_2026.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase9/cropland_built_interface_2019_2026.csv)

> **Strict Agricultural Evidence Rule:** **No crop-yield, production-tonnage, MSP, or farm-profitability data were analyzed in this satellite pipeline.** Do **NOT** claim actual yield gains or losses from LULC maps alone.

---

## 1. Agricultural Land Area & Spatial Distribution **[OBS]**
- **Native `10 m` filtered series:** Agriculture/Cropland dominates Azamgarh at **~73–75%** of the district (`3,109.0 km²` in `2019`, `3,103.8` in `2020`, `3,075.1` in `2021`, `3,076.1` in `2022`, `3,110.4` in `2023`, `3,149.2` in `2024`, `3,132.4` in `2025`, `3,124.6` in `2026*`).
- **Persistence vs swap (`2020→2025`, `10 m`):** `2,917.87 km²` (**`94.0%`**) persisted continuously; gross loss `185.94 km²`, gross gain `214.51 km²`, net **`+28.57 km²` (`+0.92%`)**, swap **`371.88 km²`** (primarily `Agri ↔ Veg` agroforestry/phenology and rural-fringe `Agri ↔ Built`).
- **Spatial structure (`100 m`, `2026*`):** Forms one dominant contiguous matrix (`371` patches, **Largest Patch Index = `77.64%`**, `3,292.76 km²`, edge density `40.25 m/ha`).

## 2. Cropland Conversion Near Development Corridors **[OBS]**
- **Purvanchal Expressway buffer rings (`2020→2025`, native `10 m`):** Gross **`Agri → Built-up`** rates are systematically higher inside every corridor ring than in the `>5 km` control:
  - `0–500 m`: **`1.81%`** (`1.39 km²`)
  - `500–1,000 m`: **`1.34%`** (`1.00 km²`)
  - `1,000–2,000 m`: **`1.42%`** (`2.00 km²`)
  - `2,000–5,000 m`: **`1.46%`** (`5.90 km²`)
  - `>5 km` Control: **`1.13%`** (`38.17 km²`)
- **Independent optical confirmation (`2020→2025`):** `ΔNDBI` rose `+0.0134` to `+0.0193` and `ΔBSI` rose `+0.0156` to `+0.0188` across `500 m–5 km`, versus `ΔNDBI = −0.0011` in `>5 km` control — verifying increased impervious/bare surfaces around cropland in the expressway zone.
- **Note on UPEIDA land acquisition (`REF` official agency record):** Original Purvanchal Expressway records proposed `>1,000 ha` in Azamgarh (records cite `~1,020–1,093 ha` prior to final parcel adjustments; exact final gazetted area pending direct UPEIDA notification check).

## 3. Cropland Fragmentation & Built-up Interspersion **[OBS]**
- **`88.98%–92.71%`** of all Azamgarh cropland (`100 m` grid) lies within **`500 m`** of a Built-up pixel (`2026*`: **`2,951.53 km²`** within `500 m`; **`1,254.06 km²` = `37.81%`** within `200 m`; **`546.66 km²` = `16.48%`** within `100 m`).
- This reflects Azamgarh's characteristic Indo-Gangetic **dispersed village/hamlet (*purva*) settlement geometry**, creating a long agricultural–residential interface vulnerable to incremental edge conversion, shading, trespass, and drainage conflicts.
- *(Methodological caveat: The slight apparent drop in `% within 200 m` from `41.64% → 37.81%` between `2020` and `2026*` reflects rural-fringe Built-up classification drift, **NOT** village contraction.)*

## 4. Cropland Spatial Vulnerability Exposure Proxy (`2026*`, `100 m`) **[OBS + EXP]**
Composite physical exposure proxy (`0–1` = `0.35 × expressway proximity + 0.40 × Built-up proximity + 0.25 × 5×5 local Built-up density`; saved at `data/phase9/cropland_vulnerability_proxy_2026_100m.tif`). **Measures spatial conversion *exposure*, NOT soil fertility or farm income:**

| Exposure Tier | `2026*` Cropland (km²) | Share (%) | `BAU 2030` `Agri→Built` (km², *EXP*) | `Dev 2030` `Agri→Built` (km², *EXP*) |
|---|---:|---:|---:|---:|
| **Low (`<0.25`)** | 659.98 | 19.90% | 0.00 | 0.00 |
| **Moderate (`0.25–0.50`)** | 2,166.14 | 65.30% | 1.08 | 0.05 |
| **High (`0.50–0.70`)** | 422.67 | 12.74% | 3.58 | 3.91 |
| **Very High (`≥0.70`)** | **68.18** | **2.06%** | 1.83 | **23.21** *(85.4% of Dev conv.!)* |

Geographically, **Very High** exposure clusters tightly along the **Purvanchal Expressway corridor**, **Azamgarh City peri-urban ring**, and the **Gorakhpur Link Expressway junction zone**.

## 5. Potential Implications for Farmers & Productivity **[LIT + INT]**
- **[LIT — Survey Evidence]** Yadav, Kheraj & Kuzur (2025, `REF-05`, *Asian J. Geogr. Res.*, DOI `10.9734/ajgr/2025/v8i3275`, `n = 330` farmers; *ScienceDomain caveat*) document livelihood disruption, reduced cultivable holdings, livestock declines, and shifts toward unorganized/construction labor following Purvanchal Expressway land acquisition.
- **[LIT — Agroforestry]** Kaushal et al. (2023, `REF-06`, DOI `10.9734/ijecc/2023/v13i61846`, Palhani/Bilariyaganj/Mehnagar/Jahanaganj blocks) document prevailing agroforestry adoption, explaining `Agri ↔ Veg` edge mixing and supporting livelihood diversification opportunities.
- **[LIT — Soil Salinity]** Singh & Prasad (2020, `REF-08`, DOI `10.18811/ijpen.v6i02.07`) highlight alkaline/saline soil patches (`pH 7.6–10.1`, `EC 0.76–48.3 dS/m`) as an existing agronomic constraint unrelated to expressway conversion.
- **[INT — Hypotheses requiring crop/field data]** Parcel bisection by access-controlled roads can lengthen detour distances to fields and split irrigation channels; localized conversion of prime multi-cropped land near interchanges reduces district arable acreage incrementally (`−23.9` to `−27.7 km²` under exploratory `2030` scenarios, `<0.9%` of total cropland). **Actual crop-yield impacts remain unverified without official Directorate of Economics & Statistics (UP) yield series.**

## 6. Literature & Data Gaps
- `REF-04` (Shukla, 2024, *Cosmos*) and `NEW-09` (Shukla et al., 2024, preprint on cropping patterns) are **missing PDFs / non-Scopus** and were **not** cited for quantitative yield or crop-acreage numbers.
- Exact parcel-level crop-yield statistics (wheat, paddy, sugarcane, pulses) from UP Agriculture Department should be integrated in future updates before computing production-loss estimates.
