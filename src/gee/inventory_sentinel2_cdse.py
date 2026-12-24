"""
Phase 2: Official ESA Copernicus Data Space Ecosystem (CDSE) Sentinel-2 L2A
(S2MSI2A) Live Scene Inventory (2019-2026).

Why CDSE OData Catalog?
- Directly operated by the European Space Agency (ESA) / Copernicus — the
  exact authoritative upstream archive feeding Google Earth Engine
  `COPERNICUS/S2_SR_HARMONIZED`.
- Public metadata search requires no API key or private credentials.

Transparency & Integrity:
- Cloud Score+ (`GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED`, band `cs_cdf`)
  is Google-hosted in GEE and requires a registered Earth Engine Project ID;
  therefore `cloud_score_plus_status` is explicitly marked PENDING_GEE_PROJECT_ID
  and no `cs_cdf` values are fabricated.
"""
from __future__ import annotations

import re
import time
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

ROOT = Path(__file__).resolve().parents[2]
VER_DIR = ROOT / "data" / "boundaries" / "verified_boundary_files"
INV_DIR = ROOT / "data" / "inventory"
INV_DIR.mkdir(parents=True, exist_ok=True)

CDSE_ODATA = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
TO_UTM44N = Transformer.from_crs("EPSG:4326", "EPSG:32644", always_xy=True).transform
HEADERS = {"User-Agent": "AzamgarhGeointelligenceResearch/1.0"}


def season_of_month(m: int) -> str:
    if m in (1, 2, 3):
        return "Rabi / Winter (Jan-Mar)"
    if m in (4, 5, 6):
        return "Zaid / Pre-Monsoon (Apr-Jun)"
    if m in (7, 8, 9):
        return "Monsoon / Kharif (Jul-Sep)"
    return "Post-Monsoon (Oct-Dec)"


def parse_s2_name(name: str) -> Dict[str, str]:
    """Parse standard Sentinel-2 SAFE product name.
    Example: S2B_MSIL2A_20250214T050929_N0511_R019_T44RPR_20250214T074623.SAFE
    """
    m = re.match(r"^(S2[ABC])_MSIL2A_(\d{8}T\d{6})_N(\d{4})_R(\d{3})_T([A-Z0-9]{5})_", name or "")
    if not m:
        return {"platform": "", "pb": "", "rel_orbit": "", "mgrs_tile": ""}
    plat_map = {"S2A": "sentinel-2a", "S2B": "sentinel-2b", "S2C": "sentinel-2c"}
    pb_raw = m.group(3)
    pb_fmt = f"{pb_raw[:2]}.{pb_raw[2:]}"
    return {
        "platform": plat_map.get(m.group(1), m.group(1)),
        "pb": pb_fmt,
        "rel_orbit": m.group(4),
        "mgrs_tile": m.group(5),
    }


def fetch_cdse_year(year: int, wkt_bbox: str, end_date: str | None = None) -> List[Dict[str, Any]]:
    start_iso = f"{year}-01-01T00:00:00.000Z"
    end_iso = f"{end_date}T23:59:59.999Z" if end_date else f"{year}-12-31T23:59:59.999Z"
    filt = (
        f"Collection/Name eq 'SENTINEL-2' "
        f"and Attributes/OData.CSC.StringAttribute/any(att:att/Name eq 'productType' and att/OData.CSC.StringAttribute/Value eq 'S2MSI2A') "
        f"and OData.CSC.Intersects(area=geography'SRID=4326;{wkt_bbox}') "
        f"and ContentDate/Start ge {start_iso} and ContentDate/Start le {end_iso}"
    )
    items: List[Dict[str, Any]] = []
    skip = 0
    top = 100
    while True:
        params = {
            "$filter": filt,
            "$orderby": "ContentDate/Start asc",
            "$expand": "Attributes",
            "$top": top,
            "$skip": skip,
        }
        payload = None
        for attempt in range(4):
            try:
                r = requests.get(CDSE_ODATA, params=params, headers=HEADERS, timeout=60)
                if r.status_code == 200:
                    payload = r.json()
                    break
                time.sleep(2 * (attempt + 1))
            except Exception:
                time.sleep(2 * (attempt + 1))
        if payload is None:
            raise RuntimeError(f"CDSE query failed for year={year} skip={skip}")
        batch = payload.get("value", [])
        items.extend(batch)
        if len(batch) < top:
            break
        skip += top
        if skip > 3000:
            print(f"WARNING: Safety skip limit hit for {year}", flush=True)
            break
    return items


def attr_map(item: Dict[str, Any]) -> Dict[str, Any]:
    out = {}
    for a in item.get("Attributes", []) or []:
        n = a.get("Name")
        if n:
            out[n] = a.get("Value")
    return out


def main():
    verified_path = VER_DIR / "azamgarh_verified_boundary_epsg4326.geojson"
    gdf_4326 = gpd.read_file(verified_path).to_crs("EPSG:4326")
    gdf_32644 = gdf_4326.to_crs("EPSG:32644")
    aoi_4326 = gdf_4326.geometry.union_all()
    aoi_32644 = gdf_32644.geometry.union_all()
    aoi_area_m2 = aoi_32644.area

    minx, miny, maxx, maxy = aoi_4326.bounds
    wkt_bbox = (
        f"POLYGON(({minx:.6f} {miny:.6f},{maxx:.6f} {miny:.6f},"
        f"{maxx:.6f} {maxy:.6f},{minx:.6f} {maxy:.6f},{minx:.6f} {miny:.6f}))"
    )
    today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    print(f"Querying official ESA CDSE OData ({CDSE_ODATA}) | AOI={aoi_area_m2/1e6:.2f} km2 | UTC={today_utc}", flush=True)

    rows: List[Dict[str, Any]] = []
    years = list(range(2019, 2027))
    for yr in years:
        end_dt = today_utc if yr == 2026 else None
        feats = fetch_cdse_year(yr, wkt_bbox, end_date=end_dt)
        kept = 0
        for item in feats:
            gf = item.get("GeoFootprint")
            if not gf:
                continue
            try:
                sg = shape(gf)
                gvalid = sg.is_valid
                if not gvalid:
                    sg = sg.buffer(0)
                if not sg.intersects(aoi_4326):
                    continue
                sg_32644 = shp_transform(TO_UTM44N, sg)
                inter_pct = sg_32644.intersection(aoi_32644).area / aoi_area_m2 * 100.0
                if inter_pct <= 0.0:
                    continue
            except Exception:
                continue

            kept += 1
            name = item.get("Name", "")
            parsed = parse_s2_name(name)
            attrs = attr_map(item)
            dt_str = (item.get("ContentDate") or {}).get("Start", "")
            dt = pd.to_datetime(dt_str, utc=True, errors="coerce")
            cc = attrs.get("cloudCover")
            try:
                cc_val = round(float(cc), 3) if cc is not None else None
            except Exception:
                cc_val = None

            pb = str(attrs.get("processingLevel") or parsed["pb"])
            # Prefer version from product name (e.g., 05.11)
            pb_ver = parsed["pb"] or pb
            try:
                pb_num = float(pb_ver)
            except Exception:
                pb_num = None
            has_pb04_offset = (pb_num is not None and pb_num >= 4.0) or (
                pd.notna(dt) and dt >= pd.Timestamp("2022-01-25", tz="UTC")
            )
            online = item.get("Online")
            content_length = item.get("ContentLength")
            missing_size = (content_length is None or content_length == 0)

            rows.append({
                "scene_id": item.get("Id"),
                "product_name": name,
                "year": int(dt.year) if pd.notna(dt) else yr,
                "month": int(dt.month) if pd.notna(dt) else None,
                "season": season_of_month(int(dt.month)) if pd.notna(dt) else "",
                "acquisition_date_utc": dt.strftime("%Y-%m-%d") if pd.notna(dt) else "",
                "acquisition_datetime_utc": dt_str,
                "platform": parsed["platform"] or str(attrs.get("platformShortName", "")).lower(),
                "mgrs_tile": parsed["mgrs_tile"] or str(attrs.get("tileId", "")),
                "relative_orbit": parsed["rel_orbit"] or attrs.get("relativeOrbitNumber"),
                "cloud_cover_pct": cc_val,
                "processing_baseline": pb_ver,
                "pb_ge_04_offset_1000_era": bool(has_pb04_offset),
                "aoi_intersection_pct": round(inter_pct, 2),
                "geometry_valid": bool(gvalid),
                "online_available": online,
                "content_length_mb": round(content_length / 1e6, 1) if content_length else None,
                "corrupt_or_empty_flag": bool(missing_size),
                "data_source": "ESA_CDSE_OData_S2MSI2A",
                "cloud_score_plus_status": "PENDING_GEE_PROJECT_ID",
            })
        print(f"  {yr}: raw_bbox_hits={len(feats)}, intersecting_azamgarh={kept}", flush=True)

    df = pd.DataFrame(rows)
    if df.empty:
        raise RuntimeError("Zero Sentinel-2 L2A scenes returned from ESA CDSE!")

    # Flag exact duplicate IDs and duplicate (mgrs_tile, date, platform) e.g. reprocessed PB versions!
    df["dup_exact_id"] = df.duplicated(subset=["scene_id"], keep=False)
    df["dup_tile_date_platform"] = df.duplicated(subset=["mgrs_tile", "acquisition_date_utc", "platform"], keep=False)
    df = df.sort_values(["acquisition_datetime_utc", "mgrs_tile", "processing_baseline"]).reset_index(drop=True)
    df.to_csv(INV_DIR / "sentinel2_scene_inventory.csv", index=False)

    # Deduplicated unique observations (keep highest processing baseline if reprocessed)
    df_dedup = df.drop_duplicates(subset=["mgrs_tile", "acquisition_date_utc", "platform"], keep="last").copy()

    # Yearly Summary
    yearly_rows = []
    all_seasons = [
        "Rabi / Winter (Jan-Mar)",
        "Zaid / Pre-Monsoon (Apr-Jun)",
        "Monsoon / Kharif (Jul-Sep)",
        "Post-Monsoon (Oct-Dec)",
    ]
    for yr in years:
        sub_all = df[df["year"] == yr]
        sub = df_dedup[df_dedup["year"] == yr]
        cc = pd.to_numeric(sub["cloud_cover_pct"], errors="coerce")
        plat_counts = Counter(sub["platform"].str.lower())
        tiles = sorted(sub["mgrs_tile"].dropna().unique().tolist())
        seasons_present = sorted(sub["season"].unique().tolist())
        missing_seasons = [s for s in all_seasons if s not in seasons_present]
        yearly_rows.append({
            "year": yr,
            "total_catalog_records": len(sub_all),
            "unique_tile_date_scenes": len(sub),
            "duplicate_or_reprocessed_records": int(len(sub_all) - len(sub)),
            "unique_acquisition_dates": int(sub["acquisition_date_utc"].nunique()),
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
            "pb_ge_04_scenes": int(sub["pb_ge_04_offset_1000_era"].sum()),
            "invalid_geom_scenes": int((~sub_all["geometry_valid"]).sum()),
            "missing_size_flag_scenes": int(sub_all["corrupt_or_empty_flag"].sum()),
            "seasons_covered_count": len(seasons_present),
            "missing_seasons": ";".join(missing_seasons) if missing_seasons else "None",
            "cloud_score_plus_status": "PENDING_GEE_PROJECT_ID",
            "full_year_coverage": "YES" if (yr < 2026 and len(seasons_present) == 4) else "CHECK_CUTOFF",
        })
    df_yearly = pd.DataFrame(yearly_rows)
    df_yearly.to_csv(INV_DIR / "yearly_scene_summary.csv", index=False)

    # Monthly Coverage (using deduplicated unique scenes to prevent double counting reprocessed PB)
    monthly_rows = []
    for yr in years:
        for mo in range(1, 13):
            sub = df_dedup[(df_dedup["year"] == yr) & (df_dedup["month"] == mo)]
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

    # Data Quality Report
    actual_2026_latest = df_dedup[df_dedup["year"] == 2026]["acquisition_date_utc"].max() if (df_dedup["year"] == 2026).any() else "NONE"
    zero_clear_months = df_monthly[df_monthly["status"] == "LOW_CLEAR_SCENES"]["year_month"].tolist()
    no_data_months = df_monthly[df_monthly["status"] == "NO_DATA"]["year_month"].tolist()
    dq_checks = [
        ("Authoritative Archive Queried", "PASS", "ESA Copernicus Data Space Ecosystem (CDSE) OData v1 — Collection SENTINEL-2, productType S2MSI2A (exact upstream of GEE COPERNICUS/S2_SR_HARMONIZED)"),
        ("Total Catalog Records (2019-2026)", "PASS", str(len(df))),
        ("Unique Deduplicated Tile+Date+Platform Scenes", "PASS", str(len(df_dedup))),
        ("Reprocessed / Duplicate Tile+Date+Platform Records", "INFO", f"{len(df) - len(df_dedup)} records (handled by keeping latest processing baseline in yearly/monthly summaries)"),
        ("Exact Duplicate Product UUIDs", "PASS" if int(df["dup_exact_id"].sum()) == 0 else "WARNING", str(int(df["dup_exact_id"].sum()))),
        ("Invalid Scene Footprint Geometries", "PASS" if int((~df["geometry_valid"]).sum()) == 0 else "WARNING", str(int((~df["geometry_valid"]).sum()))),
        ("Missing/Zero Product Size Flag", "PASS" if int(df["corrupt_or_empty_flag"].sum()) == 0 else "WARNING", str(int(df["corrupt_or_empty_flag"].sum()))),
        ("Unique MGRS Tiles Covering Azamgarh", "INFO", ";".join(sorted(df_dedup["mgrs_tile"].dropna().unique().tolist()))),
        ("Unique Relative Orbits", "INFO", ";".join(sorted(df_dedup["relative_orbit"].astype(str).dropna().unique().tolist()))),
        ("Unique Processing Baselines Observed", "INFO", ";".join(sorted(df_dedup["processing_baseline"].dropna().unique().tolist()))),
        ("PB >= 04.00 Era Unique Scenes (offset +1000 handled automatically by GEE _HARMONIZED)", "INFO", str(int(df_dedup["pb_ge_04_offset_1000_era"].sum()))),
        ("Sentinel-2A / 2B / 2C Unique Scenes", "INFO", f"S2A={int((df_dedup['platform']=='sentinel-2a').sum())}; S2B={int((df_dedup['platform']=='sentinel-2b').sum())}; S2C={int((df_dedup['platform']=='sentinel-2c').sum())}"),
        ("Actual 2026 Latest Acquisition Date (UTC)", "INFO", actual_2026_latest),
        ("Months With Zero Clear Scenes (CC < 30%)", "WARNING" if zero_clear_months else "PASS", ";".join(zero_clear_months) or "None"),
        ("Months With Zero Total Scenes", "WARNING" if no_data_months else "PASS", ";".join(no_data_months) or "None"),
        ("Band-Level Completeness Audit (GEE Asset Bands)", "PENDING", "Requires GEE asset inspection after registered Project ID is provided; CDSE S2MSI2A catalog confirms full L2A SAFE products."),
        ("Cloud Score+ (GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED, cs_cdf)", "PENDING", "Blocked: No registered GEE Project ID configured in ~/.config/earthengine/credentials. Run src/gee/inventory_gee.py --project <PROJECT_ID>."),
    ]
    pd.DataFrame(dq_checks, columns=["check_name", "status", "details"]).to_csv(INV_DIR / "data_quality_report.csv", index=False)

    print("\n=== YEARLY SUMMARY (DEDUPLICATED UNIQUE SCENES) ===", flush=True)
    print(df_yearly[["year", "unique_tile_date_scenes", "duplicate_or_reprocessed_records", "unique_acquisition_dates", "scenes_cc_lt_20pct", "scenes_cc_lt_30pct", "s2a_scenes", "s2b_scenes", "s2c_scenes", "latest_acquisition_date"]].to_string(index=False), flush=True)
    print("\nMGRS Tiles:", sorted(df_dedup["mgrs_tile"].dropna().unique().tolist()), flush=True)
    print("Actual 2026 cutoff:", actual_2026_latest, flush=True)


if __name__ == "__main__":
    main()
