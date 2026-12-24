# Data Integration Report — Phase 10 Dashboard

**Project:** AZAMGARH GEOINTELLIGENCE  
**Integration Rule:** **Zero datasets regenerated, modified, or fabricated.** All dashboard pages consume verified read-only outputs from Phases 1–9.

| Phase | Source Assets Integrated | Dashboard Page(s) | Preservation Status |
|---|---|---|---|
| **Phase 1** | `research/references.csv` *(fixed 1 unquoted CSV comma on `NEW-10` line 23!)*, `purvanchal_expressway_summary.md` | Page 9, Page 11 | Original content 100% preserved |
| **Phase 2** | `boundary_comparison_summary.csv`, `boundary_comparison_metrics.json`, `azamgarh_verified_boundary_epsg4326.geojson`, `yearly_scene_summary.csv`, `monthly_coverage.csv`, `data_quality_report.csv` | Pages 1, 2, 3, 11 | Untouched |
| **Phase 3** | Phase 3 QC metadata; aligned `100 m` optical index outputs used upstream in Phase 9 | Pages 3, 8 | Untouched |
| **Phase 4** | `validation_metrics_summary.csv`, `validation_metrics_per_class.csv`, `confusion_matrix_2021_val_gee_smilerf_10m.csv`, `confusion_matrix_2020_transfer_val_sklearn_rf.csv` | Pages 1, 10, 11 | Untouched |
| **Phase 5** | `spatial_block_uncertainty.csv`, `manual_hri_audit_results.csv` (`0/100 PENDING_HUMAN_AUDIT`), calibration summary | Pages 1, 10, 11 | Untouched |
| **Phase 6** | Raw `50 m` GeoTIFFs (`lulc_maps/`), `confidence_maps/`, `lulc_area_comparison_km2_10m.csv`, `lulc_confidence_summary_2019_2026_10m.csv` | Pages 1, 4, 5, 7, 10, 11 | Raw 10 m GEE assets untouched |
| **Phase 7** | Filtered `50 m` GeoTIFFs (`lulc_filtered_maps/`), `filtered_area_comparison_km2_10m.csv`, `raw_vs_filtered_comparison.csv`, `filtered_flip_qc.csv`, `gain_loss_swap_2020_2025.csv`, `transition_matrix_filt_2020_2025_km2.csv`, `water_body_verification_2019_2026.csv`, `purvanchal_expressway_buffer_analysis_10m.csv`, OSM expressway & ring GeoJSONs | Pages 1, 2, 4, 5, 7, 8, 11 | Filtered 10 m GEE assets untouched |
| **Phase 8** | 12 predicted `100 m` GeoTIFFs (`predicted_lulc_maps/`), 4 BAU entropy `100 m` GeoTIFFs (`prediction_uncertainty/`), `predicted_area_stats_2027_2030.csv`, `prediction_uncertainty_summary_2027_2030.csv`, `hindcast_summary_metrics.csv` | Pages 1, 6, 10, 11 | Untouched |
| **Phase 9** | `cropland_vulnerability_proxy_2026_100m.tif`, `cropland_vulnerability_tiers_2026.csv`, `vegetation_riparian_vs_inland_2019_2026.csv`, `expressway_spectral_profile_2020_2025.csv`, `landscape_fragmentation_2019_2026_100m.csv`, `scenario_tradeoffs_2030.csv`, all 8 Phase 9 reports & 4 PNG figures | Pages 6, 8, 11 | Untouched |

## Notable Data-Hygiene Fix Applied in Phase 10
- **Line 23 of `research/references.csv` (`NEW-10`):** Wrapped `"Journal article (basin-scale, verify overlap)"` in double quotes so standard RFC-4180 CSV parsers (`pandas.read_csv`) tokenize all 19 columns cleanly (zero text altered!).

## Separation Guarantees Verified
- **Raw vs Filtered:** Separately selectable on Pages 1, 4, 5, and side-by-side on Page 7.
- **Actual vs Predicted:** Strictly separated across Pages 4–5 (`ACTUAL`) vs Page 6 (`EXPLORATORY PREDICTION — NOT OBSERVED`).
- **Native `10 m` vs `100 m` domain:** Disclosed explicitly on Pages 1, 6, and 12; never concatenated across resolutions in a single chart.
