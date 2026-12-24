# Dashboard Architecture — AZAMGARH GEOINTELLIGENCE (Phase 10)

**Entry Point:** [streamlit_app.py](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/dashboard/streamlit_app.py)  
**Framework:** Streamlit `1.66.0` · Modern `st.navigation` + `st.Page` (`app_pages/` architecture)  
**Theme Config:** [.streamlit/config.toml](file:///C:/Users/kumar/Desktop/LULC/azamgarh-lulc/.streamlit/config.toml) *(locked dark-navy SaaS palette: `#0B1120` bg, `#151F32` panel, `#10B981` emerald accent, `Inter` + `JetBrains Mono`)*

---

## 1. Directory Layout

```text
azamgarh-lulc/
├── .streamlit/config.toml            # Locked dark theme & server config
├── requirements.txt                  # Reproducible dependencies (no secrets)
├── README.md                         # Project & deployment guide
├── .env.example                      # Safe template for offline GEE scripts
├── .gitignore                        # Blocks credentials, secrets, caches
├── dashboard/
│   ├── streamlit_app.py              # Entry point, sidebar branding, st.navigation
│   ├── utils/
│   │   ├── config.py                 # Central paths, locked 5-class palette, disclaimers
│   │   ├── data_loader.py            # @st.cache_data CSV/GeoJSON/raster overlay loaders
│   │   ├── maps.py                   # Key-free Folium map builders & HTML legend
│   │   └── charts.py                 # Shared dark-navy Plotly layout helper
│   └── app_pages/                    # 12 direct-script pages
│       ├── p01_overview.py
│       ├── p02_study_area.py
│       ├── p03_satellite_data.py
│       ├── p04_historical_lulc.py
│       ├── p05_current_2026.py
│       ├── p06_future_prediction.py
│       ├── p07_change_detection.py
│       ├── p08_agri_environment.py
│       ├── p09_research_library.py
│       ├── p10_accuracy_validation.py
│       ├── p11_reports_downloads.py
│       └── p12_about_project.py
└── tests/
    └── test_dashboard_pages.py       # Headless AppTest 16-check suite
```

## 2. Separation of Concerns
- **Configuration Layer (`utils/config.py`):** Single source of truth for file paths, locked 5-class IDs/colors, `2026-12-23 UTC` cutoff, GEE asset IDs, and mandatory disclosures.
- **Data Access Layer (`utils/data_loader.py`):** Read-only `@st.cache_data(ttl=3600)` loaders returning safe empty objects if a file is missing. Rasters are reprojected on the fly from `EPSG:32644` to `EPSG:4326` capped at `max_dim=560–700 px` and encoded as base64 RGBA PNGs (`ImageOverlay`) — **never loading full `10 m` district rasters into RAM**.
- **Presentation Layer (`utils/maps.py`, `utils/charts.py`):** Reusable key-free Folium basemaps (`Esri Dark Gray Canvas`, `Esri World Imagery`, `OpenStreetMap` — zero CartoDB/Mapbox API keys required) with `returned_objects=[]` so panning/zooming never triggers server reruns.
- **Page Modules (`app_pages/p01..p12`):** Direct scripts (no wrapped page functions) organized into 4 sidebar groups: *Core Intelligence*, *LULC Mapping & Forecast*, *Impact & Evidence*, and *Platform*.

## 3. Caching & Security Design
- All CSVs, JSONs, GeoJSONs, Markdown reports, and downsampled raster overlays use bounded `@st.cache_data(ttl=3600, max_entries=...)`.
- **Zero runtime Earth Engine credentials required:** Dashboard reads local Phase 1–9 outputs strictly in read-only mode.
- **Static security:** `enableXsrfProtection = true`, `.gitignore` blocks `.env`, `.streamlit/secrets.toml`, and `~/.config/earthengine/`.
