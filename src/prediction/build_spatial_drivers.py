"""
Phase 8: Prepare Spatial Driver Rasters on the EXACT Aligned 801x857 @ 100m Grid
(EPSG:32644, matching Phase 3/6/7 rasters pixel-for-pixel!).

Drivers fetched / computed:
  1. SRTM DEM Elevation (m) & Slope (deg) — from GEE `USGS/SRTMGL1_003`
  2. JRC GSW Historical Water Occurrence (0-100%) — from GEE `JRC/GSW1_4/GlobalSurfaceWater`
  3. Distance to Purvanchal Expressway (m) — from verified OSM GeoJSON
  4. Distance to Gorakhpur Link Expressway (m) — from verified OSM GeoJSON
  5. Distance to Azamgarh City Urban Core (m) — verified OSM centroid (26.0686N, 83.1836E)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import ee
import geopandas as gpd
import numpy as np
import rasterio
import requests
from rasterio.features import rasterize
from scipy.ndimage import distance_transform_edt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from preprocessing.gee_composites import TARGET_CRS, init_ee, load_verified_aoi  # noqa: E402

DRV_DIR = ROOT / "data" / "phase8" / "drivers"
DRV_DIR.mkdir(parents=True, exist_ok=True)
REF_TIF = ROOT / "data" / "outputs" / "lulc_filtered_maps" / "azamgarh_lulc_filt_2025_100m_aligned.tif"
EXP_VEC = ROOT / "data" / "boundaries" / "verified_boundary_files" / "azamgarh_expressways_epsg32644.geojson"

GRID_100M = {"crs": TARGET_CRS, "crs_transform": [100.0, 0.0, 666400.0, 0.0, -100.0, 2922800.0], "dimensions": [801, 857]}


def download_float_tif(img: ee.Image, band: str, out_path: Path):
    params = {
        "name": out_path.stem,
        "bands": [band],
        "crs": GRID_100M["crs"],
        "crs_transform": GRID_100M["crs_transform"],
        "dimensions": GRID_100M["dimensions"],
        "format": "GEO_TIFF",
    }
    url = img.select(band).toFloat().getDownloadURL(params)
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    tmp = out_path.with_suffix(".tmp.tif")
    tmp.write_bytes(r.content)
    with rasterio.open(tmp) as src:
        arr = src.read(1)
        prof = src.profile.copy()
        prof.update(compress="lzw", nodata=-9999.0, dtype="float32")
        with rasterio.open(out_path, "w", **prof) as dst:
            dst.write(arr.astype(np.float32), 1)
    tmp.unlink(missing_ok=True)
    print(f"Saved GEE driver: {out_path.name} (valid={np.sum(arr != -9999.0)} px)", flush=True)


def save_array_like_ref(arr: np.ndarray, ref_profile: dict, out_path: Path, valid_mask: np.ndarray):
    data = arr.astype(np.float32).copy()
    data[~valid_mask] = -9999.0
    prof = ref_profile.copy()
    prof.update(dtype="float32", nodata=-9999.0, compress="lzw", count=1)
    with rasterio.open(out_path, "w", **prof) as dst:
        dst.write(data, 1)
    print(f"Saved vector driver: {out_path.name} (min={data[valid_mask].min():.1f}, max={data[valid_mask].max():.1f})", flush=True)


def main():
    init_ee("azamgarh-lulc")
    aoi, _ = load_verified_aoi(simplify_tolerance_m=25.0)

    # 1. Static GEE terrain + water climatology drivers
    srtm = ee.Image("USGS/SRTMGL1_003").clip(aoi)
    elev = srtm.select("elevation").unmask(-9999).rename("elevation")
    slope = ee.Terrain.slope(srtm).unmask(-9999).rename("slope")
    jrc = ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select("occurrence").unmask(0).clip(aoi).rename("jrc_occ")

    download_float_tif(elev, "elevation", DRV_DIR / "driver_elevation_m_100m.tif")
    download_float_tif(slope, "slope", DRV_DIR / "driver_slope_deg_100m.tif")
    download_float_tif(jrc, "jrc_occ", DRV_DIR / "driver_jrc_water_occ_100m.tif")

    # 2. Vector proximity drivers computed strictly on reference 801x857 grid!
    with rasterio.open(REF_TIF) as ref:
        prof = ref.profile.copy()
        shape = (ref.height, ref.width)
        transform = ref.transform
        valid_mask = ref.read(1) > 0

    exp = gpd.read_file(EXP_VEC).to_crs(TARGET_CRS)
    for key, fname in [
        ("Purvanchal Expressway", "driver_dist_purvanchal_m_100m.tif"),
        ("Gorakhpur Link Expressway", "driver_dist_gorakhpur_link_m_100m.tif"),
    ]:
        sub = exp[exp["corridor"] == key]
        mask = rasterize(
            [(g, 1) for g in sub.geometry],
            out_shape=shape, transform=transform, fill=0, dtype="uint8", all_touched=True,
        )
        dist_m = distance_transform_edt(mask == 0) * 100.0
        save_array_like_ref(dist_m, prof, DRV_DIR / fname, valid_mask)

    # Distance to Azamgarh City center (approx municipal HQ 26.0686°N, 83.1836°E -> EPSG:32644)
    from pyproj import Transformer
    cx, cy = Transformer.from_crs("EPSG:4326", TARGET_CRS, always_xy=True).transform(83.1836, 26.0686)
    cols = np.arange(shape[1])
    rows = np.arange(shape[0])
    xx = transform.c + (cols + 0.5) * transform.a
    yy = transform.f + (rows + 0.5) * transform.e
    gx, gy = np.meshgrid(xx, yy)
    dist_city = np.sqrt((gx - cx) ** 2 + (gy - cy) ** 2)
    save_array_like_ref(dist_city, prof, DRV_DIR / "driver_dist_azamgarh_city_m_100m.tif", valid_mask)

    print("ALL PHASE 8 SPATIAL DRIVERS READY.", flush=True)


if __name__ == "__main__":
    main()
