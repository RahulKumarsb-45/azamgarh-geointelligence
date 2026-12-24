# Reference Sampling Methodology & Provenance Report (Phase 4)

**Project:** AZAMGARH GEOINTELLIGENCE  
**GEE Project:** `azamgarh-lulc`  
**Date:** 2026-12-24  
**CRS:** `EPSG:32644` (metric block design & distance audit) / `EPSG:4326` (point GeoJSON export)

---

## 1. Genuine External Reference Sources Audited

| Dataset | Collection ID | Year / Res. | License | Role in Phase 4 | Quality Findings & Caveats |
|---|---|---|---|---|---|
| **ESA WorldCover v200** | `ESA/WorldCover/v200/2021` | **2021**, 10 m (S1+S2 fused) | CC-BY 4.0 | Primary 2021 label source #1 | High-reliability baseline; distinct algorithm revision vs v100 |
| **Google Dynamic World V1** | `GOOGLE/DYNAMICWORLD/V1` | **2015–present**, 10 m (S2) | CC-BY 4.0 | Primary 2021 & 2020 consensus source #2 | **Critical finding:** 2021 DW mode *over-predicts Built-up* (~672 km² vs ESA ~186 km²) — MUST NOT be used alone! |
| **ESA WorldCover v100** | `ESA/WorldCover/v100/2020` | **2020**, 10 m (S1+S2 fused) | CC-BY 4.0 | Cross-year transfer test (2020) + provenance | **Critical finding:** v100 Bare/sparse (~187 km²) is ~6× larger than v200 (~30 km²); Tree cover ~153 km² vs ~472 km² — **algorithm shift, NOT real land-use change!** |
| **JRC Global Surface Water v1.4** | `JRC/GSW1_4/GlobalSurfaceWater` | 1984–2021, 30 m | EC Open | Provenance cross-check (`occurrence`) | Confirms Water samples (`mean occ = 20.9%`) and Barren river sandbars (`10.3%`) vs Built-up (`0.0%`) |

> **Honest Reference-Label Disclosure:** Zero coordinates were fabricated, and zero labels came from our own Random Forest predictions. However, **automated multi-product consensus labels are NOT equivalent to human-verified in-situ field GPS observations or manual HRI visual interpretation.** Every sample row records `manual_hri_verified = False`, and a **100-point stratified audit checklist** ([manual_hri_audit_checklist_100pts.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/reference_samples/manual_hri_audit_checklist_100pts.csv)) with direct Google Maps satellite links is provided for manual QA in Phase 5.

---

## 2. Exact 5-Class Consensus Label Rules

| Class ID | Class Name | Consensus Rule (`ESA WorldCover ∩ Dynamic World V1`) | 2021 Pool Size (20 m px) |
|---:|---|---|---:|
| **1** | **Agriculture / Cropland** | `ESA == 40` (Cropland) **AND** `DW == 4` (crops) | ~7,355,009 |
| **2** | **Vegetation** | `ESA == 10` (Tree cover) **AND** `DW == 1` (trees) | ~247,508 |
| **3** | **Water Bodies** | `ESA == 80` (Permanent water) **AND** `DW == 0` (water) | ~49,959 |
| **4** | **Built-up Areas** | `ESA == 50` (Built-up) **AND** `DW == 6` (built) | ~440,857 |
| **5** | **Barren / Open Land** | `ESA == 60` (Bare/sparse) **AND** `DW == 7` (bare) | ~46,106 |

*(Pixels where ESA WorldCover and Dynamic World disagreed were excluded strictly — zero forced labels!)*

---

## 3. Spatial-Block Leakage-Free Sampling Design

- **Grid:** Deterministic **5 km × 5 km metric grid** (`EPSG:32644`) → **212 blocks** intersecting Azamgarh District.
- **Stratified Split (Seed `42`):** Quadrant-stratified **70% `TRAIN` (148 blocks)** / **30% `VALIDATION` (64 blocks)**.
- **Round-Robin Block De-clustering:** Oversampled `2×` at native `10 m` in GEE (`5,000` train / `2,500` val candidates), then ranked round-robin by `block_id` per class so **no single city, river bend, or construction hotspot dominates**!
- **Final Balanced Sample Counts (100% valid, 0 nulls, 0 duplicates):**

| Class ID | Class Name | Train 2021 | Train Blocks | Val 2021 | Val Blocks | Val 2020 Transfer | Mean JRC Occ % |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Agriculture / Cropland | 500 | 135 | 250 | 61 | 200 | 0.13% |
| 2 | Vegetation | 500 | 127 | 250 | 57 | 200 | 0.14% |
| 3 | Water Bodies | 500 | 65 | 250 | 34 | 200 | 20.91% |
| 4 | Built-up Areas | 500 | 130 | 250 | 54 | 200 | 0.00% |
| 5 | Barren / Open Land | 500 | 60 | 250 | 20 | 200 | 10.27% |
| **All** | **Total** | **2,500** | **148 max** | **1,250** | **64 max** | **1,000** | — |

### Spatial Autocorrelation & Leakage Audit (`EPSG:32644`)
- **Overlapping `TRAIN` / `VAL` blocks:** **`0`** (PASS)
- **Median Train↔Val nearest-neighbor distance:** **`1,795.2 m`** (~1.8 km)
- **Mean / p05 / p95 distance:** **`1,857.6 m`** / **`405.1 m`** / **`3,469.5 m`**
- **Edge note (reported transparently):** `1` validation point (`0.08%`) fell `31.6 m` from a training point across a shared 5 km block border (`24` points within `250 m`). Adding an optional `250 m` internal block buffer can eliminate even those rare cross-border pairs in Phase 5 if desired.

### Year Coverage Gap Disclosure
- **2020 & 2021:** Dual independent 10 m product consensus exists (`ESA WorldCover` + `Dynamic World`).
- **2019 & 2022–2026:** **NO** independent `ESA WorldCover` product exists! Before generating final Phase 6 annual maps for 2019 & 2022–2026, Phase 5 should verify temporal transfer stability and execute manual HRI visual QA using our exported 100-point checklist.
