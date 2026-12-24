# Final Project Documentation — AZAMGARH GEOINTELLIGENCE

**Study Area:** Azamgarh District, Uttar Pradesh, India (`EPSG:32644`)  
**GEE Project ID:** `azamgarh-lulc`  
**Timeline:** PAST `2019–2025` (7 actual maps) · PRESENT `2026*` (partial thru `2026-12-23 UTC`) · FUTURE `2027–2030` (4 exploratory scenario horizons × 3 scenarios)

---

## Complete 10-Phase Engineering Summary

| Phase | Milestone | Key Verified Output |
|---:|---|---|
| **1** | Literature Review & Blueprint | 22 verified Azamgarh refs (`Cat A–F`: 8 A, 8 B, 2 C, 1 D, 1 E, 2 F) + Purvanchal summary |
| **2** | Boundary & Satellite Inventory | `OSM ODbL` (`4,214.8 km²` geodesic; `GAUL 2025 IoU = 0.9920`); `3,702 / 3,702` S2 + CS+ linked |
| **3** | Preprocessing & Features | `cs_cdf ≥ 0.60`; `×0.0001` only; 24 aligned `100 m` composites & 9-band index GeoTIFFs |
| **4** | Reference Sampling & 10 m RF | `212` `5×5 km` spatial blocks (`148 TRAIN / 64 VAL`); 300-tree RF (`OA = 94.24%`, `κ = 0.9280` consensus) |
| **5** | Accuracy & Uncertainty | `0/100 PENDING_HUMAN_AUDIT`; 2021 `ECE = 0.0378`; KS drift (`2019 = 0.488`, `2022 = 0.277`) |
| **6** | Annual 10 m LULC Maps | 8 permanent GEE assets (`lulc_10m/`) + local `50 m`/`100 m` GeoTIFFs & confidence maps |
| **7** | Filtering, Water & Expressway | 8 filtered GEE assets (`lulc_filtered_maps/`); turnover cut `52–85%`; Water `−45%` verified; Expwy `0–500 m` `+7.92 pp` (`+9.49 pp` DiD) |
| **8** | Hindcast & Future Scenarios | 3 leak-free windows; `RF_CA_NetSwap` won `FoM` (`2.04–3.49%`, LOW); zero-ratchet `BAU`/`Dev`/`Cons` `2027–2030` + `N=20` entropy |
| **9** | Impact Synthesis | 8 reports + 4 PNGs; cropland exposure proxy; optical `ΔNDBI` corridor profile; strict evidence separation |
| **10** | Premium 12-Page Dashboard | Dark-navy Streamlit `1.66` SaaS platform, `16/16` AppTest PASS, deployment configs & docs |

## Deployment Readiness Checklist (GitHub + Streamlit Community Cloud)
- [x] `.streamlit/config.toml` configured (dark theme, padding, `enableXsrfProtection = true`).
- [x] `requirements.txt` pinned safely (no hardcoded secrets, GEE optional for offline scripts).
- [x] `.gitignore` blocks `.env`, `.streamlit/secrets.toml`, keys, and `~/.config/earthengine/`.
- [x] `.env.example` template provided.
- [x] `README.md` documents local launch, testing, disclosures, and cloud deployment steps.
- [ ] **Cloud deployment itself NOT performed** (requires user's GitHub push & Streamlit Cloud account link — honestly disclosed!).

## Mandatory Scientific Limitations
1. `2026*` is **partial-year** through `2026-12-23 UTC`.
2. `2019` (`KS = 0.488`) and `2022` (`KS = 0.277`) have elevated spectral drift.
3. Manual human HRI audit remains **`0/100 PENDING_HUMAN_AUDIT`**.
4. Consensus-label accuracy is **not** field-GPS accuracy.
5. `2027–2030` maps are **exploratory scenarios** (`Persistence` beat transition models on `OA/F1/κ`; absolute `FoM` is low: `2.04%–3.49%`).
6. Expressway associations do **not** establish sole causation.
7. No unsupported crop-yield, household income, wage, or groundwater-depletion claims.
8. `21/22` Phase 1 full-text PDFs remain uninspected locally.
