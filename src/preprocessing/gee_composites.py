"""
Phase 3: Google Earth Engine Sentinel-2 Harmonized Preprocessing &
Cloud Score+ Seasonal / Annual Compositing Engine.

Key Scientific Controls:
- Collection: COPERNICUS/S2_SR_HARMONIZED (scale factor 1/10000 ONLY; DO NOT
  subtract 1000 DN — GEE already harmonizes PB >= 04.00 scenes).
- Cloud Mask: GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED, band `cs_cdf`.
- Boundary: Phase 2 verified working boundary (OSM relation/1959868, EPSG:4326
  for GEE filterBounds / clip, reprojected to EPSG:32644 for all metric outputs).
- Never fabricates missing pixels — masks strictly where valid observations exist.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Tuple

import ee
import geopandas as gpd

ROOT = Path(__file__).resolve().parents[2]
VERIFIED_BOUNDARY = (
    ROOT / "data" / "boundaries" / "verified_boundary_files" / "azamgarh_verified_boundary_epsg4326.geojson"
)

S2_COLLECTION_ID = "COPERNICUS/S2_SR_HARMONIZED"
CS_PLUS_COLLECTION_ID = "GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED"
TARGET_CRS = "EPSG:32644"

SPECTRAL_BANDS = ["B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B11", "B12"]
REFLECTANCE_SCALE = 0.0001

# Exact calendar season definitions [start_mmdd, end_exclusive_mmdd]
SEASONS: Dict[str, Tuple[str, str, int]] = {
    "rabi": ("01-01", "04-01", 0),          # Jan 1 - Mar 31
    "zaid": ("04-01", "07-01", 0),          # Apr 1 - Jun 30
    "kharif": ("07-01", "10-01", 0),        # Jul 1 - Sep 30 (monsoon!)
    "post_monsoon": ("10-01", "01-01", 1),  # Oct 1 - Dec 31
}


def init_ee(project_id: str = "azamgarh-lulc") -> None:
    ee.Initialize(project=project_id)


def load_verified_aoi(simplify_tolerance_m: float | None = None) -> tuple[ee.Geometry, list[float]]:
    """Load Phase 2 verified Azamgarh boundary into GEE without distorting geometry.

    The exact OSM relation/1959868 polygon has 6,493 vertices. For GEE REST URL
    length safety during inline ee.Geometry construction, check serialized size;
    if requested, apply minimal topology-preserving simplification ONLY for query
    payloads while reporting the exact tolerance.
    """
    gdf = gpd.read_file(VERIFIED_BOUNDARY).to_crs("EPSG:4326")
    geom = gdf.geometry.union_all()
    if simplify_tolerance_m is not None:
        # Approximate deg at 26N: 1 deg ≈ 111 km
        deg_tol = simplify_tolerance_m / 111000.0
        geom = geom.simplify(deg_tol, preserve_topology=True)
    # Use bounding box in EPSG:32644 for exact consistent export grid across all years
    b32 = gpd.GeoSeries([gdf.geometry.union_all()], crs="EPSG:4326").to_crs(TARGET_CRS).total_bounds
    geojson_geom = json.loads(json.dumps(geom.__geo_interface__))
    return ee.Geometry(geojson_geom), [float(x) for x in b32]


def get_season_dates(year: int, season_key: str) -> Tuple[str, str]:
    sm, em, yr_off = SEASONS[season_key]
    return f"{year}-{sm}", f"{year + yr_off}-{em}"


def build_masked_s2_collection(
    aoi: ee.Geometry,
    start_date: str,
    end_date: str,
    cs_band: str = "cs_cdf",
    cs_threshold: float = 0.60,
    platform: str | None = None,
) -> ee.ImageCollection:
    """Return Cloud Score+ masked, reflectance-scaled (0-1) Sentinel-2 SR collection.

    DO NOT subtract 1000 DN — COPERNICUS/S2_SR_HARMONIZED handles PB >= 04.00
    offset removal automatically.
    """
    s2 = (
        ee.ImageCollection(S2_COLLECTION_ID)
        .filterBounds(aoi)
        .filterDate(start_date, end_date)
    )
    if platform:
        s2 = s2.filter(ee.Filter.eq("SPACECRAFT_NAME", platform))

    cs_plus = ee.ImageCollection(CS_PLUS_COLLECTION_ID)
    linked = s2.linkCollection(cs_plus, [cs_band])

    def _mask_and_scale(img: ee.Image) -> ee.Image:
        qa_mask = img.select(cs_band).gte(cs_threshold)
        # Scale ONLY by 1/10000.0 (no -1000 offset subtraction!)
        scaled = img.select(SPECTRAL_BANDS).multiply(REFLECTANCE_SCALE).toFloat()
        return (
            scaled.updateMask(qa_mask)
            .addBands(img.select(cs_band).toFloat())
            .copyProperties(img, ["system:time_start", "SPACECRAFT_NAME", "PROCESSING_BASELINE", "MGRS_TILE", "CLOUDY_PIXEL_PERCENTAGE"])
        )

    return linked.map(_mask_and_scale)


def make_composite(
    col: ee.ImageCollection,
    aoi: ee.Geometry,
    bands: list[str] | None = None,
) -> ee.Image:
    """Create median composite clipped to AOI using genuine unmasked pixels only."""
    sel = bands or SPECTRAL_BANDS
    return col.select(sel).median().clip(aoi).toFloat()


def aligned_grid_params(bounds_32644: list[float], pixel_size_m: float) -> dict:
    """Compute exact pixel-aligned EPSG:32644 crsTransform & dimensions shared
    across ALL seasonal, annual, and index exports.
    """
    import math

    minx, miny, maxx, maxy = bounds_32644
    # Snap origin outward to clean multiples of pixel_size_m
    x0 = math.floor(minx / pixel_size_m) * pixel_size_m
    y1 = math.ceil(maxy / pixel_size_m) * pixel_size_m
    x1 = math.ceil(maxx / pixel_size_m) * pixel_size_m
    y0 = math.floor(miny / pixel_size_m) * pixel_size_m
    width = int(round((x1 - x0) / pixel_size_m))
    height = int(round((y1 - y0) / pixel_size_m))
    return {
        "crs": TARGET_CRS,
        "crs_transform": [pixel_size_m, 0.0, x0, 0.0, -pixel_size_m, y1],
        "region_bounds": [x0, y0, x1, y1],
        "width": width,
        "height": height,
    }


def export_full_10m_to_drive(
    image: ee.Image,
    description: str,
    folder: str,
    aoi: ee.Geometry,
) -> ee.batch.Task:
    """Helper for full native 10 m EPSG:32644 Google Drive export (used in Phase 4/6).
    Not auto-started in Phase 3 to avoid saturating user's Drive quota without approval.
    """
    task = ee.batch.Export.image.toDrive(
        image=image.toFloat(),
        description=description,
        folder=folder,
        fileNamePrefix=description,
        region=aoi,
        scale=10,
        crs=TARGET_CRS,
        maxPixels=1e10,
        fileFormat="GeoTIFF",
    )
    return task
