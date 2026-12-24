# AZAMGARH GEOINTELLIGENCE — LULC Analysis, Research & Exploratory Prediction Platform

End-to-end Sentinel-2 Land Use & Land Cover (LULC) monitoring, literature audit, Purvanchal Expressway corridor analysis, and hindcast-tested exploratory `2027–2030` scenario platform for **Azamgarh District, Uttar Pradesh, India** (`EPSG:32644`).

## Quick Start (Dashboard)

```bash
pip install -r requirements.txt
streamlit run dashboard/streamlit_app.py
```

The app opens on `http://localhost:8501` with a locked dark-navy geospatial theme (`.streamlit/config.toml`) and **12 interactive pages**:

1. **Overview** — KPIs, interactive map, 5-class summary, historical & `2030` status
2. **Study Area** — Verified OSM boundary (`4,214.8 km²` geodesic), CRS, expressways & buffer rings
3. **Satellite Data** — `COPERNICUS/S2_SR_HARMONIZED` + `CLOUD_SCORE_PLUS` inventory & QC
4. **Historical LULC (2019–2025)** — Annual filtered/raw maps, class filter, trends
5. **Current LULC 2026\*** — Partial-year map (`thru 2026-12-23 UTC`) & RF confidence
6. **Future Prediction (2027–2030)** — `BAU`, `Development`, `Conservation` exploratory scenarios + entropy maps
7. **Change Detection** — Side-by-side raw vs filtered comparison, transition matrix, gain/loss/swap
8. **Agriculture & Environment** — Cropland exposure proxy, water verification, vegetation, expressway optical profile
9. **Research Library** — Searchable 22-reference Azamgarh bibliography (Cat A–F)
10. **Accuracy & Validation** — Confusion matrices, drift KS, hindcast comparison, `0/100` HRI audit queue
11. **Reports & Downloads** — Direct preview & download of verified CSVs, GeoTIFFs, reports, and figures
12. **About Project** — Schema, data sources, technology stack, and scientific disclosures

## Locked 5-Class LULC Palette

| ID | Class | Colour |
|---:|---|---|
| 1 | Agriculture / Cropland | `#E6C453` |
| 2 | Vegetation | `#238B57` |
| 3 | Water Bodies | `#2585D8` |
| 4 | Built-up Areas | `#D95F59` |
| 5 | Barren / Open Land | `#C7A27C` |

## Automated Testing

```bash
python tests/test_dashboard_pages.py
```

## Key Scientific Disclosures

- **2026\* is partial-year** strictly through **`2026-12-23 UTC`**.
- **2019** (`KS = 0.488`) and **2022** (`KS = 0.277`) show high spectral drift vs `2021`.
- Phase 5 manual 100-point HRI audit remains **`0/100 PENDING_HUMAN_AUDIT`** (consensus labels are **not** field-GPS ground truth).
- Phase 8 `2027–2030` outputs are **exploratory scenarios** (`Persistence_Null` led `OA`/`Macro-F1`/`κ`; `RF_CA_NetSwap` won `FoM` at `2.04%–3.49%`, LOW).
- Expressway buffer-ring differences indicate **spatial association**, not proof of sole causation.
- No unsupported crop-yield, household income, or groundwater-depletion claims are made.

## Streamlit Community Cloud / GitHub Deployment

1. Push the repository to GitHub (never commit `.env`, `.streamlit/secrets.toml`, or `~/.config/earthengine/`).
2. In **Streamlit Community Cloud**, select **Main file path:** `dashboard/streamlit_app.py`.
3. Ensure the precomputed local aligned GeoTIFFs (`50 m` / `100 m`), CSVs, GeoJSONs, and reports under `data/`, `research/`, and `reports/` are included (or mounted via approved storage). Note: The dashboard reads **local exports only** and does **not** require Earth Engine credentials at runtime.
4. For optional future live GEE workflows, store service credentials strictly in Streamlit Cloud **Secrets** (`st.secrets`) — never in code.
