"""
Phase 7: Fetch verified OpenStreetMap geometry for Purvanchal Expressway &
Gorakhpur Link Expressway inside Azamgarh District (Overpass API, ODbL 1.0).

Preserves unmodified raw response in data/boundaries/original_boundary_files/
and clips/projects metric corridor centerlines & disjoint buffer rings
(0-500m, 500-1000m, 1000-2000m, 2000-5000m) in EPSG:32644.
"""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests
from shapely.geometry import LineString
from shapely.ops import linemerge, unary_union

ROOT = Path(__file__).resolve().parents[2]
ORIG_DIR = ROOT / "data" / "boundaries" / "original_boundary_files"
VER_DIR = ROOT / "data" / "boundaries" / "verified_boundary_files"
DIST_4326 = VER_DIR / "azamgarh_verified_boundary_epsg4326.geojson"
DIST_32644 = VER_DIR / "azamgarh_verified_boundary_epsg32644.geojson"

OVERPASS_MIRRORS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.openstreetmap.ru/api/interpreter",
]
HEADERS = {"User-Agent": "AzamgarhGeointelligenceResearch/1.0"}


def main():
    dist4326 = gpd.read_file(DIST_4326).to_crs("EPSG:4326")
    dist32644 = gpd.read_file(DIST_32644).to_crs("EPSG:32644")
    dist_poly = dist32644.geometry.union_all()
    minx, miny, maxx, maxy = dist4326.total_bounds
    # Slightly padded bbox: (south, west, north, east)
    bbox_str = f"{miny - 0.05:.5f},{minx - 0.05:.5f},{maxy + 0.05:.5f},{maxx + 0.05:.5f}"

    query = f"""
    [out:json][timeout:60];
    (
      way["name"~"Purvanchal Expressway",i]({bbox_str});
      way["name"~"Gorakhpur Link Expressway",i]({bbox_str});
    );
    out geom;
    """
    print(f"Querying Overpass API mirrors for Purvanchal & Gorakhpur Link Expressways ({bbox_str})...", flush=True)
    raw = None
    for url in OVERPASS_MIRRORS:
        try:
            print(f"  trying {url} ...", flush=True)
            r = requests.post(url, data={"data": query}, headers=HEADERS, timeout=90)
            if r.status_code == 200:
                raw = r.json()
                break
            print(f"  HTTP {r.status_code} from {url}", flush=True)
        except Exception as exc:
            print(f"  error from {url}: {exc}", flush=True)
    if raw is None:
        raise RuntimeError("All Overpass mirrors failed!")
    (ORIG_DIR / "osm_expressways_raw.json").write_text(json.dumps(raw, indent=2), encoding="utf-8")

    elems = raw.get("elements", [])
    print(f"Retrieved {len(elems)} OSM highway way segments", flush=True)
    rows = []
    for e in elems:
        if e.get("type") != "way" or not e.get("geometry"):
            continue
        coords = [(pt["lon"], pt["lat"]) for pt in e["geometry"]]
        if len(coords) < 2:
            continue
        tags = e.get("tags", {})
        name = tags.get("name", "Unknown")
        corridor = "Purvanchal Expressway" if "purvanchal" in name.lower() else "Gorakhpur Link Expressway"
        rows.append({
            "osm_id": e.get("id"),
            "name": name,
            "corridor": corridor,
            "highway": tags.get("highway", ""),
            "ref": tags.get("ref", ""),
            "lanes": tags.get("lanes", ""),
            "geometry": LineString(coords),
        })

    if not rows:
        raise RuntimeError("No expressway segments returned from Overpass!")

    gdf = gpd.GeoDataFrame(rows, crs="EPSG:4326").to_crs("EPSG:32644")
    # Clip strictly to Azamgarh District boundary!
    gdf_clip = gpd.clip(gdf, dist32644).copy()
    gdf_clip.to_file(VER_DIR / "azamgarh_expressways_epsg32644.geojson", driver="GeoJSON")
    gdf_clip.to_crs("EPSG:4326").to_file(VER_DIR / "azamgarh_expressways_epsg4326.geojson", driver="GeoJSON")

    # Compute centerline length per corridor (note: dual-carriageway OSM ways = divide ~2 for route km!)
    for corr, sub in gdf_clip.groupby("corridor"):
        raw_km = sub.geometry.length.sum() / 1e3
        print(f"  {corr}: {len(sub)} clipped ways, total carriageway length = {raw_km:.2f} km (≈ {raw_km/2:.2f} dual-carriageway route km)")

    # Build Purvanchal-only disjoint buffer rings inside Azamgarh District
    purv = gdf_clip[gdf_clip["corridor"] == "Purvanchal Expressway"]
    both = gdf_clip

    ring_specs = [(0, 500), (500, 1000), (1000, 2000), (2000, 5000)]
    purv_u = unary_union(purv.geometry)
    ring_rows = []
    prev_buf = None
    for lo, hi in ring_specs:
        buf = purv_u.buffer(hi).intersection(dist_poly)
        geom = buf if prev_buf is None else buf.difference(prev_buf)
        ring_rows.append({
            "ring_id": f"{lo}_{hi}m",
            "ring_label": f"{lo}–{hi} m",
            "inner_m": lo,
            "outer_m": hi,
            "area_km2": round(geom.area / 1e6, 3),
            "geometry": geom,
        })
        prev_buf = buf

    # Non-corridor control: > 5 km from BOTH Purvanchal & Gorakhpur Link Expressways
    both_5km = unary_union(both.geometry).buffer(5000).intersection(dist_poly)
    control_geom = dist_poly.difference(both_5km)
    ring_rows.append({
        "ring_id": "gt_5000m_control",
        "ring_label": "> 5 km (Non-Corridor Control)",
        "inner_m": 5000,
        "outer_m": -1,
        "area_km2": round(control_geom.area / 1e6, 3),
        "geometry": control_geom,
    })

    # Also Gorakhpur Link 0-2 km separate ring for transparency
    gl_sub = gdf_clip[gdf_clip["corridor"] == "Gorakhpur Link Expressway"]
    if len(gl_sub):
        gl_2km = unary_union(gl_sub.geometry).buffer(2000).intersection(dist_poly)
        # Note: overlaps Purvanchal near Salarpur junction — stored separately!
        gpd.GeoDataFrame([{"corridor": "Gorakhpur Link Expressway (0-2 km)", "area_km2": round(gl_2km.area / 1e6, 3), "geometry": gl_2km}], crs="EPSG:32644").to_file(
            VER_DIR / "gorakhpur_link_2km_buffer_epsg32644.geojson", driver="GeoJSON"
        )
        print(f"  Gorakhpur Link 0-2 km buffer area: {gl_2km.area/1e6:.2f} km2")

    rings_gdf = gpd.GeoDataFrame(ring_rows, crs="EPSG:32644")
    rings_gdf.to_file(VER_DIR / "purvanchal_corridor_rings_epsg32644.geojson", driver="GeoJSON")
    rings_gdf.to_crs("EPSG:4326").to_file(VER_DIR / "purvanchal_corridor_rings_epsg4326.geojson", driver="GeoJSON")
    print("\nDisjoint Purvanchal Buffer Rings (EPSG:32644):")
    print(rings_gdf.drop(columns="geometry").to_string(index=False))


if __name__ == "__main__":
    main()
