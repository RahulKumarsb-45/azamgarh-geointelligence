# AZAMGARH GEOINTELLIGENCE — Complete Project Blueprint (Phase 1 Deliverable)

**Study Area:** Azamgarh District, Uttar Pradesh, India (~4,054 sq km; 8 tehsils; 22 development blocks; 2011 Census pop. 4,613,913)  
**Project Timeline:** PAST (**2019–2025**, 7 actual annual maps) · PRESENT (**2026**, actual partial/latest-available-year map with full acquisition disclosure) · FUTURE (**2027–2030**, 4 hindcast-validated predicted maps)  
**Blueprint Date:** 2026-12-24  
**Gate:** Awaiting user approval of Phase 1 before scaffolding source code or running GEE pipelines.

---

## 1. Locked 5-Class LULC Schema (Consistent Across All Phases, Maps & UI)

| Class ID | Class Name | Hex Color | Spectral & Phenological Definition in Azamgarh |
|---:|---|---|---|
| **1** | **Agriculture / Cropland** | `#E6C453` | Cultivated Kharif, Rabi & Zaid crops, seasonal fallows showing strong intra-annual NDVI amplitude |
| **2** | **Vegetation** | `#238B57` | Perennial tree cover, groves/orchards, agroforestry woodlots, dense riparian & shrub vegetation |
| **3** | **Water Bodies** | `#2585D8` | Rivers (Ghaghara/Saryu, Tamsa/Tons, Chhoti Sarju, Beso), canals, *taals*/wetlands, village ponds |
| **4** | **Built-up Areas** | `#D95F59` | Urban cores (Azamgarh City, Mubarakpur, etc.), rural settlements, paved roads, Purvanchal Expressway, industrial/brick-kiln pads |
| **5** | **Barren / Open Land** | `#C7A27C` | Uncultivated bare soil, *usar* / saline-alkaline patches (ref: REF-08), river sandbars, cleared construction sites |

---

## 2. Verified Satellite Data & Ancillary Inventory

### 2A. Primary Imagery & Quality Masking (Google Earth Engine)

| Dataset | GEE Collection ID | Resolution / CRS | Period Used | Technical Notes & Mandatory Handling |
|---|---|---|---|---|
| **Sentinel-2 Level-2A SR (Harmonized)** | `COPERNICUS/S2_SR_HARMONIZED` | 10 m (`B2,B3,B4,B8`), 20 m (`B5,B6,B7,B8A,B11,B12` resampled to 10 m) · **UTM Zone 44N (`EPSG:32644`)** · MGRS grid **`44R`** | 2019–2026 | **Do NOT subtract 1000 DN** — GEE already reverses the PB 04.00 (+1000) offset introduced Jan 25, 2022. Scale by `/ 10000.0` only. **Sentinel-2C note:** S2C launched Sep 5, 2024 and replaced S2A operationally on **Jan 21, 2025**; slight SRF difference exists (notably red-edge `B5`), so monitor 2025–2026 cross-sensor drift carefully! |
| **Cloud Score+** | `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` | 10 m | 2019–2026 | Link via `.linkCollection()`. Prefer `cs_cdf` (temporal contextual clarity score, threshold ~0.60–0.65 tested per season in Phase 2) to avoid masking bright barren/*usar* or urban roofs as clouds! |

### 2B. Study-Area Boundary & Ancillary Datasets (Cross-Check Only — NEVER Fabricated Labels!)

| Dataset | Source / ID | Role & Important Caveats |
|---|---|---|
| **Administrative Boundary (District)** | `FAO/GAUL/2015/level2` (`ADM0_NAME='India'`, `ADM2_NAME='Azamgarh'`) — cross-check against official Census/DataMeet/UP district shapefile | **Caveat:** GAUL 2015 geometry is simplified and may differ slightly in area from the official **4,054 sq km** (`azamgarh.nic.in`). Report both computed polygon area (`EPSG:32644`) and official area transparently in Phase 2! |
| **Dynamic World V1** | `GOOGLE/DYNAMICWORLD/V1` | Independent 10 m cross-comparison / disagreement flagging only (NOT used blindly as ground truth!). |
| **ESA WorldCover v200 (2021)** | `ESA/WorldCover/v200/2021` | Independent 2021 baseline cross-comparison (Sentinel-1 + Sentinel-2 fused). |
| **DEM / Terrain** | `USGS/SRTMGL1_003` (30 m) or Copernicus DEM GLO-30 (`COPERNICUS/DEM/GLO30`) | Slope/elevation driver for CA-Markov suitability & flood-plain sandbar interpretation. |
| **Expressway & Road Network** | OpenStreetMap (ODbL) + UPEIDA corridor alignment reference | Vector mask/buffers (500 m, 1 km, 2 km, 5 km) for Purvanchal Expressway & Salarpur interchange change detection. |

### 2C. Seasonal Composite Strategy (Handling Monsoon Cloud Cover)
Because Azamgarh experiences heavy Southwest Monsoon cloudiness (June–September), single annual medians blur cropland vs fallow. Build **3 seasonal composites per year** (or **2 primary + 1 dry** if 2026 is partial):
1. **Winter / Rabi Peak (`Jan 1 – Mar 31`):** Peak wheat/mustard greenness; clearest skies; separates Rabi cropland, perennial trees, water, built-up.
2. **Pre-Monsoon / Summer (`Apr 1 – Jun 15`):** Post-harvest bare fields vs perennial vegetation vs permanent water vs built-up & saline *usar* land!
3. **Post-Monsoon / Late Kharif (`Oct 1 – Dec 31`):** High soil moisture, peak pond/wetland extent, Kharif harvest transition.
- **Present-Year 2026 Disclosure:** Query actual max acquisition date in GEE during Phase 2 (`latest_available_date <= 2026-12-24` or later upon execution). Clearly display exact **`start_date` – `end_date`**, scene count, valid-pixel % per season, and a visible **`PARTIAL-YEAR / OBSERVATION WINDOW`** badge on the 2026 dashboard page whenever any season is incomplete or fewer scenes exist!

---

## 3. Recommended Classification Methodology (Phase 3–5)

### 3A. Feature Stack (Computed at 10 m, `EPSG:32644`)
- **Spectral Bands (per season):** `B2, B3, B4, B5, B6, B7, B8, B8A, B11, B12` (scaled 0–1; optional note on B5 S2C sensitivity test).
- **Required Spectral Indices (per season):**
  - `NDVI = (B8 - B4) / (B8 + B4)` (Vegetation & crop vigor)
  - `NDWI = (B3 - B8) / (B3 + B8)` (McFeeters open water)
  - `MNDWI = (B3 - B11) / (B3 + B11)` (Xu modified water — suppresses built-up noise)
  - `NDBI = (B11 - B8) / (B11 + B8)` (Built-up / impervious surfaces)
  - `BSI = ((B11 + B4) - (B8 + B2)) / ((B11 + B4) + (B8 + B2))` (Bare soil / *usar* / fallow)
- **Temporal Phenology Metrics (Annual):** `NDVI_max`, `NDVI_min`, `NDVI_range` (strong separator of **seasonal Cropland** vs **perennial Vegetation**!), plus `MNDWI_max` (captures seasonal vs permanent ponds).
- **Terrain / Texture (optional Phase 3 ablation):** Elevation/slope from DEM; 3×3 GLCM homogeneity/contrast on NIR `B8` if needed to separate urban vs saline barren.

### 3B. Classifier & Anti-Leakage Validation Protocol
- **Primary Classifier:** **Random Forest (`ee.Classifier.smileRandomForest` / `scikit-learn` `RandomForestClassifier`)** — initial config: `n_trees=200–300`, tuned via spatial CV (`minLeafPopulation`, `variablesPerSplit`).
- **Genuine Reference Samples:**
  - Stratified random polygons/points labeled manually against high-resolution imagery (Google Earth / Bing / ESRI Wayback) + multi-season Sentinel-2 false-color stacks — **zero fabricated labels, zero unverified Dynamic World auto-labels!**
  - Target minimum: **≥200–300 spatially separated polygons/points per class** (balanced across urban cores, northern Kachhar floodplains, southern Bhangar/saline tracts, and expressway corridor).
- **Spatial Leakage Prevention:** Split **70% train / 30% validation** using **spatial block grids (e.g., 5 km × 5 km blocks)** rather than random pixel splitting! Ensure pixels from the same polygon never appear in both train and test.
- **Metrics Reported (per year & pooled):**
  - Full **5×5 Confusion Matrix**
  - **Overall Accuracy (OA)**
  - **Producer's Accuracy (PA)** & **User's Accuracy (UA)** per class
  - **F1-score** (per class + macro)
  - **Cohen's Kappa** (reported alongside **Olofsson et al. 2014** area-adjusted accuracy & 95% CI, since Kappa alone has known limitations under class imbalance!).
- **Post-Classification Consistency Check:** Temporal smoothing/logic flag to catch impossible 1-year flips (e.g., dense `Built-up → Water → Built-up` noise) — always storing *both* raw RF outputs and temporally filtered maps transparently!

---

## 4. Recommended Future Prediction Methodology (2027–2030) — Comparative Analysis

Based on peer-reviewed Indo-Gangetic Plain literature (e.g., **Singh et al. 2024**, `10.3390/su162310722`, Hindon Basin UP) and spatial ML practice:

| Model | Spatial Realism | Non-Linear Drivers | Data Requirements | Key Limitations | Recommendation |
|---|---|---|---|---|---|
| **Markov Chain only** | Low (aspatial) | Poor | Transition matrices only | Produces class area totals only — **no maps** | Baseline quantitative benchmark only |
| **CA-Markov (Classic)** | High (neighborhood rules) | Moderate (AHP/logistic weights) | Historical LULC maps + suitability rasters | Stationary transition matrix assumption; linear driver weights | **Strong candidate / Benchmark #1** |
| **Random Forest + CA (Hybrid RF-CA)** | **Very High** | **Strong** (learns road/city/expressway proximity non-linearly) | Historical LULC (2019–2025/26) + driver rasters (dist. to roads, expressway, urban core, rivers, elevation, slope) | Slightly higher overfitting risk if drivers leak or training period is short | **Recommended Primary Model** (benchmarked directly against CA-Markov!) |
| **CA-ANN (MOLUSCE-style)** | High | Strong | Historical LULC + spatial drivers | Black-box training instability; sensitive to class imbalance (Water/Barren) | Optional secondary comparison |

### Mandatory Hindcasting Validation & Uncertainty Protocol
1. **Hindcast Split:** Train transition probabilities & spatial suitability drivers using **2019 → 2022** (or **2019 → 2023**) → predict **2025** → compare **predicted 2025** directly against **actual classified 2025**!
2. **Validation Metrics:** Overall Agreement, **Figure of Merit (FoM)** (critical — measures *actual change* hits vs false alarms, avoiding inflated accuracy from unchanged cropland!), Class-wise Area Error (%), Producer/User accuracy of *change pixels*, and **Pontius Quantity vs Allocation Disagreement**.
3. **2027–2030 Forecasting:** Run calibrated winner (RF-CA vs CA-Markov) forward annually for **2027, 2028, 2029, 2030**, plus **scenario bands** (e.g., *Business-as-Usual 2019–2025*, *Post-Expressway Growth Rate 2022–2025*) and **pixel-level prediction probability/uncertainty raster**.
4. **Visible Disclaimer:** Every 2027–2030 chart and map carries a persistent **`PREDICTED — NOT ACTUAL OBSERVATION`** badge.

---

## 5. Exact Repository Structure (To Be Created Upon Phase 2 Approval)

```text
azamgarh-lulc/
├── config/                  # settings.yaml, classes.yaml, roi.yaml
├── data/
│   ├── raw/                 # downloaded exports / osm roads / reference polygons
│   ├── processed/           # seasonal composites, indices, driver rasters
│   ├── boundaries/          # verified Azamgarh district + tehsil + expressway buffers
│   ├── reference_samples/   # manually labeled training & validation GeoJSON/GPKG
│   └── outputs/             # annual LULC GeoTIFFs (2019-2026), predicted (2027-2030), matrices CSV
├── research/                # [PHASE 1 COMPLETE]
│   ├── literature_review.md
│   ├── references.csv
│   ├── paper_figures_inventory.md
│   ├── research_gaps.md
│   ├── purvanchal_expressway_summary.md
│   ├── project_blueprint.md
│   └── pdfs/                # optional user-dropped OA PDFs for full visual audit
├── src/
│   ├── gee/                 # auth, cloud_score_plus, composites, exports
│   ├── preprocessing/       # CRS harmonization (EPSG:32644), clipping, masking
│   ├── features/            # NDVI, NDWI, MNDWI, NDBI, BSI, phenology, DEM
│   ├── classification/      # Random Forest training, tuning, inference
│   ├── validation/          # spatial-block split, confusion matrix, Olofsson CI
│   ├── area_analysis/       # hectares, sq km, % tables
│   ├── change_detection/    # annual transition matrices, expressway buffers
│   ├── prediction/          # CA-Markov, RF-CA, hindcasting, FoM, uncertainty
│   └── impact_analysis/     # environmental & socio-economic synthesis
├── dashboard/
│   ├── app.py
│   ├── components/          # theme CSS, map builder, KPI cards, Plotly charts
│   └── pages/               # 12 sidebar pages
├── tests/                   # unit tests for indices, CRS, area sum, transition math
├── notebooks/               # exploratory QA notebooks
├── reports/                 # exported PDF/HTML/CSV summaries
├── requirements.txt
├── README.md
├── .env.example
└── .gitignore
```

---

## 6. Premium Dashboard UI/UX Wireframe (Inspired by Mapbox Studio · ArcGIS · GEE · Linear · Vercel)

### 6A. Design System Tokens
- **Theme:** Ultra-clean dark geospatial SaaS
- **Background (Canvas):** Deep Navy `#0B1120`
- **Sidebar / Elevated Surface:** Slate Navy `#0F172A`
- **Cards / Panels:** Charcoal `#151F32` with `1px solid rgba(148,163,184,0.14)` subtle hairline border, `12px` radius
- **Primary Accent:** Emerald `#10B981` · Secondary Teal `#14B8A6`
- **Status Pills:** Verified `#10B981` · Partial-Year Warning `#F59E0B` · Predicted `#A855F7` · Pending `#64748B`
- **Typography:** `Inter` (UI & KPIs, tabular-nums for area tables!) + `JetBrains Mono` (CRS, GEE IDs, DOIs, coordinates)
- **Locked LULC Map Palette:** Agriculture `#E6C453` · Vegetation `#238B57` · Water `#2585D8` · Built-up `#D95F59` · Barren `#C7A27C`
- **No-Fake-Data Rule:** Before Phases 2–8 produce real outputs, dashboard cards display honest `PENDING PIPELINE` empty states — **never dummy maps or invented numbers.**

### 6B. Overview Page Wireframe

```text
+--------------------+---------------------------------------------------------------------------+
| [AZAMGARH GEOINT]  |  Overview                          [Year: 2025 v]  [ACTUAL]  [Export] |
| LULC & Prediction  +---------------------------------------------------------------------------+
|                    | +-------------+ +-------------+ +-------------+ +-------------+ +-------+ |
| > 1. Overview      | | Study Area  | | Imagery     | | Classifier  | | Validation  | | 2026  | |
|   2. Study Area    | | 4,054 km2   | | S2-SR + CS+ | | RF (Pending)| | Pending     | | Part. | |
|   3. Satellite Data| +-------------+ +-------------+ +-------------+ +-------------+ +-------+ |
|   4. Historical    +-----------------------------------------------------+---------------------+ |
|   5. Current 2026  |                                                     |  Class Area Cards   | |
|   6. Prediction    |          LARGE INTERACTIVE FOLIUM / LEAFLET MAP     |  [Agri]     #E6C453 | |
|   7. Change Det.   |   +---------------------------------------------+   |  [Veg]      #238B57 | |
|   8. Agri & Env    |   | Layer: [x] LULC  [x] District  [x] Expwy    |   |  [Water]    #2585D8 | |
|   9. Research Lib  |   | Opacity: [=======---] 78%    [Fullscreen]   |   |  [Built-up] #D95F59 | |
|  10. Validation    |   | Compare: [Off | Swipe | Side-by-Side]       |   |  [Barren]   #C7A27C | |
|  11. Reports       |   +---------------------------------------------+   +---------------------+ |
|  12. About Project |                                                     |  Quick Trend Chart  | |
|                    |                     [Compact Legend]                |  (Plotly Area Line) | |
+--------------------+-----------------------------------------------------+---------------------+
```

### 6C. All 12 Sidebar Navigation Pages
1. **Overview** — Hero map, 5 status KPIs, 5 LULC class summary cards, quick multi-year trend sparkline.
2. **Study Area** — Official vs GAUL boundary overlay, 8 tehsils / 22 blocks, Purvanchal Expressway & Salarpur interchange corridor, elevation/DEM map.
3. **Satellite Data** — `COPERNICUS/S2_SR_HARMONIZED` scene inventory chart, Cloud Score+ valid-pixel heatmap, seasonal composite windows, Sentinel-2C 2025–2026 note.
4. **Historical LULC (2019–2025)** — Annual year selector, animated/side-by-side compare, ha/km²/% tables, transition Sankey & heatmap matrix.
5. **Current LULC 2026** — Exact acquisition window (`start–end`), scene count, cloud coverage, **visible partial-year warning banner**, latest observation map.
6. **Future Prediction (2027–2030)** — Persistent **`PREDICTED`** badge, scenario toggle (BAU vs Post-Expressway), RF-CA vs CA-Markov comparison, hindcast 2025 error map, pixel uncertainty overlay.
7. **Change Detection** — Before/After swipe map, Agri→Built-up conversion map, Purvanchal Expressway buffer analysis (500 m / 1 km / 2 km / 5 km), gain/loss/persistence bars.
8. **Agriculture & Environment** — Soil salinity context (REF-08), agroforestry note (REF-06), Tamsa/Ghaghara water bodies, NDVI trends, **explicitly labeled tabs:** *Satellite Evidence · Published Research · Survey Evidence · Hypotheses*.
9. **Research Library** — Interactive filterable table powered directly by `research/references.csv` (search, Category A–F badges, Year slider, Topic filter, DOI links, PDF inspection status, Research Gaps panel).
10. **Accuracy & Validation** — Per-year 5×5 confusion matrix heatmap, OA/PA/UA/F1/Kappa + Olofsson 95% CI, spatial-block split map, hindcast Figure of Merit (FoM).
11. **Reports & Downloads** — One-click exports: GeoTIFF metadata, CSV area & transition matrices, validated bibliography CSV, executive HTML/Markdown report.
12. **About Project** — Methodology flowchart, team/license credits, dataset citations, scientific integrity charter, limitation log.

---

## 7. Phased Roadmap & Recommended Next Steps (Upon Approval)

| Phase | Deliverable | Gate / Check |
|---|---|---|
| **Phase 1** | Literature review, 12-ref verification, Purvanchal summary, blueprint, wireframe | **CURRENT — Awaiting User Approval** |
| **Phase 2** | Initialize repo scaffold + GEE authentication + verified Azamgarh boundary (`EPSG:32644`) + live 2019–2026 Sentinel-2 scene & Cloud Score+ inventory | Verify real scene counts & exact 2026 cutoff |
| **Phase 3** | Seasonal composites + spectral indices (`NDVI, NDWI, MNDWI, NDBI, BSI`) + phenology stack | Inspect cloud-free QA composites |
| **Phase 4** | Stratified genuine reference sample collection (manual HRI verification) + Random Forest training | Zero fabricated labels; spatial-block split |
| **Phase 5** | Full accuracy assessment (CM, OA, PA, UA, F1, Kappa, Olofsson CI) | Report real metrics & refine classes if needed |
| **Phase 6** | Generate actual 2019–2025 annual maps + actual 2026 map (with acquisition disclosure) | QA check for temporal anomalies |
| **Phase 7** | Area calculations (ha, km², %), transition matrices, expressway buffer change detection | Verify totals reconcile to district polygon area |
| **Phase 8** | Hindcast-validated CA-Markov vs RF-CA → 2027–2030 predictions + uncertainty maps | Report FoM & Pontius disagreement |
| **Phase 9** | Environmental & socio-economic impact synthesis (strictly separated evidence tiers) | Cross-check against REF-05, REF-08, REF-12 |
| **Phase 10** | Build & test premium Streamlit/Plotly/Folium **Azamgarh Geointelligence** dashboard + reports | End-to-end tests + visual verification |
