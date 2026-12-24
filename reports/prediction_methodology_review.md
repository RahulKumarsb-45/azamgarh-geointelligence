# Phase 8 · Future LULC Prediction Methodology Review

**Project:** AZAMGARH GEOINTELLIGENCE — Azamgarh District, Uttar Pradesh, India  
**Spatial Domain:** `EPSG:32644` · Aligned `100 m` grid (`801 × 857 px`, `4,240.97 km²` common valid pixels)  
**Target Horizon:** `2027–2030` (anchored strictly on actual filtered `2026*`, partial-year through `2026-12-23 UTC`)  
**LULC Schema:** 1. Agriculture / Cropland (`#E6C453`) · 2. Vegetation (`#238B57`) · 3. Water Bodies (`#2585D8`) · 4. Built-up Areas (`#D95F59`) · 5. Barren / Open Land (`#C7A27C`)

---

## 1. Verified Peer-Reviewed Methodological Literature

All DOIs below were independently verified during Phase 8 before model design:

| # | Citation | Journal | DOI | Method / Concept Applied | Relevance to Azamgarh |
|---|---|---|---|---|---|
| 1 | **Singh, R., Rai, S. C., Mishra, P. K., Abdelrahman, K., & Fnais, M. S. (2024).** | *Sustainability*, 16(23), 10722 | [10.3390/su162310722](https://doi.org/10.3390/su162310722) | **CA-Markov** on Hindon River Basin, Uttar Pradesh, India | Same agro-climatic & administrative context (UP Indo-Gangetic plain); demonstrates Markov demand + spatial contiguity constraints and highlights sensitivity to short baselines. |
| 2 | **Liang, X., Guan, Q., Clarke, K. C., Liu, S., Wang, B., & Yao, Y. (2021).** | *Computers, Environment and Urban Systems*, 85, 101569 | [10.1016/j.compenvurbsys.2020.101569](https://doi.org/10.1016/j.compenvurbsys.2020.101569) | **PLUS** (Random Forest-based LEAS + multi-type CA seed allocation) | Motivates our **RF-CA** hybrid: Random Forest learns nonlinear relationships between transitions and topographic/distance/neighborhood drivers, outperforming pure 5×5 contiguity CA-Markov on spatial change skill. |
| 3 | **Pontius, R. G., Jr., Boersma, W., Castella, J.-C., Clarke, K., de Nijs, T., Dietzel, C., ... & Verburg, P. H. (2008).** | *The Annals of Regional Science*, 42(1), 11–37 | [10.1007/s00168-007-0138-2](https://doi.org/10.1007/s00168-007-0138-2) | **Null / Persistence benchmark**, Hits, Misses, False Alarms, Wrong-Gain, **Figure of Merit (FoM)** | Prevents inflating perceived model skill from static landscapes (~92% persistent); mandates comparing every transition model against `Persistence_Null` using `FoM`. |
| 4 | **Pontius, R. G., Jr., & Millones, M. (2011).** | *International Journal of Remote Sensing*, 32(15), 4407–4429 | [10.1080/01431161.2011.552923](https://doi.org/10.1080/01431161.2011.552923) | **Quantity Disagreement (Q)** & **Allocation Disagreement (A)** (replacing Kappa-only evaluation) | Exposes whether errors come from wrong class totals (`Q` — e.g., urban ratchet over-prediction) versus misplaced pixels (`A` — e.g., rural-fringe swap noise). |

---

## 2. Comparative Evaluation of Candidate Prediction Models

| Model | Demand Module | Spatial Allocation Driver | Strengths | Weaknesses / Risks | Hindcast Role |
|---|---|---|---|---|---|
| **Persistence (Null)** | Zero change (`I`) | None | Unbeatable baseline on static landscapes; exposes false skill. | Zero ability to anticipate expressway/urban expansion (`FoM = 0%`). | Mandatory benchmark (`Pontius et al., 2008`). |
| **CA-Markov** | Annualized gross Markov matrix | 5×5 (`500 m × 500 m`) Moore neighborhood fraction only | Transparent, fast, low data needs (`Singh et al., 2024`). | Blind to elevation, water permanence, city center, and expressways; inherits raw swap noise. | Classical baseline. |
| **RF-CA (Unconstrained)** | Annualized gross Markov matrix | Random Forest suitability on 14 spatial drivers (PLUS LEAS-style) | Captures nonlinear infrastructure, JRC water, and neighborhood suitability (`Liang et al., 2021`). | Without urban permanence or swap filtering, empirical negative Built-up drift gives `NewBuilt-FoM = 0%`. | Driver-ablation test. |
| **RF-CA (Constrained Gross\*)** | Gross Markov matrix + `P[3,3]=1` + Water eq. | Same 14-driver RF suitability + locked Built-up & `JRC ≥ 20%` Water | Only tested model with positive `NewBuilt-FoM` (`4.92–5.89%`). | **Severe one-way ratchet artifact:** locking `Built→Agri=0` while keeping noisy gross `Agri→Built` (`0.36%/yr`) & `Veg→Built` (`1.47%/yr`) turns symmetric confusion into fake `+22.2 km²/yr` (`+85.6 km²`/4 yr) urban explosion! | Diagnostic warning. |
| **RF-CA (NetSwap)** | Symmetric-swap-removed matrix $F^{\text{net}}_{i\to j} = \max(0, F_{i\to j}-F_{j\to i})$ | Same 14-driver RF suitability | Eliminates bidirectional classification swap noise; **wins `FoM` on all 3 hindcast windows** (`2.04%–3.49%`) and cuts `Q` disagreement vs Gross*. | Still constrained by short `2–3 yr` training spans and residual drift in `Built→Agri` (`NewBuilt-FoM = 0%`). | **Selected core framework.** |

*Note on alternative methods considered:* Full **FLUS / PLUS software binaries** and deep-learning **ConvLSTM / U-Net** spatiotemporal models were evaluated conceptually but rejected here because (a) only 6 clean annual maps (`2020–2025`) exist after excluding drifting `2019` (`KS=0.488`), which is far too short to train deep spatiotemporal neural networks without severe overfitting, and (b) our Python `RF-CA` implementation directly reproduces the core PLUS LEAS+CA mechanics reproducibly on exact project GeoTIFFs with zero black-box GUI steps.

---

## 3. Spatial Suitability Driver Suite (14 Features, `100 m` Aligned)

All drivers are derived from verified, open authoritative sources or strictly `t_start` map states (zero temporal leakage):

1. **Local Context (5 dynamic features, `5×5` = `500 m × 500 m` Moore window):** `nb5_agri`, `nb5_veg`, `nb5_water`, `nb5_built`, `nb5_barren`.
2. **Dynamic Proximity (3 Euclidean distances, `m`):** `dist_built_m`, `dist_water_m`, `dist_veg_m`.
3. **Topography (GEE `USGS/SRTMGL1_003`):** `elev_m`, `slope_deg`.
4. **Hydrology (GEE `JRC/GSW1_4/GlobalSurfaceWater`):** `jrc_occ` (0–100% occurrence, `1984–2021`).
5. **Infrastructure & Urban Accessibility (Verified Phase 7 OSM vectors + district HQ):** `dist_purv_m` (Purvanchal Expressway, 107 ways), `dist_glink_m` (Gorakhpur Link Expressway, 98 ways), `dist_city_m` (Azamgarh City, `26.0686°N, 83.1836°E`).

---

## 4. Zero-Ratchet Exploratory Scenario Design (`2027–2030`)

### Why Unadjusted `2022→2025` Gross Rates Were Rejected
In `2022→2025` (100 m), gross `Agri→Built` (`35.17 km²`) and `Veg→Built` (`20.43 km²`) were **smaller** than reverse `Built→Agri` (`60.48 km²`) and `Built→Veg` (`32.42 km²`). Locking `P[3,3]=1.0` without removing that symmetric confusion created a fake `+22.2 km²/yr` (`+85.6 km²` over 4 yrs) urban ratchet, and a 2-endpoint `2022→2025` `Veg` dip extrapolated `−57 km²` Veg loss despite `2020–2025` showing **net `+20.28 km²` agroforestry greening**.

### Verified Empirical Anchors (`2020–2025` Net Flows, `100 m` Domain)
- `Barren → Built` net: **`+8.77 km² / 5 yr` (`+1.75 km²/yr`)** — genuine expressway/urban infill signal (consistent with Phase 7 `0–500 m` Purvanchal Expressway DiD **`+9.49 pp`**).
- `Barren → Agri` net: `+2.85 km² / 5 yr` (`+0.57 km²/yr`).
- `Barren → Veg` net: `+1.56 km² / 5 yr` (`+0.31 km²/yr`).
- `Agri → Veg` net: **`+20.28 km² / 5 yr` (`+4.06 km²/yr`)** — aligns with orchard/agroforestry findings (Phase 1 `REF-06`, Kaushal et al. 2023).
- `Water`: Held near stationary seasonal equilibrium (Phase 7 verified `2019–2021` wet peak → normal seasonal baseline; **do NOT** extrapolate `−6.9 km²/yr` drying!).
- `Built-up`: Permanence enforced (`P[3,3] = 1.0`) **paired with** zero-ratchet `Agri → Built` rates below.

### Explicit Scenario Transition Rules (`1-year` Matrix Probabilities)

| Annual Parameter | **BAU** (Zero-Ratchet Empirical) | **Development** (Expressway-Led) | **Conservation** (Farmland/Wetland/Agroforestry) | Evidence Basis |
|---|---|---|---|---|
| `Agri → Built` (`P[0,3]`) | `0.00060` (`~2.0 km²/yr`) | `0.00150` (`~5.0 km²/yr`) | `0.00030` (`~1.0 km²/yr`) | **Scenario parameter** (conservative peri-urban + Phase 7 `0–500 m` residual; NOT raw noisy `0.0036/yr`). |
| `Barren → Built` (`P[4,3]`) | `0.03400` (`~1.75 km²/yr`) | `0.06800` (`~3.5 km²/yr`) | `0.01700` (`~0.9 km²/yr`) | **Empirical `2020–2025` net** (`+8.77 km²/5 yr`) scaled `×2` / `×0.5`. |
| `Veg → Built` (`P[1,3]`) | `0.00000` | `0.00200` (`~0.9 km²/yr`) | `0.00000` | Scenario hypothesis (tree clearing permitted only under Development). |
| `Agri → Veg` (`P[0,1]`) | `0.00120` (`~4.0 km²/yr`) | `0.00050` (`~1.7 km²/yr`) | `0.00180` (`~6.0 km²/yr`) | **Empirical `2020–2025` net** (`+20.28 km²/5 yr`), supported by `REF-06`. |
| `Barren → Veg` (`P[4,1]`) | `0.00600` (`~0.3 km²/yr`) | `0.00400` (`~0.2 km²/yr`) | `0.02500` (`~1.3 km²/yr`) | Empirical net baseline; afforestation push in Conservation. |
| `Barren → Water` (`P[4,2]`) | `0.00000` | `0.00000` | `0.01000` (`~0.5 km²/yr`) | Pond/wetland rejuvenation hypothesis (`CGWB 2022` / `REF-12`). |
| `Water → {Agri,Veg,Barren}` | `0.003, 0.003, 0.004` | `0.004, 0.003, 0.006` (+`0.001→Built`) | `0.001, 0.001, 0.002` | Stationary seasonal equilibrium (`JRC ≥ 20%` locked). |
| `Spatial Suitability Boost` | Empirical RF (`2022→2025`) | `+0.25·exp(-d_purv / 2.5 km)` on Built-up | `+0.20` on Water where `JRC ≥ 10%` | Spatially explicit corridor / wetland priority bias. |

> **Important Epistemic Disclaimer:** These scenarios represent **conditional "what-if" trajectories**, NOT guaranteed future observations. Policy shifts, monsoon anomalies, land-acquisition decisions, and infrastructure scheduling can deviate materially from every scenario envelope.
