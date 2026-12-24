"""
Phase 6: Extract Exact Native 10 m Area Statistics, Confidence Summaries,
Year-to-Year Transitions, Drift Diagnostics & Local Aligned GeoTIFFs from
the Materialized `projects/azamgarh-lulc/assets/lulc_10m/` Assets!

Outputs:
- data/outputs/tables/lulc_area_statistics_2019_2026_10m.csv
- data/outputs/tables/lulc_area_comparison_km2_10m.csv
- data/outputs/tables/lulc_area_comparison_pct_10m.csv
- data/outputs/tables/lulc_confidence_summary_2019_2026_10m.csv
- data/outputs/tables/lulc_year_to_year_transitions_10m.csv
- data/outputs/tables/lulc_unexpected_flips_qc.csv
- data/outputs/tables/lulc_asset_metadata_audit.csv
- data/outputs/tables/drift_seasonal_forensics_2019_2022.csv
- data/outputs/lulc_maps/azamgarh_lulc_{year}_50m_aligned.tif  (crisp preview, uint8, LZW)
- data/outputs/confidence_maps/azamgarh_conf_{year}_50m_aligned.tif (uint8, 0..100, LZW)
- data/outputs/lulc_maps/azamgarh_lulc_{year}_100m_aligned.tif (matches Phase 3 801x857 grid!)
(Full native 10 m rasters live permanently in GEE: projects/azamgarh-lulc/assets/lulc_10m/
 and `export_10m_to_drive.py` can copy them to Google Drive anytime in 1 command.)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import ee
import numpy as np
import pandas as pd
import rasterio
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from preprocessing.gee_composites import TARGET_CRS, init_ee, load_verified_aoi  # noqa: E402

ASSET_FOLDER = "projects/azamgarh-lulc/assets/lulc_10m"
LULC_DIR = ROOT / "data" / "outputs" / "lulc_maps"
CONF_DIR = ROOT / "data" / "outputs" / "confidence_maps"
TBL_DIR = ROOT / "data" / "outputs" / "tables"
IDX_DIR = ROOT / "data" / "processed" / "indices"
for d in (LULC_DIR, CONF_DIR, TBL_DIR):
    d.mkdir(parents=True, exist_ok=True)

CLASS_SCHEMA = {
    1: "Agriculture / Cropland",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up Areas",
    5: "Barren / Open Land",
}
YEARS = list(range(2019, 2027))

# Exact nested grids matching Phase 3 `801x857 @ 100m` -> `1602x1714 @ 50m` -> `8010x8570 @ 10m`!
GRID_100M = {"crs": TARGET_CRS, "crs_transform": [100.0, 0.0, 666400.0, 0.0, -100.0, 2922800.0], "dimensions": [801, 857]}
GRID_50M = {"crs": TARGET_CRS, "crs_transform": [50.0, 0.0, 666400.0, 0.0, -50.0, 2922800.0], "dimensions": [1602, 1714]}


def download_uint8_tif(img: ee.Image, band: str, grid: dict, out_path: Path, nodata_val: int = 0) -> dict:
    params = {
        "name": out_path.stem,
        "bands": [band],
        "crs": grid["crs"],
        "crs_transform": grid["crs_transform"],
        "dimensions": grid["dimensions"],
        "format": "GEO_TIFF",
    }
    last_err = None
    for attempt in range(3):
        try:
            url = img.select(band).toUint8().getDownloadURL(params)
            r = requests.get(url, timeout=120)
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
            tmp = out_path.with_suffix(".tmp.tif")
            tmp.write_bytes(r.content)
            # Re-write with LZW compression & exact nodata tag cleanly
            with rasterio.open(tmp) as src:
                arr = src.read(1)
                prof = src.profile.copy()
                prof.update(compress="lzw", nodata=nodata_val, dtype="uint8")
                with rasterio.open(out_path, "w", **prof) as dst:
                    dst.write(arr, 1)
                    dst.set_band_description(1, band)
            tmp.unlink(missing_ok=True)
            return {
                "file": str(out_path.relative_to(ROOT)),
                "crs": str(prof["crs"]),
                "width": prof["width"],
                "height": prof["height"],
                "size_mb": round(out_path.stat().st_size / 1e6, 2),
            }
        except Exception as exc:
            last_err = exc
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Failed download {out_path.name}: {last_err}")


def main():
    init_ee("azamgarh-lulc")
    aoi, _ = load_verified_aoi(simplify_tolerance_m=25.0)

    # Exact reference boundary area in EPSG:32644 (Phase 2 verified working boundary!)
    import geopandas as gpd
    b32 = gpd.read_file(ROOT / "data" / "boundaries" / "verified_boundary_files" / "azamgarh_verified_boundary_epsg32644.geojson")
    boundary_area_km2 = float(b32.geometry.union_all().area / 1e6)
    print(f"Verified Phase 2 boundary area (EPSG:32644): {boundary_area_km2:.3f} km2", flush=True)

    meta_rows = []
    area_rows = []
    conf_rows = []
    dl_manifest = []

    print("\n[1/4] Auditing 10 m GEE assets, exact 10 m area stats & confidence summaries...", flush=True)
    for yr in YEARS:
        aid = f"{ASSET_FOLDER}/azamgarh_lulc_{yr}_10m"
        info = ee.data.getAsset(aid)
        bands_info = {b["id"]: b for b in info.get("bands", [])}
        b_lulc = bands_info["lulc"]
        crs_val = b_lulc.get("crs")
        ct = b_lulc.get("crsTransform", {})
        px_x = ct.get("scaleX", 0)
        px_y = abs(ct.get("scaleY", 0))
        props = info.get("properties", {})
        meta_rows.append({
            "year": yr,
            "asset_id": aid,
            "crs": crs_val,
            "pixel_size_x_m": px_x,
            "pixel_size_y_m": px_y,
            "width_px": b_lulc.get("dimensions", {}).get("width"),
            "height_px": b_lulc.get("dimensions", {}).get("height"),
            "drift_flag_vs_2021": props.get("drift_flag_vs_2021"),
            "drift_ks_vs_2021": props.get("drift_ks_vs_2021"),
            "partial_year": props.get("partial_year"),
            "acquisition_cutoff_utc": props.get("acquisition_cutoff_utc"),
        })

        img = ee.Image(aid)
        # Exact native 10 m pixel count per class (each pixel = 100 m2 = 0.0001 km2 in EPSG:32644!)
        lulc_clip = img.select("lulc").clip(aoi)
        hist = lulc_clip.reduceRegion(
            reducer=ee.Reducer.frequencyHistogram(),
            geometry=aoi,
            scale=10,
            crs=TARGET_CRS,
            maxPixels=1e10,
            tileScale=8,
        ).getInfo().get("lulc", {})

        # Convert exact pixel counts to km2 (10m x 10m = 100 m2 = 1e-4 km2)
        px_km2 = 100.0 / 1e6
        c_counts = {int(float(k)): float(v) for k, v in hist.items()}
        nodata_px = c_counts.get(0, 0.0)
        total_classified_px = sum(v for k, v in c_counts.items() if k in CLASS_SCHEMA)
        total_aoi_px = total_classified_px + nodata_px
        classified_km2 = total_classified_px * px_km2
        nodata_km2 = nodata_px * px_km2
        total_km2 = total_aoi_px * px_km2

        for cid, cname in CLASS_SCHEMA.items():
            cnt = c_counts.get(cid, 0.0)
            a_km2 = cnt * px_km2
            pct_class = (a_km2 / classified_km2 * 100.0) if classified_km2 > 0 else 0.0
            area_rows.append({
                "year": yr,
                "class_id": cid,
                "class_name": cname,
                "pixel_count_10m": int(round(cnt)),
                "area_km2": round(a_km2, 3),
                "area_ha": round(a_km2 * 100.0, 1),
                "pct_of_classified": round(pct_class, 3),
                "total_classified_km2": round(classified_km2, 3),
                "nodata_km2": round(nodata_km2, 3),
                "nodata_pct": round((nodata_km2 / total_km2 * 100.0) if total_km2 else 0.0, 4),
                "boundary_area_epsg32644_km2": round(boundary_area_km2, 3),
                "area_diff_vs_boundary_km2": round(total_km2 - boundary_area_km2, 3),
                "partial_year": props.get("partial_year"),
                "drift_flag": props.get("drift_flag_vs_2021"),
            })

        # District-wide & per-class confidence summary (native 10 m -> scale=20 or 10 grouped)
        conf_valid = img.select("conf_pct").updateMask(img.select("lulc").gt(0)).clip(aoi)
        low_conf = conf_valid.lt(70).rename("low_conf")
        overall_c = ee.Image.cat([conf_valid, low_conf]).reduceRegion(
            reducer=ee.Reducer.mean().combine(ee.Reducer.stdDev(), "", True),
            geometry=aoi,
            scale=20,
            crs=TARGET_CRS,
            maxPixels=1e10,
            tileScale=8,
        ).getInfo()

        per_cls_c = ee.Image.cat([conf_valid, lulc_clip]).reduceRegion(
            reducer=ee.Reducer.mean().group(groupField=1, groupName="class_id"),
            geometry=aoi,
            scale=20,
            crs=TARGET_CRS,
            maxPixels=1e10,
            tileScale=8,
        ).getInfo().get("groups", [])
        cls_conf_map = {int(g["class_id"]): round(float(g["mean"]), 2) for g in per_cls_c if int(g["class_id"]) in CLASS_SCHEMA}

        conf_rows.append({
            "year": yr,
            "mean_max_prob_pct": round(float(overall_c.get("conf_pct_mean") or 0.0), 2),
            "std_max_prob_pct": round(float(overall_c.get("conf_pct_stdDev") or 0.0), 2),
            "low_conf_lt_70_pct": round(float((overall_c.get("low_conf_mean") or 0.0) * 100.0), 2),
            "conf_agri_pct": cls_conf_map.get(1),
            "conf_veg_pct": cls_conf_map.get(2),
            "conf_water_pct": cls_conf_map.get(3),
            "conf_built_pct": cls_conf_map.get(4),
            "conf_barren_pct": cls_conf_map.get(5),
            "drift_flag": props.get("drift_flag_vs_2021"),
            "drift_ks_vs_2021": props.get("drift_ks_vs_2021"),
        })

        # Download crisp local GeoTIFFs (50 m preview + 100 m Phase-3-aligned)
        dl_manifest.append(download_uint8_tif(img, "lulc", GRID_50M, LULC_DIR / f"azamgarh_lulc_{yr}_50m_aligned.tif", 0))
        dl_manifest.append(download_uint8_tif(img, "conf_pct", GRID_50M, CONF_DIR / f"azamgarh_conf_{yr}_50m_aligned.tif", 0))
        dl_manifest.append(download_uint8_tif(img, "lulc", GRID_100M, LULC_DIR / f"azamgarh_lulc_{yr}_100m_aligned.tif", 0))

        print(f"  {yr}: total={total_km2:.2f} km2 | nodata={nodata_km2:.3f} km2 | conf={conf_rows[-1]['mean_max_prob_pct']:.1f}% | low<70={conf_rows[-1]['low_conf_lt_70_pct']:.1f}%", flush=True)

    pd.DataFrame(meta_rows).to_csv(TBL_DIR / "lulc_asset_metadata_audit.csv", index=False)
    area_df = pd.DataFrame(area_rows)
    area_df.to_csv(TBL_DIR / "lulc_area_statistics_2019_2026_10m.csv", index=False)

    comp_km2 = area_df.pivot(index="year", columns="class_name", values="area_km2")[[CLASS_SCHEMA[i] for i in range(1, 6)]]
    comp_km2["Total_Classified_km2"] = comp_km2.sum(axis=1).round(3)
    comp_km2.to_csv(TBL_DIR / "lulc_area_comparison_km2_10m.csv")

    comp_pct = area_df.pivot(index="year", columns="class_name", values="pct_of_classified")[[CLASS_SCHEMA[i] for i in range(1, 6)]]
    comp_pct.to_csv(TBL_DIR / "lulc_area_comparison_pct_10m.csv")

    conf_df = pd.DataFrame(conf_rows)
    conf_df.to_csv(TBL_DIR / "lulc_confidence_summary_2019_2026_10m.csv", index=False)
    pd.DataFrame(dl_manifest).to_csv(TBL_DIR / "local_geotiff_manifest.csv", index=False)

    # [2/4] Year-to-year transition matrices at native 10 m (exact!)
    print("\n[2/4] Computing exact native 10 m year-to-year transition summaries...", flush=True)
    trans_rows = []
    flip_rows = []
    pairs = [(y, y + 1) for y in range(2019, 2026)] + [(2019, 2026)]
    for y1, y2 in pairs:
        i1 = ee.Image(f"{ASSET_FOLDER}/azamgarh_lulc_{y1}_10m").select("lulc")
        i2 = ee.Image(f"{ASSET_FOLDER}/azamgarh_lulc_{y2}_10m").select("lulc")
        valid = i1.gt(0).And(i2.gt(0))
        code = i1.multiply(10).add(i2).updateMask(valid).clip(aoi).rename("code")
        hist = code.reduceRegion(
            reducer=ee.Reducer.frequencyHistogram(),
            geometry=aoi,
            scale=10,
            crs=TARGET_CRS,
            maxPixels=1e10,
            tileScale=8,
        ).getInfo().get("code", {})
        px_km2 = 100.0 / 1e6
        changed_km2 = 0.0
        total_km2 = 0.0
        built_to_water = 0.0
        built_to_agri = 0.0
        water_to_built = 0.0
        agri_to_built = 0.0
        for k, v in hist.items():
            c = int(float(k))
            c1, c2 = c // 10, c % 10
            if c1 not in CLASS_SCHEMA or c2 not in CLASS_SCHEMA:
                continue
            km2 = float(v) * px_km2
            total_km2 += km2
            if c1 != c2:
                changed_km2 += km2
            if c1 == 4 and c2 == 3:
                built_to_water = km2
            if c1 == 4 and c2 == 1:
                built_to_agri = km2
            if c1 == 3 and c2 == 4:
                water_to_built = km2
            if c1 == 1 and c2 == 4:
                agri_to_built = km2
            trans_rows.append({
                "from_year": y1,
                "to_year": y2,
                "from_class_id": c1,
                "to_class_id": c2,
                "from_class": CLASS_SCHEMA[c1],
                "to_class": CLASS_SCHEMA[c2],
                "area_km2": round(km2, 3),
                "is_persistence": (c1 == c2),
            })
        flip_rows.append({
            "pair": f"{y1}->{y2}",
            "total_compared_km2": round(total_km2, 2),
            "total_changed_km2": round(changed_km2, 2),
            "change_pct": round(changed_km2 / total_km2 * 100.0, 2) if total_km2 else 0.0,
            "agri_to_built_km2": round(agri_to_built, 2),
            "built_to_agri_unlikely_km2": round(built_to_agri, 2),
            "built_to_water_unlikely_km2": round(built_to_water, 2),
            "water_to_built_unlikely_km2": round(water_to_built, 2),
        })
        print(f"  {y1}->{y2}: changed={changed_km2:.1f} km2 ({flip_rows[-1]['change_pct']}%) | Agri->Built={agri_to_built:.1f} | Built->Agri(unlikely)={built_to_agri:.1f}", flush=True)

    pd.DataFrame(trans_rows).to_csv(TBL_DIR / "lulc_year_to_year_transitions_10m.csv", index=False)
    pd.DataFrame(flip_rows).to_csv(TBL_DIR / "lulc_unexpected_flips_qc.csv", index=False)

    # [3/4] Drift seasonal forensics for 2019 & 2022 vs 2021 (from Phase 3 seasonal QC CSV!)
    print("\n[3/4] Running 2019 & 2022 seasonal drift forensics vs 2021...", flush=True)
    sqc = pd.read_csv(ROOT / "data" / "processed" / "qc" / "seasonal_composite_qc.csv")
    base = sqc[sqc["year"] == 2021].set_index("season")
    frows = []
    for yr in (2019, 2020, 2022, 2023, 2024, 2025, 2026):
        sub = sqc[sqc["year"] == yr].set_index("season")
        for sk in ("rabi", "zaid", "kharif", "post_monsoon"):
            frows.append({
                "year": yr,
                "season": sk,
                "clear_obs_px": float(sub.loc[sk, "mean_clear_obs_per_pixel"]),
                "delta_B4_vs_2021": round(float(sub.loc[sk, "mean_B4"] - base.loc[sk, "mean_B4"]), 4),
                "delta_B8_vs_2021": round(float(sub.loc[sk, "mean_B8"] - base.loc[sk, "mean_B8"]), 4),
                "delta_B11_vs_2021": round(float(sub.loc[sk, "mean_B11"] - base.loc[sk, "mean_B11"]), 4),
                "delta_NDVI_vs_2021": round(float(sub.loc[sk, "mean_NDVI"] - base.loc[sk, "mean_NDVI"]), 4),
                "delta_NDBI_vs_2021": round(float(sub.loc[sk, "mean_NDBI"] - base.loc[sk, "mean_NDBI"]), 4),
                "delta_BSI_vs_2021": round(float(sub.loc[sk, "mean_BSI"] - base.loc[sk, "mean_BSI"]), 4),
            })
    pd.DataFrame(frows).to_csv(TBL_DIR / "drift_seasonal_forensics_2019_2022.csv", index=False)

    print("\n=== AREA COMPARISON (km², native 10 m) ===")
    print(comp_km2.to_string())
    print("\n=== AREA COMPARISON (% of classified, native 10 m) ===")
    print(comp_pct.to_string())
    print("\n=== CONFIDENCE SUMMARY (2019-2026) ===")
    print(conf_df.to_string(index=False))
    print("\n[4/4] PHASE 6 EXTRACTION & LOCAL EXPORTS COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
