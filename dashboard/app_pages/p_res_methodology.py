"""Research & Technical Insights — Research Paper Methodology."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.data_loader import load_csv
from utils.visual_diagrams import render_methodology_flowchart

st.caption("Simple overview of our step-by-step research method and the verified peer-reviewed papers behind it.")

st.subheader("Simple research methodology flowchart")
render_methodology_flowchart()

st.info(
    "**Integrity rule:** Zero papers, authors, DOIs, or citations have been invented. "
    "We clearly distinguish each **paper's original methodology** from **what our actual Python/GEE code implements**.",
    title="Source-verified methodology audit",
)

METHOD_PAPERS = [
    {
        "id": "METH-01",
        "title": "Analysis and Future Projections of Land Use and Land Cover Changes in the Hindon River Basin, India Using the CA-Markov Model",
        "authors": "R. Singh; S. C. Rai; P. K. Mishra; K. Abdelrahman; M. S. Fnais",
        "year": 2024,
        "venue": "Sustainability, 16(23), 10722 (MDPI)",
        "doi": "10.3390/su162310722",
        "objective": "Simulate historical and future LULC changes in an Indo-Gangetic Plain basin (Uttar Pradesh).",
        "study_area": "Hindon River Basin, Uttar Pradesh, India (satellite-derived LULC time series).",
        "paper_method": "Markov transition matrix demand coupled with 5×5 contiguity Cellular Automata (CA-Markov).",
        "indices": "LULC transition probabilities & spatial neighborhood contiguity.",
        "why_selected": "Same state & agro-climatic belt (UP Indo-Gangetic Plain); peer-reviewed CA-Markov benchmark.",
        "adopted": "Implemented as our Phase 8 classical CA-Markov hindcast baseline (`src/prediction/run_phase8_hindcast_and_predict.py`).",
        "advantages": "Simple, fast, transparent, low data requirements.",
        "limitations": "Blind to expressways, DEM elevation, city center & water permanence; inherits raw classification swap noise.",
        "relation": "Serves as the baseline proving why spatial suitability drivers are needed in Azamgarh.",
    },
    {
        "id": "METH-02",
        "title": "Understanding the drivers of sustainable land expansion using a patch-generating land use simulation (PLUS) model",
        "authors": "X. Liang; Q. Guan; K. C. Clarke; S. Liu; B. Wang; Y. Yao",
        "year": 2021,
        "venue": "Computers, Environment and Urban Systems, 85, 101569 (Elsevier)",
        "doi": "10.1016/j.compenvurbsys.2020.101569",
        "objective": "Model nonlinear drivers of multi-class land expansion using Random Forest + patch CA.",
        "study_area": "Urban-rural expansion benchmarks (multi-temporal land-use grids).",
        "paper_method": "LEAS (Random Forest transition suitability on spatial drivers) + CARS multi-type CA seed allocation.",
        "indices": "Proximity, topography, neighborhood, and environmental suitability drivers.",
        "why_selected": "State-of-the-art ML-coupled CA framework replacing simple contiguity rules.",
        "adopted": "Reproduced core LEAS+CA mechanics directly in Python as `RF_CA_NetSwap` using 14 open drivers (`elev`, `slope`, `jrc_occ`, `dist_purv_m`, `dist_glink_m`, `dist_city_m`, dynamic proximity & 5×5 neighborhood).",
        "advantages": "Captures nonlinear infrastructure & terrain suitability; 100% reproducible without GUI binaries.",
        "limitations": "Unconstrained gross Markov rates created a `+22.2 km²/yr` urban-ratchet artifact; short `2–3 yr` training spans yielded low `FoM` (`2.04%–3.49%`).",
        "relation": "Forms the core exploratory `2027–2030` scenario simulation engine (NOT claimed as deterministic forecast).",
    },
    {
        "id": "METH-03",
        "title": "Comparing the input, output, and validation maps for several models of land change",
        "authors": "R. G. Pontius Jr.; W. Boersma; J.-C. Castella; K. Clarke; T. de Nijs; C. Dietzel; et al.",
        "year": 2008,
        "venue": "The Annals of Regional Science, 42(1), 11–37 (Springer)",
        "doi": "10.1007/s00168-007-0138-2",
        "objective": "Standardize fair validation of land-change models against a Null/Persistence baseline.",
        "study_area": "13 international land-change modeling case studies.",
        "paper_method": "Persistence_Null benchmark, Hits/Misses/False Alarms/Wrong-Gain, Figure of Merit (FoM).",
        "indices": "Change-allocation contingency metrics (`FoM = Hits / (Hits + Misses + False Alarms + Wrong-Gain)`).",
        "why_selected": "Prevents fake confidence on largely static landscapes (~92% unchanged).",
        "adopted": "Implemented verbatim across all 3 leak-free Phase 8 hindcast windows (`W1, W2, W3`).",
        "advantages": "Gold-standard scientific honesty metric isolating true change skill.",
        "limitations": "Strictly penalizes 1-pixel spatial near-misses; must be paired with Quantity/Allocation metrics.",
        "relation": "Exposed honestly that `Persistence_Null` led `OA/F1/κ` while `RF_CA_NetSwap` won `FoM` (`2.04%–3.49%`, LOW).",
    },
    {
        "id": "METH-04",
        "title": "Death to Kappa: birth of quantity disagreement and allocation disagreement for accuracy assessment",
        "authors": "R. G. Pontius Jr.; M. Millones",
        "year": 2011,
        "venue": "International Journal of Remote Sensing, 32(15), 4407–4429 (Taylor & Francis)",
        "doi": "10.1080/01431161.2011.552923",
        "objective": "Replace Kappa-only evaluation with interpretable error decomposition.",
        "study_area": "Remote sensing classification and land-change accuracy methodology.",
        "paper_method": "Quantity Disagreement (Q) and Allocation Disagreement (A) derived from confusion matrices.",
        "indices": "Cross-tabulation matrix disagreement components (`Total = Q + A`).",
        "why_selected": "Distinguishes wrong total area (Q) from misplaced pixels (A).",
        "adopted": "Reported in both Phase 4 classification (`validation_metrics_summary.csv`) and Phase 8 hindcasting.",
        "advantages": "Directly diagnosed why removing symmetric swap noise (`NetSwap`) slashed Q error.",
        "limitations": "Does not replace independent field-GPS ground truth.",
        "relation": "Provides transparent error diagnosis for both Random Forest and future scenario validation.",
    },
]

AZAMGARH_KEY = [
    ("REF-03 · Ajmal et al. (2026)", "Discover Cities (Springer, Tier-1)", "10.1007/s44327-026-00315-y", "Multi-temporal Landsat LULC, NDVI & LST (Azamgarh City)", "Aligned LULC/NDVI context; justified district-wide 10 m scope", "City-scale only; Landsat 30 m; no forecast"),
    ("REF-02 · Ajmal & Jamal (2023)", "Springer Book Ch. 25", "10.1007/978-3-031-21587-2_25", "Sentinel-2A (10 m) MLC + WQI groundwater (n=9)", "Confirmed 10 m Sentinel-2 utility & city water context", "Book ch., city-only, MLC, tiny sample (n=9)"),
    ("REF-05 · Yadav, Kheraj & Kuzur (2025)", "AJGR (ScienceDomain)", "10.9734/ajgr/2025/v8i3275", "Primary farmer survey (n=330) on Purvanchal Expwy acquisition", "Socio-economic livelihood context kept separate from satellite data", "ScienceDomain caveat; survey only; no satellite"),
    ("REF-06 · Kaushal et al. (2023)", "IJECC (ScienceDomain)", "10.9734/ijecc/2023/v13i61846", "Agroforestry farmer survey (4 Azamgarh blocks)", "Explains Agri–Veg spectral mixing & net +20.28 km² greening", "ScienceDomain caveat; survey only; no maps"),
    ("REF-08 · Singh & Prasad (2020)", "IJPE (BHU authors)", "10.18811/ijpen.v6i02.07", "77 GPS soil samples + lab salinity + ArcGIS", "Explains Barren (usar) vs Built-up spectral confusion", "Single-epoch point chemistry; no time series"),
    ("REF-12 · CGWB NAQUIM (2022)", "Govt. of India Report", "cgwb.gov.in/.../880", "Hydrogeological aquifer mapping & recharge plan", "Informed Conservation scenario pond/wetland hypothesis", "Govt. report (not journal); subsurface focus"),
]

# Required Comparison Table
st.subheader("Research paper comparison table")
comp_rows = []
for p in METHOD_PAPERS:
    comp_rows.append({
        "Research paper": f"{p['id']} ({p['year']}) — {p['title'][:55]}...",
        "Method used": p["paper_method"],
        "Feature adopted": p["adopted"],
        "Why selected": p["why_selected"],
        "Limitation": p["limitations"],
    })
for name, venue, doi, meth, feat, lim in AZAMGARH_KEY:
    comp_rows.append({
        "Research paper": f"{name} · {venue}",
        "Method used": meth,
        "Feature adopted": feat,
        "Why selected": "Azamgarh-specific domain evidence & local spectral/socio-economic context",
        "Limitation": lim,
    })
st.dataframe(pd.DataFrame(comp_rows), width="stretch", hide_index=True, alt="Research paper methodology comparison table")

st.divider()
st.subheader("Detailed methodology paper cards (Phase 8 modeling & validation)")
for p in METHOD_PAPERS:
    with st.container(border=True):
        h1, h2 = st.columns([4.2, 1.0])
        h1.markdown(f"**{p['id']}** · {p['title']}")
        h2.badge(f"Year {p['year']}", color="blue")
        st.caption(f"**Authors:** {p['authors']} · **Venue:** {p['venue']} · **DOI:** [{p['doi']}](https://doi.org/{p['doi']})")
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            st.markdown(f"**Objective:** {p['objective']}")
            st.markdown(f"**Study area / datasets:** {p['study_area']}")
            st.markdown(f"**Paper methodology:** {p['paper_method']}")
            st.markdown(f"**Indices / features:** {p['indices']}")
        with c2:
            st.markdown(f"**Why selected:** {p['why_selected']}")
            st.markdown(f"**Adopted in our code:** {p['adopted']}")
            st.markdown(f"**Advantages:** {p['advantages']}")
            st.markdown(f"**Limitations:** {p['limitations']}")
        st.caption(f"**Relation to Azamgarh project:** {p['relation']}")

st.divider()
st.subheader("Full Azamgarh bibliography catalog (`research/references.csv`)")
refs = load_csv("research/references.csv")
if not refs.empty:
    show_cols = [c for c in ["ref_id", "category", "year", "title", "authors", "journal_or_venue", "methodology_type", "doi"] if c in refs.columns]
    st.dataframe(refs[show_cols], width="stretch", hide_index=True, alt="All 22 verified Azamgarh references")
