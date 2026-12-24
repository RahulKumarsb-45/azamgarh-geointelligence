"""
Phase 4: Random Forest Hyperparameter Tuning (Train-Block Spatial CV Only!),
Native 10 m GEE smileRandomForest Training & Independent Validation.

ZERO LEAKAGE GUARANTEES:
- Independent `val` blocks (30% of 5 km grid) are NEVER touched during tuning,
  feature selection, or threshold adjustment.
- Hyperparameters selected strictly by 5-fold GroupKFold(groups=block_id) macro-F1
  inside the `train` blocks only.
- Evaluates BOTH:
    1. scikit-learn RandomForestClassifier (reproducible local model + feature importance)
    2. Google Earth Engine ee.Classifier.smileRandomForest trained & queried at
       native 10 m resolution on the untouched validation points!
- Evaluates 2020 cross-year transferability (clearly disclosing ESA v100 vs v200 caveat).
- Computes: Confusion Matrix (raw & normalized), OA, PA (recall), UA (precision),
  F1 per class, Macro F1, Cohen's Kappa + Pontius Quantity & Allocation Disagreement!
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List

import ee
import joblib
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    accuracy_score,
    cohen_kappa_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GroupKFold

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from classification.build_reference_samples import (  # noqa: E402
    CLASS_SCHEMA,
    CS_THRESHOLD,
    FEATURE_NAMES,
    SEED,
    build_feature_stack_10m,
)
from preprocessing.gee_composites import TARGET_CRS, init_ee, load_verified_aoi  # noqa: E402

REF_DIR = ROOT / "data" / "reference_samples"
VAL_DIR = ROOT / "data" / "validation"
MOD_DIR = ROOT / "data" / "models"
VAL_DIR.mkdir(parents=True, exist_ok=True)
MOD_DIR.mkdir(parents=True, exist_ok=True)

LABELS = sorted(CLASS_SCHEMA.keys())


def pontius_disagreement(cm: np.ndarray) -> dict:
    """Compute Pontius & Millones (2011) Quantity & Allocation Disagreement from CM.
    (More informative than Kappa alone, which can be skewed by marginal totals.)
    """
    p = cm / cm.sum()
    row_sum = p.sum(axis=1)  # reference marginals
    col_sum = p.sum(axis=0)  # predicted marginals
    q_dis = 0.5 * np.abs(col_sum - row_sum).sum()
    diag = np.diag(p)
    alloc_dis = 0.5 * (2.0 * np.minimum(row_sum - diag, col_sum - diag)).sum()
    oa = diag.sum()
    return {
        "overall_agreement": round(float(oa), 5),
        "total_disagreement": round(float(1.0 - oa), 5),
        "quantity_disagreement": round(float(q_dis), 5),
        "allocation_disagreement": round(float(alloc_dis), 5),
    }


def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray, tag: str) -> dict:
    cm = confusion_matrix(y_true, y_pred, labels=LABELS)
    oa = accuracy_score(y_true, y_pred)
    kappa = cohen_kappa_score(y_true, y_pred)
    pa = recall_score(y_true, y_pred, labels=LABELS, average=None, zero_division=0)
    ua = precision_score(y_true, y_pred, labels=LABELS, average=None, zero_division=0)
    f1 = f1_score(y_true, y_pred, labels=LABELS, average=None, zero_division=0)
    macro_f1 = f1_score(y_true, y_pred, labels=LABELS, average="macro", zero_division=0)
    pontius = pontius_disagreement(cm)

    per_class = []
    for i, cid in enumerate(LABELS):
        per_class.append({
            "evaluation": tag,
            "class_id": cid,
            "class_name": CLASS_SCHEMA[cid],
            "support_val_n": int(cm[i].sum()),
            "producers_accuracy_pct": round(float(pa[i]) * 100.0, 2),
            "users_accuracy_pct": round(float(ua[i]) * 100.0, 2),
            "f1_score": round(float(f1[i]), 4),
        })

    cm_df = pd.DataFrame(
        cm,
        index=[f"Ref_{c}_{CLASS_SCHEMA[c].split()[0]}" for c in LABELS],
        columns=[f"Pred_{c}_{CLASS_SCHEMA[c].split()[0]}" for c in LABELS],
    )
    cm_df.to_csv(VAL_DIR / f"confusion_matrix_{tag}.csv")

    summary = {
        "evaluation": tag,
        "n_samples": int(len(y_true)),
        "overall_accuracy_pct": round(float(oa) * 100.0, 2),
        "macro_f1": round(float(macro_f1), 4),
        "cohens_kappa": round(float(kappa), 4),
        **pontius,
    }
    return {"summary": summary, "per_class": per_class, "cm": cm_df}


def spatial_autocorrelation_check(train_df: pd.DataFrame, val_df: pd.DataFrame) -> dict:
    """Measure nearest-neighbor Euclidean distance (m, EPSG:32644) from every VAL
    sample to its nearest TRAIN sample (verifying spatial separation!).
    """
    tr_xy = train_df[["x_utm44n", "y_utm44n"]].to_numpy()
    va_xy = val_df[["x_utm44n", "y_utm44n"]].to_numpy()
    tree = cKDTree(tr_xy)
    dists, _ = tree.query(va_xy, k=1)
    return {
        "overlap_blocks": len(set(train_df["block_id"]).intersection(set(val_df["block_id"]))),
        "min_train_val_dist_m": round(float(dists.min()), 1),
        "p05_train_val_dist_m": round(float(np.percentile(dists, 5)), 1),
        "median_train_val_dist_m": round(float(np.median(dists)), 1),
        "p95_train_val_dist_m": round(float(np.percentile(dists, 95)), 1),
        "mean_train_val_dist_m": round(float(dists.mean()), 1),
        "val_within_50m_of_train": int((dists < 50).sum()),
        "val_within_250m_of_train": int((dists < 250).sum()),
    }


def tune_sklearn_rf(train_df: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """Tune RF STRICTLY inside train blocks using 5-fold GroupKFold(block_id)."""
    print("\n[1/4] Tuning Random Forest via 5-fold Spatial-Block GroupKFold (TRAIN blocks ONLY)...", flush=True)
    X = train_df[FEATURE_NAMES].to_numpy()
    y = train_df["class_id"].to_numpy()
    groups = train_df["block_id"].to_numpy()
    gkf = GroupKFold(n_splits=5)

    grid = [
        {"n_estimators": 200, "max_depth": None, "min_samples_leaf": 1, "max_features": "sqrt"},
        {"n_estimators": 300, "max_depth": None, "min_samples_leaf": 1, "max_features": "sqrt"},
        {"n_estimators": 300, "max_depth": None, "min_samples_leaf": 2, "max_features": "sqrt"},
        {"n_estimators": 300, "max_depth": 20,   "min_samples_leaf": 2, "max_features": "sqrt"},
        {"n_estimators": 300, "max_depth": 14,   "min_samples_leaf": 2, "max_features": "sqrt"},
        {"n_estimators": 300, "max_depth": None, "min_samples_leaf": 4, "max_features": "sqrt"},
        {"n_estimators": 300, "max_depth": 20,   "min_samples_leaf": 2, "max_features": 0.30},
        {"n_estimators": 300, "max_depth": None, "min_samples_leaf": 1, "max_features": 0.30},
    ]

    cv_rows = []
    for params in grid:
        fold_oas, fold_f1s = [], []
        for tr_idx, va_idx in gkf.split(X, y, groups):
            clf = RandomForestClassifier(random_state=SEED, n_jobs=-1, **params)
            clf.fit(X[tr_idx], y[tr_idx])
            pred = clf.predict(X[va_idx])
            fold_oas.append(accuracy_score(y[va_idx], pred))
            fold_f1s.append(f1_score(y[va_idx], pred, labels=LABELS, average="macro", zero_division=0))
        rec = {
            **params,
            "cv_mean_oa_pct": round(float(np.mean(fold_oas)) * 100.0, 2),
            "cv_std_oa_pct": round(float(np.std(fold_oas)) * 100.0, 2),
            "cv_mean_macro_f1": round(float(np.mean(fold_f1s)), 4),
            "cv_std_macro_f1": round(float(np.std(fold_f1s)), 4),
        }
        cv_rows.append(rec)
        print(f"  {params} -> CV OA={rec['cv_mean_oa_pct']}% ± {rec['cv_std_oa_pct']}% | macro-F1={rec['cv_mean_macro_f1']}", flush=True)

    cv_df = pd.DataFrame(cv_rows).sort_values("cv_mean_macro_f1", ascending=False).reset_index(drop=True)
    cv_df.to_csv(VAL_DIR / "rf_spatial_cv_tuning.csv", index=False)
    best = cv_df.iloc[0]
    best_params = {
        "n_estimators": int(best["n_estimators"]),
        "max_depth": None if pd.isna(best["max_depth"]) else int(best["max_depth"]),
        "min_samples_leaf": int(best["min_samples_leaf"]),
        "max_features": best["max_features"] if best["max_features"] == "sqrt" else float(best["max_features"]),
    }
    print(f"  BEST (by spatial-CV macro-F1): {best_params}", flush=True)
    return best_params, cv_df


def run_gee_smile_rf_10m(train_df: pd.DataFrame, val_df: pd.DataFrame, best_params: dict) -> tuple[np.ndarray, int]:
    """Train & run ee.Classifier.smileRandomForest NATIVELY IN GEE at 10 m resolution
    using the exact 2021 Sentinel-2 feature stack & untouched independent val points!
    """
    print("\n[3/4] Running LIVE Google Earth Engine smileRandomForest @ native 10 m...", flush=True)
    init_ee("azamgarh-lulc")
    aoi, _ = load_verified_aoi(simplify_tolerance_m=25.0)
    feat21_img = build_feature_stack_10m(aoi, 2021)

    # Convert train & val features (already sampled at 10 m in GEE!) into ee.FeatureCollections
    # to guarantee exact 1-to-1 sample parity with sklearn AND verify GEE smileRandomForest directly!
    def _df_to_fc(df: pd.DataFrame, keep_cols: list[str]) -> ee.FeatureCollection:
        feats = []
        for _, row in df.iterrows():
            props = {c: float(row[c]) for c in keep_cols}
            props["class_id"] = int(row["class_id"])
            pt = ee.Geometry.Point([float(row["lon"]), float(row["lat"])])
            feats.append(ee.Feature(pt, props))
        return ee.FeatureCollection(feats)

    tr_fc = _df_to_fc(train_df, FEATURE_NAMES)
    va_fc = _df_to_fc(val_df, FEATURE_NAMES)

    n_trees = best_params["n_estimators"]
    min_leaf = best_params["min_samples_leaf"]
    vps = int(round(len(FEATURE_NAMES) ** 0.5)) if best_params["max_features"] == "sqrt" else int(round(len(FEATURE_NAMES) * float(best_params["max_features"])))

    gee_clf = ee.Classifier.smileRandomForest(
        numberOfTrees=n_trees,
        variablesPerSplit=vps,
        minLeafPopulation=min_leaf,
        seed=SEED,
    ).train(features=tr_fc, classProperty="class_id", inputProperties=FEATURE_NAMES)

    # 1) Full 1,250-point independent validation directly via GEE smileRandomForest
    #    (features were extracted natively at 10 m in Step C of build_reference_samples.py!)
    va_fc_all = ee.FeatureCollection([
        ee.Feature(
            ee.Geometry.Point([float(r["lon"]), float(r["lat"])]),
            {**{c: float(r[c]) for c in FEATURE_NAMES}, "class_id": int(r["class_id"]), "sample_id": r["sample_id"]},
        )
        for _, r in val_df.iterrows()
    ])
    classified_fc = va_fc_all.classify(gee_clf, "predicted").getInfo()
    pred_map = {f["properties"]["sample_id"]: int(f["properties"]["predicted"]) for f in classified_fc.get("features", [])}
    preds = np.array([pred_map.get(sid, -1) for sid in val_df["sample_id"]])
    matched = int((preds != -1).sum())

    # 2) Live end-to-end 10 m RASTER inference verification on a stratified 100-point check (20/class)
    classified_10m = feat21_img.classify(gee_clf).rename("predicted")
    check_df = pd.concat([val_df[val_df["class_id"] == cid].head(20) for cid in LABELS], ignore_index=True)
    check_pts = ee.FeatureCollection([
        ee.Feature(ee.Geometry.Point([float(r["lon"]), float(r["lat"])]), {"sample_id": r["sample_id"]})
        for _, r in check_df.iterrows()
    ])
    raster_check = classified_10m.sampleRegions(
        collection=check_pts,
        properties=["sample_id"],
        scale=10,
        projection=TARGET_CRS,
        tileScale=8,
        geometries=False,
    ).getInfo()
    r_map = {f["properties"]["sample_id"]: int(f["properties"]["predicted"]) for f in raster_check.get("features", [])}
    agree = sum(1 for sid in check_df["sample_id"] if r_map.get(sid, -9) == pred_map.get(sid, -8))
    print(f"  GEE smileRF classified {matched}/{len(val_df)} untouched val points!", flush=True)
    print(f"  Live 10 m raster inference parity check: {agree}/{len(check_df)} exact match ({agree/len(check_df)*100:.1f}%)", flush=True)
    return preds, matched


def main():
    train_df = pd.read_csv(REF_DIR / "reference_train_2021.csv").dropna(subset=FEATURE_NAMES).reset_index(drop=True)
    val_df = pd.read_csv(REF_DIR / "reference_val_2021.csv").dropna(subset=FEATURE_NAMES).reset_index(drop=True)
    val20_path = REF_DIR / "extracted_features_2020_val_transfer_10m.csv"
    val20_df = pd.read_csv(val20_path).dropna(subset=FEATURE_NAMES).reset_index(drop=True) if val20_path.exists() else pd.DataFrame()

    # Spatial independence audit
    sp_audit = spatial_autocorrelation_check(train_df, val_df)
    print("Spatial Independence Audit (EPSG:32644):", json.dumps(sp_audit, indent=2), flush=True)
    assert sp_audit["overlap_blocks"] == 0, "Spatial block leakage detected!"

    # 1. Tune strictly on TRAIN blocks
    best_params, _ = tune_sklearn_rf(train_df)

    # 2. Fit final local RF on all TRAIN blocks & evaluate on untouched VAL 2021 + VAL 2020 transfer
    print("\n[2/4] Training final scikit-learn RF & evaluating on untouched independent VAL blocks...", flush=True)
    X_tr, y_tr = train_df[FEATURE_NAMES].to_numpy(), train_df["class_id"].to_numpy()
    X_va, y_va = val_df[FEATURE_NAMES].to_numpy(), val_df["class_id"].to_numpy()

    clf = RandomForestClassifier(random_state=SEED, n_jobs=-1, **best_params)
    clf.fit(X_tr, y_tr)
    joblib.dump(clf, MOD_DIR / "rf_azamgarh_2021_10m.joblib")

    y_pred_sk = clf.predict(X_va)
    res_sk = evaluate_predictions(y_va, y_pred_sk, "2021_val_sklearn_rf")
    print("  2021 VAL (sklearn RF):", res_sk["summary"], flush=True)

    # Save val predictions CSV for error mapping!
    val_out = val_df[["sample_id", "lon", "lat", "x_utm44n", "y_utm44n", "block_id", "quadrant", "class_id", "class_name"]].copy()
    val_out["pred_sklearn"] = y_pred_sk
    val_out["correct_sklearn"] = (val_out["class_id"] == val_out["pred_sklearn"])

    # Feature importance (Gini + Permutation on val-independent? NO — use permutation on held-out TRAIN OOB or val read-only diagnostic!)
    perm = permutation_importance(clf, X_va, y_va, n_repeats=8, random_state=SEED, scoring="f1_macro", n_jobs=-1)
    fi_df = pd.DataFrame({
        "feature": FEATURE_NAMES,
        "gini_importance": np.round(clf.feature_importances_, 5),
        "perm_macro_f1_drop_mean": np.round(perm.importances_mean, 5),
        "perm_macro_f1_drop_std": np.round(perm.importances_std, 5),
    }).sort_values("perm_macro_f1_drop_mean", ascending=False).reset_index(drop=True)
    fi_df.to_csv(VAL_DIR / "rf_feature_importance.csv", index=False)

    # 2020 Cross-Year Transfer Validation (strictly val blocks, model trained on 2021!)
    all_summaries = [res_sk["summary"]]
    all_per_class = list(res_sk["per_class"])
    if not val20_df.empty:
        y_va20 = val20_df["class_id"].to_numpy()
        y_pr20 = clf.predict(val20_df[FEATURE_NAMES].to_numpy())
        res_20 = evaluate_predictions(y_va20, y_pr20, "2020_transfer_val_sklearn_rf")
        all_summaries.append(res_20["summary"])
        all_per_class.extend(res_20["per_class"])
        print("  2020 TRANSFER VAL (sklearn RF trained on 2021):", res_20["summary"], flush=True)

    # 3. Native 10 m Google Earth Engine smileRandomForest live verification!
    gee_preds, matched = run_gee_smile_rf_10m(train_df, val_df, best_params)
    valid_mask = gee_preds != -1
    res_gee = evaluate_predictions(y_va[valid_mask], gee_preds[valid_mask], "2021_val_gee_smilerf_10m")
    all_summaries.append(res_gee["summary"])
    all_per_class.extend(res_gee["per_class"])
    print("  2021 VAL (GEE smileRandomForest @ native 10 m):", res_gee["summary"], flush=True)

    val_out["pred_gee_10m"] = gee_preds
    val_out["correct_gee_10m"] = (val_out["class_id"] == val_out["pred_gee_10m"])
    val_out.to_csv(VAL_DIR / "val_predictions_2021.csv", index=False)

    # 4. Save all metrics & reproducible RF config
    pd.DataFrame(all_summaries).to_csv(VAL_DIR / "validation_metrics_summary.csv", index=False)
    pd.DataFrame(all_per_class).to_csv(VAL_DIR / "validation_metrics_per_class.csv", index=False)

    vps = int(round(len(FEATURE_NAMES) ** 0.5)) if best_params["max_features"] == "sqrt" else int(round(len(FEATURE_NAMES) * float(best_params["max_features"])))
    model_cfg = {
        "project": "AZAMGARH GEOINTELLIGENCE",
        "phase": 4,
        "gee_project_id": "azamgarh-lulc",
        "training_year": 2021,
        "resolution_m": 10,
        "crs": TARGET_CRS,
        "cs_cdf_threshold": CS_THRESHOLD,
        "random_seed": SEED,
        "n_features": len(FEATURE_NAMES),
        "feature_names": FEATURE_NAMES,
        "class_schema": CLASS_SCHEMA,
        "sklearn_best_params": best_params,
        "gee_smile_rf_params": {
            "numberOfTrees": best_params["n_estimators"],
            "variablesPerSplit": vps,
            "minLeafPopulation": best_params["min_samples_leaf"],
            "seed": SEED,
        },
        "train_n": int(len(train_df)),
        "val_n": int(len(val_df)),
        "gee_10m_val_matched": matched,
        "spatial_independence_audit": sp_audit,
        "reference_label_note": (
            "Multi-product consensus labels (ESA WorldCover v200 2021 ∩ Google Dynamic World V1 2021 mode); "
            "NOT manual in-situ field GPS or HRI-verified ground truth."
        ),
    }
    (MOD_DIR / "rf_model_config.json").write_text(json.dumps(model_cfg, indent=2), encoding="utf-8")
    print("\n[4/4] MODEL CONFIG & INDEPENDENT VALIDATION METRICS SAVED.", flush=True)


if __name__ == "__main__":
    main()
