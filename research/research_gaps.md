# Azamgarh LULC Research Gaps & Scientific Justification

**Project:** AZAMGARH GEOINTELLIGENCE  
**Prepared:** 2026-12-24 (Phase 1)

Synthesizing all **22 evaluated Azamgarh references** (including 8 Category A journal articles, 2 book chapters, 1 conference abstract, 1 government report, 8 Category B items, and 2 preprints) reveals **8 major, verifiable research gaps**:

---

## Gap 1: No District-Wide, Annual 10 m Sentinel-2 Time Series (2019–2026)
- Every Tier-1 Springer/Scopus geospatial paper found for Azamgarh (**REF-03**, **NEW-01**, plus book chapter **REF-02**) covers only **Azamgarh City**, missing >95% of the district's **4,054 sq km** rural-agricultural matrix, 22 blocks, and 8 tehsils.
- **How our project closes it:** Full district-wide annual composites from `COPERNICUS/S2_SR_HARMONIZED` (10 m resolution, UTM Zone 44N `EPSG:32644`) for **2019–2025** plus a transparently disclosed **2026** observation map.

## Gap 2: Lack of Modern Cloud Masking & Harmonization Protocol
- None of the reviewed Azamgarh papers document **Cloud Score+** (`GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED`) masking or **Processing Baseline 04.00 (+1000 DN offset) harmonization** or **Sentinel-2C (2025–2026) spectral-response nuance**.
- **How our project closes it:** Consistent seasonal composites (Rabi + Zaid + Post-Monsoon windows to handle southwest monsoon clouds cleanly) using `COPERNICUS/S2_SR_HARMONIZED` + Cloud Score+ `cs_cdf`.

## Gap 3: Absence of Spatial-Leakage-Free Accuracy Assessment
- Accessible Azamgarh LULC literature (**REF-02** uses single-city MLC; **REF-04** lacks confirmed accuracy metrics/sensors; **NEW-08** preprint uses visual Google Earth digitizing) lacks documented **independent stratified validation**, **spatial-block train/test separation**, **Producer's/User's Accuracy**, **F1-score**, and **area-adjusted uncertainty bounds** (Olofsson et al. good-practice reporting).
- **How our project closes it:** Independent reference sample protocol, spatial block splitting to prevent pixel autocorrelation leakage, full confusion matrix, OA, PA, UA, macro/per-class F1, Kappa, and sample-size disclosure.

## Gap 4: Zero Peer-Reviewed Future LULC Predictions (2027–2030) for Azamgarh District
- No peer-reviewed Azamgarh-specific paper applies **CA-Markov**, **Random Forest-coupled CA**, or **hindcast-validated land-use simulation** to project 2027–2030.
- **How our project closes it:** Benchmark CA-Markov vs hybrid RF-transition-potential CA (referencing Indo-Gangetic methodology studies such as Singh et al. 2024 `10.3390/su162310722`), perform **strict historical hindcasting** (e.g., train on 2019–2022 → predict 2025 actual map!), quantify uncertainty/disagreement, and clearly watermark all 2027–2030 maps as **PREDICTED**.

## Gap 5: Weak Linkage Between Purvanchal Expressway Land Acquisition & District-Scale Satellite Evidence
- **REF-05** (Yadav et al., 2025) documents socio-economic livelihood impacts via **surveys (`n=330`)**, while **NEW-08** (preprint, 2026) examines only **3 villages** (*Sahda, Miria Rehra, Godhpur*) manually in Google Earth Pro. No peer-reviewed study quantifies **corridor-buffered (e.g., 500 m, 1 km, 2 km, 5 km)** agricultural-to-built-up conversion along the full Azamgarh stretch of the Purvanchal Expressway + Gorakhpur Link Expressway interchange (**Salarpur**).
- **How our project closes it:** Explicit corridor buffer change detection using genuine 2019–2026 Sentinel-2 classifications, keeping **satellite observations strictly separated from survey-based livelihood findings**.

## Gap 6: Unaddressed Spectral Confusion Specific to Azamgarh's Agro-Ecosystem
- **REF-06** (agroforestry in Palhani, Bilariyaganj, Mehnagar, Jahanaganj) highlights mixed tree-crop systems causing **Agriculture vs Vegetation** confusion.
- **REF-08** (soil salinity: EC 0.76–48.3 dS/m, pH 7.6–10.1) highlights *usar* / saline-alkaline plots that mimic **Built-up** brightness in single-date imagery and confound **Barren / Open Land**.
- **How our project closes it:** Multi-seasonal phenology features (Kharif/Rabi/Zaid NDVI amplitude) + multi-index stack (`NDVI`, `NDWI`, `MNDWI`, `NDBI`, `BSI`) to cleanly separate cropped fields, perennial vegetation, seasonal vs permanent water, built-up impervious surfaces, and barren/saline land.

## Gap 7: Missing Reproducible, Open, Interactive Geospatial Platform
- Existing studies publish static PDF figures with no open code, no downloadable annual GeoTIFFs, no transition matrices, and no searchable bibliography or transparent status tracking.
- **How our project closes it:** Modular Python/GEE pipeline + **Azamgarh Geointelligence** dark-mode SaaS-grade dashboard with verified data provenance badges on every page.

## Gap 8: Bibliographic Confusion & Low-Tier Journal Over-Reliance in Earlier Reviews
- Earlier citation lists mixed **2017 out-of-window papers**, **Springer book chapters**, **conference abstracts**, **government reports**, and **publisher-labeled Case Reports** under a single "journal papers" label.
- **How our project closes it:** Strict A–F taxonomy in `literature_review.md` and `references.csv`, flagging indexing limitations and unavailable PDFs transparently.
