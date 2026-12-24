"""
Phase 2: Download, preserve, inspect, and compare public authoritative
Azamgarh District boundary sources.

Strict Scientific Integrity Rules:
- Never fabricate or manually alter boundary geometry to match 4,054 km2.
- Always preserve unmodified original downloaded files in original_boundary_files/.
- Verify EPSG:32644 (UTM Zone 44N) metric distortion against WGS84 geodesic area.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, Any, List

import geopandas as gpd
import pandas as pd
import requests
from pyproj import Geod
from shapely.geometry import shape
from shapely.validation import explain_validity

ROOT = Path(__file__).resolve().parents[2]
ORIG_DIR = ROOT / "data" / "boundaries" / "original_boundary_files"
VER_DIR = ROOT / "data" / "boundaries" / "verified_boundary_files"
ORIG_DIR.mkdir(parents=True, exist_ok=True)
VER_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "AzamgarhGeointelligenceResearch/1.0 (academic LULC study)"}
GEOD = Geod(ellps="WGS84")


def geodesic_area_km2(geom) -> float:
    """Compute exact ellipsoidal WGS84 geodesic area in km^2."""
    area_m2, _ = GEOD.geometry_area_perimeter(geom)
    return abs(area_m2) / 1e6


def fetch_geoboundaries_azamgarh() -> Dict[str, Any]:
    meta_url = "https://www.geoboundaries.org/api/current/gbOpen/IND/ADM2/"
    meta = requests.get(meta_url, headers=HEADERS, timeout=30).json()
    meta_path = ORIG_DIR / "geoboundaries_IND_ADM2_metadata.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    # Prefer simplified? NO - download full-resolution gjDownloadURL to preserve exact original topology
    gj_url = meta["gjDownloadURL"]
    raw_path = ORIG_DIR / "geoboundaries_IND_ADM2_full.geojson"
    if not raw_path.exists():
        print(f"Downloading geoBoundaries full GeoJSON: {gj_url}")
        r = requests.get(gj_url, headers=HEADERS, timeout=120)
        r.raise_for_status()
        raw_path.write_bytes(r.content)

    gdf = gpd.read_file(raw_path)
    match = gdf[gdf["shapeName"].str.contains("Azamgarh", case=False, na=False)].copy()
    sub_path = ORIG_DIR / "geoboundaries_azamgarh_original.geojson"
    match.to_file(sub_path, driver="GeoJSON")
    return {
        "key": "geoBoundaries_gbOpen_IND_ADM2",
        "path": sub_path,
        "meta": {
            "source_url": gj_url,
            "boundarySource": meta.get("boundarySource"),
            "boundaryYearRepresented": meta.get("boundaryYearRepresented"),
            "boundaryCanonical": meta.get("boundaryCanonical"),
            "boundaryLicense": meta.get("boundaryLicense"),
            "releaseType": meta.get("releaseType"),
            "shapeID": match["shapeID"].iloc[0] if len(match) else None,
            "shapeName": match["shapeName"].iloc[0] if len(match) else None,
            "sourceDataUpdateDate": meta.get("sourceDataUpdateDate"),
        },
        "gdf": match,
    }


def fetch_osm_azamgarh() -> Dict[str, Any]:
    url = (
        "https://nominatim.openstreetmap.org/search"
        "?q=Azamgarh+District,+Uttar+Pradesh,+India"
        "&format=geojson&polygon_geojson=1&limit=5&addressdetails=1"
    )
    r = requests.get(url, headers=HEADERS, timeout=45)
    r.raise_for_status()
    data = r.json()
    raw_path = ORIG_DIR / "osm_nominatim_azamgarh_raw.json"
    raw_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    # Select county/administrative boundary polygon (not city point/boundary)
    chosen = None
    for feat in data.get("features", []):
        props = feat.get("properties", {})
        geom_type = (feat.get("geometry") or {}).get("type", "")
        if geom_type in ("Polygon", "MultiPolygon") and (
            props.get("addresstype") in ("county", "state_district")
            or props.get("type") == "administrative"
            and "district" in (props.get("display_name", "").lower())
        ):
            chosen = feat
            break
    if chosen is None:
        # fallback: largest polygon
        polys = [f for f in data.get("features", []) if (f.get("geometry") or {}).get("type") in ("Polygon", "MultiPolygon")]
        if not polys:
            raise RuntimeError("No polygon returned from OSM Nominatim for Azamgarh District")
        chosen = max(polys, key=lambda f: geodesic_area_km2(shape(f["geometry"])))

    fc = {"type": "FeatureCollection", "features": [chosen]}
    sub_path = ORIG_DIR / "osm_azamgarh_district_original.geojson"
    sub_path.write_text(json.dumps(fc, indent=2), encoding="utf-8")
    gdf = gpd.read_file(sub_path)
    props = chosen.get("properties", {})
    return {
        "key": "OpenStreetMap_Nominatim_ODbL",
        "path": sub_path,
        "meta": {
            "source_url": url,
            "osm_type": props.get("osm_type"),
            "osm_id": props.get("osm_id"),
            "display_name": props.get("display_name"),
            "addresstype": props.get("addresstype"),
            "boundaryLicense": "ODbL 1.0 (OpenStreetMap contributors)",
        },
        "gdf": gdf,
    }


def fetch_geohacker_datameet_azamgarh() -> Dict[str, Any]:
    url = "https://raw.githubusercontent.com/geohacker/india/master/district/india_district.geojson"
    raw_path = ORIG_DIR / "geohacker_india_district_full.geojson"
    if not raw_path.exists():
        print(f"Downloading geohacker/GADM-derived India districts: {url}")
        r = requests.get(url, headers=HEADERS, timeout=120)
        r.raise_for_status()
        raw_path.write_bytes(r.content)

    gdf = gpd.read_file(raw_path)
    col = "NAME_2" if "NAME_2" in gdf.columns else gdf.columns[0]
    match = gdf[gdf[col].str.contains("Azamgarh", case=False, na=False)].copy()
    sub_path = ORIG_DIR / "geohacker_gadm_azamgarh_original.geojson"
    match.to_file(sub_path, driver="GeoJSON")
    return {
        "key": "GADM_via_geohacker_india_district",
        "path": sub_path,
        "meta": {
            "source_url": url,
            "matched_name": match[col].iloc[0] if len(match) else None,
            "state_name": match["NAME_1"].iloc[0] if "NAME_1" in match.columns and len(match) else None,
            "note": "Legacy GADM-derived India district GeoJSON (pre-2015 vintage; comparison only)",
        },
        "gdf": match,
    }


def fetch_datameet_2011_azamgarh() -> Dict[str, Any]:
    # Official DataMeet 2011 Census district shapefile mirror (raw GitHub)
    url = "https://raw.githubusercontent.com/udit-001/india-maps-data/main/geojson/states/uttar-pradesh.geojson"
    raw_path = ORIG_DIR / "up_districts_india_maps_data.geojson"
    if not raw_path.exists():
        print(f"Downloading UP districts GeoJSON (india-maps-data): {url}")
        r = requests.get(url, headers=HEADERS, timeout=60)
        r.raise_for_status()
        raw_path.write_bytes(r.content)

    gdf = gpd.read_file(raw_path)
    name_col = next((c for c in ["district", "dtname", "NAME_2", "name", "DISTRICT"] if c in gdf.columns), gdf.columns[0])
    match = gdf[gdf[name_col].astype(str).str.contains("Azamgarh", case=False, na=False)].copy()
    sub_path = ORIG_DIR / "india_maps_data_azamgarh_original.geojson"
    match.to_file(sub_path, driver="GeoJSON")
    return {
        "key": "India_Maps_Data_UP_Districts_SOI_Census_mirror",
        "path": sub_path,
        "meta": {
            "source_url": url,
            "matched_name": str(match[name_col].iloc[0]) if len(match) else None,
            "columns": list(match.columns),
            "note": "Community mirror of Census/SOI UP districts GeoJSON (verification comparison only)",
        },
        "gdf": match,
    }


def inspect_source(entry: Dict[str, Any]) -> Dict[str, Any]:
    gdf = entry["gdf"]
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    gdf_4326 = gdf.to_crs("EPSG:4326")
    gdf_32644 = gdf_4326.to_crs("EPSG:32644")
    gdf_6933 = gdf_4326.to_crs("EPSG:6933")

    geom_4326 = gdf_4326.geometry.union_all()
    geom_32644 = gdf_32644.geometry.union_all()
    geom_6933 = gdf_6933.geometry.union_all()

    area_geod = geodesic_area_km2(geom_4326)
    area_32644 = geom_32644.area / 1e6
    area_6933 = geom_6933.area / 1e6
    perim_32644 = geom_32644.length / 1e3

    # Vertex count
    def count_vertices(g):
        if g.geom_type == "Polygon":
            return len(g.exterior.coords) + sum(len(r.coords) for r in g.interiors)
        if g.geom_type == "MultiPolygon":
            return sum(count_vertices(p) for p in g.geoms)
        return 0

    bounds = geom_4326.bounds  # minx, miny, maxx, maxy
    centroid = geom_4326.centroid
    ref_area = 4054.0

    rec = {
        "source_key": entry["key"],
        "n_features": len(gdf),
        "geom_type": geom_4326.geom_type,
        "original_crs": str(entry["gdf"].crs),
        "is_valid_4326": bool(geom_4326.is_valid),
        "validity_4326": explain_validity(geom_4326),
        "is_valid_32644": bool(geom_32644.is_valid),
        "vertex_count": count_vertices(geom_4326),
        "area_geodesic_wgs84_km2": round(area_geod, 3),
        "area_epsg32644_km2": round(area_32644, 3),
        "area_epsg6933_km2": round(area_6933, 3),
        "utm44n_vs_geodesic_diff_pct": round((area_32644 - area_geod) / area_geod * 100.0, 5),
        "diff_from_4054_km2": round(area_geod - ref_area, 3),
        "diff_from_4054_pct": round((area_geod - ref_area) / ref_area * 100.0, 3),
        "perimeter_epsg32644_km": round(perim_32644, 3),
        "lon_min": round(bounds[0], 5),
        "lat_min": round(bounds[1], 5),
        "lon_max": round(bounds[2], 5),
        "lat_max": round(bounds[3], 5),
        "centroid_lon": round(centroid.x, 5),
        "centroid_lat": round(centroid.y, 5),
        "meta": entry["meta"],
    }
    return rec


def main():
    fetchers = [
        fetch_geoboundaries_azamgarh,
        fetch_osm_azamgarh,
        fetch_geohacker_datameet_azamgarh,
        fetch_datameet_2011_azamgarh,
    ]
    entries = []
    errors = []
    for fn in fetchers:
        try:
            e = fn()
            if len(e["gdf"]) == 0:
                errors.append({"source": fn.__name__, "error": "0 matching features for Azamgarh"})
            else:
                entries.append(e)
                print(f"OK: {e['key']} ({len(e['gdf'])} features)")
        except Exception as exc:
            errors.append({"source": fn.__name__, "error": str(exc)})
            print(f"FAIL: {fn.__name__} -> {exc}")

    records = [inspect_source(e) for e in entries]

    # Pairwise IoU in EPSG:32644
    geoms_32644 = {}
    for e in entries:
        g = e["gdf"]
        if g.crs is None:
            g = g.set_crs("EPSG:4326")
        gm = g.to_crs("EPSG:32644").geometry.union_all()
        if not gm.is_valid:
            gm = gm.buffer(0)
        geoms_32644[e["key"]] = gm

    pairwise: List[Dict[str, Any]] = []
    keys = list(geoms_32644.keys())
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            k1, k2 = keys[i], keys[j]
            g1, g2 = geoms_32644[k1], geoms_32644[k2]
            inter = g1.intersection(g2).area / 1e6
            union = g1.union(g2).area / 1e6
            symdiff = g1.symmetric_difference(g2).area / 1e6
            pairwise.append({
                "source_a": k1,
                "source_b": k2,
                "iou": round(inter / union, 5) if union else 0.0,
                "intersection_km2": round(inter, 3),
                "symmetric_diff_km2": round(symdiff, 3),
            })

    summary = {
        "sources": records,
        "pairwise_comparison_epsg32644": pairwise,
        "errors": errors,
    }
    out_json = VER_DIR / "boundary_comparison_metrics.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Save CSV summary (flattened)
    flat = []
    for r in records:
        row = {k: v for k, v in r.items() if k != "meta"}
        row["boundarySource"] = r["meta"].get("boundarySource") or r["meta"].get("osm_type") or r["meta"].get("note", "")
        row["boundaryYear"] = r["meta"].get("boundaryYearRepresented", "")
        flat.append(row)
    pd.DataFrame(flat).to_csv(VER_DIR / "boundary_comparison_summary.csv", index=False)

    print(f"\nSaved metrics to {out_json}")
    for r in records:
        print(
            f"  {r['source_key']}: geod={r['area_geodesic_wgs84_km2']} km2 | "
            f"32644={r['area_epsg32644_km2']} km2 (diff={r['utm44n_vs_geodesic_diff_pct']}%) | "
            f"vs4054={r['diff_from_4054_km2']:+} km2 ({r['diff_from_4054_pct']:+}%) | "
            f"verts={r['vertex_count']} | valid={r['is_valid_4326']}"
        )
    print("\nPairwise IoU (EPSG:32644):")
    for p in pairwise:
        print(f"  {p['source_a']} vs {p['source_b']}: IoU={p['iou']} | symdiff={p['symmetric_diff_km2']} km2")


if __name__ == "__main__":
    main()
