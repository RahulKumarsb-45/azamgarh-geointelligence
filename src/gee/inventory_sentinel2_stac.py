"""
Phase 2: Live Sentinel-2 L2A Scene Inventory (2019-2026) via Earth Search STAC API.

Transparency & Scientific Integrity:
- Collection queried: Element84 Earth Search `sentinel-2-l2a` (mirror of ESA
  Copernicus Sentinel-2 Level-2A, upstream source of GEE `COPERNICUS/S2_SR_HARMONIZED`).
- Cloud Score+ (`GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED`, band `cs_cdf`) CANNOT
  be fetched without an authenticated, registered Google Earth Engine Project ID;
  therefore `cloud_score_plus_status` is explicitly marked PENDING_GEE_PROJECT_ID
  and no `cs_cdf` pixel scores are fabricated here.
- Also tracks Sentinel-2A / 2B / 2C platform breakdown, processing baselines
  (highlighting PB >= 04.00 +1000 DN offset), MGRS tiles, band completeness,
  duplicate scenes, spatial coverage %, monthly & seasonal coverage, and the
  actual 2026 acquisition cutoff date.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List

import geopandas as gpd
import pandas as pd
import requests
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform as shp_transform

TO_UTM44N = Transformer.from_crs("EPSG:4326", "EPSG:32644", always_xy=True).transform

ROOT = Path(__file__).resolve().parents[2]
VER_DIR = ROOT / "data" / "boundaries" / "verified_boundary_files"
INV_DIR = ROOT / "data" / "inventory"
INV_DIR.mkdir(parents=True, exist_ok=True)

STAC_URL = "https://earth-search.aws.element84.com/v1/search"
COLLECTION = "sentinel-2-l2a"
REQUIRED_ASSETS = ["blue", "green", "red", "rededge1", "rededge2", "rededge3", "nir", "nir08", "swir16", "swir22"]


def season_of_month(m: int) -> str:
    if m in (1, 2, 3):
        return "Rabi / Winter (Jan-Mar)"
    if m in (4, 5, 6):
        return "Zaid / Pre-Monsoon (Apr-Jun)"
    if m in (7, 8, 9):
        return "Monsoon / Kharif (Jul-Sep)"
    return "Post-Monsoon (Oct-Dec)"


def fetch_stac_year(year: int, bbox: list, end_date: str | None = None) -> List[Dict[str, Any]]:
    start = f"{year}-01-01T00:00:00Z"
    end = f"{end_date}T23:59:59Z" if end_date else f"{year}-12-31T23:59:59Z"
    body = {
        "collections": [COLLECTION],
        "bbox": bbox,
        "datetime": f"{start}/{end}",
        "limit": 200,
    }
    items: List[Dict[str, Any]] = []
    seen_next = set()
    page = 0
    while True:
        page += 1
        r = requests.post(STAC_URL, json=body, timeout=60)
        r.raise_for_status()
        payload = r.json()
        feats = payload.get("features", [])
        items.extend(feats)
        next_link = next((lk for lk in payload.get("links", []) if lk.get("rel") == "next"), None)
        if not next_link or not feats:
            break
        nxt_body = next_link.get("body")
        token_key = json.dumps(nxt_body, sort_keys=True) if nxt_body else next_link.get("href", "")
        if token_key in seen_next:
            break
        seen_next.add(token_key)
        if nxt_body:
            body = nxt_body
        elif next_link.get("href"):
            r2 = requests.get(next_link["href"], timeout=60)
            r2.raise_for_status()
            payload = r2.json()
            items.extend(payload.get("features", []))
            break
        else:
            break
        if page > 25:
            print(f"WARNING: Reached safety pagination limit for {year}", flush=True)
            break
    return items


def main():
    verified_path = VER_DIR / "azamgarh_verified_boundary_epsg4326.geojson"
    if not verified_path.exists():
        # Fallback to first available verified boundary
        candidates = list(VER_DIR.glob("*.geojson"))
        if not candidates:
            print(f"ERROR: No verified boundary found in {VER_DIR}. Run boundary selection first.")
            sys.exit(1)
        verified_path = candidates[0]

    gdf_4326 = gpd.read_file(verified_path).to_crs("EPSG:4326")
    gdf_32644 = gdf_4326.to_crs("EPSG:32644")
    aoi_4326 = gdf_4326.geometry.union_all()
    aoi_32644 = gdf_32644.geometry.union_all()
    aoi_area_m2 = aoi_32644.area
    bbox = list(aoi_4326.bounds)
    today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    print(f"Querying {STAC_URL} ({COLLECTION}) bbox={bbox} -> exact polygon filter (AOI={aoi_area_m2/1e6:.2f} km2), UTC date={today_utc}", flush=True)

    rows: List[Dict[str, Any]] = []
    years = list(range(2019, 2027))
    for yr in years:
        end_dt = today_utc if yr == 2026 else None
        feats = fetch_stac_year(yr, bbox, end_date=end_dt)
        kept = 0
        for f in feats:
            props = f.get("properties", {})
            geom_raw = f.get("geometry")
            scene_geom_4326 = shape(geom_raw) if geom_raw else None
            inter_pct = 0.0
            geom_valid = False
            if scene_geom_4326 is not None:
                geom_valid = scene_geom_4326.is_valid
                try:
                    sg = scene_geom_4326 if geom_valid else scene_geom_4326.buffer(0)
                    if not sg.intersects(aoi_4326):
                        continue
                    sg_32644 = shp_transform(TO_UTM44N, sg)
                    inter_pct = sg_32644.intersection(aoi_32644).area / aoi_area_m2 * 100.0
                    if inter_pct <= 0.0:
                        continue
                except Exception:
                    inter_pct = 0.0
                    continue
            else:
                continue
            kept += 1

            dt_str = props.get("datetime", "")
            dt = pd.to_datetime(dt_str, utc=True, errors="coerce")
            assets = f.get("assets", {})
            missing_assets = [a for a in REQUIRED_ASSETS if a not in assets]
            grid_code = props.get("grid:code") or ""
            mgrs_tile = props.get("s2:mgrs_tile") or (grid_code.replace("MGRS-", "") if grid_code else "")
            pb = str(props.get("s2:processing_baseline", ""))
            try:
                pb_num = float(pb) if pb else None
            except ValueError:
                pb_num = None
            has_offset_pb04 = (pb_num is not None and pb_num >= 4.0) or (pd.notna(dt) and dt >= pd.Timestamp("2022-01-25", tz="UTC"))

            rows.append({
                "scene_id": f.get("id"),
                "product_uri": props.get("s2:product_uri", ""),
                "year": int(dt.year) if pd.notna(dt) else yr,
                "month": int(dt.month) if pd.notna(dt) else None,
                "season": season_of_month(int(dt.month)) if pd.notna(dt) else "",
                "acquisition_date_utc": dt.strftime("%Y-%m-%d") if pd.notna(dt) else "",
                "acquisition_datetime_utc": dt_str,
                "platform": props.get("platform", ""),
                "mgrs_tile": mgrs_tile,
                "epsg": props.get("proj:epsg") or props.get("proj:code"),
                "cloud_cover_pct": props.get("eo:cloud_cover"),
                "processing_baseline": pb,
                "pb_ge_04_offset_1000_era": has_offset_pb04,
                "aoi_intersection_pct": round(inter_pct, 2),
                "geometry_valid": geom_valid,
                "missing_required_bands_count": len(missing_assets),
                "missing_required_bands": ";".join(missing_assets),
                "data_source": "Element84_EarthSearch_STAC_sentinel-2-l2a",
                "cloud_score_plus_status": "PENDING_GEE_PROJECT_ID",
            })
        print(f"  {yr}: fetched={len(feats)}, intersecting_aoi={kept}", flush=True)

    df = pd.DataFrame(rows)
    if df.empty:
        print("ERROR: Zero scenes returned!")
        sys.exit(1)

    # Flag duplicates: exact scene_id OR same (mgrs_tile, acquisition_date_utc, platform)
    df["dup_exact_id"] = df.duplicated(subset=["scene_id"], keep=False)
    df["dup_tile_date_platform"] = df.duplicated(subset=["mgrs_tile", "acquisition_date_utc", "platform"], keep=False)
    # Also flag reprocessed versions of same tile+date (same mgrs_tile + date + platform, keep latest baseline)
    df["dup_tile_date_any"] = df.duplicated(subset=["mgrs_tile", "acquisition_date_utc"], keep=False)

    df = df.sort_values(["acquisition_datetime_utc", "mgrs_tile"]).reset_index(drop=True)
    df.to_csv(INV_DIR / "sentinel2_scene_inventory.csv", index=False)

    # Yearly Summary
    yearly_rows = []
    for yr in years:
        sub = df[df["year"] == yr]
        uniq_dates = sub["acquisition_date_utc"].nunique()
        cc = pd.to_numeric(sub["cloud_cover_pct"], errors="coerce")
        plat_counts = Counter(sub["platform"].str.lower())
        tiles = sorted(sub["mgrs_tile"].dropna().unique().tolist())
        seasons_present = sorted(sub["season"].unique().tolist())
        all_seasons = [
            "Rabi / Winter (Jan-Mar)",
            "Zaid / Pre-Monsoon (Apr-Jun)",
            "Monsoon / Kharif (Jul-Sep)",
            "Post-Monsoon (Oct-Dec)",
        ]
        missing_seasons = [s for s in all_seasons if s not in seasons_present]
        # Cloud-filtered scene counts (tile-level metadata proxy, NOT Cloud Score+ pixel cs_cdf!)
        yearly_rows.append({
            "year": yr,
            "total_scenes": len(sub),
            "valid_intersecting_scenes": int((sub["aoi_intersection_pct"] > 0).sum()),
            "unique_acquisition_dates": int(uniq_dates),
            "first_acquisition_date": sub["acquisition_date_utc"].min() if len(sub) else "",
            "latest_acquisition_date": sub["acquisition_date_utc"].max() if len(sub) else "",
            "scenes_cc_lt_20pct": int((cc < 20).sum()),
            "scenes_cc_lt_30pct": int((cc < 30).sum()),
            "scenes_cc_lt_50pct": int((cc < 50).sum()),
            "mean_cloud_cover_pct": round(float(cc.mean()), 2) if cc.notna().any() else None,
            "median_cloud_cover_pct": round(float(cc.median()), 2) if cc.notna().any() else None,
            "s2a_scenes": int(plat_counts.get("sentinel-2a", 0)),
            "s2b_scenes": int(plat_counts.get("sentinel-2b", 0)),
            "s2c_scenes": int(plat_counts.get("sentinel-2c", 0)),
            "unique_mgrs_tiles": len(tiles),
            "mgrs_tiles": ";".join(tiles),
            "missing_band_scenes": int((sub["missing_required_bands_count"] > 0).sum()),
            "duplicate_exact_id_rows": int(sub["dup_exact_id"].sum()),
            "duplicate_tile_date_platform_rows": int(sub["dup_tile_date_platform"].sum()),
            "pb_ge_04_scenes": int(sub["pb_ge_04_offset_1000_era"].sum()),
            "invalid_geom_scenes": int((~sub["geometry_valid"]).sum()),
            "seasons_covered_count": len(seasons_present),
            "missing_seasons": ";".join(missing_seasons) if missing_seasons else "None",
            "cloud_score_plus_status": "PENDING_GEE_PROJECT_ID",
            "full_year_coverage": "YES" if (yr < 2026 and len(seasons_present) == 4) else "CHECK_CUTOFF",
        })
    df_yearly = pd.DataFrame(yearly_rows)
    df_yearly.to_csv(INV_DIR / "yearly_scene_summary.csv", index=False)

    # Monthly Coverage
    monthly_rows = []
    for yr in years:
        for mo in range(1, 13):
            sub = df[(df["year"] == yr) & (df["month"] == mo)]
            cc = pd.to_numeric(sub["cloud_cover_pct"], errors="coerce")
            monthly_rows.append({
                "year": yr,
                "month": mo,
                "year_month": f"{yr}-{mo:02d}",
                "season": season_of_month(mo),
                "total_scenes": len(sub),
                "unique_dates": int(sub["acquisition_date_utc"].nunique()),
                "scenes_cc_lt_20pct": int((cc < 20).sum()),
                "scenes_cc_lt_30pct": int((cc < 30).sum()),
                "scenes_cc_lt_50pct": int((cc < 50).sum()),
                "mean_cloud_cover_pct": round(float(cc.mean()), 2) if cc.notna().any() else None,
                "s2a_scenes": int((sub["platform"].str.lower() == "sentinel-2a").sum()),
                "s2b_scenes": int((sub["platform"].str.lower() == "sentinel-2b").sum()),
                "s2c_scenes": int((sub["platform"].str.lower() == "sentinel-2c").sum()),
                "status": "NO_DATA" if len(sub) == 0 else ("LOW_CLEAR_SCENES" if int((cc < 30).sum()) == 0 else "OK"),
            })
    df_monthly = pd.DataFrame(monthly_rows)
    df_monthly.to_csv(INV_DIR / "monthly_coverage.csv", index=False)

    # Data Quality Report CSV
    dq_checks = [
        ("STAC Collection Queried", "PASS", f"{COLLECTION} via Element84 Earth Search STAC (upstream mirror of COPERNICUS/S2_SR_HARMONIZED)"),
        ("Total Scenes 2019-2026", "PASS", str(len(df))),
        ("Valid Intersecting Scenes (area > 0%)", "PASS", str(int((df["aoi_intersection_pct"] > 0).sum()))),
        ("Exact Duplicate Scene IDs", "PASS" if int(df["dup_exact_id"].sum()) == 0 else "WARNING", str(int(df["dup_exact_id"].sum()))),
        ("Duplicate Tile+Date+Platform Rows", "PASS" if int(df["dup_tile_date_platform"].sum()) == 0 else "WARNING", str(int(df["dup_tile_date_platform"].sum()))),
        ("Invalid Scene Footprint Geometries", "PASS" if int((~df["geometry_valid"]).sum()) == 0 else "WARNING", str(int((~df["geometry_valid"]).sum()))),
        ("Scenes Missing Any Required Band (B2-B8A,B11,B12)", "PASS" if int((df["missing_required_bands_count"] > 0).sum()) == 0 else "WARNING", str(int((df["missing_required_bands_count"] > 0).sum()))),
        ("Unique MGRS Tiles Covering Azamgarh", "INFO", ";".join(sorted(df["mgrs_tile"].dropna().unique().tolist()))),
        ("Unique Native Scene EPSG Codes", "INFO", ";".join(sorted(df["epsg"].dropna().astype(str).unique().tolist()))),
        ("Unique Processing Baselines Observed", "INFO", ";".join(sorted(df["processing_baseline"].dropna().unique().tolist()))),
        ("PB >= 04.00 Era Scenes (offset +1000 handled in GEE _HARMONIZED)", "INFO", str(int(df["pb_ge_04_offset_1000_era"].sum()))),
        ("Sentinel-2A / 2B / 2C Total Breakdown", "INFO", f"S2A={int((df['platform'].str.lower()=='sentinel-2a').sum())}; S2B={int((df['platform'].str.lower()=='sentinel-2b').sum())}; S2C={int((df['platform'].str.lower()=='sentinel-2c').sum())}"),
        ("Actual 2026 Latest Acquisition Date (UTC)", "INFO", df[df["year"] == 2026]["acquisition_date_utc"].max() if (df["year"] == 2026).any() else "NONE"),
        ("Months With Zero Clear Scenes (CC < 30%)", "WARNING", ";".join(df_monthly[df_monthly["status"] == "LOW_CLEAR_SCENES"]["year_month"].tolist()) or "None"),
        ("Months With Zero Total Scenes", "INFO" if (df_monthly["status"] == "NO_DATA").sum() == 0 else "WARNING", ";".join(df_monthly[df_monthly["status"] == "NO_DATA"]["year_month"].tolist()) or "None"),
        ("Cloud Score+ (cs_cdf) Pixel Verification in GEE", "PENDING", "Blocked: No registered GEE Project ID configured in ~/.config/earthengine/credentials. Run src/gee/inventory_gee.py --project <PROJECT_ID> once registered."),
        ("GEE COPERNICUS/S2_SR_HARMONIZED Exact Parity Check", "PENDING", "Blocked pending GEE Project ID; cross-check scene counts against this STAC inventory after auth."),
    ]
    pd.DataFrame(dq_checks, columns=["check_name", "status", "details"]).to_csv(INV_DIR / "data_quality_report.csv", index=False)

    print("\n=== YEARLY SUMMARY ===")
    print(df_yearly[["year", "total_scenes", "unique_acquisition_dates", "scenes_cc_lt_20pct", "scenes_cc_lt_30pct", "s2a_scenes", "s2b_scenes", "s2c_scenes", "latest_acquisition_date"]].to_string(index=False))


if __name__ == "__main__":
    main()
