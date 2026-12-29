# Azamgarh GeoIntelligence — AI-Based LULC Classification, Change Detection & Future Prediction

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.57%2B-FF4B4B?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4%2B-F7931E?logo=scikitlearn&logoColor=white)
![Google Earth Engine](https://img.shields.io/badge/Google%20Earth%20Engine-Sentinel--2%20SR-4285F4?logo=google-earth&logoColor=white)
![CRS](https://img.shields.io/badge/CRS-EPSG%3A32644-1E3A5F)
![Resolution](https://img.shields.io/badge/Native%20Resolution-10%20m-0D9488)
![Status](https://img.shields.io/badge/Status-Active%20Research%20Project-238B57)

> **End-to-end Remote Sensing, GIS, and Machine Learning platform for annual Land Use and Land Cover (LULC) mapping (`2019–2025`), disclosed partial-year monitoring (`2026*`), pixel-level change detection, independent verification, and hindcast-tested exploratory future scenarios (`2027–2030`) across Azamgarh District, Uttar Pradesh, India.**

| Project Metadata | Details |
|---|---|
| **Institution** | Indian Institute of Information Technology (IIIT) Ranchi — Dept. of CSE |
| **Students** | Rahul Kumar (`2023UG1043`) & Priyanshu Anand (`2023UG1039`) |
| **Supervisor** | Dr. Rajesh Dwivedi, Assistant Professor, Dept. of CSE |
| **Study Area** | Azamgarh District, Uttar Pradesh, India (`4,214.8 km²` verified OSM geodesic area) |
| **Dashboard Entry** | `dashboard/streamlit_app.py` (`28` interactive light-mode pages) |

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Dashboard Preview & Screenshots](#2-dashboard-preview--screenshots)
3. [Complete Project Architecture](#3-complete-project-architecture)
4. [Technology Stack](#4-technology-stack)
5. [Datasets & Data Sources](#5-datasets--data-sources)
6. [Methodology & Equations](#6-methodology--equations)
7. [LULC Classification & Validation Metrics](#7-lulc-classification--validation-metrics)
8. [Historical, Current & Future Analysis](#8-historical-current--future-analysis)
9. [Dashboard Navigation (28 Pages)](#9-dashboard-navigation-28-pages)
10. [Research Foundation (15 Verified References)](#10-research-foundation-15-verified-references)
11. [Installation & Setup (Windows & Linux)](#11-installation--setup-windows--linux)
12. [Usage Guide](#12-usage-guide)
13. [Outputs & Verified Results](#13-outputs--verified-results)
14. [Limitations & Scientific Integrity](#14-limitations--scientific-integrity)
15. [Future Improvements](#15-future-improvements)
16. [Contribution, Acknowledgements & License](#16-contribution-acknowledgements--license)

---

## 1. Project Overview

### Purpose & Problem Statement
Prior Tier-1 peer-reviewed geospatial studies in Azamgarh focused primarily on **Azamgarh City** rather than the full `4,214.8 km²` rural-agricultural district. Monitoring eastern Uttar Pradesh annually from optical satellite imagery is further challenged by monsoon cloud cover, agroforestry/cropland spectral mixing, bright saline *usar* soils resembling built-up surfaces, and spatial leakage in random train/test splits.

**Azamgarh GeoIntelligence** addresses these gaps with a reproducible, transparent pipeline built on open **Sentinel-2 (10 m)** imagery, **Cloud Score+** masking, spatially disjoint **`5×5 km` block validation**, multi-source verification, and a strict separation between **real observations (`2019–2026*`)** and **exploratory future scenarios (`2027–2030`)**.

### Key Objectives
1. Verify the authoritative Azamgarh District boundary and assemble a Cloud Score+ masked Sentinel-2 archive (`2019–2026*`).
2. Extract seasonal spectral features (Rabi, Zaid, Post-Monsoon) across five standard indices (`NDVI`, `NDWI`, `MNDWI`, `NDBI`, `BSI`).
3. Train and evaluate five-class Random Forest and engineered ensemble models using leak-free spatial-block holdout and cross-year (`2020`) transfer validation.
4. Quantify annual areas, temporal noise filtering, pixel-level transitions, three-source surface-water behavior, and Purvanchal Expressway corridor rings.
5. Generate hindcast-tested exploratory **`2027–2030`** scenarios (`Conservation`, `Business-As-Usual`, `Development`) strictly separate from observed maps.
6. Deliver a light-mode, interactive Streamlit dashboard with downloadable verified datasets, maps, and research documentation.

### Five Locked LULC Classes

| ID | Class | Colour | Scope |
|---:|---|---|---|
| `1` | **Agriculture / Cropland** | `#E6C453` | Seasonal Rabi, Kharif, and Zaid croplands |
| `2` | **Vegetation** | `#238B57` | Trees, orchards, agroforestry, and dense canopy |
| `3` | **Water Bodies** | `#2585D8` | Rivers (Ghaghara, Tamsa), ponds, and seasonal *taals* |
| `4` | **Built-up Areas** | `#D95F59` | Settlements, buildings, roads, and expressways |
| `5` | **Barren / Open Land** | `#C7A27C` | Bare soil, sandbars, and saline *usar* patches |

---

## 2. Dashboard Preview & Screenshots

### Research Papers & Scientific Evidence (Latest Live Captures)

| Desktop — Hero, KPIs, Workflow & Filter Toolbar | Desktop — Individual Paper Detail Panel (`#11`) |
|---|---|
| ![Research Evidence Top](docs/assets/research_evidence_top.png) | ![Research Evidence Detail](docs/assets/research_evidence_detail.png) |

| Desktop — Research Synthesis (`A–F`) & Provenance | Mobile (`390×844`) — Zero Horizontal Overflow |
|---|---|
| ![Research Evidence Synthesis](docs/assets/research_evidence_synthesis.png) | ![Research Evidence Mobile](docs/assets/research_evidence_mobile.png) |

### Core Dashboard Views & Scientific Maps

| Main Overview | Historical LULC (`2019–2025`) | Current LULC (`2026*`) |
|---|---|---|
| ![Main Overview](reports/figures/phase10_screenshots/p01_overview.png) | ![Historical LULC](reports/figures/phase10_screenshots/p04_historical_lulc.png) | ![Current 2026](reports/figures/phase10_screenshots/p05_current_2026.png) |

| Future Prediction (`2027–2030`) | Change Detection | Reports & Downloads |
|---|---|---|
| ![Future Prediction](reports/figures/phase10_screenshots/p06_future_prediction.png) | ![Change Detection](reports/figures/phase10_screenshots/p07_change_detection.png) | ![Reports and Downloads](reports/figures/phase10_screenshots/p11_reports_downloads.png) |

---

## 3. Complete Project Architecture

### A. End-to-End Methodology Pipeline

```mermaid
flowchart LR
    A["Satellite Data<br/>Sentinel-2 SR + Cloud Score+"] --> B["Preprocessing<br/>cs_cdf >= 0.60, x0.0001"]
    B --> C["Feature Engineering<br/>35 Base / 66 Eng. Features"]
    C --> D["LULC Classification<br/>Random Forest / Ensemble"]
    D --> E["Validation<br/>5x5 km Spatial Blocks"]
    E --> F["Change Detection<br/>Transitions & Filtering"]
    F --> G["Future Prediction<br/>RF-CA (NetSwap) 2027-2030"]
    G --> H["Streamlit Dashboard<br/>28 Light-Mode Pages"]
    H --> I["Reports & Exports<br/>CSV, GeoTIFF, PDF, PPTX"]
```

### B. System Architecture

```mermaid
flowchart TB
    subgraph Cloud["Cloud Preprocessing (Optional for Re-runs)"]
        GEE["Google Earth Engine<br/>S2 SR, Cloud Score+, Dynamic World, JRC GSW, SRTM"]
    end
    subgraph Processing["Local Python Processing Pipeline (src/)"]
        P1["Classification & CV Benchmark<br/>scikit-learn, joblib, numpy, pandas"]
        P2["Change Detection & Hindcasting<br/>rasterio, geopandas, shapely, pyproj, scipy"]
    end
    subgraph Storage["Precomputed Local Data Store"]
        DATA["data/ (aligned 50 m / 100 m GeoTIFFs, CSVs)<br/>research/ (references.csv) · reports/figures/"]
    end
    subgraph UI["Interactive Frontend (dashboard/)"]
        ST["Streamlit 1.57+ Light-Mode App<br/>Plotly Charts · Folium Maps · AppTest"]
    end
    GEE --> P1
    GEE --> P2
    P1 --> DATA
    P2 --> DATA
    DATA --> ST
```

> **Runtime Note:** The dashboard reads **local precomputed exports only** under `data/`, `research/`, and `reports/` — live Google Earth Engine credentials are **not** required to run the web app.

### Repository Folder Structure

```text
azamgarh-lulc/
├── dashboard/
│   ├── streamlit_app.py              # Main entry point (28-page sidebar & light theme CSS)
│   ├── .streamlit/config.toml        # Locked light-mode Streamlit configuration
│   ├── app_pages/                    # Individual page modules (p01..p13, p_lc_*, p_ben_*, p_res_*, p_research_evidence)
│   └── utils/                        # Theme, Plotly charts, Folium maps, diagrams & comparison helpers
├── docs/assets/                      # README screenshots copied without modifying source outputs
├── src/
│   ├── classification/               # Model training & leak-free accuracy benchmark scripts
│   └── change_detection/             # Year-wise comparison & transition analysis engine
├── data/                             # Precomputed GeoTIFFs, annual area CSVs & validation outputs
├── research/references.csv           # Verified Azamgarh research bibliography (22 entries)
├── reports/figures/                  # Publication-grade maps, charts & QA screenshots
├── tests/                            # AppTest & unit test suites
├── .streamlit/config.toml            # Root light-mode theme configuration
├── requirements.txt                  # Python dependencies
└── README.md                         # Project documentation
```

---

## 4. Technology Stack

All packages below are verified directly against `requirements.txt` and repository source code:

| Category | Technologies | Role in Project |
|---|---|---|
| **Language** | Python `3.12` | Core processing, modelling, testing, and dashboard |
| **Core Scientific** | `numpy >= 1.26.0`, `pandas >= 2.2.0`, `scipy >= 1.12.0`, `pyyaml >= 6.0.1` | Array math, tabular statistics, KS drift & config |
| **Remote Sensing & GIS** | `rasterio >= 1.3.10`, `geopandas >= 0.14.0`, `pyproj >= 3.6.0`, `shapely >= 2.0.0`, `pillow >= 10.2.0` | GeoTIFF I/O, vector boundaries, CRS (`EPSG:32644`), image handling |
| **Machine Learning** | `scikit-learn >= 1.4.0`, `joblib >= 1.3.2` | Random Forest, ExtraTrees, HistGradientBoosting, RBF-SVM, MLP, SoftVote Ensemble, CV |
| **Dashboard & UI** | `streamlit >= 1.57.0` | Multi-page light-mode interactive web application |
| **Visualization & Maps** | `plotly >= 5.20.0`, `folium >= 0.16.0`, `streamlit-folium >= 0.20.0`, `matplotlib >= 3.9.0` | Interactive charts, Esri Light Gray basemap maps, static figures |
| **Cloud EO (Optional)** | `earthengine-api >= 1.0.0`, `geemap >= 0.32.0` *(commented in `requirements.txt`)* | Optional: only required to re-run Phases 2–7 GEE pipelines |

---

## 5. Datasets & Data Sources

| Dataset | Official Source / Provider | Spatial Res. | Time Period | Purpose in Project |
|---|---|---:|---|---|
| [`COPERNICUS/S2_SR_HARMONIZED`](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED) | ESA / Copernicus | `10 m / 20 m` | `2019–2026*` | Primary optical imagery (`3,702` GEE tile-date scenes) |
| [`GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED`](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_CLOUD_SCORE_PLUS_V1_S2_HARMONIZED) | Google Research | `10 m` | `2019–2026*` | Cloud & shadow masking (`cs_cdf >= 0.60`) |
| [`GOOGLE/DYNAMICWORLD/V1`](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1) | Google / WRI | `10 m` | `2015–present` | Consensus reference labels & independent water check |
| [`ESA/WorldCover v100 & v200`](https://esa-worldcover.org/) | ESA | `10 m` | `2020 & 2021` | Consensus reference labels (`v200 ∩ Dynamic World`) |
| [`JRC/GSW1_4/GlobalSurfaceWater`](https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_GlobalSurfaceWater) | European Commission JRC | `30 m` | `1984–2021` | Long-term water baseline (`42.17 km²` seasonal) |
| [`USGS/SRTMGL1_003`](https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003) | NASA / USGS | `30 m` | Static DEM | Elevation & slope drivers for future scenario modelling |
| [OpenStreetMap (`relation/1959868`)](https://www.openstreetmap.org/relation/1959868) | OSM Contributors (ODbL) | Vector | `2026` | District boundary (`4,214.8 km²` geodesic; GAUL `IoU = 0.9920`) & expressways |

---

## 6. Methodology & Equations

1. **Study-Area Preparation:** OSM district boundary (`EPSG:32644`), verified against FAO GAUL 2025 (`IoU = 0.9920`).
2. **Satellite Acquisition & Cloud Masking:** Sentinel-2 SR linked to Cloud Score+ (`cs_cdf >= 0.60`); surface reflectance scaled by `×0.0001`.
3. **Seasonal Composites:** Median composites across **Rabi**, **Zaid**, and **Post-Monsoon** windows to reduce monsoon gaps.
4. **Spectral Feature Extraction (5 Core Indices):**
   - $\text{NDVI} = \frac{B8 - B4}{B8 + B4}$ *(vegetation greenness)*
   - $\text{NDWI} = \frac{B3 - B8}{B3 + B8}$ *(surface moisture / rivers)*
   - $\text{MNDWI} = \frac{B3 - B11}{B3 + B11}$ *(open water bodies)*
   - $\text{NDBI} = \frac{B11 - B8}{B11 + B8}$ *(built-up / impervious surfaces)*
   - $\text{BSI} = \frac{(B11 + B4) - (B8 + B2)}{(B11 + B4) + (B8 + B2)}$ *(bare & saline soil)*
5. **Spatial-Block Split:** `212` disjoint `5×5 km` blocks (`148 TRAIN` / `64 VAL`) preventing spatial leakage.
6. **Classification:** Production `300`-tree Random Forest (`35` base features) + leak-free `7`-model benchmark (`66` engineered features, 5-fold `GroupKFold(block_id)` on `TRAIN 2021`).
7. **Temporal QC & Change Detection:** Noise filtering reduces single-year flips by **`52–85%`**. Aligned `50 m` (`1714×1602`) transition matrices quantify exact conversions.
8. **Future Prediction:** `RF-CA (NetSwap)` anchored on actual `2026*`, evaluated via **Pontius (2008) Figure of Merit (`FoM`)** and **`Persistence_Null`** hindcasting.

---

## 7. LULC Classification & Validation Metrics

Verified from `data/validation/accuracy_upgrade_experiments.csv`:

| Model | Features | 5-Fold Spatial CV OA | `VAL 2021` OA | `VAL 2021` Macro-F1 | `VAL 2021` `κ` | `VAL 2020` Transfer OA | `VAL 2020` `κ` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`SoftVote_Ensemble_Eng`** | `66` | **`94.72% ± 0.83%`** | **`95.52%`** | `0.9552` | **`0.9440`** | **`92.60%`** | **`0.9075`** |
| `ExtraTrees_600_Eng` | `66` | `94.48% ± 0.94%` | `95.12%` | `0.9512` | `0.9390` | `91.00%` | `0.8875` |
| `SVM_RBF_Eng` | `66` | `94.44% ± 0.90%` | `95.52%` | `0.9553` | `0.9440` | `92.50%` | `0.9062` |
| `HistGradBoost_Eng` | `66` | `94.36% ± 0.89%` | `95.12%` | `0.9513` | `0.9390` | `92.50%` | `0.9062` |
| `MLP_128x64_Eng` | `66` | `94.36% ± 1.17%` | `94.24%` | `0.9424` | `0.9280` | `92.00%` | `0.9000` |
| `RF_Tuned_600_Eng` | `66` | `94.08% ± 1.31%` | `94.72%` | `0.9472` | `0.9340` | `91.30%` | `0.8912` |
| `RF_Baseline_300` | `35` | `93.88% ± 1.18%` | `94.32%` | `0.9432` | `0.9290` | `91.20%` | `0.8900` |
| *Production GEE 10 m RF* | `35` | *Spatial holdout* | **`94.24%`** | `0.9420` | **`0.9280`** | **`91.70%`** | `0.8960` |

> **Honest target note:** The aspirational **`97%` OA target was NOT reached** (`−1.48 pp` gap) due to agroforestry/crop mixing, saline *usar* soils resembling concrete, and consensus (non-field-GPS) labels.

![Phase 4 confusion matrices](reports/figures/phase4/confusion_matrices_phase4.png)

---

## 8. Historical, Current & Future Analysis

- **Historical (`2019–2025` — Actual Observations):** `7` complete annual filtered `10 m` maps. Agriculture remained dominant (`~74%`, `94%` persistence `2020→2025`); Vegetation grew **`+12.44%` net**. High spectral drift flagged in `2019` (`KS = 0.488`) and `2022` (`KS = 0.277`).
- **Current (`2026*` — Partial-Year Observations):** Genuine Sentinel-2 observations strictly through **`2026-12-23 UTC`** (`525` scenes). Mean RF confidence: `72.6%`. Agriculture `3,124.6 km²`, Vegetation `561.9 km²`, Built-up `412.9 km²`, Barren `68.9 km²`, Water `47.7 km²`.
- **Future (`2027–2030` — Exploratory Scenarios, NOT Actual Observations):** Anchored on actual `2026*` (`100 m` grid). `2030` Built-up change vs `2026*`: **Conservation `+7.2 km²`**, **BAU `+14.5 km²`**, **Development `+36.4 km²`**. Hindcast `Persistence_Null` led `OA`/`F1`/`κ`; `RF_CA_NetSwap` won `FoM` (**`2.04%–3.49%`**, LOW).

| Annual Filtered LULC Maps (`2019–2026*`) | Change Map (`2020→2025`) | Exploratory BAU (`2027–2030`) |
|---|---|---|
| ![LULC grid](reports/figures/phase6/lulc_maps_2019_2026_grid.png) | ![Change map](reports/figures/phase7/change_map_2020_2025_expressway.png) | ![Predicted BAU](reports/figures/phase8/predicted_lulc_bau_2027_2030.png) |

---

## 9. Dashboard Navigation (`28` Pages)

1. **College Project Demonstration:** `Main Overview`
2. **Land Cover Analysis:** `Agriculture Analysis` · `Vegetation Analysis` · `Water Bodies Analysis` · `Built-up Area Analysis` · `Barren / Open Land Analysis`
3. **Project Features:** `Historical LULC (2019–2025)` · `Current LULC 2026` · `Year-wise Comparison` · `Future Prediction (2027–2030)` · `Change Detection` · `Agriculture & Environment`
4. **Research Papers & Scientific Evidence:** `Research Papers & Scientific Evidence` *(card grid, 8-block detail view, code-verified `4 / 6 / 5` breakdown & synthesis `A–F`)*
5. **Project Impact & Benefits:** `Farmer Benefits` · `Government & Administration Benefits` · `Environment & Water Resource Benefits` · `Urban & Rural Planning Benefits` · `Research & Academic Benefits`
6. **Study Area, Data & Validation:** `Research Papers & Data Sources` · `Study Area` · `Satellite Data` · `Accuracy & Validation`
7. **Research & Technical Insights:** `Research Paper Methodology` · `Project Advantages` · `Limitations` · `Future Scope`
8. **Platform:** `Reports & Downloads` · `About Project`

---

## 10. Research Foundation (15 Verified References)

Code-audited roles: **`4` Directly Implemented / Applied** (`#11, #12, #13, #15`), **`6` Methodology / Reference Support** (`#4, #6, #7, #8, #10, #14`), **`5` Comparison / Background** (`#1, #2, #3, #5, #9`).

| # | Paper (Authors, Year) | Role | Official Link | Key Relevance |
|---:|---|---|---|---|
| 1 | Ajmal & Jamal (2023) — *Azamgarh City LULC & WQI* | Background | [DOI](https://doi.org/10.1007/978-3-031-21587-2_25) | Local Sentinel-2A context (`n=9` samples, city-only) |
| 2 | Ajmal et al. (2026) — *Azamgarh Urban Green Space* | Background | [DOI](https://doi.org/10.1007/s44327-026-00315-y) | Tier-1 city-only NDVI/green-space benchmark |
| 3 | Kumar & Agrawal (2023) — *Prayagraj MLP-Markov* | Background | [DOI](https://doi.org/10.1007/s10661-023-11205-w) | Eastern UP district modelling comparator |
| 4 | Singh et al. (2024) — *Hindon Basin CA-Markov* | Methodology | [DOI](https://doi.org/10.3390/su162310722) | UP river-basin CA-Markov baseline workflow |
| 5 | Khan & Khan (2025/2026) — *Lucknow CA-ANN & LST* | Background | [DOI](https://doi.org/10.1080/24749508.2025.2524207) | Urban growth & thermal comparator |
| 6 | Roy, Soren & Biswas (2024/2026) — *Ganges GEE + RF + CA* | Methodology | [DOI](https://doi.org/10.1007/s10668-024-05545-x) | Alluvial-plain GEE + RF + CA blueprint |
| 7 | Suman, Rawat & Kumar (2026) — *Haridwar S2 RF* | Methodology | [DOI](https://doi.org/10.58825/jog.2026.20.2.320) | Probability, persistence & transition reporting |
| 8 | Patil et al. (2026) — *Kolar GEE ML Classification* | Methodology | [DOI](https://doi.org/10.1525/cse.2026.2817061) | Spectral indices + multi-classifier benchmark |
| 9 | Srivastava et al. (2026) — *S2 MSI vs Landsat OLI* | Background | [DOI](https://doi.org/10.3846/gac.2026.22919) | Justifies Sentinel-2 (`10 m`) over Landsat (`30 m`) |
| 10 | Shandu, Xulu & Gebreslasie (2025) — *S2 + Aux RF* | Methodology | [DOI](https://doi.org/10.3389/frsen.2025.1697897) | Independent validation principle |
| 11 | Brown et al. (2022) — *Dynamic World (10 m)* | **Implemented** | [DOI](https://doi.org/10.1038/s41597-022-01307-4) | Consensus labels & 3-source water verification |
| 12 | Pasquarella et al. (2023) — *Cloud Score+* | **Implemented** | [DOI](https://doi.org/10.1109/CVPRW59228.2023.00206) | `cs_cdf >= 0.60` masking on `3,702` GEE scenes |
| 13 | Breiman (2001) — *Random Forests* | **Implemented** | [DOI](https://doi.org/10.1023/A:1010933404324) | Core classifier in GEE & `scikit-learn` |
| 14 | Olofsson et al. (2014) — *Area & Accuracy Practices* | Methodology | [DOI](https://doi.org/10.1016/j.rse.2014.02.015) | Error-matrix ethics (full CIs await HRI audit) |
| 15 | Pontius et al. (2008) — *Land-Change Validation* | **Implemented** | [DOI](https://doi.org/10.1007/s00168-007-0138-2) | `FoM` & `Persistence_Null` hindcast checks |

---

## 11. Installation & Setup (Windows & Linux)

**Prerequisites:** Python `3.12+`, Git, ~2 GB free disk space.

### Windows (PowerShell / Git Bash)
```bash
git clone https://github.com/RahulKumarsb-45/azamgarh-geointelligence.git
cd azamgarh-geointelligence
python -m venv .venv
# PowerShell: .venv\Scripts\Activate.ps1
# Git Bash:   source .venv/Scripts/activate
pip install -r requirements.txt
python -m streamlit run dashboard/streamlit_app.py
```

### Linux / macOS
```bash
git clone https://github.com/RahulKumarsb-45/azamgarh-geointelligence.git
cd azamgarh-geointelligence
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m streamlit run dashboard/streamlit_app.py
```

### Optional: Google Earth Engine (Only for Re-running Phases 2–7)
Do **not** commit credentials or tokens. Never hardcode API keys.
```bash
pip install earthengine-api geemap
earthengine authenticate
```

---

## 12. Usage Guide

1. Start the app (`python -m streamlit run dashboard/streamlit_app.py`) and open **`http://localhost:8501`**.
2. Begin on **Main Overview** for simple explanations, study-area map, and project timeline.
3. Explore **LULC Analysis** (`5` dedicated pages) to view class-specific distributions, trends, and `2020→2025` gain/loss maps.
4. Use **Year-wise Comparison** to compare any two actual years (`2019–2026*`) side-by-side with transition matrices.
5. Visit **Future Prediction (2027–2030)** to inspect `BAU`, `Conservation`, and `Development` exploratory scenarios (strictly separated from real maps).
6. Open **Research Papers & Scientific Evidence** to filter all `15` papers, inspect `8`-block detail panels, and view the paper-to-module map.
7. Export verified CSVs, GeoTIFFs, and reports from **Reports & Downloads**.

---

## 13. Outputs & Verified Results

- **Annual Area Stats (`2019–2026*`):** `data/phase7/filtered_area_comparison_km2_10m.csv` (Total `4,216.05 km²` classified).
- **Change Detection (`2020→2025`, `50 m`):** `526.36 km²` (`12.45%`) changed; `Agri→Veg: 102.70 km²`, `Agri→Built: 44.31 km²`, `Veg→Built: 27.91 km²`, `Barren→Built: 17.73 km²`, `Water→Agri: 13.45 km²`.
- **Water Verification (`2020→2025`):** 3-source match (`RF −45.1%`, `Dynamic World −45.6%`, `MNDWI −49.0%`) returning to JRC seasonal baseline (`42.17 km²`) — **not** groundwater depletion.
- **Purvanchal Expressway (`0–500 m`, `2020→2025`):** Built-up `+7.92 pp` (`+9.49 pp` DiD; optical `ΔNDBI +0.0193` vs `−0.0011` control) — **spatial association only**.
- **Accuracy Benchmark:** `data/validation/accuracy_upgrade_experiments.csv` (`SoftVote_Ensemble_Eng`: `95.52%` `VAL 2021`, `92.60%` `VAL 2020`).

---

## 14. Limitations & Scientific Integrity

- **`2026*` is partial-year** strictly through **`2026-12-23 UTC`** (`525` scenes).
- **`2019` (`KS = 0.488`)** and **`2022` (`KS = 0.277`)** show high spectral drift vs `2021`.
- **Manual HRI Audit:** Remains **`0/100 PENDING_HUMAN_AUDIT`** (consensus labels ≠ field-GPS ground truth; full Olofsson CIs pending).
- **Accuracy Ceiling:** Best leak-free CV ensemble reached **`95.52%`** (`−1.48 pp` below `97%` aspirational target).
- **Future Scenarios (`2027–2030`):** Model-based **exploratory projections**, NOT observed satellite data (`FoM = 2.04%–3.49%`, LOW).
- **No Unsupported Claims:** Does not claim crop yield, soil fertility, farmer income, groundwater depletion, or causal expressway proof. `10 m` pixels can miss ponds `<10–30 m` wide.

---

## 15. Future Improvements

1. Complete the `100`-point manual HRI audit & collect field-GPS polygons across all 22 blocks to enable full Olofsson (`#14`) area-adjusted CIs.
2. Fuse cloud-penetrating **Sentinel-1 SAR** radar for monsoon/Kharif crop monitoring.
3. Integrate IMD weather/rainfall, soil pH/salinity, and CGWB piezometer well logs.
4. Expand temporal modelling & uncertainty decomposition with road/settlement suitability updates.
5. Build lightweight Hindi block-level advisories for farmers and district planners.

---

## 16. Contribution, Acknowledgements & License

- **Contributions & Bug Reports:** Open an issue or pull request with clear reproduction steps and data provenance notes. Do not commit `.env`, `.streamlit/secrets.toml`, or Earth Engine credentials.
- **Acknowledgements:** ESA Copernicus (`Sentinel-2`), Google Earth Engine (`Cloud Score+`, `Dynamic World`), EC JRC (`Global Surface Water`), NASA/USGS (`SRTM`), and OpenStreetMap contributors.
- **License:** *No `LICENSE` file is currently specified in this repository.* Please add an explicit license (e.g., MIT or Apache-2.0) before public redistribution.
