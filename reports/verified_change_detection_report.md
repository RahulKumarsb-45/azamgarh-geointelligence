# Verified Filtered Change Detection Report (2019–2026) (Phase 7)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Date:** 2026-12-24  
**Assets Used:** `projects/azamgarh-lulc/assets/lulc_filtered_10m/` *(Phase 6 raw assets preserved unmodified!)*

---

## 1. Temporal Consistency Filtering Rules & Exact Impact

- **Rule 1 (Interior 2020–2025, Symmetric 3-Yr Isolated-Spike Filter):** If `raw(t−1) == raw(t+1)` and `raw(t) != raw(t−1)` → replace single-year flip with `raw(t−1)`. Applied symmetrically to **all 5 classes**.
- **Rule 2 (Edges `2019` HIGH DRIFT & `2026*` PARTIAL-YEAR, Confidence-Gated):** Align edge pixel only if adjacent 2 years agree AND raw `conf_pct < 70%` (preserves all high-confidence real changes!).
- **Rule 3 (Strict NoData Conservation):** `raw(t) == 0` stays `0` (`nodata_preserved = True` across **all 8 years**).

| Year | Changed by Filter (10 m px) | Changed Area (km²) | % of District | NoData Preserved? |
|---:|---:|---:|---:|:---:|
| **2019** *(HIGH DRIFT)* | 3,105,621 | **310.56** | **7.37%** *(largest — Kharif haze removed!)* | **True** (`0.000 km²`) |
| **2020** | 2,044,661 | 204.47 | 4.85% | **True** (`0.000 km²`) |
| **2021** | 1,825,955 | 182.60 | 4.33% | **True** (`0.000 km²`) |
| **2022** *(HIGH DRIFT)* | 1,882,144 | 188.21 | 4.46% | **True** (`0.000 km²`) |
| **2023** | 1,712,356 | 171.24 | 4.06% | **True** (`0.000 km²`) |
| **2024** | 1,622,413 | 162.24 | 3.85% | **True** (`0.000 km²`) |
| **2025** | 1,444,446 | **144.45** | **3.43%** *(cleanest year!)* | **True** (`0.000 km²`) |
| **2026\*** *(PARTIAL)* | 2,282,496 | 228.25 | 5.41% | **True** (`0.017 km²`) |

### Flip-Noise Reduction Achieved
- **`2019 → 2020` turnover:** `618.6 km² (14.67%)` → **`103.6 km² (2.46%)` (−83%!)** · `Built → Agri`: `115.0` → **`16.7 km²`**
- **`2020 → 2021` turnover:** `523.5 km² (12.42%)` → **`249.6 km² (5.92%)` (−52%!)**
- **`2021 → 2022` turnover:** `522.7 km² (12.40%)` → **`240.5 km² (5.70%)` (−54%!)**
- **`2023 → 2024` `Built → Agri`:** `110.4` → **`42.3 km²` (−62%!)**
- **`2025 → 2026*` turnover:** `440.6 km² (10.45%)` → **`67.9 km² (1.61%)` (−85%!)**

---

## 2. Primary Low-Drift Change Summary (`2020 → 2025`, Native `10 m`)

| Class | 2020 (km²) | 2025 (km²) | Persistence | Loss | Gain | Net Δ (km²) | Net Δ (%) | **Swap (km²)** | Interpretation |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **1. Agriculture / Cropland** | 3,103.81 | 3,132.38 | 2,917.87 | 185.94 | 214.51 | +28.57 | +0.92% | **371.88** | Stable core (`94.0%` persistence); swap dominates |
| **2. Vegetation** | 489.40 | 550.28 | 363.62 | 125.79 | 186.66 | +60.87 | +12.44% | **251.57** | Apparent canopy gain + `Agri ↔ Veg` agroforestry swap |
| **3. Water Bodies** | 85.00 | 46.65 | 26.77 | 58.23 | 19.87 | **−38.35** | **−45.12%** | 39.75 | **Verified** across DW & MNDWI: 2020 wet peak → normal! |
| **4. Built-up Areas** | 466.15 | 414.91 | 308.11 | 158.04 | 106.80 | **−51.24** | **−10.99%** | **213.59** | **ARTIFACT in >5 km rural fringe!** (Real **+7.92 pp** inside 0–500 m expressway!) |
| **5. Barren / Open Land** | 71.69 | 71.84 | 25.05 | 46.64 | 46.79 | +0.14 | +0.20% | **93.28** | **99.9% swap** (expressway paving + river sandbars!) |

### Critical Evidence Gate for Phase 8 (CA-Markov / Future Prediction)
- **SWAP represents 81–99.9% of total apparent change** in `Agri`, `Veg`, `Built-up`, and `Barren`!
- Feeding raw `2020 → 2025` district-wide negative `Built-up` net Δ (`−51.24 km²`) directly into a naive CA-Markov model would predict **Azamgarh's cities shrinking in 2027–2030 — physically absurd!**
- Phase 8 **MUST** model **realistic, justified forward transition constraints** (e.g., permanent built-up assumption / verified urban + expressway growth trends) transparently alongside historical baseline comparisons.

See [raw_vs_filtered_flips.png](figures/phase7/raw_vs_filtered_flips.png) and [transition_matrix_2020_2025.png](figures/phase7/transition_matrix_2020_2025.png).
