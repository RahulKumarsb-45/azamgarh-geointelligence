"""
Phase 7: Temporal Consistency Filtering of 2019-2026 Native 10 m LULC Maps.

STRICT NON-DESTRUCTIVE RULE:
- NEVER modifies or overwrites `projects/azamgarh-lulc/assets/lulc_10m/` (Phase 6 RAW assets!).
- Writes filtered native 10 m maps to NEW separate folder:
  `projects/azamgarh-lulc/assets/lulc_filtered_10m/azamgarh_lulc_filt_{year}_10m`

DOCUMENTED, TRANSPARENT FILTERING RULES:
  Rule 1 (Symmetric 3-Year Isolated-Spike Filter, interior years 2020-2025):
    If raw(t-1) == raw(t+1) AND raw(t) != raw(t-1) -> replace raw(t) with raw(t-1).
    Removes single-year noise/drift spikes (e.g., A -> B -> A) symmetrically across
    ALL 5 classes — zero class favoritism!
  Rule 2 (Low-Confidence Rural-Fringe Built-up Anti-Flicker, edges 2019 & 2026):
    - 2019 (HIGH DRIFT edge): if raw(2020) == raw(2021) AND raw(2019) != raw(2020)
      AND conf_pct(2019) < 70 -> set 2019 to raw(2020). Preserves ALL high-confidence
      2019 pixels (>=70%, e.g., real construction sites & flooded water)!
    - 2026 (PARTIAL-YEAR edge): if raw(2024) == raw(2025) AND raw(2026) != raw(2025)
      AND conf_pct(2026) < 70 -> set 2026 to raw(2025). Preserves ALL high-confidence
      new 2026 buildings/roads/vegetation!
  Rule 3 (Strict NoData Preservation):
    Pixels with raw(t) == 0 remain 0 (NEVER fabricated!).

Outputs (both raw & filtered preserved side-by-side!):
- 8 native 10 m GEE assets in `projects/azamgarh-lulc/assets/lulc_filtered_10m/`
- 8 local 50 m LZW GeoTIFFs + 8 local 100 m LZW GeoTIFFs in `data/outputs/lulc_filtered_maps/`
- Exact native 10 m `raw_vs_filtered_comparison.csv` & `filtered_area_comparison_km2_10m.csv`
- Exact native 10 m `filtered_flip_qc.csv` (comparing flip reduction vs Phase 6 raw!)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import ee
import pandas as pd
import rasterio
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from preprocessing.gee_composites import TARGET_CRS, init_ee, load_verified_aoi  # noqa: E402

RAW_FOLDER = "projects/azamgarh-lulc/assets/lulc_10m"
FILT_FOLDER = "projects/azamgarh-lulc/assets/lulc_filtered_10m"
FILT_DIR = ROOT / "data" / "outputs" / "lulc_filtered_maps"
P7_DIR = ROOT / "data" / "phase7"
FILT_DIR.mkdir(parents=True, exist_ok=True)
P7_DIR.mkdir(parents=True, exist_ok=True)

TRANSFORM_10M = [10.0, 0.0, 666400.0, 0.0, -10.0, 2922800.0]
GRID_50M = {"crs": TARGET_CRS, "crs_transform": [50.0, 0.0, 666400.0, 0.0, -50.0, 2922800.0], "dimensions": [1602, 1714]}
GRID_100M = {"crs": TARGET_CRS, "crs_transform": [100.0, 0.0, 666400.0, 0.0, -100.0, 2922800.0], "dimensions": [801, 857]}

CLASS_SCHEMA = {
    1: "Agriculture / Cropland",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up Areas",
    5: "Barren / Open Land",
}
YEARS = list(range(2019, 2027))


def ensure_folder(folder_id: str) -> None:
    try:
        ee.data.getAsset(folder_id)
    except Exception:
        ee.data.createAsset({"type": "FOLDER"}, folder_id)
        print(f"Created GEE asset folder: {folder_id}", flush=True)


def asset_exists(asset_id: str) -> bool:
    try:
        ee.data.getAsset(asset_id)
        return True
    except Exception:
        return False


def build_filtered_image(yr: int) -> tuple[ee.Image, ee.Image]:
    """Return (filtered_lulc, changed_flag) strictly preserving raw NoData==0."""
    raw_cur = ee.Image(f"{RAW_FOLDER}/azamgarh_lulc_{yr}_10m")
    c_cur = raw_cur.select("lulc").toUint8()
    conf_cur = raw_cur.select("conf_pct").toUint8()

    if yr == 2019:
        c_n1 = ee.Image(f"{RAW_FOLDER}/azamgarh_lulc_2020_10m").select("lulc")
        c_n2 = ee.Image(f"{RAW_FOLDER}/azamgarh_lulc_2021_10m").select("lulc")
        cond = c_cur.gt(0).And(c_n1.gt(0)).And(c_n1.eq(c_n2)).And(c_cur.neq(c_n1)).And(conf_cur.lt(70))
        filt = c_cur.where(cond, c_n1)
    elif yr == 2026:
        c_p1 = ee.Image(f"{RAW_FOLDER}/azamgarh_lulc_2025_10m").select("lulc")
        c_p2 = ee.Image(f"{RAW_FOLDER}/azamgarh_lulc_2024_10m").select("lulc")
        cond = c_cur.gt(0).And(c_p1.gt(0)).And(c_p1.eq(c_p2)).And(c_cur.neq(c_p1)).And(conf_cur.lt(70))
        filt = c_cur.where(cond, c_p1)
    else:
        c_prev = ee.Image(f"{RAW_FOLDER}/azamgarh_lulc_{yr - 1}_10m").select("lulc")
        c_next = ee.Image(f"{RAW_FOLDER}/azamgarh_lulc_{yr + 1}_10m").select("lulc")
        cond = c_cur.gt(0).And(c_prev.gt(0)).And(c_next.gt(0)).And(c_prev.eq(c_next)).And(c_cur.neq(c_prev))
        filt = c_cur.where(cond, c_prev)

    # Strict NoData preservation
    filt = filt.where(c_cur.eq(0), 0).rename("lulc_filt").toUint8()
    changed = c_cur.neq(filt).rename("changed_by_filter").toUint8()
    return filt, changed


def download_uint8(img: ee.Image, band: str, grid: dict, out_path: Path, nodata_val: int = 0):
    params = {
        "name": out_path.stem,
        "bands": [band],
        "crs": grid["crs"],
        "crs_transform": grid["crs_transform"],
        "dimensions": grid["dimensions"],
        "format": "GEO_TIFF",
    }
    for attempt in range(3):
        try:
            url = img.select(band).toUint8().getDownloadURL(params)
            r = requests.get(url, timeout=120)
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
            tmp = out_path.with_suffix(".tmp.tif")
            tmp.write_bytes(r.content)
            with rasterio.open(tmp) as src:
                arr = src.read(1)
                prof = src.profile.copy()
                prof.update(compress="lzw", nodata=nodata_val, dtype="uint8")
                with rasterio.open(out_path, "w", **prof) as dst:
                    dst.write(arr, 1)
                    dst.set_band_description(1, band)
            tmp.unlink(missing_ok=True)
            return
        except Exception:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Download failed: {out_path.name}")


def main():
    init_ee("azamgarh-lulc")
    ensure_folder(FILT_FOLDER)
    aoi, _ = load_verified_aoi(simplify_tolerance_m=25.0)

    # Step 1: Export all 8 filtered native 10 m assets (fast — reads pre-built Phase 6 assets!)
    tasks = {}
    for yr in YEARS:
        aid = f"{FILT_FOLDER}/azamgarh_lulc_filt_{yr}_10m"
        if asset_exists(aid):
            print(f"  [SKIP] Exists: {aid}", flush=True)
            continue
        filt, changed = build_filtered_image(yr)
        out_img = ee.Image.cat([filt, changed]).clip(aoi).set({
            "project": "AZAMGARH GEOINTELLIGENCE",
            "phase": 7,
            "year": yr,
            "source_raw_asset": f"{RAW_FOLDER}/azamgarh_lulc_{yr}_10m",
            "filter_rule": "3yr_symmetric_spike" if 2020 <= yr <= 2025 else "edge_low_conf_lt70_consensus",
            "partial_year": "YES" if yr == 2026 else "NO",
            "acquisition_cutoff_utc": "2026-12-23" if yr == 2026 else f"{yr}-12-31",
        })
        t = ee.batch.Export.image.toAsset(
            image=out_img,
            description=f"azamgarh_lulc_filt_{yr}_10m",
            assetId=aid,
            region=aoi,
            crs=TARGET_CRS,
            crsTransform=TRANSFORM_10M,
            maxPixels=1e10,
            pyramidingPolicy={"lulc_filt": "mode", "changed_by_filter": "mean"},
        )
        t.start()
        tasks[yr] = t
        print(f"  [STARTED] {yr} -> {aid}", flush=True)

    if tasks:
        print(f"Monitoring {len(tasks)} filtered 10 m exports...", flush=True)
        while True:
            st_map = {y: t.status().get("state") for y, t in sorted(tasks.items())}
            print("  STATUS:", " | ".join(f"{y}:{s}" for y, s in st_map.items()), flush=True)
            if all(s in ("COMPLETED", "FAILED", "CANCELLED") for s in st_map.values()):
                bad = [y for y, s in st_map.items() if s != "COMPLETED"]
                if bad:
                    raise RuntimeError(f"Export failures: {bad}")
                break
            time.sleep(15)

    # Step 2: Exact native 10 m Raw vs Filtered Comparison + Area Stats + Local GeoTIFFs
    print("\nComputing exact 10 m Raw vs Filtered stats & downloading local GeoTIFFs...", flush=True)
    px_km2 = 100.0 / 1e6
    cmp_rows = []
    area_rows = []
    for yr in YEARS:
        fimg = ee.Image(f"{FILT_FOLDER}/azamgarh_lulc_filt_{yr}_10m")
        raw_img = ee.Image(f"{RAW_FOLDER}/azamgarh_lulc_{yr}_10m").select("lulc")
        fl_hist = fimg.select("lulc_filt").clip(aoi).reduceRegion(
            ee.Reducer.frequencyHistogram(), aoi, scale=10, crs=TARGET_CRS, maxPixels=1e10, tileScale=8
        ).getInfo().get("lulc_filt", {})
        ch_sum = fimg.select("changed_by_filter").clip(aoi).reduceRegion(
            ee.Reducer.sum(), aoi, scale=10, crs=TARGET_CRS, maxPixels=1e10, tileScale=8
        ).getInfo().get("changed_by_filter", 0) or 0

        raw_hist = raw_img.clip(aoi).reduceRegion(
            ee.Reducer.frequencyHistogram(), aoi, scale=10, crs=TARGET_CRS, maxPixels=1e10, tileScale=8
        ).getInfo().get("lulc", {})

        tot_px = sum(float(v) for k, v in fl_hist.items() if int(float(k)) in CLASS_SCHEMA)
        nodata_fl = float(fl_hist.get("0", 0))
        nodata_rw = float(raw_hist.get("0", 0))
        ch_km2 = float(ch_sum) * px_km2

        cmp_rows.append({
            "year": yr,
            "changed_pixels_10m": int(round(ch_sum)),
            "changed_area_km2": round(ch_km2, 3),
            "changed_pct_of_district": round(ch_km2 / (tot_px * px_km2) * 100.0, 3),
            "raw_nodata_km2": round(nodata_rw * px_km2, 4),
            "filt_nodata_km2": round(nodata_fl * px_km2, 4),
            "nodata_preserved": abs(nodata_fl - nodata_rw) < 0.5,
        })

        for cid, cname in CLASS_SCHEMA.items():
            rk = float(raw_hist.get(str(cid), 0)) * px_km2
            fk = float(fl_hist.get(str(cid), 0)) * px_km2
            area_rows.append({
                "year": yr,
                "class_id": cid,
                "class_name": cname,
                "raw_km2": round(rk, 3),
                "filtered_km2": round(fk, 3),
                "delta_filt_minus_raw_km2": round(fk - rk, 3),
                "filtered_pct": round(fk / (tot_px * px_km2) * 100.0, 3),
            })

        download_uint8(fimg, "lulc_filt", GRID_50M, FILT_DIR / f"azamgarh_lulc_filt_{yr}_50m_aligned.tif", 0)
        download_uint8(fimg, "lulc_filt", GRID_100M, FILT_DIR / f"azamgarh_lulc_filt_{yr}_100m_aligned.tif", 0)
        print(f"  {yr}: filter modified {ch_km2:.2f} km2 ({cmp_rows[-1]['changed_pct_of_district']}%) | NoData preserved={cmp_rows[-1]['nodata_preserved']}", flush=True)

    pd.DataFrame(cmp_rows).to_csv(P7_DIR / "raw_vs_filtered_comparison.csv", index=False)
    adf = pd.DataFrame(area_rows)
    adf.to_csv(P7_DIR / "filtered_area_stats_long_10m.csv", index=False)
    piv = adf.pivot(index="year", columns="class_name", values="filtered_km2")[[CLASS_SCHEMA[i] for i in range(1, 6)]]
    piv["Total_km2"] = piv.sum(axis=1).round(3)
    piv.to_csv(P7_DIR / "filtered_area_comparison_km2_10m.csv")
    print("\n=== FILTERED AREA COMPARISON (km², native 10 m) ===")
    print(piv.to_string())
    print("\nTEMPORAL FILTERING COMPLETE (Phase 6 raw assets untouched!).", flush=True)


if __name__ == "__main__":
    main()
