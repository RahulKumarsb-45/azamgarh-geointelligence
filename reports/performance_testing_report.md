# Performance, Automated & Visual QA Report — AZAMGARH GEOINTELLIGENCE (Phase 10)

**QA Date:** `2026-12-25`  
**Framework:** Streamlit `1.66.0` · Automated `AppTest` + **Live Microsoft Edge Chromium CDP (`1440×1080`)**  
**Test Script:** [test_dashboard_pages.py](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/tests/test_dashboard_pages.py)  
**Screenshots Folder:** `azamgarh-lulc/reports/figures/phase10_screenshots/` (**13 genuine PNGs verified on disk** + `qa_audit_results.json`)

---

## 1. Automated Headless `AppTest` Results (`16 / 16 PASS`, `0` Failures, `0` RuntimeWarnings)

| Check | Page / Widget | Status | Duration (s) | Notes |
|---:|---|:---:|---:|---|
| 1 | `p01_overview` (cold boot) | **PASS** | `3.51` | 4 KPIs, 1 warning (`2026*` partial-year), map + 2 Plotly charts |
| 2 | `p02_study_area` | **PASS** | `1.00` | 4 KPIs, boundary comparison table, zero errors |
| 3 | `p03_satellite_data` | **PASS** | `0.91` | 4 KPIs, 2 tabs/dataframes, S2 platform & heatmap |
| 4 | `p04_historical_lulc` | **PASS** | `0.94` | Year slider, class multi-select filter, donut + bars |
| 5 | `p05_current_2026` | **PASS** | `0.86` | 4 KPIs, Filtered/Raw/Confidence toggle, partial-year warning |
| 6 | `p06_future_prediction` | **PASS** | `0.97` | 3 scenarios, entropy overlay, exploratory disclaimer |
| 7 | `p07_change_detection` | **PASS** | `1.13` | Side-by-side raw vs filtered maps, matrix heatmap |
| 8 | `p08_agri_environment` | **PASS** | `1.36` | 4 tabs, cropland exposure map, 3 dataframes |
| 9 | `p09_research_library` | **PASS** | `0.72` | 5 category KPIs, 22 verified Azamgarh refs |
| 10 | `p10_accuracy_validation` | **PASS** | `0.77` | 4 KPIs, 4 dataframes, intentional `0/100 HRI` disclosure banner |
| 11 | `p11_reports_downloads` | **PASS** | `0.76` | 4 catalog counts, live download button & preview |
| 12 | `p12_about_project` | **PASS** | `0.67` | Locked 5-class schema, GEE IDs, all 8 disclosures |
| 13–16 | Interactive checks (`p04`, `p06`, `p09`, `p11`) | **PASS** | — | All 4 widget/filter assertions passed |

---

## 2. Live Chromium Visual QA & Genuine Screenshot Inventory (`1440×1080`)

Captured via headless Microsoft Edge (`msedge.exe`, CDP `Page.captureScreenshot`) against **`http://localhost:8501`** after applying all visual fixes:

| Screenshot File | Size | Exceptions | Broken Imgs | Horiz. Overflow | Visual Inspection Result |
|---|---:|---:|---:|:---:|---|
| [p01_overview.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p01_overview.png) | 284 KB | `0` | `0` | `False` | **PASS** — Dark navy theme, full district map, crisp legend, aligned KPIs |
| [p02_study_area.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p02_study_area.png) | 289 KB | `0` | `0` | `False` | **PASS** — Buffer rings, HQ marker, OSM boundary fully framed |
| [p03_satellite_data.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p03_satellite_data.png) | 163 KB | `0` | `0` | `False` | **PASS** — `2026-12-23` fits cleanly; crisp S2 stack & heatmap |
| [p04_historical_lulc.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p04_historical_lulc.png) | 264 KB | `0` | `0` | `False` | **PASS** — Emerald sliders/pills, spotless donut (no clipped `%`) |
| [p05_current_2026.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p05_current_2026.png) | 269 KB | `0` | `0` | `False` | **PASS** — Partial-year banner, emerald confidence bars, full map |
| [p06_future_prediction.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p06_future_prediction.png) | 296 KB | `0` | `0` | `False` | **PASS** — Prominent EXPLORATORY warning, 5 scenario cards |
| [p07_change_detection.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p07_change_detection.png) | 231 KB | `0` | `0` | `False` | **PASS** — Side-by-side raw vs filtered maps framed identically |
| [p08_agri_environment.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p08_agri_environment.png) | 336 KB | `0` | `0` | `False` | **PASS** — Exposure heatmap, tier chart & table clean |
| [p08_tab_expressway.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p08_tab_expressway.png) | 141.9 KB | `0` | `0` | `False` | **PASS** — Crisp short ring labels (`0–500 m` .. `>5 km ctrl`), optical S2 ΔNDBI visible |
| [p09_research_library.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p09_research_library.png) | 217 KB | `0` | `0` | `False` | **PASS** — Rounded dark cards, `Cat A–E` badges, DOI links |
| [p10_accuracy_validation.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p10_accuracy_validation.png) | 195 KB | `0` | `0` | `False` | **PASS** — Clean `Reference` axis labels; `0/100` red banner |
| [p11_reports_downloads.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p11_reports_downloads.png) | 203 KB | `0` | `0` | `False` | **PASS** — Emerald download button, Markdown preview |
| [p12_about_project.png](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/reports/figures/phase10_screenshots/p12_about_project.png) | 223 KB | `0` | `0` | `False` | **PASS** — Locked 5-class swatches, GEE IDs, disclosures |

### Live Interactive Browser Checks (`4 / 4 PASS`)
- `p06 → Development` scenario button: clicked ✅ · UI updated to `408.9 km²` Built-up ✅
- `p08 → Expressway corridor` tab: clicked ✅ · rendered `33×` comparison content & optical S2 chart ✅
- `p09 → search 'Salinity'`: entered ✅ · filtered cleanly to **`REF-08` (`Showing 1 of 22`)** ✅
- `p11 → download button`: rendered & enabled (`Download accuracy_assessment_report.md (2.8 KB)`) ✅

---

## 3. Visual Issues Discovered on First Screenshot Pass & Fixed Immediately
1. **Dark theme not loaded when launched from parent directory** → Placed `.streamlit/config.toml` inside `azamgarh-lulc/dashboard/.streamlit/config.toml` AND restarted Streamlit from `azamgarh-lulc/`. Result: full `#0B1120` / `#151F32` / `#10B981` SaaS theme rendered cleanly across all 12 pages, fixing low-contrast legend text on white.
2. **Folium `zoom=10` clipped western & southern borders of Azamgarh** → Added `m.fit_bounds([[25.76, 82.65], [26.47, 83.62]], padding=(12, 12))` in `utils/maps.py`. Every district edge now frames cleanly.
3. **KPI truncation `"2026-12-2..."` (`p03`, `p05`)** → Shortened metric value to `"2026-12-23"` with `delta="Partial-year (UTC)"`.
4. **Clarified `p01` / `p03` CDSE vs GEE scene counts** → Explicitly labeled `"CDSE tile-date scenes: 3,670"` and `"GEE 3,702 · 100% CS+"`.
5. **Donut chart `%` clip (`p04`)** → Switched to `textinfo="none"` with rich hover template (exact `%` listed right underneath).
6. **Expressway ring tick label rotation (`p08`)** → Shortened to `0–500 m`, `500–1k m`, `1–2 km`, `2–5 km`, `>5 km ctrl`.
7. **Confusion-matrix axis label `"Unnamed: 0"` (`p10`)** → Renamed index cleanly to `"Reference"`.

## 4. Minor Non-Blocking Observations (Scientific Datasets Left Untouched)
- **`p03_satellite_data.png` table column:** Original Phase 2 `yearly_scene_summary.csv` retains the pre-GEE text string `"PENDING_GEE_PROJECT..."` in `cloud_score_plus_status`; left unmodified per rule 7 (do not alter existing datasets). The live GEE verification KPI directly above correctly shows `100.0% · 3,702 / 3,702 matched`.
- **Cloud deployment NOT performed** (awaiting explicit user approval & GitHub push).
