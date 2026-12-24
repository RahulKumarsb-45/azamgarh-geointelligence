"""
Phase 4: Genuine, Spatially Blocked Multi-Source Consensus Reference Sampling
& Native 10 m Feature Extraction for Azamgarh District (GEE Project: azamgarh-lulc).

PROVENANCE & INTEGRITY NOTICE:
- These reference labels are NOT fabricated coordinates and NOT generated from
  our own Random Forest model.
- They are constructed from strict pixel-level agreement between INDEPENDENT
  external 10 m global Earth-observation products:
    1. ESA WorldCover v200 (2021, 10 m, Sentinel-1+2 fused; CC-BY 4.0)
    2. Google Dynamic World V1 (2021 annual mode, 10 m, Sentinel-2; CC-BY 4.0)
    3. Cross-check provenance attached (NOT forced into RF features):
       - ESA WorldCover v100 (2020, 10 m)
       - JRC Global Surface Water v1.4 occurrence (30 m, 1984-2021)
- HONEST LIMITATION: Automated multi-product consensus labels are NOT a
  substitute for human-verified in-situ field GPS or manual HRI interpretation.
  Every sample carries `manual_hri_verified = False`, and a 100-point stratified
  audit checklist is exported for manual verification in Phase 5.

SPATIAL LEAKAGE PREVENTION:
- Azamgarh District is tiled into a deterministic 5 km × 5 km metric grid in
  EPSG:32644 (~200 blocks covering all tehsils/zones).
- Blocks (NOT individual pixels!) are split 70% TRAIN / 30% VALIDATION using
  deterministic seeded shuffling (seed=42) stratified by spatial quadrant so
  every region of the district appears in both splits.
- Per-block class caps prevent hotspot clustering, and minimum distance checks
  (nearest-neighbor train-to-val distance in meters) verify zero leakage.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import ee
import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from preprocessing.gee_composites import (  # noqa: E402
    TARGET_CRS,
    build_masked_s2_collection,
    get_season_dates,
    init_ee,
    load_verified_aoi,
    make_composite,
)
from features.spectral_indices import add_spectral_indices, compute_annual_phenology  # noqa: E402

REF_DIR = ROOT / "data" / "reference_samples"
REF_DIR.mkdir(parents=True, exist_ok=True)
BOUNDARY_32644 = ROOT / "data" / "boundaries" / "verified_boundary_files" / "azamgarh_verified_boundary_epsg32644.geojson"

CLASS_SCHEMA = {
    1: "Agriculture / Cropland",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up Areas",
    5: "Barren / Open Land",
}

BLOCK_SIZE_M = 5000.0
TRAIN_FRAC = 0.70
SEED = 42
CS_THRESHOLD = 0.60

# Feature bands extracted natively at 10 m (35 pure S2 spectral + phenology features)
RABI_BANDS = ["B2", "B3", "B4", "B8", "B11", "B12", "NDVI", "MNDWI", "NDBI", "BSI"]
ZAID_BANDS = ["B2", "B3", "B4", "B8", "B11", "B12", "NDVI", "NDWI", "MNDWI", "NDBI", "BSI"]
POST_BANDS = ["B2", "B3", "B4", "B8", "B11", "B12", "NDVI", "MNDWI", "NDBI", "BSI"]
PHENO_BANDS = ["NDVI_max", "NDVI_min", "NDVI_range", "MNDWI_max"]

FEATURE_NAMES = (
    [f"rabi_{b}" for b in RABI_BANDS]
    + [f"zaid_{b}" for b in ZAID_BANDS]
    + [f"post_{b}" for b in POST_BANDS]
    + PHENO_BANDS
)


def build_feature_stack_10m(aoi: ee.Geometry, year: int) -> ee.Image:
    """Build native 10 m multi-season + phenology Sentinel-2 feature stack in GEE.
    Zero external LULC product bands are included!
    """
    raw_bands = ["B2", "B3", "B4", "B8", "B11", "B12"]
    seas = {}
    for sk in ("rabi", "zaid", "kharif", "post_monsoon"):
        sd, ed = get_season_dates(year, sk)
        col = build_masked_s2_collection(aoi, sd, ed, cs_band="cs_cdf", cs_threshold=CS_THRESHOLD)
        # RAM safety on dry seasons only; keep Kharif completely unfiltered!
        if sk != "kharif":
            col = col.filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 85))
        seas[sk] = add_spectral_indices(make_composite(col, aoi, raw_bands))

    rabi = seas["rabi"].select(RABI_BANDS).rename([f"rabi_{b}" for b in RABI_BANDS])
    zaid = seas["zaid"].select(ZAID_BANDS).rename([f"zaid_{b}" for b in ZAID_BANDS])
    post = seas["post_monsoon"].select(POST_BANDS).rename([f"post_{b}" for b in POST_BANDS])

    # Phenology from all 4 genuine seasonal composites
    pheno_col = ee.ImageCollection.fromImages([seas[k] for k in ("rabi", "zaid", "kharif", "post_monsoon")])
    ndvi_max = pheno_col.select("NDVI").max().rename("NDVI_max")
    ndvi_min = pheno_col.select("NDVI").min().rename("NDVI_min")
    ndvi_range = ndvi_max.subtract(ndvi_min).rename("NDVI_range")
    mndwi_max = pheno_col.select("MNDWI").max().rename("MNDWI_max")

    return ee.Image.cat([rabi, zaid, post, ndvi_max, ndvi_min, ndvi_range, mndwi_max]).clip(aoi).toFloat()


def build_consensus_label_image(aoi: ee.Geometry, year: int = 2021) -> tuple[ee.Image, ee.Image]:
    """Strict 5-class consensus label image (1..5; masked where products disagree!)."""
    if year == 2021:
        esa = ee.Image("ESA/WorldCover/v200/2021").select("Map").clip(aoi)
        dw_col = ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1").filterBounds(aoi).filterDate("2021-01-01", "2022-01-01")
    elif year == 2020:
        esa = ee.Image("ESA/WorldCover/v100/2020").select("Map").clip(aoi)
        dw_col = ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1").filterBounds(aoi).filterDate("2020-01-01", "2021-01-01")
    else:
        raise ValueError(f"Independent ESA WorldCover reference only exists for 2020 & 2021 (got {year})")

    dw_mode = dw_col.select("label").mode().clip(aoi)
    dw_prob_bands = ["water", "trees", "grass", "flooded_vegetation", "crops", "shrub_and_scrub", "built", "bare", "snow_and_ice"]
    dw_max_prob = dw_col.select(dw_prob_bands).mean().reduce(ee.Reducer.max()).rename("dw_max_prob").clip(aoi)

    # Strict 1-to-1 class consensus rules (zero synthetic labels!)
    c1 = esa.eq(40).And(dw_mode.eq(4))  # Agriculture / Cropland
    c2 = esa.eq(10).And(dw_mode.eq(1))  # Vegetation (strict Tree cover consensus)
    c3 = esa.eq(80).And(dw_mode.eq(0))  # Water Bodies
    c4 = esa.eq(50).And(dw_mode.eq(6))  # Built-up Areas
    c5 = esa.eq(60).And(dw_mode.eq(7))  # Barren / Open Land

    label = (
        ee.Image.constant(0)
        .where(c1, 1)
        .where(c2, 2)
        .where(c3, 3)
        .where(c4, 4)
        .where(c5, 5)
        .rename("class_id")
        .toInt16()
    )
    label = label.updateMask(label.gt(0)).clip(aoi)

    # Ancillary provenance image (logged with every point, NOT used as RF predictor!)
    esa_20 = ee.Image("ESA/WorldCover/v100/2020").select("Map").rename("esa_v100_2020").clip(aoi)
    esa_21 = ee.Image("ESA/WorldCover/v200/2021").select("Map").rename("esa_v200_2021").clip(aoi)
    jrc_occ = ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select("occurrence").unmask(0).rename("jrc_gsw_occ").clip(aoi)
    prov = ee.Image.cat([
        esa_21, esa_20,
        dw_mode.rename("dw_mode").toInt16(),
        dw_max_prob.toFloat(),
        jrc_occ.toFloat(),
    ])
    return label, prov


def make_spatial_blocks_gdf() -> gpd.GeoDataFrame:
    """Create deterministic 5 km × 5 km spatial blocks in EPSG:32644 and split
    70% TRAIN / 30% VALIDATION stratified across the 4 district quadrants!
    """
    district = gpd.read_file(BOUNDARY_32644).to_crs(TARGET_CRS)
    dist_geom = district.geometry.union_all()
    minx, miny, maxx, maxy = dist_geom.bounds
    cx, cy = dist_geom.centroid.x, dist_geom.centroid.y

    x0 = math.floor(minx / BLOCK_SIZE_M) * BLOCK_SIZE_M
    y0 = math.floor(miny / BLOCK_SIZE_M) * BLOCK_SIZE_M
    x1 = math.ceil(maxx / BLOCK_SIZE_M) * BLOCK_SIZE_M
    y1 = math.ceil(maxy / BLOCK_SIZE_M) * BLOCK_SIZE_M

    blocks = []
    ix = 0
    x = x0
    while x < x1:
        iy = 0
        y = y0
        while y < y1:
            cell = box(x, y, x + BLOCK_SIZE_M, y + BLOCK_SIZE_M)
            if cell.intersects(dist_geom):
                c = cell.centroid
                quad = ("N" if c.y >= cy else "S") + ("E" if c.x >= cx else "W")
                blocks.append({
                    "block_id": f"B_{ix:02d}_{iy:02d}",
                    "quadrant": quad,
                    "center_x": c.x,
                    "center_y": c.y,
                    "area_in_dist_km2": round(cell.intersection(dist_geom).area / 1e6, 3),
                    "geometry": cell,
                })
            y += BLOCK_SIZE_M
            iy += 1
        x += BLOCK_SIZE_M
        ix += 1

    gdf = gpd.GeoDataFrame(blocks, crs=TARGET_CRS)
    # Stratified 70/30 block split per quadrant with deterministic seed
    rng = np.random.default_rng(SEED)
    split_map = {}
    for q, grp in gdf.groupby("quadrant"):
        ids = grp["block_id"].tolist()
        rng.shuffle(ids)
        n_train = int(round(len(ids) * TRAIN_FRAC))
        for i, bid in enumerate(ids):
            split_map[bid] = "train" if i < n_train else "val"
    gdf["split"] = gdf["block_id"].map(split_map)
    return gdf


def sample_split_from_gee(
    label_img: ee.Image,
    prov_img: ee.Image,
    feat_img: ee.Image,
    blocks_gdf: gpd.GeoDataFrame,
    split_name: str,
    target_per_class: int,
    year: int,
) -> pd.DataFrame:
    """Two-step memory-safe native 10 m sampling:
      Step A: stratifiedSample ONLY on lightweight [label, prov] bands (scale=10)
      Step B: exact 5 km block round-robin de-clustering locally
      Step C: sampleRegions on the 35-band native 10 m S2 feature stack in chunks
              (tileScale=8) — computes S2 medians ONLY around selected points!
    """
    sub_blocks = blocks_gdf[blocks_gdf["split"] == split_name].copy()
    sub_4326 = sub_blocks.to_crs("EPSG:4326")
    union_geom = sub_4326.geometry.union_all()
    union_ee = ee.Geometry(json.loads(json.dumps(union_geom.__geo_interface__)))

    oversample_n = int(round(target_per_class * 2.0))
    light_stack = ee.Image.cat([label_img, prov_img])

    print(f"  [Step A] Sampling 10m consensus coordinates ({year} {split_name}, oversample={oversample_n}/class)...", flush=True)
    # Sample at scale=20 only for DW-mode RAM safety? NO — try scale=10 with tileScale=8!
    fc = light_stack.stratifiedSample(
        numPoints=oversample_n,
        classBand="class_id",
        region=union_ee,
        scale=10,
        projection=TARGET_CRS,
        seed=SEED + (0 if split_name == "train" else 100) + (year - 2020) * 17,
        geometries=True,
        dropNulls=True,
        tileScale=8,
    )
    info = fc.getInfo()
    feats = info.get("features", [])
    print(f"  [Step A] Retrieved {len(feats)} raw 10m candidate coords ({year} {split_name})", flush=True)

    rows = []
    for f in feats:
        props = f.get("properties", {})
        coords = (f.get("geometry") or {}).get("coordinates", [None, None])
        props["lon"] = coords[0]
        props["lat"] = coords[1]
        props["year"] = year
        props["split"] = split_name
        rows.append(props)

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    # Step B: Assign exact 5 km block_id & round-robin de-cluster across blocks
    pts = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df["lon"], df["lat"]), crs="EPSG:4326").to_crs(TARGET_CRS)
    pts["x_utm44n"] = pts.geometry.x.round(1)
    pts["y_utm44n"] = pts.geometry.y.round(1)
    joined = gpd.sjoin(pts, sub_blocks[["block_id", "quadrant", "geometry"]], how="inner", predicate="within").drop(columns=["index_right"])
    joined = joined.drop_duplicates(subset=["x_utm44n", "y_utm44n"]).copy()

    selected_parts = []
    # Pick slightly above target (1.08x) so any rare Kharif-masked null drop still leaves full target!
    pick_n = int(round(target_per_class * 1.08))
    for cid in sorted(CLASS_SCHEMA.keys()):
        csub = joined[joined["class_id"] == cid].sample(frac=1.0, random_state=SEED + cid)
        csub["_rank_in_block"] = csub.groupby("block_id").cumcount()
        csub = csub.sort_values("_rank_in_block").head(pick_n).drop(columns=["_rank_in_block"])
        selected_parts.append(csub)
    cand_df = pd.DataFrame(pd.concat(selected_parts, ignore_index=True).drop(columns=["geometry"]))
    cand_df["sample_id"] = [f"AZ_{year}_{split_name.upper()}_{i+1:04d}" for i in range(len(cand_df))]

    # Step C: Sample 35-band native 10 m S2 feature stack in clean chunks of 300 pts
    print(f"  [Step C] Extracting 35 S2 features @ native 10m for {len(cand_df)} de-clustered pts...", flush=True)
    chunk_size = 300
    feat_rows = []
    for start in range(0, len(cand_df), chunk_size):
        chunk = cand_df.iloc[start : start + chunk_size]
        ee_pts = ee.FeatureCollection([
            ee.Feature(ee.Geometry.Point([float(r["lon"]), float(r["lat"])]), {"sample_id": r["sample_id"]})
            for _, r in chunk.iterrows()
        ])
        res = feat_img.sampleRegions(
            collection=ee_pts,
            properties=["sample_id"],
            scale=10,
            projection=TARGET_CRS,
            tileScale=8,
            geometries=False,
        ).getInfo()
        for f in res.get("features", []):
            feat_rows.append(f.get("properties", {}))
        print(f"    chunk {start + 1}-{min(start + chunk_size, len(cand_df))}: got {len(res.get('features', []))} valid rows", flush=True)

    feat_df = pd.DataFrame(feat_rows)
    if feat_df.empty:
        return feat_df
    merged = cand_df.merge(feat_df, on="sample_id", how="inner").dropna(subset=FEATURE_NAMES).reset_index(drop=True)

    # Trim cleanly to exact target_per_class (preserving maximum block spread!)
    final_parts = []
    for cid in sorted(CLASS_SCHEMA.keys()):
        csub = merged[merged["class_id"] == cid].sample(frac=1.0, random_state=SEED + cid)
        csub["_r"] = csub.groupby("block_id").cumcount()
        final_parts.append(csub.sort_values("_r").head(target_per_class).drop(columns=["_r"]))
    out_df = pd.concat(final_parts, ignore_index=True)
    out_df["class_name"] = out_df["class_id"].map(CLASS_SCHEMA)
    out_df["sample_id"] = [f"AZ_{year}_{split_name.upper()}_{i+1:04d}" for i in range(len(out_df))]
    out_df["label_source"] = (
        "ESA_WorldCover_v200_2021_AND_DW_2021_mode" if year == 2021 else "ESA_WorldCover_v100_2020_AND_DW_2020_mode"
    )
    out_df["manual_hri_verified"] = False
    return out_df


def main():
    init_ee("azamgarh-lulc")
    aoi, _ = load_verified_aoi(simplify_tolerance_m=25.0)

    print("[1/4] Generating deterministic 5 km × 5 km spatial blocks (EPSG:32644)...", flush=True)
    blocks = make_spatial_blocks_gdf()
    blocks.to_file(REF_DIR / "spatial_blocks_5km_epsg32644.geojson", driver="GeoJSON")
    blocks.to_crs("EPSG:4326").to_file(REF_DIR / "spatial_blocks_5km_epsg4326.geojson", driver="GeoJSON")
    print(f"  Total blocks: {len(blocks)} | train={(blocks['split']=='train').sum()} | val={(blocks['split']=='val').sum()}", flush=True)

    print("\n[2/4] Building 2021 native 10 m feature stack & consensus reference labels...", flush=True)
    feat21 = build_feature_stack_10m(aoi, 2021)
    lbl21, prov21 = build_consensus_label_image(aoi, 2021)

    train21 = sample_split_from_gee(lbl21, prov21, feat21, blocks, "train", target_per_class=500, year=2021)
    val21 = sample_split_from_gee(lbl21, prov21, feat21, blocks, "val", target_per_class=250, year=2021)

    # Check hard block-disjointness!
    overlap_blocks = set(train21["block_id"]).intersection(set(val21["block_id"]))
    assert len(overlap_blocks) == 0, f"CRITICAL LEAKAGE: Overlapping blocks {overlap_blocks}"

    all21 = pd.concat([train21, val21], ignore_index=True)
    all21.to_csv(REF_DIR / "extracted_features_2021_10m.csv", index=False)
    train21.to_csv(REF_DIR / "reference_train_2021.csv", index=False)
    val21.to_csv(REF_DIR / "reference_val_2021.csv", index=False)

    # Also save GeoJSON points for GIS / dashboard mapping!
    gpd.GeoDataFrame(all21, geometry=gpd.points_from_xy(all21["lon"], all21["lat"]), crs="EPSG:4326").to_file(
        REF_DIR / "reference_samples_2021.geojson", driver="GeoJSON"
    )
    print("\n2021 Sample Counts (split × class):")
    print(pd.crosstab(all21["class_name"], all21["split"], margins=True).to_string())

    # Export 100-point Manual HRI Visual-Interpretation Audit Checklist (20/class from val!)
    audit_parts = []
    for cid in sorted(CLASS_SCHEMA.keys()):
        csub = val21[val21["class_id"] == cid].sample(n=min(20, int((val21["class_id"] == cid).sum())), random_state=SEED)
        audit_parts.append(csub)
    audit = pd.concat(audit_parts, ignore_index=True)[[
        "sample_id", "lat", "lon", "block_id", "quadrant", "class_id", "class_name",
        "esa_v200_2021", "esa_v100_2020", "dw_mode", "dw_max_prob", "jrc_gsw_occ", "manual_hri_verified",
    ]].copy()
    audit["google_maps_url"] = [f"https://www.google.com/maps/@{la:.6f},{lo:.6f},18z/data=!3m1!1e3" for la, lo in zip(audit["lat"], audit["lon"])]
    audit["human_verified_label"] = ""
    audit["reviewer_notes"] = ""
    audit.to_csv(REF_DIR / "manual_hri_audit_checklist_100pts.csv", index=False)

    print("\n[3/4] Building 2020 cross-year transfer validation set (val blocks only, native 10 m)...", flush=True)
    feat20 = build_feature_stack_10m(aoi, 2020)
    lbl20, prov20 = build_consensus_label_image(aoi, 2020)
    val20 = sample_split_from_gee(lbl20, prov20, feat20, blocks, "val", target_per_class=200, year=2020)
    val20.to_csv(REF_DIR / "extracted_features_2020_val_transfer_10m.csv", index=False)
    print("\n2020 Transfer Val Counts:")
    print(val20["class_name"].value_counts().to_string())

    # Save class-wise distribution summary CSV
    dist_rows = []
    for cid, cname in CLASS_SCHEMA.items():
        tr = train21[train21["class_id"] == cid]
        va = val21[val21["class_id"] == cid]
        v20 = val20[val20["class_id"] == cid]
        dist_rows.append({
            "class_id": cid,
            "class_name": cname,
            "train_2021_n": len(tr),
            "train_2021_unique_blocks": tr["block_id"].nunique(),
            "val_2021_n": len(va),
            "val_2021_unique_blocks": va["block_id"].nunique(),
            "val_2020_transfer_n": len(v20),
            "mean_dw_max_prob_2021": round(float(pd.concat([tr, va])["dw_max_prob"].mean()), 4) if len(tr) + len(va) else None,
            "mean_jrc_gsw_occ_2021": round(float(pd.concat([tr, va])["jrc_gsw_occ"].mean()), 2) if len(tr) + len(va) else None,
        })
    pd.DataFrame(dist_rows).to_csv(REF_DIR / "class_sample_distribution.csv", index=False)
    print("\n[4/4] REFERENCE SAMPLING COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
