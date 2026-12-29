"""Page 9 — Research Library: Searchable verified Azamgarh bibliography (22 refs, Cat A–F)."""
from __future__ import annotations

import streamlit as st

from utils.data_loader import load_csv, load_markdown
from utils.visual_diagrams import render_data_source_flowchart

st.caption("22 verified Azamgarh-specific references (12 user-provided + 10 newly discovered), strictly categorized A–F with zero fabricated metadata")

st.subheader("How our datasets work together")
render_data_source_flowchart()
st.divider()

refs = load_csv("research/references.csv")

if refs.empty:
    st.error("`research/references.csv` not found.", title="Missing bibliography")
else:
    # Summary counts
    c1, c2, c3, c4, c5 = st.columns(5)
    counts = refs["category"].value_counts().to_dict()
    for col, cat, lbl in [
        (c1, "A", "Cat A · Journal"),
        (c2, "B", "Cat B · Needs check"),
        (c3, "C", "Cat C · Book ch."),
        (c4, "D", "Cat D · Conf."),
        (c5, "E", "Cat E · Govt."),
    ]:
        with col:
            with st.container(border=True):
                st.metric(lbl, str(counts.get(cat, 0)))

    # Filters
    f1, f2, f3 = st.columns([1.4, 1.0, 1.0])
    with f1:
        q = st.text_input("Search title, authors, venue, or notes", placeholder="e.g., Purvanchal, salinity, Ajmal, Tamsa...", key="rl_q")
    with f2:
        cats = st.multiselect("Category", options=["A", "B", "C", "D", "E", "F"], default=["A", "B", "C", "D", "E", "F"], key="rl_cats")
    with f3:
        yrs = sorted(refs["year"].dropna().astype(int).unique().tolist())
        sel_yrs = st.multiselect("Year", options=yrs, default=yrs, key="rl_yrs")

    fdf = refs[refs["category"].isin(cats) & refs["year"].isin(sel_yrs)]
    if q.strip():
        mask = (
            fdf["title"].fillna("").str.contains(q, case=False)
            | fdf["authors"].fillna("").str.contains(q, case=False)
            | fdf["journal_or_venue"].fillna("").str.contains(q, case=False)
            | fdf["notes"].fillna("").str.contains(q, case=False)
        )
        fdf = fdf[mask]

    st.markdown(f"Showing **{len(fdf)}** of **{len(refs)}** references")

    for _, r in fdf.iterrows():
        badge_col = {"A": "green", "B": "orange", "C": "blue", "D": "violet", "E": "gray", "F": "red"}.get(str(r["category"]), "gray")
        with st.container(border=True):
            h_a, h_b = st.columns([4.0, 1.0])
            h_a.markdown(f"**{r['ref_id']}** · {r['title']}")
            h_b.badge(f"Cat {r['category']} · {r['year']}", color=badge_col)
            st.caption(f"**Authors:** {r['authors']} · **Venue:** {r['journal_or_venue']} ({r['publisher']})")
            st.markdown(f"**Study area:** {r['study_area']} · **Method:** {r['methodology_type']} · **PDF status:** `{r['pdf_status']}`")
            if str(r.get("notes", "")).strip() and str(r.get("notes", "")) != "nan":
                st.caption(f"Note: {r['notes']}")
            link_parts = []
            doi = str(r.get("doi", "")).strip()
            url = str(r.get("url", "")).strip()
            if doi and doi != "nan":
                link_parts.append(f"[DOI: `{doi}`](https://doi.org/{doi})")
            if url and url != "nan":
                link_parts.append(f"[Source link]({url})")
            if link_parts:
                st.markdown(" · ".join(link_parts))

st.divider()
st.subheader("Research gaps & methodological papers (Phase 8)")
st.markdown(
    "- **Singh et al. (2024)**, *Sustainability* 16(23), 10722 — DOI: [10.3390/su162310722](https://doi.org/10.3390/su162310722) (CA-Markov, UP)\n"
    "- **Liang et al. (2021)**, *Comp. Environ. Urban Syst.* 85, 101569 — DOI: [10.1016/j.compenvurbsys.2020.101569](https://doi.org/10.1016/j.compenvurbsys.2020.101569) (PLUS / RF-CA)\n"
    "- **Pontius et al. (2008)**, *Ann. Reg. Sci.* 42, 11–37 — DOI: [10.1007/s00168-007-0138-2](https://doi.org/10.1007/s00168-007-0138-2) (Figure of Merit)\n"
    "- **Pontius & Millones (2011)**, *Int. J. Remote Sens.* 32, 4407–4429 — DOI: [10.1080/01431161.2011.552923](https://doi.org/10.1080/01431161.2011.552923) (Q/A Disagreement)"
)
with st.expander("Open Purvanchal Expressway literature summary (Phase 1)", on_change="rerun"):
    st.markdown(load_markdown("research/purvanchal_expressway_summary.md"))
