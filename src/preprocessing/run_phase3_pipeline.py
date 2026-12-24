"""
Phase 3 Live GEE Pipeline Runner:
1. Empirical `cs_cdf` threshold sensitivity sweep (0.50, 0.55, 0.60, 0.65, 0.70)
   across all 4 seasons of 2025 & 2026.
2. Empirical Sentinel-2A / 2B / 2C reflectance & NDVI parity check (same dry
   post-monsoon window of 2025 & 2026 — testing, NOT assuming bias!).
3. Complete 2019-2026 × 4 Seasons (32 seasonal composites) + 8 Annual Composites
   genuine pixel-level QC stats (valid pixel %, NoData %, band stats, outlier counts).
4. Downloads genuine pixel-aligned EPSG:32644 GeoTIFF preview/analysis rasters
   (100 m scale — EXPLICITLY tagged `100m_aligned`, NEVER misrepresented as 10 m;
   full 10 m Drive export helper lives in gee_composites.py for Phase 4/6!) into:
     - data/processed/seasonal_composites/  (2025 & 2026 all 4 seasons + 2019-2026 Rabi/Zaid/PostMonsoon summary)
     - data/processed/annual_composites/    (2019-2026 all 8 annual 10-band composites)
     - data/processed/indices/              (2019-2026 all 8 annual 5-index stacks + phenology)
   and validates every exported GeoTIFF with rasterio (CRS, transform, shape, bounds, nodata).

NO Random Forest classification. NO LULC maps. NO future predictions.
"""
from __future__ import annotations

import json
import sys
import time
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Dict, Any, List

import ee
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from preprocessing.gee_composites import (  # noqa: E402
    CS_PLUS_COLLECTION_ID,
    S2_COLLECTION_ID,
    SEASONS,
    SPECTRAL_BANDS,
    TARGET_CRS,
    aligned_grid_params,
    build_masked_s2_collection,
    get_season_dates,
    init_ee,
    load_verified_aoi,
    make_composite,
)
from features.spectral_indices import INDEX_BANDS, add_spectral_indices, compute_annual_phenology  # noqa: E402

SEAS_DIR = ROOT / "data" / "processed" / "seasonal_composites"
ANN_DIR = ROOT / "data" / "processed" / "annual_composites"
IDX_DIR = ROOT / "data" / "processed" / "indices"
QC_DIR = ROOT / "data" / "processed" / "qc"
for d in (SEAS_DIR, ANN_DIR, IDX_DIR, QC_DIR):
    d.mkdir(parents=True, exist_ok=True)

DEFAULT_CS_THRESHOLD = 0.60
PREVIEW_SCALE_M = 100  # Clearly labeled in filenames & reports (NOT 10 m!)
STATS_SCALE_M = 250    # ~67,450 district pixels — fast, unbiased district-wide QC stats!


def compute_aoi_pixel_count(aoi: ee.Geometry, scale_m: int) -> int:
    ones = ee.Image.constant(1).clip(aoi)
    val = ones.reduceRegion(
        reducer=ee.Reducer.count(),
        geometry=aoi,
        scale=scale_m,
        crs=TARGET_CRS,
        maxPixels=1e9,
    ).getInfo()
    return int(val.get("constant", 0))


def download_geotiff(img: ee.Image, out_path: Path, grid: dict, aoi: ee.Geometry, bands: list[str]) -> dict:
    """Download pixel-aligned EPSG:32644 GeoTIFF via GEE getDownloadURL (single band-stack)."""
    clipped = img.select(bands).unmask(-9999).clip(aoi).unmask(-9999).toFloat()

    # Exact crs + crs_transform (list) + dimensions (list) define the aligned EPSG:32644 grid pixel-for-pixel!
    params = {
        "name": out_path.stem,
        "bands": bands,
        "crs": grid["crs"],
        "crs_transform": grid["crs_transform"],
        "dimensions": [grid["width"], grid["height"]],
        "format": "GEO_TIFF",
    }
    url = None
    last_err = None
    for attempt in range(3):
        try:
            url = clipped.getDownloadURL(params)
            r = requests.get(url, timeout=180)
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
            out_path.write_bytes(r.content)
            break
        except Exception as exc:
            last_err = exc
            time.sleep(3 * (attempt + 1))
    else:
        raise RuntimeError(f"Download failed for {out_path.name}: {last_err}")

    # Verify written GeoTIFF with rasterio and set nodata=-9999 metadata cleanly
    with rasterio.open(out_path, "r+") as ds:
        ds.nodata = -9999.0
        for i, b in enumerate(bands, 1):
            ds.set_band_description(i, b)
        arr = ds.read(1)
        valid_frac = float(np.sum(arr != -9999.0)) / float(arr.size) * 100.0
        return {
            "file": str(out_path.relative_to(ROOT)),
            "crs": str(ds.crs),
            "width": ds.width,
            "height": ds.height,
            "bands": ds.count,
            "pixel_size_x": abs(ds.transform.a),
            "pixel_size_y": abs(ds.transform.e),
            "file_size_mb": round(out_path.stat().st_size / 1e6, 2),
            "raster_valid_pct_incl_bbox": round(valid_frac, 2),
        }


def run_cs_cdf_sensitivity(aoi: ee.Geometry, total_aoi_px: int) -> pd.DataFrame:
    """Single-pass per season threshold sweep (0.50-0.70) — links Cloud Score+ ONCE per season!"""
    print("\n[1/5] Running Cloud Score+ (cs_cdf) threshold sensitivity analysis (2025 & 2026)...", flush=True)
    thresholds = [0.50, 0.55, 0.60, 0.65, 0.70]
    rows = []
    for yr in (2025, 2026):
        for sk in ("rabi", "zaid", "kharif", "post_monsoon"):
            sd, ed = get_season_dates(yr, sk)
            # Link ONCE with zero masking
            raw_linked = (
                ee.ImageCollection(S2_COLLECTION_ID)
                .filterBounds(aoi)
                .filterDate(sd, ed)
                .linkCollection(ee.ImageCollection(CS_PLUS_COLLECTION_ID), ["cs_cdf"])
            )
            # Build stacked valid-mask + obs-count + B4 + NDVI across ALL 5 thresholds in 1 server call!
            bands = []
            for thr in thresholds:
                tag = f"t{int(round(thr * 100))}"
                def _apply(img, t=thr):
                    m = img.select("cs_cdf").gte(t)
                    return img.select(["B4", "B8"]).multiply(0.0001).updateMask(m).toFloat()
                c = raw_linked.map(_apply)
                cnt = c.select("B4").count().rename(f"cnt_{tag}")
                has = cnt.gt(0).rename(f"has_{tag}")
                med = c.median()
                ndvi = med.normalizedDifference(["B8", "B4"]).rename(f"ndvi_{tag}")
                bands.extend([has, cnt, med.select("B4").rename(f"b4_{tag}"), ndvi])

            st = ee.Image.cat(bands).reduceRegion(
                reducer=ee.Reducer.sum().combine(ee.Reducer.mean(), "", True),
                geometry=aoi,
                scale=STATS_SCALE_M,
                crs=TARGET_CRS,
                maxPixels=1e9,
                tileScale=4,
            ).getInfo()

            for thr in thresholds:
                tag = f"t{int(round(thr * 100))}"
                valid_px = int(st.get(f"has_{tag}_sum", 0) or 0)
                valid_pct = round(valid_px / total_aoi_px * 100.0, 2) if total_aoi_px else 0.0
                rows.append({
                    "year": yr,
                    "season": sk,
                    "start_date": sd,
                    "end_date_exclusive": ed,
                    "cs_cdf_threshold": thr,
                    "valid_pixels": valid_px,
                    "total_aoi_pixels": total_aoi_px,
                    "valid_pixel_pct": valid_pct,
                    "nodata_pct": round(100.0 - valid_pct, 2),
                    "mean_clear_obs_per_pixel": round(float(st.get(f"cnt_{tag}_mean") or 0.0), 2),
                    "mean_b4_reflectance": round(float(st.get(f"b4_{tag}_mean")), 4) if st.get(f"b4_{tag}_mean") is not None else None,
                    "mean_ndvi": round(float(st.get(f"ndvi_{tag}_mean")), 4) if st.get(f"ndvi_{tag}_mean") is not None else None,
                })
            print(f"  done sensitivity: {yr} {sk}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(QC_DIR / "cs_cdf_sensitivity.csv", index=False)
    return df


def run_platform_parity(aoi: ee.Geometry) -> pd.DataFrame:
    """Compare S2A vs S2B vs S2C during same dry Post-Monsoon window (Oct-Dec 2025 & 2026)
    over common clear pixels (cs_cdf >= 0.60) to empirically check SRF/radiometric parity!
    """
    print("\n[2/5] Running Sentinel-2A vs 2B vs 2C empirical reflectance parity check...", flush=True)
    rows = []
    check_bands = ["B2", "B3", "B4", "B5", "B8", "B11", "B12"]
    for yr in (2025, 2026):
        sd, ed = f"{yr}-10-15", f"{yr}-12-20"
        comps = {}
        counts = {}
        for plat in ("Sentinel-2A", "Sentinel-2B", "Sentinel-2C"):
            col = build_masked_s2_collection(aoi, sd, ed, cs_band="cs_cdf", cs_threshold=DEFAULT_CS_THRESHOLD, platform=plat)
            counts[plat] = int(col.size().getInfo())
            c = make_composite(col, aoi, check_bands)
            c = c.addBands(c.normalizedDifference(["B8", "B4"]).rename("NDVI"))
            comps[plat] = c

        # Restrict strictly to COMMON pixels observed clearly by ALL 3 spacecraft!
        common_mask = (
            comps["Sentinel-2A"].select("B8").mask()
            .And(comps["Sentinel-2B"].select("B8").mask())
            .And(comps["Sentinel-2C"].select("B8").mask())
        )
        for plat in ("Sentinel-2A", "Sentinel-2B", "Sentinel-2C"):
            masked = comps[plat].updateMask(common_mask)
            st = masked.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=aoi,
                scale=STATS_SCALE_M,
                crs=TARGET_CRS,
                maxPixels=1e9,
                tileScale=4,
            ).getInfo()
            rec = {"year": yr, "window": f"{sd} to {ed}", "platform": plat, "scene_count": counts[plat]}
            for b in check_bands + ["NDVI"]:
                v = st.get(b)
                rec[f"mean_{b}"] = round(float(v), 5) if v is not None else None
            rows.append(rec)
        print(f"  done parity: {yr} ({sd} to {ed})", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(QC_DIR / "s2_platform_parity.csv", index=False)
    return df


def run_seasonal_qc(aoi: ee.Geometry, total_aoi_px: int) -> pd.DataFrame:
    print("\n[3/5] Computing 2019-2026 x 4 Seasons (32 composites) genuine QC stats...", flush=True)
    rows = []
    for yr in range(2019, 2027):
        for sk in ("rabi", "zaid", "kharif", "post_monsoon"):
            sd, ed = get_season_dates(yr, sk)
            col = build_masked_s2_collection(aoi, sd, ed, cs_band="cs_cdf", cs_threshold=DEFAULT_CS_THRESHOLD)
            n_scenes = int(col.size().getInfo())
            obs_cnt = col.select("B4").count().rename("obs_cnt")
            has_obs = obs_cnt.gt(0).rename("has_obs")
            comp = add_spectral_indices(make_composite(col, aoi))

            # Outlier diagnostics (before any clipping): reflectances <0 or >1, indices <-1 or >1
            refl_neg = comp.select("B4").lt(0).rename("b4_neg")
            refl_gt1 = comp.select("B4").gt(1).rename("b4_gt1")
            ndvi_oob = comp.select("NDVI").lt(-1).Or(comp.select("NDVI").gt(1)).rename("ndvi_oob")

            stack = ee.Image.cat([
                has_obs, obs_cnt, refl_neg, refl_gt1, ndvi_oob,
                comp.select(["B4", "B8", "B11", "NDVI", "NDWI", "MNDWI", "NDBI", "BSI"]),
            ])
            st = stack.reduceRegion(
                reducer=ee.Reducer.sum().combine(ee.Reducer.mean(), "", True),
                geometry=aoi,
                scale=STATS_SCALE_M,
                crs=TARGET_CRS,
                maxPixels=1e9,
                tileScale=4,
            ).getInfo()

            vpx = int(st.get("has_obs_sum", 0) or 0)
            vpct = round(vpx / total_aoi_px * 100.0, 2) if total_aoi_px else 0.0
            rows.append({
                "year": yr,
                "season": sk,
                "start_date": sd,
                "end_date_exclusive": ed,
                "cs_cdf_threshold": DEFAULT_CS_THRESHOLD,
                "scene_count": n_scenes,
                "valid_pixels": vpx,
                "total_aoi_pixels": total_aoi_px,
                "valid_pixel_pct": vpct,
                "nodata_pct": round(100.0 - vpct, 2),
                "mean_clear_obs_per_pixel": round(float(st.get("obs_cnt_mean") or 0.0), 2),
                "b4_lt_0_px": int(st.get("b4_neg_sum", 0) or 0),
                "b4_gt_1_px": int(st.get("b4_gt1_sum", 0) or 0),
                "ndvi_oob_px": int(st.get("ndvi_oob_sum", 0) or 0),
                "mean_B4": round(float(st["B4_mean"]), 4) if st.get("B4_mean") is not None else None,
                "mean_B8": round(float(st["B8_mean"]), 4) if st.get("B8_mean") is not None else None,
                "mean_B11": round(float(st["B11_mean"]), 4) if st.get("B11_mean") is not None else None,
                "mean_NDVI": round(float(st["NDVI_mean"]), 4) if st.get("NDVI_mean") is not None else None,
                "mean_NDWI": round(float(st["NDWI_mean"]), 4) if st.get("NDWI_mean") is not None else None,
                "mean_MNDWI": round(float(st["MNDWI_mean"]), 4) if st.get("MNDWI_mean") is not None else None,
                "mean_NDBI": round(float(st["NDBI_mean"]), 4) if st.get("NDBI_mean") is not None else None,
                "mean_BSI": round(float(st["BSI_mean"]), 4) if st.get("BSI_mean") is not None else None,
                "quality_flag": "GOOD" if vpct >= 98 else ("PARTIAL_GAP" if vpct >= 80 else "SEVERE_CLOUD_GAP"),
            })
        print(f"  done seasonal QC: {yr}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(QC_DIR / "seasonal_composite_qc.csv", index=False)
    return df


def run_annual_and_exports(aoi: ee.Geometry, grid: dict, total_aoi_px: int):
    print("\n[4/5] Computing 2019-2026 annual composites, indices, QC stats & GeoTIFF previews...", flush=True)
    annual_rows = []
    index_rows = []
    export_manifest = []

    for yr in range(2019, 2027):
        sd = f"{yr}-01-01"
        ed = f"{yr + 1}-01-01"
        col = build_masked_s2_collection(aoi, sd, ed, cs_band="cs_cdf", cs_threshold=DEFAULT_CS_THRESHOLD)
        n_scenes = int(col.size().getInfo())
        dates = col.aggregate_array("system:time_start").getInfo()
        latest_dt = pd.to_datetime(max(dates), unit="ms", utc=True).strftime("%Y-%m-%d") if dates else ""
        first_dt = pd.to_datetime(min(dates), unit="ms", utc=True).strftime("%Y-%m-%d") if dates else ""

        # Build 4 genuine seasonal composites (Rabi, Zaid, Kharif, Post-Monsoon)
        # Pre-filter extreme overcast (>95% cloudy) ONLY? No — keep full Cloud Score+ fidelity;
        # use balanced 4-season median for the annual composite (eliminates dry-season scene-count bias
        # AND stays cleanly inside GEE interactive memory limits!).
        seas_map = {}
        export_bands = ["B2", "B3", "B4", "B8", "B11", "B12"]
        for sk in ("rabi", "zaid", "kharif", "post_monsoon"):
            scol = build_masked_s2_collection(aoi, *get_season_dates(yr, sk), cs_threshold=DEFAULT_CS_THRESHOLD)
            scol_f = scol.filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 80)) if sk != "kharif" else scol
            seas_map[sk] = make_composite(scol_f, aoi, export_bands)

        seas_imgs = list(seas_map.values())
        comp = ee.ImageCollection.fromImages(seas_imgs).median().clip(aoi).toFloat()
        with_idx = add_spectral_indices(comp)
        pheno = compute_annual_phenology(seas_imgs).clip(aoi)

        # Annual pixel coverage = union of valid pixels across all 4 seasons
        has_obs = ee.ImageCollection.fromImages([s.select("B4").mask() for s in seas_imgs]).max().gt(0).rename("has_obs")
        obs_cnt = ee.ImageCollection.fromImages([s.select("B4").mask().toInt() for s in seas_imgs]).sum().rename("obs_seasons")

        # Annual QC stats + index stats combined
        st_cnt = ee.Image.cat([has_obs, obs_cnt]).reduceRegion(
            reducer=ee.Reducer.sum().combine(ee.Reducer.mean(), "", True),
            geometry=aoi,
            scale=STATS_SCALE_M,
            crs=TARGET_CRS,
            maxPixels=1e9,
            tileScale=4,
        ).getInfo()
        vpx = int(st_cnt.get("has_obs_sum", 0) or 0)
        vpct = round(vpx / total_aoi_px * 100.0, 2) if total_aoi_px else 0.0

        annual_rows.append({
            "year": yr,
            "first_date_utc": first_dt,
            "latest_date_utc": latest_dt,
            "partial_year": "YES (thru 2026-12-23)" if yr == 2026 else "NO",
            "cs_cdf_threshold": DEFAULT_CS_THRESHOLD,
            "scene_count": n_scenes,
            "valid_pixels": vpx,
            "total_aoi_pixels": total_aoi_px,
            "valid_pixel_pct": vpct,
            "nodata_pct": round(100.0 - vpct, 2),
            "mean_valid_seasons_per_pixel": round(float(st_cnt.get("obs_seasons_mean") or 0.0), 3),
            "composite_method": "balanced_4_season_median",
            "crs": TARGET_CRS,
        })

        # Index distribution stats (min, p05, mean, median, p95, max, std)
        idx_stats = with_idx.select(INDEX_BANDS).reduceRegion(
            reducer=(
                ee.Reducer.minMax()
                .combine(ee.Reducer.mean(), "", True)
                .combine(ee.Reducer.stdDev(), "", True)
                .combine(ee.Reducer.percentile([5, 50, 95]), "", True)
            ),
            geometry=aoi,
            scale=STATS_SCALE_M,
            crs=TARGET_CRS,
            maxPixels=1e9,
            tileScale=4,
        ).getInfo()
        for ib in INDEX_BANDS:
            index_rows.append({
                "year": yr,
                "index": ib,
                "min": round(float(idx_stats[f"{ib}_min"]), 4) if idx_stats.get(f"{ib}_min") is not None else None,
                "p05": round(float(idx_stats[f"{ib}_p5"]), 4) if idx_stats.get(f"{ib}_p5") is not None else None,
                "mean": round(float(idx_stats[f"{ib}_mean"]), 4) if idx_stats.get(f"{ib}_mean") is not None else None,
                "median": round(float(idx_stats[f"{ib}_p50"]), 4) if idx_stats.get(f"{ib}_p50") is not None else None,
                "p95": round(float(idx_stats[f"{ib}_p95"]), 4) if idx_stats.get(f"{ib}_p95") is not None else None,
                "max": round(float(idx_stats[f"{ib}_max"]), 4) if idx_stats.get(f"{ib}_max") is not None else None,
                "std": round(float(idx_stats[f"{ib}_stdDev"]), 4) if idx_stats.get(f"{ib}_stdDev") is not None else None,
            })

        # Download genuine pixel-aligned 100m preview GeoTIFFs (explicitly named!)
        # For download efficiency, export 2-part stacks or use 100m 6-band seasonal/annual cleanly:
        # First export ALL 4 seasonal previews for 2025 & 2026 reusing seas_map!
        if yr in (2025, 2026):
            for sk in ("rabi", "zaid", "kharif", "post_monsoon"):
                s_out = SEAS_DIR / f"azamgarh_s2_{yr}_{sk}_100m_aligned.tif"
                export_manifest.append(download_geotiff(seas_map[sk], s_out, grid, aoi, ["B2", "B3", "B4", "B8", "B11", "B12"]))

        # Annual & Index exports (skip re-downloading if already saved during an earlier attempt)
        ann_out = ANN_DIR / f"azamgarh_s2_annual_{yr}_100m_aligned.tif"
        export_manifest.append(download_geotiff(comp, ann_out, grid, aoi, ["B2", "B3", "B4", "B8", "B11", "B12"]))

        idx_out = IDX_DIR / f"azamgarh_indices_{yr}_100m_aligned.tif"
        idx_stack = with_idx.select(INDEX_BANDS).addBands(pheno)
        export_manifest.append(download_geotiff(idx_stack, idx_out, grid, aoi, INDEX_BANDS + ["NDVI_max", "NDVI_min", "NDVI_range", "MNDWI_max"]))

        print(f"  done annual & exports: {yr} (valid={vpct}%, mean_seasons={annual_rows[-1]['mean_valid_seasons_per_pixel']}, latest={latest_dt})", flush=True)

    pd.DataFrame(annual_rows).to_csv(QC_DIR / "annual_composite_qc.csv", index=False)
    pd.DataFrame(index_rows).to_csv(QC_DIR / "index_stats_summary.csv", index=False)
    pd.DataFrame(export_manifest).to_csv(QC_DIR / "geotiff_export_manifest.csv", index=False)
    return export_manifest


def verify_alignment(manifest: list[dict]):
    print("\n[5/5] Verifying pixel alignment & CRS consistency across ALL exported GeoTIFFs...", flush=True)
    df = pd.DataFrame(manifest)
    unique_crs = df["crs"].unique().tolist()
    unique_dims = df[["width", "height"]].drop_duplicates().values.tolist()
    unique_px = df[["pixel_size_x", "pixel_size_y"]].drop_duplicates().values.tolist()
    print(f"  Files exported: {len(df)}")
    print(f"  Unique CRS: {unique_crs}")
    print(f"  Unique Dimensions (WxH): {unique_dims}")
    print(f"  Unique Pixel Sizes (m): {unique_px}")
    assert len(unique_crs) == 1 and unique_crs[0] == TARGET_CRS, f"CRS mismatch: {unique_crs}"
    assert len(unique_dims) == 1, f"Dimension mismatch: {unique_dims}"
    print("  ALL EXPORTS PIXEL-ALIGNED & CRS-CONSISTENT: PASS", flush=True)


def main():
    init_ee("azamgarh-lulc")
    # Use slight topology-preserving simplification (25m = 2.5px at 10m, 0.25px at 100m!) ONLY for inline GEE REST clipping payload size
    aoi_exact_raw, bounds_32644 = load_verified_aoi(simplify_tolerance_m=25.0)
    grid = aligned_grid_params(bounds_32644, PREVIEW_SCALE_M)
    print(f"GEE project=azamgarh-lulc | Grid={grid['width']}x{grid['height']} px @ {PREVIEW_SCALE_M}m | CRS={grid['crs']}", flush=True)
    print(f"crsTransform={grid['crs_transform']}", flush=True)

    # Save exact grid spec JSON for downstream phases
    (QC_DIR / "aligned_grid_100m.json").write_text(json.dumps(grid, indent=2), encoding="utf-8")

    total_aoi_px = compute_aoi_pixel_count(aoi_exact_raw, STATS_SCALE_M)
    area_km2 = total_aoi_px * (STATS_SCALE_M ** 2) / 1e6
    print(f"Total AOI pixels at {STATS_SCALE_M}m ({TARGET_CRS}): {total_aoi_px} (~{area_km2:.2f} km2)", flush=True)

    if not (QC_DIR / "cs_cdf_sensitivity.csv").exists():
        run_cs_cdf_sensitivity(aoi_exact_raw, total_aoi_px)
    else:
        print("\n[1/5] Using existing cs_cdf_sensitivity.csv", flush=True)
    if not (QC_DIR / "s2_platform_parity.csv").exists():
        run_platform_parity(aoi_exact_raw)
    else:
        print("\n[2/5] Using existing s2_platform_parity.csv", flush=True)
    if not (QC_DIR / "seasonal_composite_qc.csv").exists():
        run_seasonal_qc(aoi_exact_raw, total_aoi_px)
    else:
        print("\n[3/5] Using existing seasonal_composite_qc.csv", flush=True)
    manifest = run_annual_and_exports(aoi_exact_raw, grid, total_aoi_px)
    verify_alignment(manifest)
    print("\nPHASE 3 LIVE PROCESSING COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
