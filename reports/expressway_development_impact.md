# Purvanchal Expressway & Development Corridor Impact Synthesis (Phase 9)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Vector Source:** OpenStreetMap (`ODbL 1.0`) — Purvanchal Expressway (`107` clipped ways ≈ `75.69 km` dual-carriageway route) & Gorakhpur Link Expressway (`98` clipped ways ≈ `17.19 km` route)  
**Visual:** [expressway_corridor_impact_synthesis.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase9/expressway_corridor_impact_synthesis.png)  
**Data Tables:** [purvanchal_expressway_buffer_analysis_10m.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase7/purvanchal_expressway_buffer_analysis_10m.csv) · [expressway_spectral_profile_2020_2025.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase9/expressway_spectral_profile_2020_2025.csv)

> **Causality & Evidence Disclaimer:** Buffer-ring contrasts quantify **spatial association**, **NOT proof of sole causation**. Concurrent urbanization, existing highway links, and rural-fringe spectral drift also operate near the route. **Do NOT conflate Purvanchal Expressway with Azamgarh Airport expansion or ADA Master Plan 2031.**

---

## 1. Combined Evidence Table: Native `10 m` LULC + Pure Optical Sentinel-2 (`2020 → 2025`)

| Buffer Ring | `10 m` Area (km²) | Built Δ (pp) | **DiD vs Control (pp)** | **`Barren→Built` (%)** | **`Agri→Built` (%)** | `ΔNDVI` *(optical)* | `ΔMNDWI` *(optical)* | **`ΔNDBI`** *(optical)* | **`ΔBSI`** *(optical)* |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`0–500 m` (ROW)** | 76.86 | **`+7.92`** | **`+9.49`** | **`9.59%` (`7.37 km²`)** | **`1.81%` (`1.39 km²`)** | **`+0.0317`** | **`−0.0370`** | `+0.0089` | `+0.0056` |
| **`500–1,000 m`** | 74.31 | `−0.86` | `+0.71` | `0.39%` (`0.29 km²`) | `1.34%` (`1.00 km²`) | **`−0.0056`** | `−0.0156` | **`+0.0193`** | **`+0.0188`** |
| **`1,000–2,000 m`** | 141.13 | `−1.02` | `+0.55` | `0.44%` (`0.62 km²`) | `1.42%` (`2.00 km²`) | `−0.0037` | `−0.0167` | **`+0.0173`** | **`+0.0182`** |
| **`2,000–5,000 m`** | 404.93 | `−1.09` | `+0.48` | `0.36%` (`1.45 km²`) | `1.46%` (`5.90 km²`) | `+0.0015` | `−0.0208` | **`+0.0134`** | **`+0.0156`** |
| **`>5 km` Control** | 3,375.76 | `−1.57` | `0.00` | **`0.29%` (`9.80 km²`)** | **`1.13%` (`38.17 km²`)** | `+0.0064` | `−0.0109` | **`−0.0011`** | **`+0.0028`** |

*(Optical index means are computed on the aligned `100 m` Phase 3 grid, independent of the RF classifier — **zero machine learning**!)*

---

## 2. Three Independent Remote-Sensing Signatures **[OBS]**
1. **Construction → Pavement Signal (`0–500 m` ROW):** `Barren` fell sharply from **`14.13%` (`2020` active construction) → `1.55%` (`2025` paved 6-lane highway)**; **`Barren → Built-up` (`9.59%`, `7.37 km²`) is `33×` the `>5 km` control (`0.29%`)**. Meanwhile `ΔNDVI` **rose** (`+0.0317`) as embankment verges and adjacent strips recovered from 2020 excavation scars, while `ΔMNDWI` dropped **`3.4×` steeper** (`−0.0370` vs `−0.0109` control) — consistent with compacted fill, paving, and surface drainage changes.
2. **Secondary Imperviousness Gradient (`500 m – 5 km`, Zero ML!):** Even where the RF classifier exhibited slight rural-fringe drift, **pure optical `ΔNDBI` and `ΔBSI` peak sharply at `500–1,000 m` (`+0.0193`, `+0.0188`) and decay monotonically toward `>5 km` control (`−0.0011`, `+0.0028`)!** Likewise `ΔNDVI` turns slightly negative (`−0.0056`, `−0.0037`) within `500 m–2 km`, contrasting with greening (`+0.0064`) in the control.
3. **Monotonic `Built-up DiD` Decay:** Relative to control, net Built-up change declines monotonically: **`+9.49` → `+0.71` → `+0.55` → `+0.48` → `0.00 pp`**.

## 3. Verified Village Attribution (Strictly Tagged by Source — Zero Invented Names!)
- **UPEIDA Official Alignment Records** *(agency records — **not** necessarily surveyed households!)*: **Salarpur** (Gorakhpur Link junction), **Gobindpur**, **Mojrapur**, **Ranipur**, **Neebe Khurd**, **Bamhor**, **Nibibujurg**, **Petara**, **Damodarpur**, **Lohra**, **Gajahda**, **Fakhrudeen Pur**, **Gauspur**, **Tulsipur**, **Satiyava**, **Chak Tagi**, **Nasirudeenpur**, **Pusara Aaima**, **Devriya Aaima**, **Asona**.
- **`NEW-08` Preprint (Yadav, Sapna, Yadav & Kuzur, 2026 — *preprint, NOT peer-reviewed journal*)**: Micro-scale Google Earth Pro + QGIS analysis (`2015–2025`) of **Sahda (Sehda)**, **Miria Rehra**, and **Godhpur** reports declining farmland/vegetation/water and expanding built-up/road networks *(exact CAGRs unverified until PDF retrieved)*.
- **`REF-05` Survey (Yadav, Kheraj & Kuzur, 2025, `n=330`, DOI `10.9734/ajgr/2025/v8i3275`)**: Exact surveyed village list **pending full PDF inspection** — **do NOT substitute UPEIDA or NEW-08 village names!**

## 4. Development Opportunities vs Environmental Risks **[INT]**
- **Potential Opportunities (conditional on planning & governance):** Faster freight/passenger connectivity to Lucknow/Ghazipur/Gorakhpur; potential logistics, agro-processing, wayside amenities, and industrial-cluster nodes near **Salarpur** and designated interchanges. *(Note: actual employment or GDP gains are unmeasured in this study.)*
- **Observed & Potential Environmental Risks:**
  - Incremental loss of fertile alluvial cropland (`1.34–1.81%` gross `Agri→Built` in `0–5 km`, with **`23.2 km²` of Very-High-exposure cropland** projected at risk under the *exploratory* `Development 2030` scenario).
  - Potential localized **drainage impedance & waterlogging** where elevated embankments cross natural micro-drainage lines (`ΔMNDWI = −0.0370` in `0–500 m` warrants hydraulic field verification).
  - Ribbon sprawl along access/feeder roads if zoning fails to restrict unregulated strip development.
  - Dust, noise, and fragmented field access during and after construction.
