# Future Scenario Impact Comparison — 2030 (Phase 9)

**Project:** AZAMGARH GEOINTELLIGENCE  
**Visual:** [scenario_tradeoffs_2030.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase9/scenario_tradeoffs_2030.png)  
**Data Tables:** [scenario_tradeoffs_2030.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase9/scenario_tradeoffs_2030.csv) · [predicted_area_stats_2027_2030.csv](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/data/phase8/predicted_area_stats_2027_2030.csv)

> [!WARNING]
> **EXPLORATORY PREDICTIONS ONLY — NOT ACTUAL OBSERVATIONS**  
> Phase 8 multi-window hindcast validation showed that **`Persistence_Null` outperformed all transition models on `OA` (`92.16–92.48%`), `Macro-F1` (`0.7463–0.7546`), and `Kappa` (`0.7894–0.7965`)**. While **`RF_CA_NetSwap`** beat `CA-Markov` on `Figure of Merit` across all 3 windows (`W1 2.65%`, `W2 2.04%`, `W3 3.49%`), **absolute `FoM` remains LOW** (`<10%`). Therefore, the `2030` scenarios below are strictly **directional "what-if" planning envelopes**, NOT pixel-accurate forecasts. Baseline `2026*` is **partial-year through `2026-12-23 UTC`**.

---

## 1. Side-by-Side `2030` Scenario Impact Matrix (`100 m` Domain, `4,240.97 km²`)

| Indicator | Actual `2026*` | **BAU 2030** *(Zero-Ratchet)* | **Development 2030** *(Expressway-Led)* | **Conservation 2030** *(Protection & Agroforestry)* |
|---|---:|---:|---:|---:|
| **Agriculture / Cropland** | 3,316.97 km² | **3,293.08** (`−23.89`, −0.72%) | **3,289.27** (`−27.70`, −0.84%) | **3,289.53** (`−27.44`, −0.83%) |
| **Vegetation** | 463.60 km² | **481.08** (`+17.48`, +3.77%) | **467.68** (`+4.08`, +0.88%) | **492.29** (`+28.69`, +6.19%) |
| **Water Bodies** | 36.77 km² | **35.32** (`−1.45`, −3.94%) | **34.75** (`−2.02`, −5.49%) | **38.06** (`+1.29`, +3.51%) |
| **Built-up Areas** | 372.49 km² | **387.02** (`+14.53`, **+3.90%**) | **408.93** (`+36.44`, **+9.78%**) | **379.67** (`+7.18`, **+1.93%**) |
| **Barren / Open Land** | 51.14 km² | **44.47** (`−6.67`, −13.04%) | **40.34** (`−10.80`, −21.12%) | **41.42** (`−9.72`, −19.01%) |
| **Built-up Gain / Net Veg Gain** | — | **`0.83`** | **`8.93`** | **`0.25`** |
| **Agri→Built in `Very High` Tier** | — | `1.83 km²` | **`23.21 km²`** *(85.4% of Dev conv.!)* | — *(not separately run)* |
| **Ensemble `<80%` Uncertain Area** | — | `23.72 km²` (0.56%) | `34.98 km²` (0.82%) | `23.95 km²` (0.56%) |
| **Data Classification** | **ACTUAL (`partial`)** | **EXPLORATORY PREDICTION** | **EXPLORATORY PREDICTION** | **EXPLORATORY PREDICTION** |

*(Derived delta-anchored native `10 m` equivalents in `predicted_area_stats_2027_2030.csv`: Built-up 2030 ≈ `427.4 km²` BAU / `449.3 km²` Dev / `420.1 km²` Cons; Veg 2030 ≈ `579.4` / `566.0` / `590.6 km²`. Direct `10 m` forecasting was NOT run.)*

---

## 2. Comparative Environmental & Land-Use Trade-offs **[EXP + INT]**

### A. Why All Three Scenarios Show Similar `~−24 to −28 km²` Agriculture Change — For **Opposite Reasons**!
- Under **`Development`**, Agriculture decreases (`−27.70 km²`) primarily to **permanent Built-up conversion** (`+36.44 km²` Built-up across `Agri`, `Barren`, and `Veg`), concentrating **`85.4%` (`23.21 km²`)** of `Agri→Built` inside the `Very High` corridor/peri-urban exposure tier.
- Under **`Conservation`**, Agriculture decreases (`−27.44 km²`) primarily to **agroforestry/orchard Vegetation gain** (`+28.69 km²`, *reversible canopy*), keeping Built-up growth minimal (`+7.18 km²`) and lifting Water modestly (`+1.29 km²`).
- Under **`BAU`**, Agriculture declines (`−23.89 km²`) across a balanced mix of **agroforestry (`+17.48 km²` Veg)** and **moderate urban/corridor fill (`+14.53 km²` Built)**.

### B. Trade-off Frontier (`Built-up Gain : Net Vegetation Gain`)
- **`Conservation` (`0.25`):** Adds **`4×` more net green cover than Built-up**, protects wetlands (`+1.29 km²` Water), and minimizes permanent sealing of prime alluvial soil — at the possible cost of slower industrial/logistics footprint expansion if land is withheld without brownfield/barren alternatives.
- **`BAU` (`0.83`):** Maintains near-parity between urban infill and agroforestry greening; gradual erosion of seasonal depressions (`−1.45 km²` Water) and `14.5 km²` permanent sealing remain manageable if directed onto degraded/barren parcels.
- **`Development` (`8.93`):** **`~10.8×` higher Built-up-to-Veg ratio than `BAU`** and **`~36×` higher than `Conservation`** — maximizes corridor-growth footprint (`+36.4 km²` Built-up) while leaving the lowest Water buffer (`−2.02 km²`), lowest greening margin (`+4.08 km²`), and **largest frontier uncertainty (`34.98 km²`)**.

## 3. Uncertainty & Interpretation Guardrails
- **Monsoon variance dominates Water:** A single wet/dry monsoon year shifted actual surface water by `±38 km²` (`2020→2025`), dwarfing the `−2.0` to `+1.3 km²` modeled `2030` spread.
- **No epistemic certainty:** `N=20` Monte-Carlo intervals reflect stochastic allocation + `±12%/yr` rate jitter ONLY — **not** policy shifts, real-estate shocks, climate extremes, or upstream classification error (`0/100` human HRI audit pending).
- **Use strictly for strategic trade-off comparison**, never for parcel-level expropriation, tax assessment, or deterministic infrastructure sizing.
