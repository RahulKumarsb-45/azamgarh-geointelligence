"""
Phase 5: Comprehensive Accuracy Assessment, Class-Wise Uncertainty,
2020 Barren Forensic Investigation, Spatial Uncertainty & 2019-2026 Covariate Drift.

STRICT INTEGRITY GUARANTEES:
- NEVER fabricates manual HRI labels — all 100 checklist rows retain
  `human_verified_label = ""`, `manual_hri_verified = False`, and
  `audit_status = "PENDING_HUMAN_AUDIT"`.
- NEVER modifies any Phase 4 reference CSVs or model artifacts.
- NEVER claims annual accuracy for years without independent reference data
  (2019, 2022-2026); instead computes real spectral covariate-shift metrics
  (KS statistic & Wasserstein distance vs 2021 baseline) from Phase 3 GeoTIFFs!
- Builds an interactive self-contained HTML HRI Audit Workbench so the user can
  visually inspect genuine Esri World Imagery at all 100 points and export a
  human-verified CSV.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import geopandas as gpd
import joblib
import numpy as np
import pandas as pd
import rasterio
from scipy.stats import ks_2samp, wasserstein_distance
from sklearn.metrics import brier_score_loss, log_loss

ROOT = Path(__file__).resolve().parents[2]
REF_DIR = ROOT / "data" / "reference_samples"
VAL_DIR = ROOT / "data" / "validation"
MOD_DIR = ROOT / "data" / "models"
IDX_DIR = ROOT / "data" / "processed" / "indices"
P5_DIR = ROOT / "data" / "phase5"
FIG_DIR = ROOT / "reports" / "figures" / "phase5"
P5_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

CLASS_SCHEMA = {
    1: "Agriculture / Cropland",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up Areas",
    5: "Barren / Open Land",
}
SHORT = {1: "agri", 2: "veg", 3: "water", 4: "built", 5: "barren"}
LABELS = [1, 2, 3, 4, 5]


def norm_entropy(probs: np.ndarray) -> np.ndarray:
    """Normalized Shannon entropy in [0, 1] for K=5 classes."""
    eps = 1e-12
    p = np.clip(probs, eps, 1.0)
    h = -np.sum(p * np.log(p), axis=1)
    return h / np.log(probs.shape[1])


def prob_margin(probs: np.ndarray) -> np.ndarray:
    """Top-1 minus Top-2 class probability (lower = more ambiguous)."""
    s = np.sort(probs, axis=1)
    return s[:, -1] - s[:, -2]


def expected_calibration_error(y_true_idx: np.ndarray, probs: np.ndarray, n_bins: int = 10) -> tuple[float, pd.DataFrame]:
    conf = probs.max(axis=1)
    preds = probs.argmax(axis=1)
    acc = (preds == y_true_idx).astype(float)
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    rows = []
    ece = 0.0
    n = len(conf)
    for i in range(n_bins):
        lo, hi = bins[i], bins[i + 1]
        m = (conf >= lo) & (conf < hi if i < n_bins - 1 else conf <= hi)
        if m.sum() == 0:
            continue
        b_conf = float(conf[m].mean())
        b_acc = float(acc[m].mean())
        w = float(m.sum()) / n
        ece += w * abs(b_acc - b_conf)
        rows.append({
            "bin_lo": round(lo, 2),
            "bin_hi": round(hi, 2),
            "count": int(m.sum()),
            "mean_confidence": round(b_conf, 4),
            "empirical_accuracy": round(b_acc, 4),
            "abs_gap": round(abs(b_acc - b_conf), 4),
        })
    return round(float(ece), 5), pd.DataFrame(rows)


def enrich_probs(df: pd.DataFrame, clf, feature_names: list[str]) -> pd.DataFrame:
    X = df[feature_names].to_numpy()
    probs = clf.predict_proba(X)
    out = df.copy()
    for i, cid in enumerate(LABELS):
        out[f"p_{SHORT[cid]}"] = np.round(probs[:, i], 4)
    out["rf_pred_id"] = clf.classes_[probs.argmax(axis=1)]
    out["rf_pred_name"] = out["rf_pred_id"].map(CLASS_SCHEMA)
    out["rf_max_prob"] = np.round(probs.max(axis=1), 4)
    out["rf_entropy_norm"] = np.round(norm_entropy(probs), 4)
    out["rf_margin"] = np.round(prob_margin(probs), 4)
    out["rf_correct_vs_consensus"] = (out["rf_pred_id"] == out["class_id"])
    return out


def build_pending_hri_audit(val_probs: pd.DataFrame):
    """Build manual_hri_audit_results.csv — STRICTLY preserving unaudited status!"""
    orig = pd.read_csv(REF_DIR / "manual_hri_audit_checklist_100pts.csv")
    cols_add = [
        "sample_id", "rf_pred_id", "rf_pred_name", "rf_max_prob",
        "rf_entropy_norm", "rf_margin", "rf_correct_vs_consensus",
        "p_agri", "p_veg", "p_water", "p_built", "p_barren",
    ]
    merged = orig.merge(val_probs[cols_add], on="sample_id", how="left")
    merged["manual_hri_verified"] = False
    merged["human_verified_label"] = ""
    merged["human_verified_class_id"] = ""
    merged["audit_status"] = "PENDING_HUMAN_AUDIT"
    merged["audit_method_required"] = "Visual interpretation on high-res imagery (Esri Wayback / Google Earth Pro 2021)"
    merged["esri_wayback_url"] = [
        f"https://livingatlas.arcgis.com/wayback/#active=1034&mapCenter={lo:.6f}%2C{la:.6f}%2C18"
        for la, lo in zip(merged["lat"], merged["lon"])
    ]
    out_csv = P5_DIR / "manual_hri_audit_results.csv"
    merged.to_csv(out_csv, index=False)

    # Also build self-contained interactive HTML audit workbench!
    records = merged[[
        "sample_id", "lat", "lon", "block_id", "class_id", "class_name",
        "rf_pred_name", "rf_max_prob", "rf_entropy_norm", "esa_v200_2021",
        "esa_v100_2020", "dw_mode", "jrc_gsw_occ", "google_maps_url", "esri_wayback_url",
    ]].to_dict(orient="records")

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Azamgarh Geointelligence — 100-Point Manual HRI Audit Workbench</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
  body {{ margin:0; font-family:Inter,system-ui,sans-serif; background:#0B1120; color:#E2E8F0; display:grid; grid-template-columns:380px 1fr; height:100vh; }}
  #side {{ background:#0F172A; border-right:1px solid #26334D; padding:16px; overflow-y:auto; }}
  #map {{ width:100%; height:100vh; }}
  h1 {{ font-size:15px; margin:0 0 6px; color:#10B981; }}
  .badge {{ display:inline-block; padding:3px 8px; border-radius:99px; font-size:11px; background:#F59E0B22; color:#F59E0B; border:1px solid #F59E0B66; margin-bottom:10px; }}
  .card {{ background:#151F32; border:1px solid #26334D; border-radius:10px; padding:12px; margin-bottom:12px; font-size:12.5px; line-height:1.5; }}
  .btns button {{ display:block; width:100%; margin:5px 0; padding:8px; border-radius:8px; border:1px solid #334155; background:#1E293B; color:#E2E8F0; cursor:pointer; text-align:left; font-size:12.5px; }}
  .btns button:hover {{ border-color:#10B981; }}
  .btns button.sel {{ background:#10B98133; border-color:#10B981; color:#6EE7B7; font-weight:600; }}
  .nav {{ display:flex; gap:8px; margin-top:8px; }}
  .nav button {{ flex:1; padding:8px; border-radius:8px; border:1px solid #334155; background:#1E293B; color:#E2E8F0; cursor:pointer; }}
  .export {{ width:100%; padding:10px; background:#10B981; color:#0B1120; font-weight:700; border:none; border-radius:8px; cursor:pointer; margin-top:10px; }}
  a {{ color:#38BDF8; text-decoration:none; }}
  code {{ font-family:monospace; color:#CBD5E1; }}
</style>
</head>
<body>
<div id="side">
  <h1>AZAMGARH GEOINTELLIGENCE</h1>
  <div class="badge">PENDING HUMAN AUDIT — 0 / 100 Verified</div>
  <div class="card">
    <div id="idxTxt" style="font-weight:700;margin-bottom:4px;"></div>
    <div id="meta"></div>
    <div id="links" style="margin-top:6px;"></div>
  </div>
  <div class="card btns">
    <div style="font-weight:600;margin-bottom:6px;">Assign Visual HRI Label (2021):</div>
    <button data-c="1">1. Agriculture / Cropland</button>
    <button data-c="2">2. Vegetation (Trees / Groves)</button>
    <button data-c="3">3. Water Bodies</button>
    <button data-c="4">4. Built-up Areas</button>
    <button data-c="5">5. Barren / Open Land</button>
    <button data-c="9">? Ambiguous / Uninterpretable</button>
    <textarea id="notes" placeholder="Optional reviewer notes..." style="width:100%;box-sizing:border-box;margin-top:8px;background:#0B1120;color:#E2E8F0;border:1px solid #334155;border-radius:6px;padding:6px;font-size:12px;" rows="2"></textarea>
  </div>
  <div class="nav">
    <button id="prevBtn">← Prev</button>
    <button id="nextBtn">Next →</button>
  </div>
  <button class="export" id="expBtn">Export Completed Audit CSV</button>
  <p style="font-size:11px;color:#94A3B8;margin-top:10px;">
    Tip: Labels are stored ONLY in your browser until you click Export. Re-run Phase 5 comparison script on the exported CSV to compute human-verified Olofsson accuracy & 95% CIs.
  </p>
</div>
<div id="map"></div>
<script>
const PTS = {json.dumps(records)};
const NAMES = {{"1":"Agriculture / Cropland","2":"Vegetation","3":"Water Bodies","4":"Built-up Areas","5":"Barren / Open Land","9":"Ambiguous"}};
let cur = 0, answers = {{}};
const map = L.map('map').setView([PTS[0].lat, PTS[0].lon], 18);
L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{maxZoom:20, attribution:'Esri World Imagery'}}).addTo(map);
const marker = L.circleMarker([PTS[0].lat, PTS[0].lon], {{radius:12, color:'#F59E0B', weight:3, fillOpacity:0.08}}).addTo(map);
function render() {{
  const p = PTS[cur];
  const done = Object.keys(answers).filter(k => answers[k].code).length;
  document.querySelector('.badge').textContent = `${{done===100?'AUDIT COMPLETE':'PENDING HUMAN AUDIT'}} — ${{done}} / ${{PTS.length}} Verified`;
  document.getElementById('idxTxt').textContent = `${{cur+1}} / ${{PTS.length}} — ${{p.sample_id}}`;
  document.getElementById('meta').innerHTML =
    `Coords: <code>${{p.lat.toFixed(6)}}, ${{p.lon.toFixed(6)}}</code><br>` +
    `Block: <code>${{p.block_id}}</code> | JRC water occ: <b>${{p.jrc_gsw_occ}}%</b><br>` +
    `Consensus Ref: <b>${{p.class_name}}</b><br>` +
    `RF Pred: <b>${{p.rf_pred_name}}</b> (p=${{p.rf_max_prob}}, H=${{p.rf_entropy_norm}})`;
  document.getElementById('links').innerHTML = `<a href="${{p.google_maps_url}}" target="_blank">Open Google Maps Sat ↗</a> · <a href="${{p.esri_wayback_url}}" target="_blank">Esri Wayback ↗</a>`;
  const a = answers[p.sample_id] || {{}};
  document.querySelectorAll('.btns button').forEach(b => b.classList.toggle('sel', b.dataset.c === String(a.code || '')));
  document.getElementById('notes').value = a.notes || '';
  marker.setLatLng([p.lat, p.lon]);
  map.setView([p.lat, p.lon], 18);
}}
document.querySelectorAll('.btns button').forEach(b => b.onclick = () => {{
  const p = PTS[cur];
  answers[p.sample_id] = {{code: b.dataset.c, label: NAMES[b.dataset.c], notes: document.getElementById('notes').value}};
  render();
}});
document.getElementById('notes').oninput = () => {{
  const p = PTS[cur];
  answers[p.sample_id] = answers[p.sample_id] || {{}};
  answers[p.sample_id].notes = document.getElementById('notes').value;
}};
document.getElementById('prevBtn').onclick = () => {{ cur = Math.max(0, cur-1); render(); }};
document.getElementById('nextBtn').onclick = () => {{ cur = Math.min(PTS.length-1, cur+1); render(); }};
document.getElementById('expBtn').onclick = () => {{
  const hdr = 'sample_id,lat,lon,block_id,consensus_class_id,consensus_class_name,rf_pred_name,rf_max_prob,human_verified_class_id,human_verified_label,manual_hri_verified,reviewer_notes\\n';
  const rows = PTS.map(p => {{
    const a = answers[p.sample_id] || {{}};
    const v = !!a.code;
    return [p.sample_id,p.lat,p.lon,p.block_id,p.class_id,`"${{p.class_name}}"`,`"${{p.rf_pred_name}}"`,p.rf_max_prob,a.code||'',`"${{a.label||''}}"`,v,`"${{(a.notes||'').replace(/"/g,'""')}}"`].join(',');
  }});
  const blob = new Blob([hdr + rows.join('\\n')], {{type:'text/csv'}});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a'); a.href = url; a.download = 'manual_hri_audit_human_completed.csv'; a.click();
}};
render();
</script>
</body>
</html>"""
    (FIG_DIR / "hri_audit_workbench.html").write_text(html, encoding="utf-8")
    return merged


def class_uncertainty_analysis(val21_p: pd.DataFrame, val20_p: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for tag, df in (("2021_independent_val", val21_p), ("2020_transfer_val", val20_p)):
        probs = df[[f"p_{SHORT[c]}" for c in LABELS]].to_numpy()
        y_idx = df["class_id"].to_numpy() - 1
        ece, bins_df = expected_calibration_error(y_idx, probs, n_bins=10)
        bins_df.to_csv(P5_DIR / f"calibration_bins_{tag}.csv", index=False)
        ll = float(log_loss(y_idx, probs, labels=[0, 1, 2, 3, 4]))
        brier_multi = float(np.mean(np.sum((probs - np.eye(5)[y_idx]) ** 2, axis=1)))

        # Overall row
        rows.append({
            "evaluation": tag,
            "class_id": 0,
            "class_name": "ALL CLASSES",
            "n_samples": len(df),
            "accuracy_vs_consensus_pct": round(float(df["rf_correct_vs_consensus"].mean() * 100), 2),
            "mean_max_prob": round(float(df["rf_max_prob"].mean()), 4),
            "mean_entropy_norm": round(float(df["rf_entropy_norm"].mean()), 4),
            "mean_margin": round(float(df["rf_margin"].mean()), 4),
            "pct_low_conf_lt_070": round(float((df["rf_max_prob"] < 0.70).mean() * 100), 2),
            "pct_high_uncert_H_gt_050": round(float((df["rf_entropy_norm"] > 0.50).mean() * 100), 2),
            "brier_multiclass": round(brier_multi, 4),
            "log_loss": round(ll, 4),
            "ece_10bin": ece,
        })

        for cid in LABELS:
            sub = df[df["class_id"] == cid]
            sp = probs[df["class_id"].to_numpy() == cid]
            y_bin = (df["class_id"].to_numpy() == cid).astype(int)
            brier_c = float(brier_score_loss(y_bin, probs[:, cid - 1]))
            rows.append({
                "evaluation": tag,
                "class_id": cid,
                "class_name": CLASS_SCHEMA[cid],
                "n_samples": len(sub),
                "accuracy_vs_consensus_pct": round(float(sub["rf_correct_vs_consensus"].mean() * 100), 2),
                "mean_max_prob": round(float(sub["rf_max_prob"].mean()), 4),
                "mean_entropy_norm": round(float(sub["rf_entropy_norm"].mean()), 4),
                "mean_margin": round(float(sub["rf_margin"].mean()), 4),
                "pct_low_conf_lt_070": round(float((sub["rf_max_prob"] < 0.70).mean() * 100), 2),
                "pct_high_uncert_H_gt_050": round(float((sub["rf_entropy_norm"] > 0.50).mean() * 100), 2),
                "brier_multiclass": round(brier_c, 4),
                "log_loss": None,
                "ece_10bin": None,
            })

    out = pd.DataFrame(rows)
    out.to_csv(P5_DIR / "uncertainty_metrics.csv", index=False)
    return out


def barren_2020_forensic(val21_p: pd.DataFrame, val20_p: pd.DataFrame) -> pd.DataFrame:
    """Deep forensic audit of why 2020 Barren recall fell from 96.4% -> 81.5%."""
    key_cols = [
        "NDVI_min", "NDVI_max", "NDVI_range", "MNDWI_max",
        "post_NDVI", "post_NDBI", "post_BSI", "post_B11", "post_B12",
        "zaid_BSI", "zaid_NDVI", "rabi_NDVI", "rabi_B11",
        "jrc_gsw_occ", "rf_max_prob", "rf_entropy_norm",
    ]
    b21 = val21_p[val21_p["class_id"] == 5].copy()
    b20 = val20_p[val20_p["class_id"] == 5].copy()
    b20["outcome"] = np.where(
        b20["rf_pred_id"] == 5, "2020_Correct_Barren",
        "2020_Confused_as_" + b20["rf_pred_id"].map(SHORT),
    )

    rows = []
    # Reference 2021 Barren baseline
    rec21 = {"group": "2021_Ref_Barren_All", "n": len(b21), "esa_v200_2021_is_60_pct": round((b21["esa_v200_2021"] == 60).mean() * 100, 1)}
    for c in key_cols:
        rec21[c] = round(float(b21[c].mean()), 4)
    rows.append(rec21)

    for grp, sub in b20.groupby("outcome"):
        rec = {
            "group": grp,
            "n": len(sub),
            # CRITICAL CHECK: Was this 2020 ESA_v100==60 pixel STILL Bare(60) in ESA_v200(2021)?
            "esa_v200_2021_is_60_pct": round((sub["esa_v200_2021"] == 60).mean() * 100, 1),
            "esa_v200_2021_is_40_agri_pct": round((sub["esa_v200_2021"] == 40).mean() * 100, 1),
            "esa_v200_2021_is_50_built_pct": round((sub["esa_v200_2021"] == 50).mean() * 100, 1),
            "esa_v200_2021_is_80_water_pct": round((sub["esa_v200_2021"] == 80).mean() * 100, 1),
        }
        for c in key_cols:
            rec[c] = round(float(sub[c].mean()), 4)
        rows.append(rec)

    df = pd.DataFrame(rows)
    df.to_csv(P5_DIR / "barren_2020_forensic.csv", index=False)
    b20[["sample_id", "lon", "lat", "block_id", "outcome", "esa_v100_2020", "esa_v200_2021", "dw_mode", "jrc_gsw_occ", "rf_max_prob", "rf_entropy_norm", "NDVI_min", "post_NDVI", "post_NDBI", "zaid_BSI", "MNDWI_max"]].to_csv(
        P5_DIR / "barren_2020_sample_audit.csv", index=False
    )
    return df


def spatial_uncertainty_analysis(val21_p: pd.DataFrame) -> pd.DataFrame:
    blk_stats = val21_p.groupby(["block_id", "quadrant"]).agg(
        n_val=("sample_id", "count"),
        n_errors=("rf_correct_vs_consensus", lambda s: int((~s).sum())),
        error_rate_pct=("rf_correct_vs_consensus", lambda s: round(float((~s).mean() * 100), 2)),
        mean_max_prob=("rf_max_prob", lambda s: round(float(s.mean()), 4)),
        mean_entropy_norm=("rf_entropy_norm", lambda s: round(float(s.mean()), 4)),
        pct_low_conf_lt_070=("rf_max_prob", lambda s: round(float((s < 0.70).mean() * 100), 2)),
        classes_present=("class_id", "nunique"),
        barren_n=("class_id", lambda s: int((s == 5).sum())),
        built_n=("class_id", lambda s: int((s == 4).sum())),
    ).reset_index()
    blk_stats["reliability_tier"] = np.where(
        (blk_stats["error_rate_pct"] >= 15) | (blk_stats["mean_entropy_norm"] >= 0.35),
        "HIGH_UNCERTAINTY",
        np.where(
            (blk_stats["error_rate_pct"] >= 5) | (blk_stats["mean_entropy_norm"] >= 0.25),
            "MODERATE_UNCERTAINTY",
            "RELIABLE",
        ),
    )
    blk_stats = blk_stats.sort_values(["mean_entropy_norm", "error_rate_pct"], ascending=False).reset_index(drop=True)
    blk_stats.to_csv(P5_DIR / "spatial_block_uncertainty.csv", index=False)

    # Also save GeoJSON joining block geometry for crisp mapping!
    blocks_gdf = gpd.read_file(REF_DIR / "spatial_blocks_5km_epsg32644.geojson")
    merged_g = blocks_gdf.merge(blk_stats.drop(columns=["quadrant"]), on="block_id", how="left")
    merged_g.to_file(P5_DIR / "spatial_block_uncertainty.geojson", driver="GeoJSON")
    return blk_stats


def temporal_covariate_drift_2019_2026() -> pd.DataFrame:
    """Measure real distribution shift (KS stat & Wasserstein distance) of all 5
    Phase 3 spectral indices across 2019-2026 relative to the 2021 training year!
    (Honest quantitative proxy for temporal transfer risk — NOT fake annual accuracy!)
    """
    idx_names = ["NDVI", "NDWI", "MNDWI", "NDBI", "BSI"]
    ref_path = IDX_DIR / "azamgarh_indices_2021_100m_aligned.tif"
    ref_samples = {}
    rng = np.random.default_rng(42)

    with rasterio.open(ref_path) as ds:
        for i, name in enumerate(idx_names, 1):
            a = ds.read(i).astype(np.float32)
            v = a[(a != -9999.0) & np.isfinite(a)]
            ref_samples[name] = rng.choice(v, size=min(40000, len(v)), replace=False)

    rows = []
    for yr in range(2019, 2027):
        p = IDX_DIR / f"azamgarh_indices_{yr}_100m_aligned.tif"
        if not p.exists():
            continue
        with rasterio.open(p) as ds:
            for i, name in enumerate(idx_names, 1):
                a = ds.read(i).astype(np.float32)
                v = a[(a != -9999.0) & np.isfinite(a)]
                cur = rng.choice(v, size=min(40000, len(v)), replace=False)
                ks_stat, _ = ks_2samp(ref_samples[name], cur)
                wd = wasserstein_distance(ref_samples[name], cur)
                delta_med = float(np.median(cur) - np.median(ref_samples[name]))
                rows.append({
                    "year": yr,
                    "index": name,
                    "median_val": round(float(np.median(cur)), 4),
                    "median_delta_vs_2021": round(delta_med, 4),
                    "ks_stat_vs_2021": round(float(ks_stat), 4),
                    "wasserstein_vs_2021": round(float(wd), 4),
                    "independent_esa_ref_available": "YES" if yr in (2020, 2021) else "NO",
                    "drift_flag": "BASELINE" if yr == 2021 else ("HIGH_DRIFT" if ks_stat >= 0.25 else ("MODERATE_DRIFT" if ks_stat >= 0.12 else "LOW_DRIFT")),
                })
    df = pd.DataFrame(rows)
    df.to_csv(P5_DIR / "temporal_covariate_drift_2019_2026.csv", index=False)
    return df


def main():
    cfg = json.loads((MOD_DIR / "rf_model_config.json").read_text(encoding="utf-8"))
    fnames = cfg["feature_names"]
    clf = joblib.load(MOD_DIR / "rf_azamgarh_2021_10m.joblib")

    # Read Phase 4 files READ-ONLY — never modified!
    val21 = pd.read_csv(REF_DIR / "reference_val_2021.csv").dropna(subset=fnames).reset_index(drop=True)
    val20 = pd.read_csv(REF_DIR / "extracted_features_2020_val_transfer_10m.csv").dropna(subset=fnames).reset_index(drop=True)

    print("[1/5] Scoring RF class probabilities & entropy on 2021 & 2020 val sets...", flush=True)
    val21_p = enrich_probs(val21, clf, fnames)
    val20_p = enrich_probs(val20, clf, fnames)
    val21_p.to_csv(P5_DIR / "val21_with_probabilities.csv", index=False)
    val20_p.to_csv(P5_DIR / "val20_with_probabilities.csv", index=False)

    print("[2/5] Creating pending 100-pt manual HRI audit CSV & interactive HTML workbench...", flush=True)
    audit = build_pending_hri_audit(val21_p)
    print(f"  Audit rows: {len(audit)} | human_verified={int(audit['manual_hri_verified'].sum())} | PENDING={int((audit['audit_status']=='PENDING_HUMAN_AUDIT').sum())}")

    print("[3/5] Computing class-wise uncertainty, Brier, Log-Loss & ECE calibration...", flush=True)
    um = class_uncertainty_analysis(val21_p, val20_p)
    print(um[um["class_id"] == 0][["evaluation", "accuracy_vs_consensus_pct", "mean_max_prob", "mean_entropy_norm", "pct_low_conf_lt_070", "brier_multiclass", "log_loss", "ece_10bin"]].to_string(index=False))

    print("\n[4/5] Forensic investigation of 2020 Barren / Open Land transfer weakness...", flush=True)
    bf = barren_2020_forensic(val21_p, val20_p)
    print(bf[["group", "n", "esa_v200_2021_is_60_pct", "esa_v200_2021_is_40_agri_pct", "esa_v200_2021_is_50_built_pct", "jrc_gsw_occ", "post_NDVI", "post_NDBI", "zaid_BSI", "rf_entropy_norm"]].to_string(index=False))

    print("\n[5/5] Spatial block uncertainty & 2019-2026 spectral covariate drift...", flush=True)
    sp = spatial_uncertainty_analysis(val21_p)
    print("  Block reliability tiers:", sp["reliability_tier"].value_counts().to_dict())
    print("  By quadrant:")
    print(val21_p.groupby("quadrant").agg(n=("sample_id", "count"), err_pct=("rf_correct_vs_consensus", lambda s: round((~s).mean()*100, 2)), mean_H=("rf_entropy_norm", lambda s: round(s.mean(), 4))).to_string())

    dr = temporal_covariate_drift_2019_2026()
    print("\n  Mean KS stat vs 2021 across 5 indices:")
    print(dr.groupby(["year", "independent_esa_ref_available"])["ks_stat_vs_2021"].mean().round(4).to_string())
    print("\nPHASE 5 ANALYSIS COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
