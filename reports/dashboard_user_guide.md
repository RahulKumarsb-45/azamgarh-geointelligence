# Dashboard User Guide — AZAMGARH GEOINTELLIGENCE (Phase 10)

## Launching Locally
```bash
cd azamgarh-lulc
pip install -r requirements.txt
streamlit run dashboard/streamlit_app.py
```
Open **`http://localhost:8501`** in a modern browser.

## Page-by-Page Navigation Guide

1. **Overview** — Start here for district-level KPIs, quick year/raw-vs-filtered explorer map, 5-class area cards, `2019–2026*` trajectory, and exploratory `2030` Built-up summary.
2. **Study area** — Switch between *Esri Dark Gray*, *Satellite Imagery*, and *OpenStreetMap*; toggle district boundary, OSM expressway centerlines, and `0–5 km` buffer rings; inspect boundary-source comparison metrics.
3. **Satellite data** — Explore annual Sentinel-2A/B/C scene counts, monthly availability heatmap, `Cloud Score+` (`100%` linked), and Phase 2–3 QC checks.
4. **Historical LULC (2019–2025)** — Use the year slider, switch between *Filtered (Phase 7)* and *Raw (Phase 6)*, filter individual LULC classes with multi-select pills, and inspect donut/bar trends. Drift advisories appear automatically on `2019` and `2022`.
5. **Current LULC 2026** — Inspect the actual **partial-year `2026*` map** (`thru 2026-12-23 UTC`), toggle between Filtered, Raw, and `RF Confidence (%)`, and view per-class confidence bars.
6. **Future prediction (2027–2030)** — Switch between `BAU`, `Development`, and `Conservation` scenarios, slide across `2027–2030`, toggle *Ensemble Entropy (BAU)*, and compare `2030` trade-offs. All outputs carry a prominent **EXPLORATORY** warning.
7. **Change detection** — Compare *Raw Phase 6* vs *Filtered Phase 7* side-by-side for any year, inspect `2020→2025` gain/loss/swap charts, transition-matrix heatmap, and flip-QC logs.
8. **Agriculture & environment** — Four tabs: *Cropland exposure* (map + tiers), *Water & vegetation* (multi-source water verification + riparian/inland split), *Expressway corridor* (pure optical `ΔNDVI/ΔMNDWI/ΔNDBI/ΔBSI` + `10 m` rates), and *Fragmentation* (per-class patch counts & edge density).
9. **Research library** — Live keyword, category (`A–F`), and year filters over all 22 verified Azamgarh references with active DOI/source links, plus Phase 8 methodological citations and Purvanchal summary.
10. **Accuracy & validation** — Inspect `2021` GEE `10 m` and `2020` transfer confusion matrices, temporal KS drift, spatial block reliability, Phase 8 hindcast validation (`FoM` vs `Persistence_Null`), and the **`0/100 PENDING_HUMAN_AUDIT`** queue.
11. **Reports & downloads** — Browse, preview, and download real CSV tables, GeoTIFF rasters, Markdown reports, and PNG figures via native `st.download_button`.
12. **About project** — Locked 5-class definitions/palette, GEE asset IDs, pipeline summary, and full scientific disclosures.

## Interactive Tips
- Use the top-left **fullscreen button** on any Folium map for zoomed-in inspection.
- Use the **layer control icon** (top-right inside each map) to switch basemaps or toggle overlays.
- Panning and zooming maps do **not** trigger page reruns (`returned_objects=[]`).
