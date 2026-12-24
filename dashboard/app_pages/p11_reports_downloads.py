"""Page 11 — Reports & Downloads: Real CSVs, GeoTIFFs, Markdown reports, PNG figures."""
from __future__ import annotations

from pathlib import Path

import streamlit as st

from utils.config import PROJECT_ROOT
from utils.data_loader import list_downloadable_files

st.caption("Direct downloads of verified Phase 1–9 outputs — zero fabricated exports, safe local read-only access")

catalog = list_downloadable_files()

c1, c2, c3, c4 = st.columns(4)
for col, key in zip([c1, c2, c3, c4], ["CSV Tables", "GeoTIFF Rasters", "Markdown Reports", "Visual Figures"]):
    with col:
        with st.container(border=True):
            st.metric(key, str(len(catalog.get(key, []))))

cat_sel = st.segmented_control(
    "Asset category",
    options=["CSV Tables", "GeoTIFF Rasters", "Markdown Reports", "Visual Figures"],
    default="Markdown Reports",
    key="p11_cat",
)

items = catalog.get(cat_sel or "Markdown Reports", [])
if not items:
    st.info("No files found in this category.", title="Empty catalog")
else:
    labels = [f"{it['label']}  ({it['size_kb']:.1f} KB)" for it in items]
    chosen_lbl = st.selectbox("Select file to preview & download", options=labels, key="p11_file")
    chosen = items[labels.index(chosen_lbl)]
    fpath: Path = PROJECT_ROOT / chosen["rel_path"]

    mime_map = {
        ".csv": "text/csv",
        ".tif": "image/tiff",
        ".md": "text/markdown",
        ".png": "image/png",
    }
    mime = mime_map.get(fpath.suffix.lower(), "application/octet-stream")

    if fpath.exists():
        st.download_button(
            label=f"Download {fpath.name} ({chosen['size_kb']:.1f} KB)",
            data=fpath.read_bytes(),
            file_name=fpath.name,
            mime=mime,
            icon=":material/download:",
            type="primary",
        )
        st.divider()
        if fpath.suffix.lower() == ".md":
            st.markdown(fpath.read_text(encoding="utf-8"))
        elif fpath.suffix.lower() == ".png":
            st.image(str(fpath), caption=chosen["label"], width="stretch", alt=fpath.name)
        elif fpath.suffix.lower() == ".csv":
            import pandas as pd
            st.dataframe(pd.read_csv(fpath), width="stretch", hide_index=True, alt=fpath.name)
        else:
            st.info(f"GeoTIFF ready for download (`{chosen['rel_path']}`, `EPSG:32644`). Open in QGIS, ArcGIS Pro, or rasterio.", title="Binary raster file")
    else:
        st.error(f"File not accessible: `{chosen['rel_path']}`", title="Missing file")
