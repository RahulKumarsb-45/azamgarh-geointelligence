"""
Research Papers & Scientific Evidence — Premium Academic Portal UI.

ONLY modifies this standalone page. Zero changes to sidebar or other pages.
Grounded strictly in:
  Azamgarh_LULC_15_Research_Papers_and_Data_Usage_Guide.pdf (all 7 pages)
and audited directly against src/ implementation evidence:
  - Directly Implemented / Applied: 4 (#11, #12, #13, #15)
  - Methodology / Reference Support: 6 (#4, #6, #7, #8, #10, #14)
  - Comparison / Background: 5 (#1, #2, #3, #5, #9)
"""
from __future__ import annotations

import html
import pandas as pd
import streamlit as st

PAPERS: list[dict] = [{'id': 1, 'short': 'Ajmal & Jamal (2023)', 'title': 'A Remote Sensing and GIS-Based Approach for Assessment of Drinking Water Quality and Its Association with Land-Use Land-Cover in Azamgarh City, India', 'authors': 'Uzma Ajmal; Saleha Jamal', 'year': '2023', 'venue': 'Advancements in Urban Environmental Studies (Ch. 25, pp. 431–444), Springer International Publishing', 'type': 'Book Chapter', 'doi': '10.1007/978-3-031-21587-2_25', 'doi_url': 'https://doi.org/10.1007/978-3-031-21587-2_25', 'pdf_url': 'https://www.researchgate.net/publication/368994585_A_Remote_Sensing_and_GIS-Based_Approach_for_Assessment_of_Dr_inking_Water_Quality_and_Its_Association_with_Land-Use_Land-Cover_in_Azamgarh_City_India', 'access': 'Springer book chapter (institutional access may be required; ResearchGate route provided).', 'status': 'Comparison / Background', 'code_evidence': 'Literature context only — no raw data or code reused.', 'about': 'This chapter investigated how urban land use and land cover relate to drinking-water quality in **Azamgarh City**, Uttar Pradesh. Its objective was to map city-scale LULC classes and examine spatial patterns in measured drinking-water quality parameters across residential neighborhoods. The study highlights localized water-quality concerns linked to urban land-use patterns.', 'data_used': '**Satellite imagery:** Sentinel-2A (`10 m` spatial resolution). **Supporting observations:** `9` drinking-water samples collected within Azamgarh City. **Study area:** Azamgarh City (urban extent only — NOT the full rural district). Exact acquisition dates and full accuracy tables are not reproduced here because only the bibliographic/guide record is verified locally.', 'method_paper': 'Supervised **Maximum Likelihood Classification (MLC)** on Sentinel-2A imagery to derive city-scale LULC, combined with a **Water Quality Index (WQI)** computed from the `9` samples and **Inverse Distance Weighting (IDW)** spatial interpolation in GIS.', 'why_selected': "Very few Sentinel-2 studies focus directly on **Azamgarh**. Including this chapter grounds our project in real local literature and confirms that `10 m` Sentinel-2 imagery is practical for mapping Azamgarh's mixed urban-water-vegetation surface.", 'what_we_took': '**Category:** Comparison / Background only. We used it solely as **local context** linking residential land use with water quality and as qualitative confirmation of Sentinel-2 `10 m` suitability. We did **NOT** implement Maximum Likelihood Classification, did **NOT** compute WQI/IDW, and did **NOT** reuse its `9` water samples or raw satellite images.', 'advantages': 'Provides direct, Azamgarh-specific context rather than relying purely on distant cities; demonstrates the practical value of `10 m` Sentinel-2A imagery over traditional coarser Landsat products for local features.', 'limitations': '**Publication/data scope caveats:** It is an edited **book chapter** rather than a peer-reviewed journal article, and relies on only `n = 9` drinking-water samples. **Azamgarh district applicability (our assessment):** Because it covers only **Azamgarh City**, neither its LULC proportions nor its 9 water samples can represent our `4,214.8 km²` district.', 'relevance': 'Fits into the **Local Context & Problem Statement** stage — demonstrating why moving from a city-scale single-epoch study to a district-wide, multi-year (`2019–2026*`) Sentinel-2 framework adds clear value.', 'summary': 'Links urban LULC to drinking-water quality in Azamgarh City using Sentinel-2A (10 m) and 9 samples.'}, {'id': 2, 'short': 'Ajmal et al. (2026)', 'title': 'Analysis of urban green space distribution patterns and associated environmental externalities in Azamgarh city, India', 'authors': 'Uzma Ajmal; Mohd Saqib; Saleha Jamal; Md Babor Ali; Wani Suhail Ahmad; Md. Ashif Ali', 'year': '2026', 'venue': 'Discover Cities, Springer Nature (published 1 July 2026)', 'type': 'Peer-reviewed Journal Article', 'doi': '10.1007/s44327-026-00315-y', 'doi_url': 'https://doi.org/10.1007/s44327-026-00315-y', 'pdf_url': 'https://link.springer.com/content/pdf/10.1007/s44327-026-00315-y.pdf', 'access': 'Open-access PDF available directly on Springer Nature.', 'status': 'Comparison / Background', 'code_evidence': 'Literature benchmark only — no raw data or code reused.', 'about': 'Published in *Discover Cities* (Springer Nature), this paper analyzes **urban green-space distribution patterns** and associated environmental externalities inside **Azamgarh City**. Its objective is to quantify how vegetation and green spaces are distributed across the urban area and discuss environmental implications using remote sensing indicators.', 'data_used': '**Study area:** Azamgarh City (urban extent only). **Data/context reported in guide:** Urban green-space distribution and **vegetation / NDVI context** (Landsat-based remote sensing; exact epoch dates require checking the full Springer PDF before citing specific numbers). No district-wide ground-truth dataset is reported for our project.', 'method_paper': 'Multi-temporal Remote Sensing & GIS analysis focusing on **LULC**, **NDVI-based vegetation/green-space assessment**, and associated urban environmental patterns.', 'why_selected': 'This is the **closest recent Tier-1 peer-reviewed LULC and vegetation study directly set in Azamgarh**. Comparing our work against it directly frames the scope difference between city-scale urban green-space mapping and full district-scale agricultural/rural monitoring.', 'what_we_took': '**Category:** Comparison / Background only. Used to frame **local vegetation/NDVI discussion** and highlight the **city-vs-district gap** in Azamgarh literature. We did **NOT** copy its raw imagery, NDVI tables, or urban statistics into our district results.', 'advantages': 'Open-access, Tier-1 Springer Nature journal publication (July 2026) offering an up-to-date local benchmark with strong peer-review credibility.', 'limitations': '**Geographic applicability (our assessment):** Covers **Azamgarh City only**, where impervious density dominates — its percentages and urban green-space patterns must **not** be generalized to the predominantly agricultural (`~74%` cropland) Azamgarh District.', 'relevance': 'Supports our **Literature Review, Vegetation Context, and Research Gap** by proving that even the strongest 2026 Azamgarh journal article stops at the city boundary.', 'summary': 'Tier-1 Springer study on urban green-space & NDVI distribution patterns inside Azamgarh City.'}, {'id': 3, 'short': 'Kumar & Agrawal (2023)', 'title': 'A multi-layer perceptron-Markov chain based LULC change analysis and prediction using remote sensing data in Prayagraj district, India', 'authors': 'Kumar; Agrawal (confirm full initials on publisher page before final APA citation)', 'year': '2023', 'venue': 'Environmental Monitoring and Assessment, Springer', 'type': 'Peer-reviewed Journal Article', 'doi': '10.1007/s10661-023-11205-w', 'doi_url': 'https://doi.org/10.1007/s10661-023-11205-w', 'pdf_url': 'https://pubmed.ncbi.nlm.nih.gov/37103760/', 'access': 'Springer publisher page may require institutional access; PubMed record verified.', 'status': 'Comparison / Background', 'code_evidence': 'Regional comparator only — MLP-Markov is not implemented in our Phase 8 code.', 'about': 'This study examined historical **LULC change and future prediction** across **Prayagraj District**, Eastern Uttar Pradesh. Its objective was to model class-to-class land transitions over time and generate future LULC projections using a hybrid neural-network and Markov-chain framework.', 'data_used': '**Study area:** Prayagraj District, Uttar Pradesh. **Data reported:** Multi-temporal remote-sensing LULC time series (exact sensor epochs/resolutions require full Springer text; PubMed record confirms authors, year, journal, and DOI).', 'method_paper': '**Multi-Layer Perceptron (MLP) neural network** paired with a **Markov Chain** model (**MLP-Markov**) to capture transition potential and project future district-scale land cover.', 'why_selected': 'Prayagraj is a **nearby Eastern Uttar Pradesh district** sharing similar alluvial plains, monsoonal climate, and agricultural-urban pressures. It shows that hybrid ML + Markov prediction is a peer-reviewed standard in Eastern UP.', 'what_we_took': '**Category:** Comparison / Background only. Used as a **regional methodological comparator** when selecting our Phase 8 prediction model (`RF-CA NetSwap` vs `CA-Markov`). We did **NOT** implement MLP-Markov and did **NOT** transfer any Prayagraj area or projection values to Azamgarh.', 'advantages': 'Demonstrates district-scale transition modelling in a geographically comparable Eastern UP setting within an established Springer journal.', 'limitations': '**Access caveat:** Full text may require institutional access beyond the PubMed abstract. **Azamgarh applicability (our assessment):** Prayagraj is a much larger metro-centered district with different urbanization dynamics; its transition rates cannot be applied to Azamgarh without complete local recalibration.', 'relevance': "Provides **regional Eastern UP precedent** in our Future Prediction literature comparison and justifies recalibrating all transition rules strictly from Azamgarh's own maps.", 'summary': 'Eastern UP district-scale MLP-Markov model projecting future LULC transitions in Prayagraj.'}, {'id': 4, 'short': 'Singh et al. (2024)', 'title': 'Analysis and Future Projections of Land Use and Land Cover Changes in the Hindon River Basin, India Using the CA-Markov Model', 'authors': 'Singh et al. (verify complete author list on MDPI record before final citation)', 'year': '2024', 'venue': 'Sustainability 16(23), 10722, MDPI', 'type': 'Peer-reviewed Journal Article', 'doi': '10.3390/su162310722', 'doi_url': 'https://doi.org/10.3390/su162310722', 'pdf_url': 'https://www.mdpi.com/2071-1050/16/23/10722/pdf', 'access': 'Open-access full PDF available directly on MDPI.', 'status': 'Methodology / Reference Support', 'code_evidence': 'CA-Markov workflow informed Phase 8 baseline comparator (run_phase8_hindcast_and_predict.py).', 'about': 'This open-access study analyzed historical LULC changes and projected **future land-cover scenarios** across the **Hindon River Basin**, Uttar Pradesh. Its objective was to quantify river-basin land transitions and evaluate future land-use trajectories under observed transition probabilities.', 'data_used': '**Study area:** Hindon River Basin, Uttar Pradesh. **Data reported:** Multi-temporal historical LULC maps and study-specific future projection horizons (exact scene counts and driver rasters are inside the full MDPI PDF).', 'method_paper': '**CA-Markov model** — combining a **Markov Chain transition probability matrix** (estimating *how much* land changes) with **Cellular Automata** spatial allocation rules (estimating *where* changes occur).', 'why_selected': 'Provides a transparent, **open-access Uttar Pradesh benchmark** for structuring a CA-Markov transition pipeline and scenario-based future discussion.', 'what_we_took': "**Category:** Methodology / Reference Support. Informed our **transition-probability workflow** and the inclusion of **`CA_Markov`** as a baseline comparator inside our Phase 8 hindcast evaluation (`run_phase8_hindcast_and_predict.py`). All transition matrices and suitability drivers were computed **strictly from Azamgarh's own classified rasters** — zero Hindon Basin data reused.", 'advantages': 'Open access, easy to audit, and clearly separates transition quantity (Markov) from spatial allocation (CA) in a Uttar Pradesh river-basin setting.', 'limitations': '**Azamgarh applicability (our assessment):** The Hindon Basin lies in heavily industrialized Western UP (NCR influence), whereas Azamgarh is predominantly rural-agricultural. Transition rates differ substantially and must never be copied.', 'relevance': 'Directly supports our **Change Detection & Future Prediction Baseline** by justifying why we benchmark `RF_CA_NetSwap` against `CA_Markov` and `Persistence_Null`.', 'summary': 'Open-access UP river-basin CA-Markov workflow informing our transition & scenario baseline.'}, {'id': 5, 'short': 'Khan & Khan (2025/2026)', 'title': 'Modelling urban future: integrating CA-ANN model for comprehensive understanding of land use, land cover changes, and temperature dynamics in Lucknow City, India', 'authors': 'Khan; Khan', 'year': '2026', 'venue': 'Geology, Ecology, and Landscapes, Taylor & Francis (online 2025; issue 2026)', 'type': 'Peer-reviewed Journal Article', 'doi': '10.1080/24749508.2025.2524207', 'doi_url': 'https://doi.org/10.1080/24749508.2025.2524207', 'pdf_url': 'https://www.tandfonline.com/doi/pdf/10.1080/24749508.2025.2524207', 'access': 'Taylor & Francis publisher PDF (institutional access may be required).', 'status': 'Comparison / Background', 'code_evidence': 'Literature comparator only — neither CA-ANN nor LST is implemented in this project.', 'about': 'This study modeled historical **LULC change and land-surface temperature (LST)** dynamics in **Lucknow City**, Uttar Pradesh, over `2001–2021`, and projected urban future conditions to **`2031`**.', 'data_used': '**Study area:** Lucknow City, Uttar Pradesh. **Satellite imagery:** Landsat time series (`2001–2021`). **Variables:** Classified LULC maps and derived Land Surface Temperature (LST).', 'method_paper': 'Integrated **Cellular Automata – Artificial Neural Network (CA-ANN)** model for simulating future urban growth alongside multi-temporal LST analysis.', 'why_selected': 'Shows how modern UP urban-growth studies pair machine learning with Cellular Automata for `~2030` horizon planning and links land-cover change to thermal (LST) impacts.', 'what_we_took': '**Category:** Comparison / Background only. Used purely for **regional UP urban-expansion discussion** and as a **future-scope idea** (adding thermal LST analysis to Azamgarh later). We did **NOT** implement CA-ANN or LST and did **NOT** reuse Lucknow statistics or `2031` projections.', 'advantages': 'Connects spatial land-cover change directly to real environmental externalities (heat/LST) using a modern CA-ANN framework.', 'limitations': '**Access caveat:** Full PDF may require institutional access. **Azamgarh applicability (our assessment):** Lucknow is a rapidly sprawling state capital; its urban expansion rates and `2031` projections are not representative of rural Azamgarh District.', 'relevance': 'Contextualizes our **Future Prediction & Future Scope** sections, showing a clear pathway for integrating thermal LST analysis in future work.', 'summary': 'CA-ANN urban growth & surface-temperature (2031) projection comparator for Lucknow City.'}, {'id': 6, 'short': 'Roy, Soren & Biswas (2024/2026)', 'title': 'Land-use/cover change and future prediction by integrating the ML techniques of random forest and CA-Markov chain model of the Ganges alluvial tract of Eastern India', 'authors': 'Roy; Soren; Biswas', 'year': '2026', 'venue': 'Environment, Development and Sustainability, Springer (online 2024; issue 2026)', 'type': 'Peer-reviewed Journal Article', 'doi': '10.1007/s10668-024-05545-x', 'doi_url': 'https://doi.org/10.1007/s10668-024-05545-x', 'pdf_url': 'https://www.researchgate.net/publication/385244343_Land-usecover_change_and_future_prediction_by_integrating_the_ML_t_echniques_of_random_forest_and_CA-Markov_chain_model_of_the_Ganges_alluvial_tract_of_Eastern_India', 'access': 'Springer record (institutional access may be required; ResearchGate route provided).', 'status': 'Methodology / Reference Support', 'code_evidence': 'GEE + Random Forest + CA blueprint mirrors our overall pipeline architecture.', 'about': 'This study mapped long-term LULC changes (`1992–2022`) and predicted future land-cover dynamics across the **Ajay River watershed** in the **Ganges alluvial tract of Eastern India**.', 'data_used': '**Study area:** Ajay River watershed, Ganges alluvial tract, Eastern India. **Period:** `1992–2022` multi-temporal satellite LULC processed inside **Google Earth Engine (GEE)**.', 'method_paper': 'Integrated **Google Earth Engine**, **Random Forest (RF)** machine-learning classification, and **CA-Markov chain** spatial modelling for future prediction.', 'why_selected': 'Among all 15 papers, this is one of the **closest geomorphological and technological matches**: a Ganges alluvial landscape in Eastern India using the exact **GEE → Random Forest → CA** pipeline.', 'what_we_took': '**Category:** Methodology / Reference Support. Adopted the **end-to-end architectural concept** of pairing GEE Random Forest classification with CA-based future transition modelling. No Ajay River data, rasters, or area statistics were used.', 'advantages': 'Strong regional alluvial relevance; demonstrates that combining cloud-based RF classification with CA transition modelling is well accepted in Springer sustainability literature.', 'limitations': '**Bibliographic/access note:** Verify final issue year (`2024` online vs `2026` issue) and author initials against Springer before formal submission; full text may require institutional access. **Azamgarh applicability (our assessment):** Watershed-scale `1992–2022` dynamics differ from our `2019–2026*` district-scale Sentinel-2 study.', 'relevance': 'Supports our **Overall System Architecture** linking GEE classification outputs to Python-based future scenario modelling.', 'summary': 'Ganges alluvial tract blueprint integrating GEE, Random Forest & CA-Markov prediction.'}, {'id': 7, 'short': 'Suman, Rawat & Kumar (2026)', 'title': 'Probabilistic Multi-Temporal Land Use and Land Cover Change Analysis Using Random Forest and Sentinel-2 Data in Haridwar, India', 'authors': 'Suman; Rawat; Kumar', 'year': '2026', 'venue': 'Journal of Geomatics 20(2), Indian Society of Geomatics', 'type': 'Peer-reviewed Journal Article', 'doi': '10.58825/jog.2026.20.2.320', 'doi_url': 'https://doi.org/10.58825/jog.2026.20.2.320', 'pdf_url': 'https://onlinejog.org/index.php/journal_of_geomatics/article/download/320/135', 'access': 'Open-access PDF download directly from Journal of Geomatics.', 'status': 'Methodology / Reference Support', 'code_evidence': 'Probabilistic confidence, persistence & transition-matrix reporting implemented in Phases 6–7.', 'about': 'This Indian remote-sensing study performed a **probabilistic multi-temporal LULC change analysis** in **Haridwar, Uttarakhand** over `2017–2025`, quantifying not only hard class labels but also **class probabilities, persistence, and class-to-class transitions**.', 'data_used': '**Study area:** Haridwar, India. **Satellite imagery:** Multi-temporal **Sentinel-2** (`2017–2025`).', 'method_paper': '**Random Forest** classification generating per-pixel **class probability surfaces**, temporal **persistence** metrics, and **class-to-class transition matrices**.', 'why_selected': 'Its timeframe (**`2017–2025`**) and sensor (**Sentinel-2 + Random Forest**) closely mirror our **`2019–2026*`** Azamgarh design, highlighting the value of reporting **model confidence alongside hard maps**.', 'what_we_took': '**Category:** Methodology / Reference Support. Reinforced our decision to export **RF confidence maps** (mean `72.6%` in `2026*`), report **class persistence** (`94%` agriculture), and build **pixel-level transition matrices**. No Haridwar data or statistics were reused.', 'advantages': 'Open access, recent (`2026`), Indian context, and promotes uncertainty-aware (probabilistic) reporting instead of overconfident hard classification maps.', 'limitations': "**Azamgarh applicability (our assessment):** Haridwar includes Himalayan foothills and forest-urban interfaces, unlike Azamgarh's flat Indo-Gangetic alluvial plains. Methodological comparator only.", 'relevance': 'Directly supports **Historical LULC Confidence Maps, Persistence Stats, and Transition Matrices** in Phases 6–7.', 'summary': 'Recent Indian Sentinel-2 + RF study emphasizing probabilities, persistence & transitions.'}, {'id': 8, 'short': 'Patil et al. (2026)', 'title': 'Machine Learning-Based Land Use/Land Cover Classification Using Google Earth Engine: A Case Study of Kolar District, India', 'authors': 'Patil et al. (verify full author list on UC Press record before final APA citation)', 'year': '2026', 'venue': 'Case Studies in the Environment 10(1), University of California Press', 'type': 'Peer-reviewed Journal Article', 'doi': '10.1525/cse.2026.2817061', 'doi_url': 'https://doi.org/10.1525/cse.2026.2817061', 'pdf_url': 'https://online.ucpress.edu/cse/article-abstract/10/1/2817061/218242/Machine-Learning-Based-Land-Use-Land-Cover', 'access': 'Abstract open on UC Press; full PDF may require institutional access.', 'status': 'Methodology / Reference Support', 'code_evidence': 'Multi-classifier & spectral-index comparison logic applied in accuracy_improvement_experiment.py.', 'about': 'This district-scale Indian case study evaluated **machine-learning LULC classification in Google Earth Engine** for **Kolar District, Karnataka**, comparing multiple classifiers built on Sentinel-2 multispectral bands and spectral indices.', 'data_used': '**Study area:** Kolar District, Karnataka, India. **Satellite imagery:** **Sentinel-2 (`2023`)** processed inside Google Earth Engine.', 'method_paper': 'Feature stack combining **multispectral Sentinel-2 bands** with **`NDVI`, `NDWI`, and `NDBI`**, used to benchmark **Random Forest** against alternative ML classifiers inside GEE.', 'why_selected': 'Demonstrates a clean **district-scale Indian GEE + Sentinel-2 workflow** combining spectral indices with multi-classifier comparison.', 'what_we_took': '**Category:** Methodology / Reference Support. Supported combining raw Sentinel-2 reflectance bands with spectral indices (`NDVI`, `NDWI`, `MNDWI`, `NDBI`, `BSI`) and benchmarking **7 classifiers** (RF, ExtraTrees, HistGradientBoosting, RBF-SVM, MLP, SoftVote Ensemble) under fair CV. No Kolar data or results were copied.', 'advantages': 'Directly relevant district-level Indian GEE design; confirms that index-augmented feature stacks improve class separability and supports comparing RF against alternatives.', 'limitations': '**Access caveat:** Only the abstract is openly visible on the linked UC Press page. **Azamgarh applicability (our assessment):** Kolar is a semi-arid southern plateau district, whereas Azamgarh is irrigated alluvial farmland with monsoon cloudiness.', 'relevance': 'Supports our **Feature Engineering & Multi-Classifier Accuracy Benchmark** (`35` base features vs `66` engineered features).', 'summary': 'District-scale Indian GEE study pairing Sentinel-2 indices (NDVI/NDWI/NDBI) with ML models.'}, {'id': 9, 'short': 'Srivastava et al. (2026)', 'title': 'Evaluation of Sentinel-2 MSI and Landsat OLI data for land use and land cover classification across diverse geospatial regions using supervised machine learning classifiers', 'authors': 'Srivastava; Masood; Abid; Chadha', 'year': '2026', 'venue': 'Geodesy and Cartography 52(2), 99–108, Vilnius Tech', 'type': 'Peer-reviewed Journal Article', 'doi': '10.3846/gac.2026.22919', 'doi_url': 'https://doi.org/10.3846/gac.2026.22919', 'pdf_url': 'https://journals.vilniustech.lt/index.php/GAC/article/download/22919/13499', 'access': 'Open-access PDF download directly from Vilnius Tech.', 'status': 'Comparison / Background', 'code_evidence': 'Sensor-selection justification only — Landsat OLI is not processed in our pipeline.', 'about': 'This comparative study evaluated **Sentinel-2 MSI** versus **Landsat OLI** satellite imagery for LULC classification across multiple diverse geospatial regions using supervised ML classifiers.', 'data_used': '**Sensors compared:** Sentinel-2 MSI (`10 m` visible/NIR) vs Landsat OLI (`30 m`). **Study area:** Multi-region comparative evaluation (not Azamgarh-specific).', 'method_paper': 'Supervised machine-learning LULC classification comparing sensor resolution, spectral characteristics, and classification performance across regions.', 'why_selected': "Directly justifies **why we chose Sentinel-2 (`10 m`) over Landsat (`30 m`)** for resolving Azamgarh's small village settlements, narrow canals, and expressway rings.", 'what_we_took': '**Category:** Comparison / Background only. Used to substantiate **sensor-selection and resolution trade-off discussion** (Sentinel-2 gives `9×` finer pixel area than Landsat `30 m`, while Landsat offers longer pre-2015 history). No Landsat data or paper accuracy scores are used in our pipeline.', 'advantages': 'Open access, peer-reviewed multi-region benchmark specifically comparing the two leading free optical Earth-observation missions.', 'limitations': '**Azamgarh applicability (our assessment):** Does not report Azamgarh land-cover area or monsoon-specific cloud-free scene counts.', 'relevance': 'Strengthens the **Satellite Data Selection** rationale in both the Thesis and dashboard.', 'summary': 'Multi-region benchmark comparing Sentinel-2 MSI (10 m) vs Landsat OLI (30 m) with ML.'}, {'id': 10, 'short': 'Shandu, Xulu & Gebreslasie (2025)', 'title': 'Enhancing land cover classification in the heterogeneous landscape by integrating auxiliary data with Sentinel-2 imagery using the random forest algorithm', 'authors': 'Shandu; Xulu; Gebreslasie', 'year': '2025', 'venue': 'Frontiers in Remote Sensing, Frontiers', 'type': 'Peer-reviewed Journal Article', 'doi': '10.3389/frsen.2025.1697897', 'doi_url': 'https://doi.org/10.3389/frsen.2025.1697897', 'pdf_url': 'https://www.frontiersin.org/journals/remote-sensing/articles/10.3389/frsen.2025.1697897/full', 'access': 'Open-access full HTML/PDF article on Frontiers.', 'status': 'Methodology / Reference Support', 'code_evidence': 'Independent validation principle informs our 5×5 km split (block size chosen independently).', 'about': 'This study tested whether adding **auxiliary predictor datasets** to **Sentinel-2 imagery** improves Random Forest land-cover classification in a heterogeneous landscape, and explicitly compared **independent validation** against conventional holdout validation.', 'data_used': '**Satellite imagery:** Sentinel-2. **Supporting data:** Auxiliary landscape predictors (external study area).', 'method_paper': '**Random Forest** classifier trained with Sentinel-2 + auxiliary variables, evaluated under **independent validation vs conventional holdout validation**.', 'why_selected': 'Directly addresses one of the most common mistakes in student LULC projects: relying only on random holdout validation, which can inflate accuracy in spatially autocorrelated landscapes.', 'what_we_took': '**Category:** Methodology / Reference Support. Reinforced our **independent-validation principle** (keeping training and test areas strictly disjoint). *Important precaution from PDF:* We do **NOT** claim this paper proves our specific `5×5 km` block-CV design — that grid size was selected as a project engineering decision.', 'advantages': 'Open access, clear validation comparison, and strong conceptual backing for honest ML accuracy reporting.', 'limitations': '**Azamgarh applicability (our assessment):** Conducted outside India; specific accuracy gains from auxiliary features cannot be assumed for Azamgarh without local testing.', 'relevance': 'Supports our **Validation Strategy** and motivates adding auxiliary layers (DEM/slope, distance-to-road) in future modelling.', 'summary': 'Highlights independent validation & auxiliary predictors with Sentinel-2 Random Forest.'}, {'id': 11, 'short': 'Brown et al. (2022)', 'title': 'Dynamic World, Near real-time global 10 m land use land cover mapping', 'authors': 'Christopher F. Brown et al.', 'year': '2022', 'venue': 'Scientific Data 9, Nature Portfolio', 'type': 'Peer-reviewed Data Descriptor', 'doi': '10.1038/s41597-022-01307-4', 'doi_url': 'https://doi.org/10.1038/s41597-022-01307-4', 'pdf_url': 'https://www.nature.com/articles/s41597-022-01307-4.pdf', 'access': 'Open-access PDF on Nature Scientific Data; public dataset hosted on GEE.', 'status': 'Directly Implemented / Applied', 'code_evidence': 'VERIFIED IN CODE: GOOGLE/DYNAMICWORLD/V1 queried in build_reference_samples.py & run_phase7_water_and_change.py.', 'about': 'Introduces **Dynamic World**, a global, near-real-time **`10 m` land-use/land-cover product** derived continuously from **Sentinel-2** imagery using deep learning, providing per-pixel class probabilities across 9 global classes.', 'data_used': '**Source product:** `GOOGLE/DYNAMICWORLD/V1` (`10 m`, Sentinel-2-aligned, global `2015–present`).', 'method_paper': 'Deep-learning (FCNN) per-scene classification generating continuous probabilities for 9 global LULC classes, enabling composite mode/mean summaries over any date window.', 'why_selected': 'It is the **only globally consistent, Sentinel-2-aligned `10 m` near-real-time probability product** freely accessible in GEE across all years `2019–2026*`.', 'what_we_took': '**Category:** Directly Implemented / Applied. Our GEE scripts directly query **`GOOGLE/DYNAMICWORLD/V1`** (remapped to our 5 classes) for **(1) consensus training/validation reference labels** (`ESA WorldCover v200 ∩ Dynamic World`) and **(2) independent 3-source water-body verification** (`RF −45.1%` vs `Dynamic World −45.6%` vs `MNDWI −49.0%`).', 'advantages': 'Open access, exact `10 m` co-registration with Sentinel-2, continuous multi-year coverage, and independent model family (deep learning vs our RF).', 'limitations': '**Product/schema caveats:** Dynamic World is itself a **model output — NOT ground truth**. Its 9-class global schema does not map 1:1 to our 5 Azamgarh classes (e.g., flooded veg / crops / trees boundaries can differ).', 'relevance': 'Core **Consensus Reference & Water Verification Data Source** directly executed in Phases 4 and 7.', 'summary': 'Global 10 m near-real-time Sentinel-2 product used directly for labels & water verification.'}, {'id': 12, 'short': 'Pasquarella et al. (2023)', 'title': 'Comprehensive Quality Assessment of Optical Satellite Imagery Using Weakly Supervised Video Learning', 'authors': 'Valerie J. Pasquarella et al.', 'year': '2023', 'venue': 'IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW 2023)', 'type': 'Peer-reviewed Conference Paper', 'doi': '10.1109/CVPRW59228.2023.00206', 'doi_url': 'https://doi.org/10.1109/CVPRW59228.2023.00206', 'pdf_url': 'https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_CLOUD_SCORE_PLUS_V1_S2_HARMONIZED', 'access': 'IEEE record (institutional access may apply); official GEE dataset catalog documentation open.', 'status': 'Directly Implemented / Applied', 'code_evidence': 'VERIFIED IN CODE: GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED (cs_cdf ≥ 0.60) in inventory_gee.py.', 'about': 'Presents the research behind **Cloud Score+**, a weakly supervised computer-vision quality-assessment model that assigns continuous per-pixel **clear-sky usability scores (`cs` and `cs_cdf`)** to optical Sentinel-2 imagery.', 'data_used': '**Product:** `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` (`10 m`, synchronized with Sentinel-2 SR scenes).', 'method_paper': 'Weakly supervised video learning over multi-temporal optical sequences to detect clouds, haze, and cloud shadows far more reliably than rule-based legacy bitmasks (`QA60`).', 'why_selected': 'Eastern Uttar Pradesh suffers heavy monsoon cloud and winter haze. Legacy cloud masks often leak thin haze into composites, corrupting NDVI/NDBI seasonality.', 'what_we_took': '**Category:** Directly Implemented / Applied. Our GEE pipeline links **`GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED`** to all **`3,702` Sentinel-2 scenes** and masks pixels with **`cs_cdf < 0.60`** (chosen via sensitivity testing).', 'advantages': 'Cleaner seasonal composites, tunable threshold (`cs_cdf`), minimal false masking of bright rooftops/saline soil compared to legacy masks.', 'limitations': '**Scope caveat:** This is a computer-vision **image-quality** paper, not an Azamgarh LULC study. Residual haze can still affect seasonal medians (as reflected in `2019` `KS = 0.488` drift).', 'relevance': 'Foundation of our **Cloud Masking & Image Quality Pipeline** (Phase 3).', 'summary': 'Weakly supervised clear-sky scoring powering our Cloud Score+ masking (cs_cdf ≥ 0.60).'}, {'id': 13, 'short': 'Breiman (2001)', 'title': 'Random Forests', 'authors': 'Leo Breiman', 'year': '2001', 'venue': 'Machine Learning 45, 5–32, Springer', 'type': 'Foundational Journal Article', 'doi': '10.1023/A:1010933404324', 'doi_url': 'https://doi.org/10.1023/A:1010933404324', 'pdf_url': 'https://www.scienceopen.com/document?vid=9b277a49-1380-45af-a954-d248d60c4a3f', 'access': 'Springer record / ScienceOpen metadata route.', 'status': 'Directly Implemented / Applied', 'code_evidence': 'VERIFIED IN CODE: GEE smileRandomForest(300) & scikit-learn RandomForestClassifier.', 'about': "Leo Breiman's classic foundational paper introducing **Random Forests** — an ensemble machine-learning algorithm combining bootstrap-aggregated (bagged) decision trees with random feature selection at each split.", 'data_used': 'General benchmark ML datasets for foundational algorithmic theory (no satellite imagery).', 'method_paper': 'Ensemble decision-tree classification/regression using majority voting, out-of-bag error estimation, and permutation-based **variable importance**.', 'why_selected': 'Random Forest is the **core production classifier** used in our project — requiring its canonical primary citation.', 'what_we_took': "**Category:** Directly Implemented / Applied. Directly implemented as **300-tree Random Forest (`max_features='sqrt'`)** in both **GEE `smileRandomForest`** (production `10 m` maps) and **`scikit-learn`** (local validation & `RF_Baseline_300` / `RF_Tuned_600_Eng` benchmark), plus **feature-importance diagnostics**.", 'advantages': 'Handles non-linear spectral bands well, resists overfitting, requires minimal scaling, outputs per-class probabilities, and provides interpretable feature importances.', 'limitations': '**Scope caveat:** Foundational ML theory paper (2001), not a remote-sensing or Azamgarh case study. Standard RF also assumes i.i.d. samples, which is why we enforce `5×5 km` spatial-block CV externally.', 'relevance': 'Algorithmic backbone of our **LULC Classification & Feature Importance Modules** (Phases 4–6).', 'summary': 'Foundational Random Forest algorithm implemented in GEE & scikit-learn (300 trees).'}, {'id': 14, 'short': 'Olofsson et al. (2014)', 'title': 'Good practices for estimating area and assessing accuracy of land change', 'authors': 'Pontus Olofsson et al.', 'year': '2014', 'venue': 'Remote Sensing of Environment 148, 42–57, Elsevier', 'type': 'Peer-reviewed Journal Article', 'doi': '10.1016/j.rse.2014.02.015', 'doi_url': 'https://doi.org/10.1016/j.rse.2014.02.015', 'pdf_url': 'https://nottingham-repository.worktribe.com/output/728216', 'access': 'Elsevier record (institutional access may apply); Nottingham repository open route.', 'status': 'Methodology / Reference Support', 'code_evidence': 'VERIFIED PARTIAL ONLY: Error matrices reported; full Olofsson stratified area-adjusted CI NOT yet implemented (0/100 HRI audit pending).', 'about': 'Establishes the international **good-practice standard** for designing land-change accuracy assessments — covering **probability sampling design, response design, error matrices, area-adjusted unbiased area estimates, and 95% confidence intervals**.', 'data_used': 'Illustrative land-change error matrices and methodological derivations (no Azamgarh data).', 'method_paper': 'Stratified random sampling, error-matrix weighting by map-class proportions, area-adjusted estimators, and standard-error/confidence-interval formulas.', 'why_selected': 'The gold-standard citation explaining why **raw classified pixel counts are NOT automatically unbiased ground areas**.', 'what_we_took': "**Category:** Methodology / Reference Support *(honestly reclassified from 'Implemented' after code audit)*. We **follow its error-matrix reporting discipline** (OA, per-class Precision/Recall/F1, confusion matrices) and explicitly disclose area-estimation caveats — but **full Olofsson stratified area-adjusted CI estimation is NOT yet implemented** because our `100`-point manual HRI audit remains **`0/100 PENDING_HUMAN_AUDIT`**.", 'advantages': 'Raises scientific honesty by separating map-pixel totals from statistically unbiased area estimates with uncertainty intervals.', 'limitations': '**Implementation gap (our assessment):** Requires truly independent, human-verified reference samples (not consensus satellite labels). Completing the pending HRI/field-GPS audit is required to fully implement Olofsson CIs.', 'relevance': 'Guides **Accuracy & Validation Disclosures** and directly shapes **Step 1 of our Future Scope**.', 'summary': 'Gold-standard error-matrix, area-adjustment & confidence-interval reporting guidelines.'}, {'id': 15, 'short': 'Pontius et al. (2008)', 'title': 'Comparing the input, output, and validation maps for several models of land change', 'authors': 'Robert Gilmore Pontius Jr. et al.', 'year': '2008', 'venue': 'The Annals of Regional Science 42(1), 11–37, Springer', 'type': 'Peer-reviewed Journal Article', 'doi': '10.1007/s00168-007-0138-2', 'doi_url': 'https://doi.org/10.1007/s00168-007-0138-2', 'pdf_url': 'https://research.wur.nl/en/publications/comparing-the-input-output-and-validation-maps-for-several-models/', 'access': 'Wageningen record provides abstract/metadata only (NOT asserted as full PDF; institutional access may apply).', 'status': 'Directly Implemented / Applied', 'code_evidence': 'VERIFIED IN CODE: Pontius (2008) Change Breakdown, FoM & Persistence_Null implemented in run_phase8_hindcast_and_predict.py.', 'about': 'Presents a rigorous framework for validating land-change simulation models by comparing **input (`t0`), simulated output (`t1_sim`), and observed validation (`t1_ref`) maps** — separating real hits, misses, false alarms, and wrong-gain errors.', 'data_used': 'Multi-model simulated vs reference land-change maps used to demonstrate validation diagnostics (no Azamgarh data).', 'method_paper': 'Three-map comparison decomposing errors into **Hits, Misses, False Alarms, and Wrong Gain** to compute **Figure of Merit (`FoM`)** alongside a **`Null` persistence baseline**.', 'why_selected': "When `~88%` of a district stays unchanged, even a 'predict nothing changes' model gets high Overall Accuracy. `FoM` measures **true change-prediction skill** honestly.", 'what_we_took': '**Category:** Directly Implemented / Applied. Literally implemented in **`run_phase8_hindcast_and_predict.py`** (`# Pontius (2008) Change Breakdown & Figure of Merit (FoM)!`) comparing `Persistence_Null`, `CA_Markov`, and `RF_CA_NetSwap` across hindcast windows.', 'advantages': 'Eliminates misleadingly high OA claims on static landscapes and proves transparently that our `2027–2030` scenarios have **low spatial allocation skill (`FoM = 2.04%–3.49%`)**.', 'limitations': '**Access caveat:** The linked Wageningen repository page provides bibliographic metadata/abstract only (not a full PDF). **Implementation note:** We implemented `FoM`, error breakdown, and `Persistence_Null`, not every multi-resolution figure in the original paper.', 'relevance': 'Core **Phase 8 Hindcast Validation Engine** explaining why `2027–2030` outputs are labeled **Exploratory Scenarios**, not guaranteed forecasts.', 'summary': 'Three-map change validation framework powering our Phase 8 FoM & Persistence_Null checks.'}]

ROLE_META = {
    "Directly Implemented / Applied": {
        "short": "Implemented",
        "accent": "#0D9488",
        "bg": "#F0FDFA",
        "border": "#99F6E4",
        "text": "#0F766E",
    },
    "Methodology / Reference Support": {
        "short": "Methodology Support",
        "accent": "#2563EB",
        "bg": "#EFF6FF",
        "border": "#BFDBFE",
        "text": "#1D4ED8",
    },
    "Comparison / Background": {
        "short": "Background",
        "accent": "#64748B",
        "bg": "#F8FAFC",
        "border": "#CBD5E1",
        "text": "#475569",
    },
}

# ---------- PAGE-SCOPED ACADEMIC PORTAL CSS ----------
st.html(
    """
    <style>
      .rp-hero {
        background: linear-gradient(135deg, #FFFFFF 0%, #F0FDFA 55%, #EFF6FF 100%);
        border: 1px solid #CBD5E1;
        border-radius: 14px;
        padding: 22px 26px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 24px;
        margin-bottom: 18px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
      }
      .rp-hero-title {
        font-size: 1.55rem;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: -0.02em;
        margin: 0 0 6px 0;
      }
      .rp-hero-sub {
        font-size: 0.98rem;
        color: #0F766E;
        font-weight: 600;
        margin: 0 0 8px 0;
      }
      .rp-hero-desc {
        font-size: 0.87rem;
        color: #475569;
        line-height: 1.5;
        margin: 0;
        max-width: 720px;
      }
      .rp-kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 14px;
        margin-bottom: 18px;
      }
      .rp-kpi {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 14px 16px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
      }
      .rp-kpi-top {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 0.78rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.03em;
      }
      .rp-dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        display: inline-block;
        flex-shrink: 0;
      }
      .rp-kpi-num {
        font-size: 1.85rem;
        font-weight: 800;
        color: #0F172A;
        line-height: 1.15;
        margin-top: 6px;
      }
      .rp-kpi-note {
        font-size: 0.76rem;
        color: #64748B;
        margin-top: 3px;
      }
      .rp-flow {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 20px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
      }
      .rp-flow-title {
        font-size: 0.85rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 12px;
        letter-spacing: 0.01em;
      }
      .rp-flow-row {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 10px;
      }
      .rp-stage {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #0D9488;
        border-radius: 9px;
        padding: 10px 11px;
        min-height: 82px;
      }
      .rp-stage-num {
        font-size: 0.68rem;
        font-weight: 700;
        color: #0F766E;
        letter-spacing: 0.04em;
        text-transform: uppercase;
      }
      .rp-stage-name {
        font-size: 0.82rem;
        font-weight: 700;
        color: #0F172A;
        margin: 3px 0 5px 0;
        line-height: 1.25;
      }
      .rp-stage-refs {
        font-size: 0.75rem;
        color: #475569;
        font-weight: 600;
      }
      .rp-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid var(--rp-accent, #64748B);
        border-radius: 11px;
        padding: 15px 16px 13px 16px;
        min-height: 224px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
        margin-bottom: 6px;
      }
      .rp-hero-stats {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        background: #FFFFFF;
        border: 1px solid #99F6E4;
        border-radius: 14px;
        padding: 12px 18px;
        min-width: 112px;
        flex-shrink: 0;
        box-shadow: 0 2px 6px rgba(13, 148, 136, 0.08);
      }
      .rp-card-meta {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 8px;
      }
      .rp-card-id {
        font-size: 0.76rem;
        font-weight: 700;
        color: #334155;
      }
      .rp-pill {
        font-size: 0.70rem;
        font-weight: 700;
        padding: 2px 9px;
        border-radius: 999px;
        background: var(--rp-bg, #F1F5F9);
        color: var(--rp-text, #475569);
        border: 1px solid var(--rp-border, #CBD5E1);
        white-space: nowrap;
      }
      .rp-card-title {
        font-size: 0.94rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.35;
        margin-bottom: 6px;
      }
      .rp-card-authors {
        font-size: 0.79rem;
        color: #475569;
        margin-bottom: 3px;
      }
      .rp-card-venue {
        font-size: 0.76rem;
        color: #64748B;
        font-style: italic;
        margin-bottom: 8px;
      }
      .rp-card-sum {
        font-size: 0.82rem;
        color: #334155;
        line-height: 1.42;
      }
      .rp-detail-head {
        background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
        border: 1px solid #CBD5E1;
        border-left: 5px solid var(--rp-accent, #0D9488);
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 12px;
      }
      .rp-block {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 12px 15px;
        margin-bottom: 10px;
      }
      .rp-block-h {
        font-size: 0.84rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 5px;
      }
      @media (max-width: 900px) {
        .rp-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .rp-flow-row { grid-template-columns: repeat(1, minmax(0, 1fr)); }
        .rp-hero { flex-direction: column; align-items: flex-start; }
      }
    </style>
    """
)

# ---------- SECTION A — PREMIUM HEADER ----------
st.html(
    """
    <div class="rp-hero">
      <div>
        <div class="rp-hero-title">Research Papers &amp; Scientific Evidence</div>
        <div class="rp-hero-sub">Scientific foundation, methodological references, and evidence supporting the Azamgarh LULC project.</div>
        <p class="rp-hero-desc">
          Documents <strong>15 verified research references</strong> from the project guide PDF, audited directly against
          actual code in <code>src/</code>. Clearly separates <strong>directly implemented methods &amp; public products</strong>
          from <strong>methodological support</strong> and <strong>background comparison literature</strong>.
        </p>
      </div>
      <div class="rp-hero-stats">
        <div style="font-size:1.75rem;font-weight:800;color:#0F766E;line-height:1;">15</div>
        <div style="font-size:0.70rem;font-weight:700;color:#475569;text-transform:uppercase;letter-spacing:0.04em;margin-top:4px;text-align:center;">Verified<br/>Sources</div>
        <div style="display:flex;gap:5px;margin-top:7px;">
          <span class="rp-dot" style="background:#0D9488;width:7px;height:7px;"></span>
          <span class="rp-dot" style="background:#2563EB;width:7px;height:7px;"></span>
          <span class="rp-dot" style="background:#64748B;width:7px;height:7px;"></span>
        </div>
      </div>
    </div>
    """
)

# ---------- SECTION B — RESEARCH STATISTICS ----------
n_total = len(PAPERS)
n_impl = sum(1 for p in PAPERS if p["status"] == "Directly Implemented / Applied")
n_meth = sum(1 for p in PAPERS if p["status"] == "Methodology / Reference Support")
n_comp = sum(1 for p in PAPERS if p["status"] == "Comparison / Background")

st.html(
    f"""
    <div class="rp-kpi-grid">
      <div class="rp-kpi">
        <div class="rp-kpi-top"><span class="rp-dot" style="background:#0F172A;"></span>References Reviewed</div>
        <div class="rp-kpi-num">{n_total}</div>
        <div class="rp-kpi-note">Verified from 7-page guide PDF</div>
      </div>
      <div class="rp-kpi">
        <div class="rp-kpi-top"><span class="rp-dot" style="background:#0D9488;"></span>Implemented / Applied</div>
        <div class="rp-kpi-num" style="color:#0F766E;">{n_impl}</div>
        <div class="rp-kpi-note">Code-verified: #11, #12, #13, #15</div>
      </div>
      <div class="rp-kpi">
        <div class="rp-kpi-top"><span class="rp-dot" style="background:#2563EB;"></span>Methodology Support</div>
        <div class="rp-kpi-num" style="color:#1D4ED8;">{n_meth}</div>
        <div class="rp-kpi-note">#4, #6, #7, #8, #10, #14 (CIs pending)</div>
      </div>
      <div class="rp-kpi">
        <div class="rp-kpi-top"><span class="rp-dot" style="background:#64748B;"></span>Comparison / Background</div>
        <div class="rp-kpi-num" style="color:#475569;">{n_comp}</div>
        <div class="rp-kpi-note">Local &amp; regional context (#1–#3, #5, #9)</div>
      </div>
    </div>
    """
)

# ---------- SECTION C — VISUAL RESEARCH CONTRIBUTION WORKFLOW ----------
st.html(
    """
    <div class="rp-flow">
      <div class="rp-flow-title">How These 15 Papers Support Our Project Workflow</div>
      <div class="rp-flow-row">
        <div class="rp-stage" style="border-top-color:#0D9488;">
          <div class="rp-stage-num">Stage 1</div>
          <div class="rp-stage-name">Satellite Data &amp; Preprocessing</div>
          <div class="rp-stage-refs">Papers: #9, #11, #12</div>
        </div>
        <div class="rp-stage" style="border-top-color:#2563EB;">
          <div class="rp-stage-num">Stage 2</div>
          <div class="rp-stage-name">Spectral Features &amp; Classification</div>
          <div class="rp-stage-refs">Papers: #2, #7, #8, #10, #13</div>
        </div>
        <div class="rp-stage" style="border-top-color:#0D9488;">
          <div class="rp-stage-num">Stage 3</div>
          <div class="rp-stage-name">Historical Change Analysis</div>
          <div class="rp-stage-refs">Papers: #1, #4, #6, #7</div>
        </div>
        <div class="rp-stage" style="border-top-color:#2563EB;">
          <div class="rp-stage-num">Stage 4</div>
          <div class="rp-stage-name">Future Prediction (2027–2030)</div>
          <div class="rp-stage-refs">Papers: #3, #4, #5, #6</div>
        </div>
        <div class="rp-stage" style="border-top-color:#0F172A;">
          <div class="rp-stage-num">Stage 5</div>
          <div class="rp-stage-name">Accuracy &amp; Validation</div>
          <div class="rp-stage-refs">Papers: #10, #14, #15</div>
        </div>
      </div>
    </div>
    """
)

# ---------- SECTION 3 — CLEAN HORIZONTAL FILTER TOOLBAR ----------
if "rp_sel_id" not in st.session_state:
    st.session_state["rp_sel_id"] = None


def _clear_filters() -> None:
    st.session_state["rp_q"] = ""
    st.session_state["rp_role"] = "All Roles"
    st.session_state["rp_year"] = "All Years"


f1, f2, f3, f4 = st.columns([2.6, 1.5, 1.0, 0.85], vertical_alignment="bottom")
with f1:
    q = st.text_input("Search papers", placeholder="Search title, author, or method…", key="rp_q")
with f2:
    sel_role = st.selectbox(
        "Research category",
        ["All Roles", "Directly Implemented / Applied", "Methodology / Reference Support", "Comparison / Background"],
        key="rp_role",
    )
with f3:
    year_opts = ["All Years"] + sorted({p["year"] for p in PAPERS}, reverse=True)
    sel_year = st.selectbox("Year", year_opts, key="rp_year")
with f4:
    st.button("Clear filters", on_click=_clear_filters, width="stretch", key="rp_clear")

filtered = []
for p in PAPERS:
    if sel_role != "All Roles" and p["status"] != sel_role:
        continue
    if sel_year != "All Years" and p["year"] != sel_year:
        continue
    if q and q.strip():
        blob = " ".join(str(v) for v in p.values()).lower()
        if q.strip().lower() not in blob:
            continue
    filtered.append(p)

st.caption(f"Showing **{len(filtered)} of {n_total}** verified research papers. Click **View Research Details** on any card to inspect all 8 structured blocks.")

# ---------- SECTION E — FULL-WIDTH INDIVIDUAL PAPER DETAIL PANEL ----------
sel_id = st.session_state.get("rp_sel_id")
active_paper = next((p for p in PAPERS if p["id"] == sel_id), None)

if active_paper is not None:
    rm = ROLE_META[active_paper["status"]]
    st.html(
        f"""
        <div class="rp-detail-head" style="--rp-accent:{rm['accent']};--rp-bg:{rm['bg']};--rp-border:{rm['border']};--rp-text:{rm['text']};">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:6px;flex-wrap:wrap;">
            <span style="font-size:0.8rem;font-weight:700;color:#475569;">DETAILED PROFILE · PAPER #{active_paper['id']} OF 15 · {html.escape(active_paper['year'])}</span>
            <span class="rp-pill">{html.escape(active_paper['status'])}</span>
          </div>
          <div style="font-size:1.18rem;font-weight:800;color:#0F172A;line-height:1.35;margin-bottom:4px;">{html.escape(active_paper['title'])}</div>
          <div style="font-size:0.86rem;color:#475569;">{html.escape(active_paper['authors'])} &nbsp;·&nbsp; <em>{html.escape(active_paper['venue'])}</em></div>
        </div>
        """
    )
    nb1, nb2, nb3, _ = st.columns([0.9, 0.9, 1.0, 3.2])
    with nb1:
        if st.button("← Previous", disabled=(active_paper["id"] <= 1), key="rp_prev", width="stretch"):
            st.session_state["rp_sel_id"] = active_paper["id"] - 1
            st.rerun()
    with nb2:
        if st.button("Next →", disabled=(active_paper["id"] >= 15), key="rp_next", width="stretch"):
            st.session_state["rp_sel_id"] = active_paper["id"] + 1
            st.rerun()
    with nb3:
        if st.button("✕ Close View", key="rp_close", width="stretch"):
            st.session_state["rp_sel_id"] = None
            st.rerun()

    d_left, d_right = st.columns(2)
    with d_left:
        with st.container(border=True):
            st.markdown("**1. Publication Information**")
            st.markdown(
                f"- **Authors:** {active_paper['authors']}\n"
                f"- **Year / Type:** `{active_paper['year']}` · `{active_paper['type']}`\n"
                f"- **Journal / Publisher:** {active_paper['venue']}\n"
                f"- **DOI:** [`{active_paper['doi']}`]({active_paper['doi_url']})\n"
                f"- **Links:** [Official Source]({active_paper['doi_url']}) &nbsp;|&nbsp; [PDF / Repository Route]({active_paper['pdf_url']})\n"
                f"- **Access Note:** *{active_paper['access']}*"
            )
        with st.container(border=True):
            st.markdown("**3. Data & Methods Reported**")
            st.markdown(active_paper["data_used"])
            st.markdown(active_paper["method_paper"])
        with st.container(border=True):
            st.markdown("**5. Contribution to Our Project**")
            st.markdown(active_paper["what_we_took"])
            st.caption(f"**Code verification:** {active_paper['code_evidence']}")
        with st.container(border=True):
            st.markdown("**7. Limitations**")
            st.markdown(active_paper["limitations"])

    with d_right:
        with st.container(border=True):
            st.markdown("**2. Research Overview**")
            st.markdown(active_paper["about"])
        with st.container(border=True):
            st.markdown("**4. Why We Selected This Paper**")
            st.markdown(active_paper["why_selected"])
        with st.container(border=True):
            st.markdown("**6. Advantages & Strengths**")
            st.markdown(active_paper["advantages"])
        with st.container(border=True):
            st.markdown("**8. Project Connection**")
            st.markdown(active_paper["relevance"])

    st.divider()

# ---------- SECTION D — RESPONSIVE 2-COLUMN CARD GRID ----------
if not filtered:
    st.info("No papers match your current search/filters. Click **Clear filters** to show all 15 papers.")
else:
    for i in range(0, len(filtered), 2):
        cols = st.columns(2, gap="medium")
        for j in range(2):
            if i + j >= len(filtered):
                continue
            p = filtered[i + j]
            rm = ROLE_META[p["status"]]
            venue_short = p["venue"].split(",")[0]
            with cols[j]:
                st.html(
                    f"""
                    <div class="rp-card" style="--rp-accent:{rm['accent']};--rp-bg:{rm['bg']};--rp-border:{rm['border']};--rp-text:{rm['text']};">
                      <div>
                        <div class="rp-card-meta">
                          <span class="rp-card-id">#{p['id']} &nbsp;·&nbsp; {html.escape(p['year'])}</span>
                          <span class="rp-pill">{html.escape(rm['short'])}</span>
                        </div>
                        <div class="rp-card-title">{html.escape(p['title'])}</div>
                        <div class="rp-card-authors">{html.escape(p['authors'])}</div>
                        <div class="rp-card-venue">{html.escape(venue_short)}</div>
                      </div>
                      <div class="rp-card-sum">{html.escape(p['summary'])}</div>
                    </div>
                    """
                )
                is_open = (sel_id == p["id"])
                lbl = "Viewing Details ↑" if is_open else f"View Research Details — #{p['id']}"
                if st.button(lbl, key=f"rp_open_{p['id']}", width="stretch", type=("primary" if is_open else "secondary")):
                    st.session_state["rp_sel_id"] = p["id"]
                    st.rerun()

st.divider()

# ---------- SECTION 4 — PROFESSIONAL RESEARCH SYNTHESIS (A–F) ----------
st.subheader("Research Synthesis & Project Mapping")
st.caption("Explore how all 15 papers work together across rationale, advantages, real-world benefits, gaps, and exact code modules.")

SYNTH_OPTS = [
    "A. Rationale",
    "B. Advantages",
    "C. Benefits",
    "D. Gaps",
    "E. Contribution",
    "F. Module Map",
]
syn = st.segmented_control(
    "Research synthesis section",
    options=SYNTH_OPTS,
    default=SYNTH_OPTS[0],
    label_visibility="collapsed",
    key="rp_synth_nav",
) or SYNTH_OPTS[0]

if syn == "A. Rationale":
    sc1, sc2, sc3 = st.columns(3)
    with sc1:
        with st.container(border=True):
            st.markdown("**Local & Regional Anchors**")
            st.markdown("`#1, #2` establish Azamgarh City precedents; `#3, #4, #5, #6` ground transition & CA modelling in UP & Ganges alluvial landscapes.")
    with sc2:
        with st.container(border=True):
            st.markdown("**Sensor, Cloud & Label Basis**")
            st.markdown("`#9` justifies Sentinel-2 (`10 m`) over Landsat; `#12` powers Cloud Score+ (`cs_cdf ≥ 0.60`); `#11` supplies Dynamic World consensus & water checks.")
    with sc3:
        with st.container(border=True):
            st.markdown("**ML & Honest Validation**")
            st.markdown("`#7, #8, #10, #13` back RF & spectral indices; `#14, #15` enforce error-matrix ethics, area caveats & `FoM`/`Persistence_Null` hindcasting.")

elif syn == "B. Advantages":
    st.markdown(
        """
        - **Reproducible, open inputs:** Uses public GEE collections (`Sentinel-2 SR`, `Cloud Score+`, `Dynamic World`, `JRC GSW`, `SRTM`).
        - **Cloud-resilient composites:** Clear-sky scoring (`#12`) preserves usable seasonal imagery during monsoon months.
        - **Statistically disciplined validation:** Avoids random-split leakage (`#10`) and reports honest `FoM`/`Null` hindcast skill (`#15`).
        - **Multi-source cross-checking:** Water changes verified independently across RF, Dynamic World (`#11`), and raw `MNDWI`.
        - **Honest role separation:** `4` directly implemented methods cleanly separated from `6` support & `5` background papers.
        """
    )

elif syn == "C. Benefits":
    ben_df = pd.DataFrame([
        ["Farmers", "Cropland extent, tree cover & seasonal pond maps", "Potential block-level planning (NO yield/income/soil claims)"],
        ["Government & Admin", "Verified 4,214.8 km² baseline & Expressway rings", "Long-term monitoring support (NOT legal cadastre)"],
        ["Environment & Water", "3-source surface-water & +12.44% vegetation trend", "Wetland awareness (NO groundwater-depletion claims alone)"],
        ["Urban & Rural Planners", "Change hotspots & exploratory 2030 scenarios", "Balanced corridor planning (association ≠ sole causation)"],
        ["Academic & Research", "Code-audited 15-paper base & open exports", "Reproducible template for adding SAR & field-GPS truth"],
    ], columns=["Stakeholder", "Demonstrated by This Project", "Potential Future Benefit / Caution"])
    st.dataframe(ben_df, width="stretch", hide_index=True)

elif syn == "D. Gaps":
    lc1, lc2 = st.columns(2)
    with lc1:
        with st.container(border=True):
            st.markdown("**Literature & Access Gaps**")
            st.markdown(
                "- Local Azamgarh studies (`#1`, `#2`) cover **city-scale only**.\n"
                "- External papers (`#3–#8`, `#10`) cover other basins/districts.\n"
                "- Several publisher PDFs may require institutional access; `#15`'s Wageningen link is abstract-only."
            )
    with lc2:
        with st.container(border=True):
            st.markdown("**Implementation & Validation Limits**")
            st.markdown(
                "- Manual 100-point HRI audit remains **`0/100 PENDING_HUMAN_AUDIT`**, preventing full Olofsson (`#14`) CI estimation.\n"
                "- Best CV ensemble achieved **`95.52%`** (`2021`) / **`92.60%`** (`2020`) — below the aspirational `97%` target.\n"
                "- Exploratory `2027–2030` scenarios show low hindcast `FoM` (`2.04%–3.49%`)."
            )

elif syn == "E. Contribution":
    st.markdown(
        """
        **Gap Identified:** Prior reviewed Azamgarh studies (`#1`, `#2`) stopped at the **city boundary**, leaving a lack of an auditable, full-district **`4,214.8 km²`** annual `10 m` Sentinel-2 LULC series combining Cloud Score+ masking, spatial-block CV, 3-source water verification, Expressway diagnostics, and hindcast-tested `2027–2030` scenarios.

        **Our Scoped Contribution:**
        1. Full-district `2019–2025` annual maps + disclosed partial-year `2026*` (`thru 2026-12-23 UTC`).
        2. Code-audited validation (`5×5 km` blocks, `2020` transfer, `GroupKFold` benchmark = `95.52%`, Pontius `FoM`/`Null`).
        3. Independent water & Expressway optical verification without overstating causality or groundwater claims.
        4. Clear separation between **actual satellite observations** and **exploratory `2027–2030` scenarios**.
        """
    )

elif syn == "F. Module Map":
    mod_map = pd.DataFrame([
        ["Sentinel-2 data selection", "#1, #2, #7, #8, #9", "Comparison / Justification", "COPERNICUS/S2_SR_HARMONIZED (10 m)"],
        ["Cloud masking & preprocessing", "#12 Pasquarella et al. (2023)", "Directly Implemented", "inventory_gee.py (cs_cdf ≥ 0.60)"],
        ["Random Forest classification", "#13 Breiman (2001); #6, #7, #8, #10", "Directly Implemented (#13)", "GEE smileRandomForest(300) & scikit-learn"],
        ["Spectral indices (NDVI/NDWI/MNDWI/NDBI/BSI)", "#2, #8 Patil et al. (2026)", "Methodology Support", "35 base & 66 engineered features"],
        ["Dynamic World comparison & consensus", "#11 Brown et al. (2022)", "Directly Implemented", "build_reference_samples.py & Phase 7 water"],
        ["Historical LULC analysis (2019–2025)", "#1, #2, #6, #7", "Support / Context", "Filtered annual 10 m series & confidence maps"],
        ["Change detection & transitions", "#4, #6, #7 Suman et al. (2026)", "Methodology Support", "50 m aligned transition matrix & hotspots"],
        ["Future prediction (2027–2030)", "#3, #4, #5, #6", "Methodology Support", "RF_CA_NetSwap & CA_Markov baseline"],
        ["Accuracy assessment", "#10, #14 Olofsson et al. (2014)", "Methodology Support", "5×5 km spatial-block CV & error matrices"],
        ["Area estimation & model validation", "#14, #15 Pontius et al. (2008)", "Implemented (#15) / Support (#14)", "FoM & Persistence_Null; Olofsson CIs pending"],
    ], columns=["Project Module", "Supporting Papers", "Status", "Actual Code / Implementation"])
    st.dataframe(mod_map, width="stretch", hide_index=True)

with st.expander("Data Provenance Checklist (PDF Page 6 — Required Metadata for Every Export)"):
    st.markdown(
        """
        - Study boundary source (`OSM relation/1959868`), vintage, and geodesic/projected area calculation.
        - Satellite collection, sensor, acquisition dates, seasonal window, and scene count (`3,702` GEE scenes).
        - Cloud/shadow masking method (`Cloud Score+`), threshold (`cs_cdf ≥ 0.60`), and clear-pixel coverage.
        - Band/index definitions, scale factor (`×0.0001`), CRS (`EPSG:32644`), resolution, and resampling method.
        - Training sample source, count, class schema, and spatial split (`212` `5×5 km` blocks).
        - Classifier settings, model version, random seed, and validation design.
        - Confusion matrix, per-class metrics, and honest Olofsson area-estimation caveats.
        - Transition matrix source years, calibration period, suitability inputs, and scenario assumptions.
        - Backtesting year, reference map, and Figure of Merit (`FoM`) metrics.
        - Export path, timestamp, software versions, and data provenance metadata.
        """
    )
