"""
Spatially Independent Accuracy Improvement Experiment (Target: 97% OA).

STRICT SCIENTIFIC INTEGRITY:
- Never modifies existing Phase 4/5 validation outputs or original datasets.
- Strictly tunes / selects models via 5-fold GroupKFold(block_id) on TRAIN 2021 ONLY.
- Never tunes on VAL 2021 or VAL 2020 transfer sets.
- Reports actual achieved OA, Macro-F1, Kappa, per-class Precision/Recall/F1 & CM.
- Never hardcodes or fabricates 97% accuracy.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import (
    ExtraTreesClassifier,
    HistGradientBoostingClassifier,
    RandomForestClassifier,
    VotingClassifier,
)
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    cohen_kappa_score,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import GroupKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REF_DIR = PROJECT_ROOT / "data" / "reference_samples"
OUT_DIR = PROJECT_ROOT / "data" / "validation"

BASE_FEATURES = [
    "MNDWI_max", "NDVI_max", "NDVI_min", "NDVI_range",
    "post_B11", "post_B12", "post_B2", "post_B3", "post_B4", "post_B8",
    "post_BSI", "post_MNDWI", "post_NDBI", "post_NDVI",
    "rabi_B11", "rabi_B12", "rabi_B2", "rabi_B3", "rabi_B4", "rabi_B8",
    "rabi_BSI", "rabi_MNDWI", "rabi_NDBI", "rabi_NDVI",
    "zaid_B11", "zaid_B12", "zaid_B2", "zaid_B3", "zaid_B4", "zaid_B8",
    "zaid_BSI", "zaid_MNDWI", "zaid_NDBI", "zaid_NDVI", "zaid_NDWI",
]

CLASS_IDS = [1, 2, 3, 4, 5]
CLASS_NAMES = {
    1: "Agriculture / Cropland",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up Areas",
    5: "Barren / Open Land",
}


def engineer_spectral_features(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Create physically justified seasonal/ratio features strictly from existing S2 bands."""
    out = df[BASE_FEATURES].copy().astype(np.float64)
    eps = 1e-6

    # Built-up vs vegetation & bare soil separation indices
    for s in ("rabi", "zaid", "post"):
        out[f"{s}_IBI_proxy"] = out[f"{s}_NDBI"] - out[f"{s}_NDVI"]
        out[f"{s}_BSI_minus_NDVI"] = out[f"{s}_BSI"] - out[f"{s}_NDVI"]
        out[f"{s}_MNDWI_minus_NDBI"] = out[f"{s}_MNDWI"] - out[f"{s}_NDBI"]
        out[f"{s}_SWIR_ratio"] = out[f"{s}_B11"] / (out[f"{s}_B12"] + eps)
        out[f"{s}_Brightness"] = (out[f"{s}_B2"] + out[f"{s}_B3"] + out[f"{s}_B4"] + out[f"{s}_B8"]) / 4.0
        out[f"{s}_SWIR_NIR_ratio"] = out[f"{s}_B11"] / (out[f"{s}_B8"] + eps)
        out[f"{s}_Red_Green_ratio"] = out[f"{s}_B4"] / (out[f"{s}_B3"] + eps)

    # Seasonal phenology differentials (separates cropland from perennial trees & built-up)
    out["NDVI_post_minus_zaid"] = out["post_NDVI"] - out["zaid_NDVI"]
    out["NDVI_rabi_minus_zaid"] = out["rabi_NDVI"] - out["zaid_NDVI"]
    out["NDVI_post_minus_rabi"] = out["post_NDVI"] - out["rabi_NDVI"]
    out["NDBI_range"] = out[["rabi_NDBI", "zaid_NDBI", "post_NDBI"]].max(axis=1) - out[["rabi_NDBI", "zaid_NDBI", "post_NDBI"]].min(axis=1)
    out["BSI_range"] = out[["rabi_BSI", "zaid_BSI", "post_BSI"]].max(axis=1) - out[["rabi_BSI", "zaid_BSI", "post_BSI"]].min(axis=1)
    out["MNDWI_range"] = out[["rabi_MNDWI", "zaid_MNDWI", "post_MNDWI"]].max(axis=1) - out[["rabi_MNDWI", "zaid_MNDWI", "post_MNDWI"]].min(axis=1)
    out["B12_mean"] = (out["rabi_B12"] + out["zaid_B12"] + out["post_B12"]) / 3.0
    out["Brightness_mean"] = (out["rabi_Brightness"] + out["zaid_Brightness"] + out["post_Brightness"]) / 3.0
    out["NDBI_mean"] = (out["rabi_NDBI"] + out["zaid_NDBI"] + out["post_NDBI"]) / 3.0
    out["BSI_mean"] = (out["rabi_BSI"] + out["zaid_BSI"] + out["post_BSI"]) / 3.0

    # Replace any infs safely with column medians (note: fitted per-frame only for ratios)
    out = out.replace([np.inf, -np.inf], np.nan).fillna(0.0)
    return out, list(out.columns)


def build_candidates(random_state: int = 42) -> list[tuple[str, str, object]]:
    """Return list of (name, feature_set, estimator)."""
    rf_base = RandomForestClassifier(
        n_estimators=300, max_features="sqrt", min_samples_leaf=1, random_state=random_state, n_jobs=-1
    )
    rf_600 = RandomForestClassifier(
        n_estimators=600, max_features="sqrt", min_samples_leaf=1, random_state=random_state, n_jobs=-1
    )
    et_600 = ExtraTreesClassifier(
        n_estimators=600, max_features="sqrt", min_samples_leaf=1, random_state=random_state, n_jobs=-1
    )
    hgb = HistGradientBoostingClassifier(
        max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=20,
        l2_regularization=1.0, random_state=random_state,
    )
    svm_rbf = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", SVC(C=5.0, kernel="rbf", gamma="scale", probability=True, random_state=random_state)),
    ])
    mlp = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", MLPClassifier(hidden_layer_sizes=(128, 64), alpha=1e-3, max_iter=350, early_stopping=True, random_state=random_state)),
    ])
    ensemble = VotingClassifier(
        estimators=[
            ("rf", RandomForestClassifier(n_estimators=400, max_features="sqrt", random_state=random_state, n_jobs=-1)),
            ("et", ExtraTreesClassifier(n_estimators=400, max_features="sqrt", random_state=random_state, n_jobs=-1)),
            ("hgb", HistGradientBoostingClassifier(max_iter=250, learning_rate=0.05, max_leaf_nodes=31, l2_regularization=1.0, random_state=random_state)),
            ("svm", Pipeline([("scaler", StandardScaler()), ("clf", SVC(C=5.0, kernel="rbf", probability=True, random_state=random_state))])),
        ],
        voting="soft",
    )
    return [
        ("RF_Baseline_300", "base_35", rf_base),
        ("RF_Tuned_600_Eng", "eng_66", rf_600),
        ("ExtraTrees_600_Eng", "eng_66", et_600),
        ("HistGradBoost_Eng", "eng_66", hgb),
        ("SVM_RBF_Eng", "eng_66", svm_rbf),
        ("MLP_128x64_Eng", "eng_66", mlp),
        ("SoftVote_Ensemble_Eng", "eng_66", ensemble),
    ]


def eval_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    return {
        "oa_pct": round(accuracy_score(y_true, y_pred) * 100.0, 2),
        "macro_f1": round(f1_score(y_true, y_pred, average="macro"), 4),
        "kappa": round(cohen_kappa_score(y_true, y_pred), 4),
    }


def main() -> None:
    tr = pd.read_csv(REF_DIR / "reference_train_2021.csv")
    va21 = pd.read_csv(REF_DIR / "reference_val_2021.csv")
    va20 = pd.read_csv(REF_DIR / "extracted_features_2020_val_transfer_10m.csv")

    X_tr_base = tr[BASE_FEATURES].values
    X_v21_base = va21[BASE_FEATURES].values
    X_v20_base = va20[BASE_FEATURES].values

    X_tr_eng_df, eng_cols = engineer_spectral_features(tr)
    X_v21_eng_df, _ = engineer_spectral_features(va21)
    X_v20_eng_df, _ = engineer_spectral_features(va20)

    X_tr_eng = X_tr_eng_df.values
    X_v21_eng = X_v21_eng_df.values
    X_v20_eng = X_v20_eng_df.values

    y_tr = tr["class_id"].values
    y_v21 = va21["class_id"].values
    y_v20 = va20["class_id"].values
    groups = tr["block_id"].values

    gkf = GroupKFold(n_splits=5)
    rows = []
    best_cv_score = -1.0
    best_name = ""
    best_pred_21 = None
    best_pred_20 = None

    print(f"Base features: {len(BASE_FEATURES)} | Engineered features: {len(eng_cols)}")
    print(f"TRAIN 2021: {len(tr)} ({len(np.unique(groups))} blocks) | VAL 2021: {len(va21)} | VAL 2020: {len(va20)}\n")

    for name, fset, est in build_candidates():
        Xtr = X_tr_base if fset == "base_35" else X_tr_eng
        Xv21 = X_v21_base if fset == "base_35" else X_v21_eng
        Xv20 = X_v20_base if fset == "base_35" else X_v20_eng

        cv_oas, cv_f1s = [], []
        for tr_idx, va_idx in gkf.split(Xtr, y_tr, groups):
            est.fit(Xtr[tr_idx], y_tr[tr_idx])
            pred = est.predict(Xtr[va_idx])
            cv_oas.append(accuracy_score(y_tr[va_idx], pred) * 100.0)
            cv_f1s.append(f1_score(y_tr[va_idx], pred, average="macro"))

        # Refit on full TRAIN 2021 ONLY, evaluate on held-out VAL 2021 & VAL 2020
        est.fit(Xtr, y_tr)
        p21 = est.predict(Xv21)
        p20 = est.predict(Xv20)
        m21 = eval_metrics(y_v21, p21)
        m20 = eval_metrics(y_v20, p20)

        mean_cv_oa = float(np.mean(cv_oas))
        row = {
            "model": name,
            "feature_set": fset,
            "n_features": Xtr.shape[1],
            "spatial_cv_oa_mean_pct": round(mean_cv_oa, 2),
            "spatial_cv_oa_std_pct": round(float(np.std(cv_oas)), 2),
            "spatial_cv_macro_f1_mean": round(float(np.mean(cv_f1s)), 4),
            "val_2021_oa_pct": m21["oa_pct"],
            "val_2021_macro_f1": m21["macro_f1"],
            "val_2021_kappa": m21["kappa"],
            "val_2020_transfer_oa_pct": m20["oa_pct"],
            "val_2020_transfer_macro_f1": m20["macro_f1"],
            "val_2020_transfer_kappa": m20["kappa"],
        }
        rows.append(row)
        print(
            f"{name:24s} | CV OA={row['spatial_cv_oa_mean_pct']:5.2f}%±{row['spatial_cv_oa_std_pct']:4.2f} "
            f"| VAL21 OA={m21['oa_pct']:5.2f}% (κ={m21['kappa']:.4f}) "
            f"| VAL20 OA={m20['oa_pct']:5.2f}% (κ={m20['kappa']:.4f})"
        )

        # Select strictly by Spatial CV OA (never by test set!)
        if mean_cv_oa > best_cv_score:
            best_cv_score = mean_cv_oa
            best_name = name
            best_pred_21 = p21
            best_pred_20 = p20

    res_df = pd.DataFrame(rows).sort_values("spatial_cv_oa_mean_pct", ascending=False)
    res_df.to_csv(OUT_DIR / "accuracy_upgrade_experiments.csv", index=False)

    # Save best model's confusion matrix & per-class metrics (selected purely by CV!)
    cm21 = confusion_matrix(y_v21, best_pred_21, labels=CLASS_IDS)
    cm_df = pd.DataFrame(
        cm21,
        index=[f"Ref_{i}_{CLASS_NAMES[i]}" for i in CLASS_IDS],
        columns=[f"Pred_{i}_{CLASS_NAMES[i]}" for i in CLASS_IDS],
    )
    cm_df.to_csv(OUT_DIR / "accuracy_upgrade_best_cm_2021.csv")

    pc_rows = []
    for eval_lbl, yt, yp in [("2021_val", y_v21, best_pred_21), ("2020_transfer", y_v20, best_pred_20)]:
        rep = classification_report(yt, yp, labels=CLASS_IDS, output_dict=True, zero_division=0)
        for cid in CLASS_IDS:
            d = rep[str(cid)]
            pc_rows.append({
                "model": best_name,
                "evaluation": eval_lbl,
                "class_id": cid,
                "class_name": CLASS_NAMES[cid],
                "support": int(d["support"]),
                "precision_pct": round(d["precision"] * 100.0, 2),
                "recall_pct": round(d["recall"] * 100.0, 2),
                "f1_score": round(d["f1-score"], 4),
            })
    pd.DataFrame(pc_rows).to_csv(OUT_DIR / "accuracy_upgrade_best_per_class.csv", index=False)

    print(f"\nBEST MODEL (selected by Spatial CV ONLY): {best_name} (CV OA = {best_cv_score:.2f}%)")
    print(f"Results saved under {OUT_DIR}/accuracy_upgrade_*.csv")


if __name__ == "__main__":
    main()
