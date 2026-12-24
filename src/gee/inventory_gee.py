"""
Phase 2: Google Earth Engine Live Verification & Cloud Score+ Inventory Script.

Run AFTER registering a Google Cloud Project with Earth Engine:
    python azamgarh-lulc/src/gee/inventory_gee.py --project YOUR_GCP_PROJECT_ID

What this verifies (no fabricated data):
1. Initializes Earth Engine with your registered Project ID.
2. Compares FAO/GAUL/2015/level2 vs FAO/GAUL/2025/level2 for Azamgarh District
   and exports both unmodified polygons to data/boundaries/original_boundary_files/.
3. Queries COPERNICUS/S2_SR_HARMONIZED linked with
   GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED (band: cs_cdf) for 2019-2026.
4. Writes GEE-verified yearly counts, Cloud Score+ availability, and actual 2026
   latest acquisition date to data/inventory/gee_s2_csplus_verification.csv.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import ee
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
ORIG_DIR = ROOT / "data" / "boundaries" / "original_boundary_files"
INV_DIR = ROOT / "data" / "inventory"


def export_gaul_boundaries():
    gaul2015 = (
        ee.FeatureCollection("FAO/GAUL/2015/level2")
        .filter(ee.Filter.eq("ADM0_NAME", "India"))
        .filter(ee.Filter.eq("ADM2_NAME", "Azamgarh"))
    )
    gaul2025 = (
        ee.FeatureCollection("FAO/GAUL/2025/level2")
        .filter(ee.Filter.eq("GAUL0_NAME", "India"))
        .filter(ee.Filter.eq("GAUL2_NAME", "Azamgarh"))
    )
    import json

    for name, fc in [("gaul2015_azamgarh_original.geojson", gaul2015), ("gaul2025_azamgarh_original.geojson", gaul2025)]:
        info = fc.getInfo()
        out = ORIG_DIR / name
        out.write_text(json.dumps(info, indent=2), encoding="utf-8")
        print(f"Exported {name}: {len(info.get('features', []))} features")
    return gaul2025.geometry()


def check_s2_csplus(roi):
    cs_plus = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")
    rows = []
    for yr in range(2019, 2027):
        start = f"{yr}-01-01"
        end = f"{yr + 1}-01-01"
        s2 = (
            ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
            .filterBounds(roi)
            .filterDate(start, end)
        )
        linked = s2.linkCollection(cs_plus, ["cs_cdf"])
        total = s2.size().getInfo()
        has_cs = linked.filter(ee.Filter.listContains("system:band_names", "cs_cdf")).size().getInfo()
        dates = s2.aggregate_array("system:time_start").getInfo()
        max_dt = pd.to_datetime(max(dates), unit="ms", utc=True).strftime("%Y-%m-%d") if dates else ""
        min_dt = pd.to_datetime(min(dates), unit="ms", utc=True).strftime("%Y-%m-%d") if dates else ""
        s2c = s2.filter(ee.Filter.eq("SPACECRAFT_NAME", "Sentinel-2C")).size().getInfo()
        s2b = s2.filter(ee.Filter.eq("SPACECRAFT_NAME", "Sentinel-2B")).size().getInfo()
        s2a = s2.filter(ee.Filter.eq("SPACECRAFT_NAME", "Sentinel-2A")).size().getInfo()
        rows.append({
            "year": yr,
            "gee_s2_sr_harmonized_scenes": total,
            "gee_cs_cdf_linked_scenes": has_cs,
            "missing_cs_cdf": total - has_cs,
            "s2a": s2a,
            "s2b": s2b,
            "s2c": s2c,
            "first_date_utc": min_dt,
            "latest_date_utc": max_dt,
        })
        print(f"  {yr}: total={total}, cs_cdf_linked={has_cs}, S2A={s2a}, S2B={s2b}, S2C={s2c}, latest={max_dt}")

    out_csv = INV_DIR / "gee_s2_csplus_verification.csv"
    pd.DataFrame(rows).to_csv(out_csv, index=False)
    print(f"Saved {out_csv}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=os.environ.get("EE_PROJECT") or os.environ.get("GOOGLE_CLOUD_PROJECT"))
    args = parser.parse_args()
    if not args.project:
        raise SystemExit("ERROR: Provide --project <YOUR_GCP_PROJECT_ID> or set EE_PROJECT.")
    ee.Initialize(project=args.project)
    print(f"GEE initialized successfully with project={args.project}")
    roi = export_gaul_boundaries()
    check_s2_csplus(roi)


if __name__ == "__main__":
    main()
