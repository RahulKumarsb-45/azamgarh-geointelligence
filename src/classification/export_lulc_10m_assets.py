"""
Phase 6: Submit & Monitor 8 True Native 10 m LULC + Confidence GEE Batch Exports
(2019-2026) into `projects/azamgarh-lulc/assets/lulc_10m/`.

EXACT SCIENTIFIC CONTROLS:
- Baseline model: Phase 4 tuned Random Forest (300 trees, variablesPerSplit=6,
  minLeafPopulation=1, seed=42) trained on `reference_train_2021.csv` (n=2,500).
- Native 10 m resolution in EPSG:32644:
    crsTransform = [10, 0, 666400, 0, -10, 2922800]
    dimensions   = [8010, 8570]
- Bands exported (both uint8, LZW-compact in GEE, exact pyramidingPolicy):
    1. `lulc`     (1=Agri, 2=Veg, 3=Water, 4=Built-up, 5=Barren; 0=NoData)
    2. `conf_pct` (max RF class probability * 100, 0..100; 0=NoData)
- Strict NoData preservation: masked pixels remain 0 (NEVER fabricated!).
- 2026 explicitly capped at `< 2026-12-24` (latest real scene `2026-12-23` UTC).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import ee
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from classification.build_reference_samples import (  # noqa: E402
    CS_THRESHOLD,
    FEATURE_NAMES,
    SEED,
    build_feature_stack_10m,
)
from preprocessing.gee_composites import TARGET_CRS, init_ee, load_verified_aoi  # noqa: E402

ASSET_FOLDER = "projects/azamgarh-lulc/assets/lulc_10m"
REF_TRAIN = ROOT / "data" / "reference_samples" / "reference_train_2021.csv"
MOD_CFG = ROOT / "data" / "models" / "rf_model_config.json"
TBL_DIR = ROOT / "data" / "outputs" / "tables"
TBL_DIR.mkdir(parents=True, exist_ok=True)

# Exact 10x nested grid matching Phase 3 `801x857 @ 100m` grid pixel-for-pixel!
TRANSFORM_10M = [10.0, 0.0, 666400.0, 0.0, -10.0, 2922800.0]
DIMS_10M = [8010, 8570]

DRIFT_META = {
    2019: ("HIGH_DRIFT", 0.4876, "NO", "2019-12-30"),
    2020: ("LOW_DRIFT", 0.0469, "NO", "2020-12-31"),
    2021: ("BASELINE", 0.0053, "NO", "2021-12-31"),
    2022: ("HIGH_DRIFT", 0.2767, "NO", "2022-12-31"),
    2023: ("MODERATE_DRIFT", 0.1355, "NO", "2023-12-31"),
    2024: ("MODERATE_DRIFT", 0.1405, "NO", "2024-12-30"),
    2025: ("LOW_DRIFT", 0.0663, "NO", "2025-12-30"),
    2026: ("LOW_DRIFT", 0.0824, "YES", "2026-12-23"),
}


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


def main():
    init_ee("azamgarh-lulc")
    ensure_folder(ASSET_FOLDER)

    aoi, _ = load_verified_aoi(simplify_tolerance_m=25.0)
    cfg = json.loads(MOD_CFG.read_text(encoding="utf-8"))
    gp = cfg["gee_smile_rf_params"]

    print(f"Training GEE smileRandomForest: {gp}", flush=True)
    tr = pd.read_csv(REF_TRAIN).dropna(subset=FEATURE_NAMES)
    tr_fc = ee.FeatureCollection([
        ee.Feature(
            ee.Geometry.Point([float(r["lon"]), float(r["lat"])]),
            {**{c: float(r[c]) for c in FEATURE_NAMES}, "class_id": int(r["class_id"])},
        )
        for _, r in tr.iterrows()
    ])

    clf_class = ee.Classifier.smileRandomForest(
        numberOfTrees=gp["numberOfTrees"],
        variablesPerSplit=gp["variablesPerSplit"],
        minLeafPopulation=gp["minLeafPopulation"],
        seed=gp["seed"],
    ).train(tr_fc, "class_id", FEATURE_NAMES)

    clf_prob = ee.Classifier.smileRandomForest(
        numberOfTrees=gp["numberOfTrees"],
        variablesPerSplit=gp["variablesPerSplit"],
        minLeafPopulation=gp["minLeafPopulation"],
        seed=gp["seed"],
    ).setOutputMode("MULTIPROBABILITY").train(tr_fc, "class_id", FEATURE_NAMES)

    tasks = {}
    for yr in range(2019, 2027):
        asset_id = f"{ASSET_FOLDER}/azamgarh_lulc_{yr}_10m"
        if asset_exists(asset_id):
            print(f"  [SKIP] Asset already exists: {asset_id}", flush=True)
            continue

        drift_flag, ks_val, partial, cutoff = DRIFT_META[yr]
        feat_img = build_feature_stack_10m(aoi, yr)
        # Strict NoData mask: require all 3 dry/post primary seasons to have genuine observations!
        valid_mask = (
            feat_img.select("rabi_B4").mask()
            .And(feat_img.select("zaid_B4").mask())
            .And(feat_img.select("post_B4").mask())
            .And(feat_img.select("NDVI_min").mask())
        )
        feat_clean = feat_img.updateMask(valid_mask)

        lulc = feat_clean.classify(clf_class).rename("lulc").toUint8()
        # MULTIPROBABILITY outputs 1D array of 5 class probabilities per pixel
        max_prob = (
            feat_clean.classify(clf_prob)
            .arrayReduce(ee.Reducer.max(), [0])
            .arrayGet([0])
            .multiply(100.0)
            .round()
            .clamp(0, 100)
            .rename("conf_pct")
            .toUint8()
        )
        out_img = ee.Image.cat([lulc, max_prob]).unmask(0).clip(aoi).set({
            "project": "AZAMGARH GEOINTELLIGENCE",
            "year": yr,
            "resolution_m": 10,
            "crs": TARGET_CRS,
            "cs_cdf_threshold": CS_THRESHOLD,
            "rf_trees": gp["numberOfTrees"],
            "drift_flag_vs_2021": drift_flag,
            "drift_ks_vs_2021": ks_val,
            "partial_year": partial,
            "acquisition_cutoff_utc": cutoff,
            "nodata_value": 0,
            "reference_caveat": "Trained on 2021 ESA v200 AND DW consensus (NOT field GPS)",
        })

        task = ee.batch.Export.image.toAsset(
            image=out_img,
            description=f"azamgarh_lulc_{yr}_10m",
            assetId=asset_id,
            region=aoi,
            crs=TARGET_CRS,
            crsTransform=TRANSFORM_10M,
            maxPixels=1e10,
            pyramidingPolicy={"lulc": "mode", "conf_pct": "mean"},
        )
        task.start()
        tasks[yr] = task
        print(f"  [STARTED] {yr} -> {asset_id} (task_id={task.id})", flush=True)

    # Save task manifest
    manifest = [{"year": yr, "task_id": t.id, "asset_id": f"{ASSET_FOLDER}/azamgarh_lulc_{yr}_10m"} for yr, t in tasks.items()]
    (TBL_DIR / "gee_10m_export_tasks.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    if not tasks:
        print("All 8 assets already exist!", flush=True)
        return

    print(f"\nMonitoring {len(tasks)} parallel native 10 m GEE batch exports...", flush=True)
    while True:
        statuses = {}
        done = 0
        failed = []
        for yr, t in sorted(tasks.items()):
            st = t.status()
            state = st.get("state", "UNKNOWN")
            statuses[yr] = state
            if state in ("COMPLETED", "FAILED", "CANCELLED"):
                done += 1
                if state != "COMPLETED":
                    failed.append((yr, state, st.get("error_message", "")))
        print("  STATUS:", " | ".join(f"{y}:{s}" for y, s in statuses.items()), flush=True)
        if done == len(tasks):
            if failed:
                print("FAILURES:", failed, flush=True)
                sys.exit(1)
            print("\nALL 8 NATIVE 10 m GEE LULC ASSETS COMPLETED SUCCESSFULLY!", flush=True)
            break
        time.sleep(25)


if __name__ == "__main__":
    main()
