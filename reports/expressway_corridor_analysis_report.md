# Purvanchal Expressway Corridor Buffer Analysis Report (Phase 7)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Date:** 2026-12-24  
**Vector Source:** Verified **OpenStreetMap** Overpass geometry (`ODbL 1.0`, unmodified raw archived at `data/boundaries/original_boundary_files/osm_expressways_raw.json`):
- **Purvanchal Expressway:** `107` clipped ways (`151.38 km` carriageway ≈ **`75.69 km` dual-carriageway route** inside Azamgarh)
- **Gorakhpur Link Expressway:** `98` clipped ways (`34.37 km` carriageway ≈ **`17.19 km` route**)
- **Disjoint Metric Rings (`EPSG:32644`):** `0–500 m`, `500–1,000 m`, `1,000–2,000 m`, `2,000–5,000 m`, and **`> 5 km` Non-Corridor Control** (excluding **both** expressways' 5 km buffers!).

> **Strict Causality Disclaimer:** Results below document **spatial association**, **NOT sole causation**. Expressway construction/paving, existing towns/highways near the route, and rural-fringe spectral drift all contribute to observed patterns.

---

## 1. Native `10 m` Corridor vs Non-Corridor Results (`2020 → 2025`, Low-Drift Primary Span)

| Buffer Ring | Area (km²) | Built 2020 (%) | Built 2025 (%) | Net Built Δ (pp) | Rel. vs Control (DiD) | **`Barren → Built` (%)** | **`Agri → Built` (%)** | Barren 2020 → 2025 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`0–500 m`** *(ROW + fringe)* | **76.86** | 11.12% | **19.05%** | **`+7.92 pp`** | **`+9.49 pp`** | **`9.59%` (`7.37 km²`)** | **`1.81%` (`1.39 km²`)** | `14.13% → 1.55%` |
| **`500–1,000 m`** | 74.31 | 11.33% | 10.47% | `−0.86 pp` | `+0.71 pp` | `0.39%` (`0.29 km²`) | `1.34%` (`1.00 km²`) | `1.67% → 1.33%` |
| **`1,000–2,000 m`** | 141.13 | 11.44% | 10.42% | `−1.02 pp` | `+0.55 pp` | `0.44%` (`0.62 km²`) | `1.42%` (`2.00 km²`) | `1.76% → 1.42%` |
| **`2,000–5,000 m`** | 404.93 | 13.95% | 12.86% | `−1.09 pp` | `+0.48 pp` | `0.36%` (`1.45 km²`) | `1.46%` (`5.90 km²`) | `1.25% → 1.35%` |
| **`> 5 km` *(Control)*** | **3,375.76** | 10.75% | 9.18% | **`−1.57 pp`** | `0.00 pp` | **`0.29%` (`9.80 km²`)** | **`1.13%` (`38.17 km²`)** | `1.51% → 1.80%` |

---

## 2. Key Verified Findings
1. **Unmistakable Expressway Construction → Pavement Signal (`0–500 m`):**
   - **`Barren → Built-up`** is **`9.59%` inside `0–500 m`** — **`33×` higher** than the non-corridor control (**`0.29%`**)!
   - `Barren / Open Land` inside `0–500 m` dropped sharply from **`14.13%` (2020 active construction scar) → `1.55%` (2025 completed paved 6-lane highway)**!
   - Net `Built-up` expanded **`+7.92 pp`** (`8.55 → 14.64 km²`, **`+71.2%`** relative growth inside the `0–500 m` strip!), and **`+9.49 pp` relative to the `> 5 km` control**!
2. **Moderate Secondary Corridor Gradient (`0.5–5 km`):**
   - Gross **`Agri → Built-up`** conversion is consistently **higher inside every corridor ring (`1.34–1.81%`)** than in the `> 5 km` control (`1.13%`).
   - Note that raw net `Built-up` outside `500 m` still shows small negative values (`−0.86` to `−1.57 pp`) because of **rural-fringe spectral drift/over-estimation in 2020** (notice the **monotonically cleaner gradient** from `−0.86` → `−1.02` → `−1.09` → `−1.57 pp`!).
3. **Comparison to Phase 1 Literature (`REF-05` & `NEW-08`):**
   - Satellite evidence cleanly confirms **physical land-cover conversion** inside the immediate `0–500 m` right-of-way and modestly elevated `Agri → Built-up` rates within `5 km`.
   - Socio-economic livelihood impacts (farmers' income, livestock, migration, *sarkari patta* disputes) come **strictly from survey evidence (`REF-05`, `n=330`)**, **NOT** from satellite imagery!

See [change_map_2020_2025_expressway.png](figures/phase7/change_map_2020_2025_expressway.png) and [expressway_buffer_gradient.png](figures/phase7/expressway_buffer_gradient.png).
