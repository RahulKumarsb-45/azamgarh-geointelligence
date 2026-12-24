"""
Phase 7: Independent Water-Body Verification (MNDWI + JRC GSW + Dynamic World),
Verified Filtered 10 m Change Detection (Transition Matrices + Gain/Loss/Swap),
and Purvanchal Expressway Corridor Buffer Analysis (OSM Verified Centerline).

STRICT RULES:
- Never overwrites Phase 6 raw assets.
- Never forces agreement between independent water datasets.
- Never claims causation from spatial expressway association alone.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import ee
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from preprocessing.gee_composites import TARGET_CRS, init_ee, load_verified_aoi  # noqa: E402

RAW_FOLDER = "projects/azamgarh-lulc/assets/lulc_10m"
FILT_FOLDER = "projects/azamgarh-lulc/assets/lulc_filtered_10m"
VER_DIR = ROOT / "data" / "boundaries" / "verified_boundary_files"
IDX_DIR = ROOT / "data" / "processed" / "indices"
P7_DIR = ROOT / "data" / "phase7"
CHG_DIR = ROOT / "data" / "outputs" / "change_maps"
P7_DIR.mkdir(parents=True, exist_ok=True)
CHG_DIR.mkdir(parents=True, exist_ok=True)

CLASS_SCHEMA = {
    1: "Agriculture / Cropland",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up Areas",
    5: "Barren / Open Land",
}
YEARS = list(range(2019, 2027))
GRID_50M = {"crs": TARGET_CRS, "crs_transform": [50.0, 0.0, 666400.0, 0.0, -50.0, 2922800.0], "dimensions": [1602, 1714]}


def verify_water_bodies(aoi: ee.Geometry):
    """Cross-check Water Body area (2019-2026) against 3 INDEPENDENT sources:
       1. Local Phase 3 Sentinel-2 MNDWI (>0.0, >0.10) & MNDWI_max (>0.0, >0.15)
       2. Google Dynamic World V1 annual `water` mode (10 m, live GEE!)
       3. JRC Global Surface Water v1.4 occurrence & seasonality (permanent vs seasonal vs ephemeral sandbars!)
    """
    print("\n[1/3] Running independent Water-Body verification (MNDWI + Dynamic World + JRC GSW)...", flush=True)

    # 1. Local MNDWI from Phase 3 aligned 100 m index GeoTIFFs (each px = 0.01 km2)
    mndwi_map = {}
    for yr in YEARS:
        p = IDX_DIR / f"azamgarh_indices_{yr}_100m_aligned.tif"
        with rasterio.open(p) as ds:
            mndwi = ds.read(3).astype(np.float32)       # annual balanced median MNDWI
            mndwi_max = ds.read(9).astype(np.float32)   # seasonal max MNDWI
            valid = (mndwi != -9999.0) & np.isfinite(mndwi)
            px_km2 = (abs(ds.transform.a) * abs(ds.transform.e)) / 1e6
            mndwi_map[yr] = {
                "mndwi_med_gt0_km2": round(float((mndwi[valid] > 0.0).sum()) * px_km2, 2),
                "mndwi_med_gt01_km2": round(float((mndwi[valid] > 0.10).sum()) * px_km2, 2),
                "mndwi_max_gt0_km2": round(float((mndwi_max[valid] > 0.0).sum()) * px_km2, 2),
                "mndwi_max_gt015_km2": round(float((mndwi_max[valid] > 0.15).sum()) * px_km2, 2),
            }

    # 2. Live GEE Dynamic World V1 water area (2019-2026, scale=30 for fast district check!)
    filt_area = pd.read_csv(P7_DIR / "filtered_area_stats_long_10m.csv")
    raw_area = pd.read_csv(ROOT / "data" / "outputs" / "tables" / "lulc_area_statistics_2019_2026_10m.csv")

    wrows = []
    for yr in YEARS:
        sd, ed = f"{yr}-01-01", f"{yr+1}-01-01"
        dw_col = ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1").filterBounds(aoi).filterDate(sd, ed)
        dw_n = int(dw_col.size().getInfo())
        # Annual mode == 0 (water) AND post-monsoon mode (Oct-Dec) == 0 (water)
        dw_water = dw_col.select("label").mode().eq(0).rename("w").multiply(ee.Image.pixelArea()).clip(aoi)
        dw_area_m2 = dw_water.reduceRegion(ee.Reducer.sum(), aoi, scale=30, crs=TARGET_CRS, maxPixels=1e9, tileScale=8).getInfo().get("w", 0) or 0
        # Also Dry-season (Jan-May) permanent water vs Post-monsoon (Oct-Dec) DW water!
        dw_dry_m2 = (
            dw_col.filterDate(f"{yr}-01-01", f"{yr}-06-01").select("label").mode().eq(0)
            .multiply(ee.Image.pixelArea()).clip(aoi)
            .reduceRegion(ee.Reducer.sum(), aoi, scale=30, crs=TARGET_CRS, maxPixels=1e9, tileScale=8).getInfo().get("label", 0) or 0
        )

        rw = float(raw_area[(raw_area["year"] == yr) & (raw_area["class_id"] == 3)]["area_km2"].iloc[0])
        fw = float(filt_area[(filt_area["year"] == yr) & (filt_area["class_id"] == 3)]["filtered_km2"].iloc[0])
        wrows.append({
            "year": yr,
            "rf_raw_water_km2": round(rw, 2),
            "rf_filt_water_km2": round(fw, 2),
            "dw_scenes": dw_n,
            "dw_annual_mode_water_km2": round(float(dw_area_m2) / 1e6, 2),
            "dw_dry_season_water_km2": round(float(dw_dry_m2) / 1e6, 2),
            **mndwi_map[yr],
        })
        print(f"  {yr}: RF_raw={rw:.1f} | RF_filt={fw:.1f} | DW_ann={dw_area_m2/1e6:.1f} | MNDWI>0={mndwi_map[yr]['mndwi_med_gt0_km2']:.1f} | MNDWI_max>0={mndwi_map[yr]['mndwi_max_gt0_km2']:.1f} km2", flush=True)

    pd.DataFrame(wrows).to_csv(P7_DIR / "water_body_verification_2019_2026.csv", index=False)

    # 3. JRC Global Surface Water v1.4 regime breakdown (permanent vs seasonal vs ephemeral sandbar/floodplain)
    jrc = ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select("occurrence").unmask(0).clip(aoi)
    jrc_cat = (
        ee.Image.constant(0)
        .where(jrc.gte(80), 3)                                # Permanent (>=80% occ)
        .where(jrc.gte(20).And(jrc.lt(80)), 2)                # Seasonal inundation (20-79%)
        .where(jrc.gt(0).And(jrc.lt(20)), 1)                  # Ephemeral / floodplain / sandbar (1-19%)
        .rename("jrc_cat")
    )
    jh = jrc_cat.reduceRegion(ee.Reducer.frequencyHistogram(), aoi, scale=30, crs=TARGET_CRS, maxPixels=1e9, tileScale=8).getInfo().get("jrc_cat", {})
    px_km2_30 = 900.0 / 1e6
    jrc_labels = {
        3: "Permanent Water (JRC occ 80-100%)",
        2: "Seasonal Inundation (JRC occ 20-79%)",
        1: "Ephemeral Floodplain / Sandbar (JRC occ 1-19%)",
        0: "Non-Water (JRC occ 0%)",
    }
    jrows = [{"jrc_code": k, "regime": jrc_labels[k], "area_km2": round(float(jh.get(str(k), 0)) * px_km2_30, 2)} for k in (3, 2, 1, 0)]
    jdf = pd.DataFrame(jrows)
    jdf.to_csv(P7_DIR / "jrc_water_regimes.csv", index=False)
    print("\nJRC GSW v1.4 Regimes (1984-2021 baseline):")
    print(jdf.to_string(index=False))

    # Cross-check RF 2019 vs 2025 water pixels against JRC occurrence!
    for yr in (2019, 2021, 2025, 2026):
        rfw = ee.Image(f"{FILT_FOLDER}/azamgarh_lulc_filt_{yr}_10m").select("lulc_filt").eq(3)
        st = jrc_cat.updateMask(rfw).reduceRegion(ee.Reducer.frequencyHistogram(), aoi, scale=30, crs=TARGET_CRS, maxPixels=1e9, tileScale=8).getInfo().get("jrc_cat", {})
        tot_w = sum(float(v) for v in st.values()) or 1.0
        print(
            f"  RF_filt Water {yr} broken down by JRC regime: "
            f"Perm={float(st.get('3',0))/tot_w*100:.1f}%, "
            f"Seas={float(st.get('2',0))/tot_w*100:.1f}%, "
            f"Ephem={float(st.get('1',0))/tot_w*100:.1f}%, "
            f"JRC=0%={float(st.get('0',0))/tot_w*100:.1f}%"
        )


def compute_verified_transitions(aoi: ee.Geometry):
    """Compute exact native 10 m filtered transition matrices + Gain/Loss/Swap + change map GeoTIFF."""
    print("\n[2/3] Computing filtered 10 m transition matrices, net gain/loss & change map...", flush=True)
    px_km2 = 100.0 / 1e6
    key_pairs = [(y, y + 1) for y in range(2019, 2026)] + [(2020, 2025), (2020, 2026), (2021, 2025), (2019, 2026)]
    all_trans = []
    flip_summary = []

    for y1, y2 in key_pairs:
        i1 = ee.Image(f"{FILT_FOLDER}/azamgarh_lulc_filt_{y1}_10m").select("lulc_filt")
        i2 = ee.Image(f"{FILT_FOLDER}/azamgarh_lulc_filt_{y2}_10m").select("lulc_filt")
        code = i1.multiply(10).add(i2).updateMask(i1.gt(0).And(i2.gt(0))).clip(aoi).rename("code")
        hist = code.reduceRegion(ee.Reducer.frequencyHistogram(), aoi, scale=10, crs=TARGET_CRS, maxPixels=1e10, tileScale=8).getInfo().get("code", {})
        mat = np.zeros((5, 5), dtype=float)
        for k, v in hist.items():
            c = int(float(k))
            c1, c2 = c // 10, c % 10
            if 1 <= c1 <= 5 and 1 <= c2 <= 5:
                km2 = float(v) * px_km2
                mat[c1 - 1, c2 - 1] = km2
                all_trans.append({
                    "pair": f"{y1}->{y2}",
                    "from_year": y1,
                    "to_year": y2,
                    "from_class_id": c1,
                    "to_class_id": c2,
                    "from_class": CLASS_SCHEMA[c1],
                    "to_class": CLASS_SCHEMA[c2],
                    "area_km2": round(km2, 3),
                })

        # Save wide 5x5 CSV for key spans!
        if (y1, y2) in ((2020, 2025), (2020, 2026), (2021, 2025), (2019, 2026)):
            mdf = pd.DataFrame(
                np.round(mat, 3),
                index=[f"From_{i}_{CLASS_SCHEMA[i].split()[0]}" for i in range(1, 6)],
                columns=[f"To_{i}_{CLASS_SCHEMA[i].split()[0]}" for i in range(1, 6)],
            )
            mdf.to_csv(P7_DIR / f"transition_matrix_filt_{y1}_{y2}_km2.csv")

            # Pontius Gain/Loss/Net/Swap table
            gl_rows = []
            for i in range(5):
                start_a = mat[i].sum()
                end_a = mat[:, i].sum()
                pers = mat[i, i]
                loss = start_a - pers
                gain = end_a - pers
                net = end_a - start_a
                total_ch = gain + loss
                swap = 2.0 * min(gain, loss)
                gl_rows.append({
                    "class_id": i + 1,
                    "class_name": CLASS_SCHEMA[i + 1],
                    f"area_{y1}_km2": round(start_a, 2),
                    f"area_{y2}_km2": round(end_a, 2),
                    "persistence_km2": round(pers, 2),
                    "loss_km2": round(loss, 2),
                    "gain_km2": round(gain, 2),
                    "net_change_km2": round(net, 2),
                    "net_change_pct": round(net / start_a * 100.0, 2) if start_a else 0.0,
                    "swap_km2": round(swap, 2),
                    "total_change_km2": round(total_ch, 2),
                })
            pd.DataFrame(gl_rows).to_csv(P7_DIR / f"gain_loss_swap_{y1}_{y2}.csv", index=False)

        tot = mat.sum()
        chg = tot - np.trace(mat)
        flip_summary.append({
            "pair": f"{y1}->{y2}",
            "total_changed_km2": round(chg, 2),
            "change_pct": round(chg / tot * 100.0, 2) if tot else 0.0,
            "agri_to_built_km2": round(mat[0, 3], 2),
            "built_to_agri_unlikely_km2": round(mat[3, 0], 2),
            "barren_to_built_km2": round(mat[4, 3], 2),
            "agri_to_veg_km2": round(mat[0, 1], 2),
            "veg_to_agri_km2": round(mat[1, 0], 2),
            "built_water_flip_km2": round(mat[3, 2] + mat[2, 3], 2),
        })
        print(f"  {y1}->{y2}: changed={chg:.1f} km2 ({flip_summary[-1]['change_pct']}%) | Agri->Built={mat[0,3]:.1f} | Built->Agri={mat[3,0]:.1f} | Barren->Built={mat[4,3]:.1f}", flush=True)

    pd.DataFrame(all_trans).to_csv(P7_DIR / "filtered_transitions_long_10m.csv", index=False)
    pd.DataFrame(flip_summary).to_csv(P7_DIR / "filtered_flip_qc.csv", index=False)

    # Export clean 50 m categorical change map GeoTIFFs for 2020->2025 (primary LOW-DRIFT!) & 2020->2026*
    # Codes: 0=NoData, 1=Persist Agri, 2=Persist Veg, 3=Persist Water, 4=Persist Built, 5=Persist Barren,
    #        6=Agri->Built, 7=Barren->Built (expressway paving!), 8=Veg<->Agri, 9=Water Change, 10=Other Change
    for y1, y2 in ((2020, 2025), (2020, 2026)):
        i1 = ee.Image(f"{FILT_FOLDER}/azamgarh_lulc_filt_{y1}_10m").select("lulc_filt")
        i2 = ee.Image(f"{FILT_FOLDER}/azamgarh_lulc_filt_{y2}_10m").select("lulc_filt")
        chg_img = (
            ee.Image.constant(10)
            .where(i1.eq(1).And(i2.eq(1)), 1)
            .where(i1.eq(2).And(i2.eq(2)), 2)
            .where(i1.eq(3).And(i2.eq(3)), 3)
            .where(i1.eq(4).And(i2.eq(4)), 4)
            .where(i1.eq(5).And(i2.eq(5)), 5)
            .where(i1.eq(1).And(i2.eq(4)), 6)
            .where(i1.eq(5).And(i2.eq(4)), 7)
            .where((i1.eq(1).And(i2.eq(2))).Or(i1.eq(2).And(i2.eq(1))), 8)
            .where((i1.eq(3).And(i2.neq(3))).Or(i1.neq(3).And(i2.eq(3))), 9)
            .where(i1.eq(0).Or(i2.eq(0)), 0)
            .clip(aoi).toUint8().rename("change_code")
        )
        out_p = CHG_DIR / f"azamgarh_change_map_{y1}_{y2}_50m_aligned.tif"
        params = {"name": out_p.stem, "bands": ["change_code"], "crs": GRID_50M["crs"], "crs_transform": GRID_50M["crs_transform"], "dimensions": GRID_50M["dimensions"], "format": "GEO_TIFF"}
        url = chg_img.getDownloadURL(params)
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        tmp = out_p.with_suffix(".tmp.tif")
        tmp.write_bytes(r.content)
        with rasterio.open(tmp) as src:
            arr = src.read(1); prof = src.profile.copy()
            prof.update(compress="lzw", nodata=0, dtype="uint8")
            with rasterio.open(out_p, "w", **prof) as dst:
                dst.write(arr, 1)
        tmp.unlink(missing_ok=True)
        print(f"  Saved change map: {out_p.name}", flush=True)


def expressway_corridor_analysis():
    """Analyze native 10 m filtered LULC changes across Purvanchal Expressway
    disjoint metric buffer rings vs non-corridor district control (>5 km)!
    """
    print("\n[3/3] Running Purvanchal Expressway Corridor Buffer Analysis (native 10 m)...", flush=True)
    rings_path = VER_DIR / "purvanchal_corridor_rings_epsg4326.geojson"
    if not rings_path.exists():
        print("  WARNING: Expressway corridor rings not found yet — skipping.", flush=True)
        return
    rings = gpd.read_file(rings_path).to_crs("EPSG:4326")
    # Also load Gorakhpur Link 0-2 km separate ring? Include as extra row!
    i20 = ee.Image(f"{FILT_FOLDER}/azamgarh_lulc_filt_2020_10m").select("lulc_filt")
    i21 = ee.Image(f"{FILT_FOLDER}/azamgarh_lulc_filt_2021_10m").select("lulc_filt")
    i25 = ee.Image(f"{FILT_FOLDER}/azamgarh_lulc_filt_2025_10m").select("lulc_filt")
    i26 = ee.Image(f"{FILT_FOLDER}/azamgarh_lulc_filt_2026_10m").select("lulc_filt")
    px_km2 = 100.0 / 1e6

    rows = []
    for _, r in rings.iterrows():
        geom_ee = ee.Geometry(json.loads(json.dumps(r.geometry.__geo_interface__)))
        rid, rlbl = r["ring_id"], r["ring_label"]
        # Annual class areas in 2020, 2021, 2025, 2026
        yr_areas = {}
        for yr, im in ((2020, i20), (2021, i21), (2025, i25), (2026, i26)):
            h = im.reduceRegion(ee.Reducer.frequencyHistogram(), geom_ee, scale=10, crs=TARGET_CRS, maxPixels=1e10, tileScale=8).getInfo().get("lulc_filt", {})
            yr_areas[yr] = {cid: float(h.get(str(cid), 0)) * px_km2 for cid in range(1, 6)}

        # Key 2020->2025 transitions inside ring
        code = i20.multiply(10).add(i25).updateMask(i20.gt(0).And(i25.gt(0))).rename("c")
        th = code.reduceRegion(ee.Reducer.frequencyHistogram(), geom_ee, scale=10, crs=TARGET_CRS, maxPixels=1e10, tileScale=8).getInfo().get("c", {})
        agri_to_built = float(th.get("14", 0)) * px_km2
        barren_to_built = float(th.get("54", 0)) * px_km2
        built_to_agri = float(th.get("41", 0)) * px_km2
        tot20 = sum(yr_areas[2020].values()) or 1.0
        tot25 = sum(yr_areas[2025].values()) or 1.0

        rec = {
            "ring_id": rid,
            "ring_label": rlbl,
            "ring_area_km2": round(tot25, 2),
            "agri_2020_pct": round(yr_areas[2020][1] / tot20 * 100, 2),
            "agri_2025_pct": round(yr_areas[2025][1] / tot25 * 100, 2),
            "agri_net_change_km2": round(yr_areas[2025][1] - yr_areas[2020][1], 2),
            "veg_2020_pct": round(yr_areas[2020][2] / tot20 * 100, 2),
            "veg_2025_pct": round(yr_areas[2025][2] / tot25 * 100, 2),
            "water_2020_pct": round(yr_areas[2020][3] / tot20 * 100, 2),
            "water_2025_pct": round(yr_areas[2025][3] / tot25 * 100, 2),
            "built_2020_km2": round(yr_areas[2020][4], 2),
            "built_2021_km2": round(yr_areas[2021][4], 2),
            "built_2025_km2": round(yr_areas[2025][4], 2),
            "built_2026_km2": round(yr_areas[2026][4], 2),
            "built_2020_pct": round(yr_areas[2020][4] / tot20 * 100, 2),
            "built_2025_pct": round(yr_areas[2025][4] / tot25 * 100, 2),
            "built_2026_pct": round(yr_areas[2026][4] / tot25 * 100, 2),
            "built_net_delta_pp_20_25": round((yr_areas[2025][4] / tot25 - yr_areas[2020][4] / tot20) * 100, 2),
            "barren_2020_pct": round(yr_areas[2020][5] / tot20 * 100, 2),
            "barren_2025_pct": round(yr_areas[2025][5] / tot25 * 100, 2),
            "agri_to_built_20_25_km2": round(agri_to_built, 2),
            "agri_to_built_rate_pct": round(agri_to_built / tot20 * 100, 2),
            "barren_to_built_20_25_km2": round(barren_to_built, 2),
            "barren_to_built_rate_pct": round(barren_to_built / tot20 * 100, 2),
            "built_to_agri_20_25_km2": round(built_to_agri, 2),
        }
        rows.append(rec)
        print(f"  {rlbl}: Built 2020={rec['built_2020_pct']}% -> 2025={rec['built_2025_pct']}% (Δ={rec['built_net_delta_pp_20_25']:+.2f} pp) | Barren->Built={rec['barren_to_built_rate_pct']:.2f}% | Agri->Built={rec['agri_to_built_rate_pct']:.2f}%", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(P7_DIR / "purvanchal_expressway_buffer_analysis_10m.csv", index=False)


def main():
    init_ee("azamgarh-lulc")
    aoi, _ = load_verified_aoi(simplify_tolerance_m=25.0)
    verify_water_bodies(aoi)
    compute_verified_transitions(aoi)
    expressway_corridor_analysis()
    print("\nPHASE 7 ANALYSIS COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
