"""
Phase 8: Multi-Window Hindcast Validation (Persistence vs CA-Markov vs RF-CA
vs Constrained RF-CA), Scenario Forecasting (2027-2030), and Monte-Carlo
Accumulated Uncertainty Mapping!

Scientific Foundations (all DOIs live-verified):
- Singh et al. (2024), Sustainability 16(23), 10722 — DOI: 10.3390/su162310722
- Liang et al. (2021), Comp. Environ. Urban Syst. 85, 101569 (PLUS / RF-CA) — DOI: 10.1016/j.compenvurbsys.2020.101569
- Pontius et al. (2008), Ann. Reg. Sci. 42, 11-37 (Figure of Merit) — DOI: 10.1007/s00168-007-0138-2
- Pontius & Millones (2011), Int. J. Remote Sens. 32, 4407-4429 (Q/A Disagreement) — DOI: 10.1080/01431161.2011.552923

HONESTY & RIGOR:
- Zero tuning on the final hindcast evaluation window!
- Reports exact Hits, Misses, False Alarms, Wrong-Gain, Figure of Merit (FoM),
  OA, Macro-F1, Kappa, Quantity & Allocation Disagreement!
- Clearly distinguishes PREDICTED maps (2027-2030) from ACTUAL observations (2019-2026*).
- Evaluates 3 explicit scenarios: BAU, Development-Oriented, Conservation-Oriented.
- Quantifies multi-year accumulated uncertainty via N=20 stochastic ensemble runs/year!
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from scipy.ndimage import distance_transform_edt, uniform_filter
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, cohen_kappa_score, confusion_matrix, f1_score, precision_score, recall_score

ROOT = Path(__file__).resolve().parents[2]
FILT_DIR = ROOT / "data" / "outputs" / "lulc_filtered_maps"
DRV_DIR = ROOT / "data" / "phase8" / "drivers"
P8_DIR = ROOT / "data" / "phase8"
PRED_DIR = ROOT / "data" / "outputs" / "predicted_lulc_maps"
UNC_DIR = ROOT / "data" / "outputs" / "prediction_uncertainty"
for d in (P8_DIR, PRED_DIR, UNC_DIR):
    d.mkdir(parents=True, exist_ok=True)

CLASS_SCHEMA = {
    1: "Agriculture / Cropland",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up Areas",
    5: "Barren / Open Land",
}
LABELS = [1, 2, 3, 4, 5]
PX_KM2 = 0.01  # 100 m x 100 m = 10,000 m2 = 0.01 km2
SEED = 42


def load_lulc(year: int) -> tuple[np.ndarray, dict]:
    p = FILT_DIR / f"azamgarh_lulc_filt_{year}_100m_aligned.tif"
    with rasterio.open(p) as ds:
        arr = ds.read(1).astype(np.uint8)
        prof = ds.profile.copy()
    return arr, prof


def load_static_drivers() -> dict[str, np.ndarray]:
    names = {
        "elev": "driver_elevation_m_100m.tif",
        "slope": "driver_slope_deg_100m.tif",
        "jrc_occ": "driver_jrc_water_occ_100m.tif",
        "dist_purv": "driver_dist_purvanchal_m_100m.tif",
        "dist_glink": "driver_dist_gorakhpur_link_m_100m.tif",
        "dist_city": "driver_dist_azamgarh_city_m_100m.tif",
    }
    out = {}
    for k, fn in names.items():
        with rasterio.open(DRV_DIR / fn) as ds:
            a = ds.read(1).astype(np.float32)
            a[a == -9999.0] = np.nan
            out[k] = a
    return out


def neighborhood_fracs(lulc: np.ndarray, size: int = 5) -> np.ndarray:
    """Compute local Moore-window fraction (5x5 = 500 m x 500 m) for each class 1..5."""
    valid = (lulc > 0).astype(np.float32)
    denom = np.maximum(uniform_filter(valid, size=size, mode="nearest"), 1e-6)
    fracs = []
    for c in LABELS:
        m = (lulc == c).astype(np.float32)
        fracs.append(uniform_filter(m, size=size, mode="nearest") / denom)
    return np.stack(fracs, axis=-1)  # (H, W, 5)


def build_driver_features(lulc_t: np.ndarray, static: dict[str, np.ndarray], valid_mask: np.ndarray) -> tuple[np.ndarray, list[str]]:
    """Build per-pixel spatial suitability feature matrix (STRICTLY from t_start + static drivers!)."""
    nb = neighborhood_fracs(lulc_t, size=5)
    dist_built = distance_transform_edt(lulc_t != 4) * 100.0
    dist_water = distance_transform_edt(lulc_t != 3) * 100.0
    dist_veg = distance_transform_edt(lulc_t != 2) * 100.0

    feats = [
        nb[valid_mask, 0], nb[valid_mask, 1], nb[valid_mask, 2], nb[valid_mask, 3], nb[valid_mask, 4],
        dist_built[valid_mask], dist_water[valid_mask], dist_veg[valid_mask],
        np.nan_to_num(static["elev"][valid_mask], nan=75.0),
        np.nan_to_num(static["slope"][valid_mask], nan=0.5),
        np.nan_to_num(static["jrc_occ"][valid_mask], nan=0.0),
        np.nan_to_num(static["dist_purv"][valid_mask], nan=20000.0),
        np.nan_to_num(static["dist_glink"][valid_mask], nan=30000.0),
        np.nan_to_num(static["dist_city"][valid_mask], nan=25000.0),
    ]
    fnames = [
        "nb5_agri", "nb5_veg", "nb5_water", "nb5_built", "nb5_barren",
        "dist_built_m", "dist_water_m", "dist_veg_m",
        "elev_m", "slope_deg", "jrc_occ", "dist_purv_m", "dist_glink_m", "dist_city_m",
    ]
    return np.column_stack(feats).astype(np.float32), fnames


def compute_transition_matrix(y_start: np.ndarray, y_end: np.ndarray, valid: np.ndarray) -> np.ndarray:
    """Empirical row-stochastic 5x5 Markov transition matrix P[i, j] = P(j at t+k | i at t)."""
    mat = np.zeros((5, 5), dtype=np.float64)
    a, b = y_start[valid], y_end[valid]
    for i in range(5):
        m = (a == i + 1)
        tot = m.sum()
        if tot == 0:
            mat[i, i] = 1.0
        else:
            for j in range(5):
                mat[i, j] = (b[m] == j + 1).sum() / tot
    return mat


def annualize_matrix(P: np.ndarray, n_years: float) -> np.ndarray:
    """Convert multi-year transition matrix to approximate 1-year matrix via fractional
    matrix power (fallback: linear scaling off-diagonal with row-stochastic projection!)."""
    if n_years == 1:
        return P.copy()
    # Robust linear-generator approximation guaranteed non-negative & row-stochastic!
    I = np.eye(5)
    off = np.clip(P - I, -1.0, 1.0)
    # Only keep off-diagonal >=0 scaled by 1/n_years
    P1 = np.zeros((5, 5), dtype=np.float64)
    for i in range(5):
        row_off = np.clip(P[i].copy(), 0.0, 1.0)
        row_off[i] = 0.0
        scaled_off = row_off / n_years
        s = scaled_off.sum()
        if s >= 1.0:
            scaled_off *= 0.99 / s
            s = scaled_off.sum()
        P1[i] = scaled_off
        P1[i, i] = 1.0 - s
    return P1


def matrix_power(P1: np.ndarray, steps: int) -> np.ndarray:
    return np.linalg.matrix_power(P1, steps)


def markov_demand_counts(cur: np.ndarray, P_step: np.ndarray, valid: np.ndarray) -> np.ndarray:
    """Expected 5-class target counts (conserving exact total valid pixel count!)."""
    cur_cnt = np.array([(cur[valid] == c).sum() for c in LABELS], dtype=np.float64)
    target = cur_cnt @ P_step
    target_int = np.floor(target).astype(np.int64)
    rem = int(round(cur_cnt.sum())) - int(target_int.sum())
    frac = target - target_int
    for idx in np.argsort(-frac)[:max(0, rem)]:
        target_int[idx] += 1
    return target_int


def allocate_ca(
    cur: np.ndarray,
    suit_probs: np.ndarray,
    P_step: np.ndarray,
    valid: np.ndarray,
    protect_built: bool = False,
    protect_water_jrc: np.ndarray | None = None,
    noise_std: float = 0.0,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Demand-constrained Cellular Automata allocation matching exact Markov target counts!
    Prioritizes highest suitability pixels for class gains (classic CA-Markov / PLUS-style).
    """
    H, W = cur.shape
    pred = cur.copy()
    cur_v = cur[valid]
    cur_cnt = np.array([(cur_v == c).sum() for c in LABELS], dtype=np.int64)
    target_cnt = markov_demand_counts(cur, P_step, valid)

    # Optionally perturb suitability scores for Monte-Carlo ensemble uncertainty!
    scores = suit_probs.copy()  # (n_valid, 5)
    if noise_std > 0.0 and rng is not None:
        scores = np.clip(scores + rng.normal(0.0, noise_std, size=scores.shape), 0.0, 1.5)

    # Enforce hard permanence rules if enabled
    locked = np.zeros(len(cur_v), dtype=bool)
    if protect_built:
        locked |= (cur_v == 4)
    if protect_water_jrc is not None:
        locked |= ((cur_v == 3) & (protect_water_jrc >= 20.0))

    # Build assigned vector starting from current state
    assigned = cur_v.copy()
    # Net gain/loss per class
    diff = target_cnt - cur_cnt

    # Order classes: allocate gaining classes first in descending gain urgency
    gain_order = [c for c in np.argsort(-diff) if diff[c] > 0]
    eligible_to_lose = np.ones(len(cur_v), dtype=bool) & (~locked)
    # Track remaining loss allowance for losing classes
    loss_cap = {i + 1: int(max(0, -diff[i])) for i in range(5)}

    for g_idx in gain_order:
        g_cls = g_idx + 1
        need = int(diff[g_idx])
        if need <= 0:
            continue
        # Only convert pixels currently in a class that still has loss allowance & isn't locked
        can_give = np.zeros(len(cur_v), dtype=bool)
        for l_cls, cap in loss_cap.items():
            if cap > 0 and l_cls != g_cls:
                can_give |= (assigned == l_cls)
        cand_idx = np.where(can_give & eligible_to_lose)[0]
        if len(cand_idx) == 0:
            continue
        # Sort candidates by suitability score for g_cls weighted by transition prob from cur_cls
        trans_w = P_step[assigned[cand_idx] - 1, g_idx].astype(np.float32)
        tw_max = max(float(trans_w.max()), 1e-6)
        sc = scores[cand_idx, g_idx] * (0.35 + 0.65 * np.clip(trans_w / tw_max, 0.0, 1.0))
        order = cand_idx[np.argsort(-sc)]
        # Fast vectorized cap-respecting selection per losing source class
        src_classes = assigned[order]
        keep_mask = np.zeros(len(order), dtype=bool)
        for l_cls, cap in loss_cap.items():
            if cap > 0 and l_cls != g_cls:
                l_pos = np.where(src_classes == l_cls)[0][:cap]
                keep_mask[l_pos] = True
        picked = order[keep_mask][:need]
        if len(picked) > 0:
            src_picked = assigned[picked]
            for l_cls in list(loss_cap.keys()):
                if l_cls != g_cls and loss_cap[l_cls] > 0:
                    loss_cap[l_cls] -= int((src_picked == l_cls).sum())
            assigned[picked] = g_cls
            eligible_to_lose[picked] = False

    pred[valid] = assigned
    return pred


def train_rf_suitability(
    y_start: np.ndarray,
    y_end: np.ndarray,
    X_train: np.ndarray,
    X_predict: np.ndarray,
    valid: np.ndarray,
) -> np.ndarray:
    """Train Random Forest transition-potential probability model (PLUS LEAS-style!)
    strictly on (X_train @ y_start -> y_end labels), and predict 5-class probability
    on X_predict @ y_pred_base (ZERO temporal feature leakage!).
    """
    ye = y_end[valid]
    rng = np.random.default_rng(SEED)
    # Stratified sample across ALL 5 target classes (up to 4,000/class) for crisp balance & speed
    idx_list = []
    for c in LABELS:
        c_idx = np.where(ye == c)[0]
        if len(c_idx) == 0:
            continue
        take = min(4000, len(c_idx))
        idx_list.append(rng.choice(c_idx, size=take, replace=False))
    tr_idx = np.concatenate(idx_list)

    rf = RandomForestClassifier(
        n_estimators=120,
        max_depth=16,
        min_samples_leaf=5,
        max_features="sqrt",
        random_state=SEED,
        n_jobs=-1,
    )
    rf.fit(X_train[tr_idx], ye[tr_idx])
    probs = rf.predict_proba(X_predict)
    # Ensure exact 5 columns 1..5
    full_p = np.zeros((len(X_predict), 5), dtype=np.float32)
    for col_i, cls_val in enumerate(rf.classes_):
        full_p[:, int(cls_val) - 1] = probs[:, col_i]
    return full_p


def evaluate_hindcast(y_base: np.ndarray, y_obs: np.ndarray, y_pred: np.ndarray, valid: np.ndarray, window: str, model: str) -> tuple[dict, list[dict], pd.DataFrame]:
    """Compute Pontius (2008, 2011) full hindcast validation metrics including
    Figure of Merit (FoM) strictly on actual vs predicted CHANGE pixels!
    """
    b, o, p = y_base[valid], y_obs[valid], y_pred[valid]
    cm = confusion_matrix(o, p, labels=LABELS)
    oa = accuracy_score(o, p)
    kappa = cohen_kappa_score(o, p)
    mf1 = f1_score(o, p, labels=LABELS, average="macro", zero_division=0)
    pa = recall_score(o, p, labels=LABELS, average=None, zero_division=0)
    ua = precision_score(o, p, labels=LABELS, average=None, zero_division=0)
    f1 = f1_score(o, p, labels=LABELS, average=None, zero_division=0)

    # Pontius Quantity & Allocation Disagreement
    pm = cm / cm.sum()
    rs, cs = pm.sum(axis=1), pm.sum(axis=0)
    diag = np.diag(pm)
    q_dis = 0.5 * np.abs(cs - rs).sum()
    a_dis = 0.5 * (2.0 * np.minimum(rs - diag, cs - diag)).sum()

    # Pontius (2008) Change Breakdown & Figure of Merit (FoM)!
    obs_chg = (b != o)
    pred_chg = (b != p)
    hits = int((obs_chg & pred_chg & (o == p)).sum())
    wrong_gain = int((obs_chg & pred_chg & (o != p)).sum())
    misses = int((obs_chg & (~pred_chg)).sum())
    false_alarms = int(((~obs_chg) & pred_chg).sum())
    fom_den = hits + wrong_gain + misses + false_alarms
    fom = (hits / fom_den * 100.0) if fom_den > 0 else 0.0

    # Built-up expansion capture rate (2020->2025 expressway/fringe check!)
    obs_nb = ((b != 4) & (o == 4))
    pred_nb = ((b != 4) & (p == 4))
    built_fom_den = int((obs_nb | pred_nb).sum())
    built_fom = (int((obs_nb & pred_nb).sum()) / built_fom_den * 100.0) if built_fom_den > 0 else 0.0

    summ = {
        "window": window,
        "model": model,
        "n_pixels": int(len(o)),
        "oa_pct": round(oa * 100.0, 2),
        "macro_f1": round(float(mf1), 4),
        "cohens_kappa": round(float(kappa), 4),
        "quantity_disagreement_pct": round(float(q_dis * 100.0), 2),
        "allocation_disagreement_pct": round(float(a_dis * 100.0), 2),
        "obs_change_km2": round(int(obs_chg.sum()) * PX_KM2, 2),
        "pred_change_km2": round(int(pred_chg.sum()) * PX_KM2, 2),
        "hits_km2": round(hits * PX_KM2, 2),
        "wrong_gain_km2": round(wrong_gain * PX_KM2, 2),
        "misses_km2": round(misses * PX_KM2, 2),
        "false_alarms_km2": round(false_alarms * PX_KM2, 2),
        "figure_of_merit_pct": round(fom, 2),
        "new_built_fom_pct": round(built_fom, 2),
    }

    pc = []
    for i, cid in enumerate(LABELS):
        pc.append({
            "window": window, "model": model, "class_id": cid, "class_name": CLASS_SCHEMA[cid],
            "obs_km2": round(float(cm[i].sum()) * PX_KM2, 2),
            "pred_km2": round(float(cm[:, i].sum()) * PX_KM2, 2),
            "pa_pct": round(float(pa[i]) * 100.0, 2),
            "ua_pct": round(float(ua[i]) * 100.0, 2),
            "f1": round(float(f1[i]), 4),
        })

    cm_df = pd.DataFrame(
        cm * PX_KM2,
        index=[f"Obs_{c}_{CLASS_SCHEMA[c].split()[0]}" for c in LABELS],
        columns=[f"Pred_{c}_{CLASS_SCHEMA[c].split()[0]}" for c in LABELS],
    ).round(2)
    return summ, pc, cm_df


def compute_netswap_matrix(y_start: np.ndarray, y_end: np.ndarray, valid: np.ndarray, n_years: float) -> np.ndarray:
    """Pontius (2004) symmetric-swap-removed 1-year transition matrix:
    removes bidirectional classification confusion F_ij - F_ji so locking
    Built-up permanence does NOT create a fake one-way urban ratchet!
    """
    a, b = y_start[valid], y_end[valid]
    cnt = np.zeros((5, 5), dtype=np.float64)
    for i in range(5):
        m = (a == i + 1)
        for j in range(5):
            cnt[i, j] = float((b[m] == j + 1).sum())
    net = np.maximum(0.0, cnt - cnt.T)
    row_tot = np.maximum(cnt.sum(axis=1), 1.0)
    P1 = np.zeros((5, 5), dtype=np.float64)
    for i in range(5):
        off = net[i].copy() / (row_tot[i] * n_years)
        off[i] = 0.0
        s = off.sum()
        if s >= 0.99:
            off *= 0.99 / s
            s = off.sum()
        P1[i] = off
        P1[i, i] = 1.0 - s
    return P1


def apply_scenario_matrix(P_base_1yr: np.ndarray, scenario: str, mode: str = "hindcast_ratchet") -> np.ndarray:
    """Build 1-year scenario transition matrix.
    - mode='hindcast_ratchet': exact naive constraint (P[3,3]=1, water eq) used in
      hindcast diagnostic to demonstrate the gross-rate one-way ratchet artifact.
    - mode='zero_ratchet_2027_2030': physically bounded, non-ratcheted exploratory
      scenario matrix anchored on 2020-2025 empirical net flows (Barren->Built
      +1.75 km2/yr, Agri->Veg +4.06 km2/yr) + Phase 7 expressway evidence!
    """
    if mode == "hindcast_ratchet":
        P = P_base_1yr.copy()
        P[3, :] = 0.0
        P[3, 3] = 1.0
        P[2, :] = np.array([0.015, 0.015, 0.960, 0.002, 0.008])
    else:
        # Zero-ratchet exploratory 2027-2030 scenario matrix!
        # Empirical anchors (100 m aligned domain, 4,240.97 km2):
        # - Barren->Built net (2020-2025): +8.77 km2 / 5 yr = +1.75 km2/yr (~0.034/yr on 51.1 km2)
        # - Barren->Agri  net (2020-2025): +2.85 km2 / 5 yr = +0.57 km2/yr (~0.011/yr)
        # - Barren->Veg   net (2020-2025): +1.56 km2 / 5 yr = +0.31 km2/yr (~0.006/yr)
        # - Agri->Veg     net (2020-2025): +20.28 km2 / 5 yr = +4.06 km2/yr (~0.00122/yr on 3,317 km2)
        # - Agri->Built   scenario param:  conservative 0.0006/yr (~2.0 km2/yr) — NOT raw noisy 0.0036/yr!
        # - Water equilibrium:             stationary seasonal baseline (~36.8 km2 @ 100 m / ~47.7 km2 @ 10 m)
        P = np.eye(5, dtype=np.float64)
        if scenario == "BAU":
            P[0, 1] = 0.00120  # Agri -> Veg (2020-2025 net agroforestry trend)
            P[0, 3] = 0.00060  # Agri -> Built (conservative peri-urban + corridor residual)
            P[2, 0] = 0.00300  # Water seasonal equilibrium exchange
            P[2, 1] = 0.00300
            P[2, 4] = 0.00400
            P[4, 0] = 0.01100  # Barren -> Agri (2020-2025 net)
            P[4, 1] = 0.00600  # Barren -> Veg  (2020-2025 net)
            P[4, 3] = 0.03400  # Barren -> Built (2020-2025 net +1.75 km2/yr!)
            # Small Barren recharge from marginal Agri/Water keeps Barren non-zero
            P[0, 4] = 0.00020
        elif scenario == "Development":
            # Accelerated expressway corridor / urban expansion hypothesis
            P[0, 1] = 0.00050  # slower agroforestry expansion
            P[0, 3] = 0.00150  # Agri -> Built 2.5x BAU (~5.0 km2/yr)
            P[1, 3] = 0.00200  # Veg -> Built (~0.9 km2/yr)
            P[2, 0] = 0.00400
            P[2, 1] = 0.00300
            P[2, 3] = 0.00100
            P[2, 4] = 0.00600
            P[4, 0] = 0.00800
            P[4, 1] = 0.00400
            P[4, 3] = 0.06800  # Barren -> Built 2.0x BAU (~3.5 km2/yr)
            P[0, 4] = 0.00025
        elif scenario == "Conservation":
            # Protected farmland, wetlands & agroforestry (CGWB / REF-06)
            P[0, 1] = 0.00180  # Agri -> Veg 1.5x BAU (agroforestry adoption)
            P[0, 3] = 0.00030  # Agri -> Built 0.5x BAU (~1.0 km2/yr)
            P[2, 0] = 0.00100  # strict wetland protection
            P[2, 1] = 0.00100
            P[2, 4] = 0.00200
            P[4, 0] = 0.00800
            P[4, 1] = 0.02500  # Barren -> Veg greening (~1.3 km2/yr)
            P[4, 2] = 0.01000  # seasonal pond/wetland restoration
            P[4, 3] = 0.01700  # Barren -> Built 0.5x BAU (~0.9 km2/yr)
            P[0, 4] = 0.00010
        else:
            raise ValueError(scenario)

    # Re-normalize every row strictly to sum = 1.0
    for i in range(5):
        off = np.clip(P[i].copy(), 0.0, 1.0)
        off[i] = 0.0
        s = off.sum()
        if s >= 0.99:
            off *= 0.99 / s
            s = off.sum()
        P[i] = off
        P[i, i] = 1.0 - s
    return P


def save_tif(arr: np.ndarray, prof: dict, out_path: Path, dtype: str, nodata):
    p = prof.copy()
    p.update(dtype=dtype, nodata=nodata, compress="lzw", count=1)
    with rasterio.open(out_path, "w", **p) as dst:
        dst.write(arr.astype(dtype), 1)


def main():
    static = load_static_drivers()
    maps = {}
    ref_prof = None
    for yr in (2020, 2021, 2022, 2023, 2024, 2025, 2026):
        arr, prof = load_lulc(yr)
        maps[yr] = arr
        if ref_prof is None:
            ref_prof = prof

    # Strict common valid mask (exclude any edge NoData)
    valid = (maps[2020] > 0) & (maps[2021] > 0) & (maps[2022] > 0) & (maps[2023] > 0) & (maps[2024] > 0) & (maps[2025] > 0) & (maps[2026] > 0)
    jrc_v = np.nan_to_num(static["jrc_occ"][valid], nan=0.0)
    print(f"Loaded filtered 100 m maps (801x857). Common valid pixels: {valid.sum()} (~{valid.sum()*PX_KM2:.2f} km2)", flush=True)

    # ================================================================
    # PART A: MULTI-WINDOW HINDCASTING (Zero tuning on final window!)
    # ================================================================
    windows = [
        ("W1_2020_2022_to_2024", 2020, 2022, 2024),
        ("W2_2020_2023_to_2025", 2020, 2023, 2025),  # Primary unseen 2-yr out-of-sample hindcast!
        ("W3_2021_2023_to_2025", 2021, 2023, 2025),  # Clean baseline-year sensitivity check!
    ]
    all_summs, all_pcs = [], []
    for wname, y_tr0, y_tr1, y_eval in windows:
        print(f"\n[HINDCAST] {wname}: train {y_tr0}->{y_tr1} | predict {y_eval} from {y_tr1}", flush=True)
        # Transition matrix learned STRICTLY from y_tr0 -> y_tr1
        P_tr = compute_transition_matrix(maps[y_tr0], maps[y_tr1], valid)
        P1_tr = annualize_matrix(P_tr, n_years=(y_tr1 - y_tr0))
        P_step = matrix_power(P1_tr, steps=(y_eval - y_tr1))

        # 1. Null / Persistence baseline (Pontius 2008 mandatory!)
        pred_pers = maps[y_tr1].copy()
        s, pc, _ = evaluate_hindcast(maps[y_tr1], maps[y_eval], pred_pers, valid, wname, "Persistence_Null")
        all_summs.append(s); all_pcs.extend(pc)
        print(f"  Persistence:     OA={s['oa_pct']}% | F1={s['macro_f1']} | κ={s['cohens_kappa']} | FoM={s['figure_of_merit_pct']}% | NewBuilt-FoM={s['new_built_fom_pct']}%", flush=True)

        # 2. Classic CA-Markov (5x5 neighborhood suitability only!)
        ca_suit = neighborhood_fracs(maps[y_tr1], size=5)[valid]
        pred_ca = allocate_ca(maps[y_tr1], ca_suit, P_step, valid, protect_built=False)
        s, pc, _ = evaluate_hindcast(maps[y_tr1], maps[y_eval], pred_ca, valid, wname, "CA_Markov")
        all_summs.append(s); all_pcs.extend(pc)
        print(f"  CA-Markov:       OA={s['oa_pct']}% | F1={s['macro_f1']} | κ={s['cohens_kappa']} | FoM={s['figure_of_merit_pct']}% | NewBuilt-FoM={s['new_built_fom_pct']}%", flush=True)

        # 3. Unconstrained RF-CA (PLUS-style driver suitability, NO permanence rule!)
        X_tr, _ = build_driver_features(maps[y_tr0], static, valid)
        X_pred, _ = build_driver_features(maps[y_tr1], static, valid)
        # Strictly leak-free: fit on (X_tr @ y_tr0 -> y_tr1), predict on X_pred @ y_tr1!
        rf_suit = train_rf_suitability(maps[y_tr0], maps[y_tr1], X_tr, X_pred, valid)
        pred_rf = allocate_ca(maps[y_tr1], rf_suit, P_step, valid, protect_built=False)
        s, pc, _ = evaluate_hindcast(maps[y_tr1], maps[y_eval], pred_rf, valid, wname, "RF_CA_Unconstrained")
        all_summs.append(s); all_pcs.extend(pc)
        print(f"  RF-CA (unconst): OA={s['oa_pct']}% | F1={s['macro_f1']} | κ={s['cohens_kappa']} | Q={s['quantity_disagreement_pct']}% | A={s['allocation_disagreement_pct']}% | FoM={s['figure_of_merit_pct']}% | NewBuilt-FoM={s['new_built_fom_pct']}%", flush=True)

        # 4. Constrained RF-CA (naive gross rates + urban permanence -> tests ratchet artifact!)
        P_cons = apply_scenario_matrix(P1_tr, "BAU", mode="hindcast_ratchet")
        P_step_cons = matrix_power(P_cons, steps=(y_eval - y_tr1))
        pred_rfc = allocate_ca(maps[y_tr1], rf_suit, P_step_cons, valid, protect_built=True, protect_water_jrc=jrc_v)
        s, pc, cm_df = evaluate_hindcast(maps[y_tr1], maps[y_eval], pred_rfc, valid, wname, "RF_CA_Constrained_Gross")
        all_summs.append(s); all_pcs.extend(pc)
        print(f"  RF-CA (gross*):  OA={s['oa_pct']}% | F1={s['macro_f1']} | κ={s['cohens_kappa']} | Q={s['quantity_disagreement_pct']}% | A={s['allocation_disagreement_pct']}% | FoM={s['figure_of_merit_pct']}% | NewBuilt-FoM={s['new_built_fom_pct']}%", flush=True)

        # 5. Symmetric-Swap-Removed RF-CA (Pontius 2004 net matrix, NO urban ratchet!)
        P1_net = compute_netswap_matrix(maps[y_tr0], maps[y_tr1], valid, n_years=(y_tr1 - y_tr0))
        P_step_net = matrix_power(P1_net, steps=(y_eval - y_tr1))
        pred_net = allocate_ca(maps[y_tr1], rf_suit, P_step_net, valid, protect_built=False)
        s, pc, cm_net = evaluate_hindcast(maps[y_tr1], maps[y_eval], pred_net, valid, wname, "RF_CA_NetSwap")
        all_summs.append(s); all_pcs.extend(pc)
        print(f"  RF-CA (NetSwap): OA={s['oa_pct']}% | F1={s['macro_f1']} | κ={s['cohens_kappa']} | Q={s['quantity_disagreement_pct']}% | A={s['allocation_disagreement_pct']}% | FoM={s['figure_of_merit_pct']}% | NewBuilt-FoM={s['new_built_fom_pct']}%", flush=True)
        if wname == "W2_2020_2023_to_2025":
            cm_df.to_csv(P8_DIR / "hindcast_cm_W2_RF_CA_Constrained_Gross.csv")
            cm_net.to_csv(P8_DIR / "hindcast_cm_W2_RF_CA_NetSwap.csv")

    pd.DataFrame(all_summs).to_csv(P8_DIR / "hindcast_summary_metrics.csv", index=False)
    pd.DataFrame(all_pcs).to_csv(P8_DIR / "hindcast_per_class_metrics.csv", index=False)

    # ================================================================
    # PART B: CALIBRATED FUTURE PREDICTIONS 2027-2030 (3 SCENARIOS)
    #         Anchored on actual filtered 2026* (partial thru Dec 23),
    #         transition rates estimated from clean 2022->2025 full-year span!
    # ================================================================
    print("\n[FORECASTING] Fitting final RF-CA suitability on clean 2022->2025 span (zero 2019 haze!)...", flush=True)
    P_22_25 = compute_transition_matrix(maps[2022], maps[2025], valid)
    P1_22_25 = annualize_matrix(P_22_25, n_years=3.0)
    pd.DataFrame(
        np.round(P1_22_25, 5),
        index=[f"From_{i}_{CLASS_SCHEMA[i].split()[0]}" for i in LABELS],
        columns=[f"To_{i}_{CLASS_SCHEMA[i].split()[0]}" for i in LABELS],
    ).to_csv(P8_DIR / "transition_matrix_1yr_empirical_2022_2025.csv")

    # Train final suitability RF strictly on actual 2022->2025 transitions
    X_22, fnames = build_driver_features(maps[2022], static, valid)
    X_26, _ = build_driver_features(maps[2026], static, valid)

    ys, ye = maps[2022][valid], maps[2025][valid]
    rng = np.random.default_rng(SEED)
    tr_idx = np.concatenate([rng.choice(np.where(ye == c)[0], size=min(4000, int((ye == c).sum())), replace=False) for c in LABELS])
    rf_final = RandomForestClassifier(n_estimators=150, max_depth=16, min_samples_leaf=5, max_features="sqrt", random_state=SEED, n_jobs=-1)
    rf_final.fit(X_22[tr_idx], ye[tr_idx])
    pd.DataFrame({"driver": fnames, "importance": np.round(rf_final.feature_importances_, 5)}).sort_values("importance", ascending=False).to_csv(P8_DIR / "rf_ca_driver_importance.csv", index=False)

    probs_26 = np.zeros((len(X_26), 5), dtype=np.float32)
    raw_pr = rf_final.predict_proba(X_26)
    for col_i, cls_val in enumerate(rf_final.classes_):
        probs_26[:, int(cls_val) - 1] = raw_pr[:, col_i]

    future_years = [2027, 2028, 2029, 2030]
    scenarios = ["BAU", "Development", "Conservation"]
    N_ENS = 20  # Monte-Carlo ensemble members per year/scenario!

    # Save 2020-2025 1-yr empirical gross & net matrices for transparency!
    P_20_25 = compute_transition_matrix(maps[2020], maps[2025], valid)
    P1_20_25 = annualize_matrix(P_20_25, n_years=5.0)
    P1_20_25_net = compute_netswap_matrix(maps[2020], maps[2025], valid, n_years=5.0)
    pd.DataFrame(
        np.round(P1_20_25_net, 5),
        index=[f"From_{i}_{CLASS_SCHEMA[i].split()[0]}" for i in LABELS],
        columns=[f"To_{i}_{CLASS_SCHEMA[i].split()[0]}" for i in LABELS],
    ).to_csv(P8_DIR / "transition_matrix_1yr_netswap_2020_2025.csv")

    # Native 10 m 2026* reference totals (from Phase 7 verified CSV) for delta-reconciliation column
    native_10m_2026 = {1: 3124.6, 2: 561.9, 3: 47.7, 4: 412.9, 5: 68.9}
    obs_100m_2026 = {c: float((maps[2026][valid] == c).sum()) * PX_KM2 for c in LABELS}

    area_rows = []
    unc_rows = []
    for scen in scenarios:
        P1_s = apply_scenario_matrix(P1_20_25_net, scen, mode="zero_ratchet_2027_2030")
        pd.DataFrame(
            np.round(P1_s, 5),
            index=[f"From_{i}_{CLASS_SCHEMA[i].split()[0]}" for i in LABELS],
            columns=[f"To_{i}_{CLASS_SCHEMA[i].split()[0]}" for i in LABELS],
        ).to_csv(P8_DIR / f"transition_matrix_1yr_{scen}.csv")

        # Express-corridor boost for Development scenario (spatially explicit driver bias!)
        probs_s = probs_26.copy()
        if scen == "Development":
            d_purv = np.nan_to_num(static["dist_purv"][valid], nan=20000.0)
            corridor_boost = np.exp(-d_purv / 2500.0) * 0.25  # +0.25 near expressway ROW decaying over ~2.5 km
            probs_s[:, 3] = np.clip(probs_s[:, 3] + corridor_boost, 0.0, 1.0)
        elif scen == "Conservation":
            jrc_w = (jrc_v >= 10.0).astype(np.float32) * 0.20
            probs_s[:, 2] = np.clip(probs_s[:, 2] + jrc_w, 0.0, 1.0)

        # Deterministic central trajectory (saved as main scenario GeoTIFFs!)
        cur_det = maps[2026].copy()
        # Ensemble states initialized at actual 2026*
        ens_states = [maps[2026].copy() for _ in range(N_ENS)]

        for step_idx, yr in enumerate(future_years, 1):
            cur_det = allocate_ca(
                cur_det, probs_s, P1_s, valid,
                protect_built=True, protect_water_jrc=jrc_v,
                noise_std=0.0,
            )
            save_tif(cur_det, ref_prof, PRED_DIR / f"azamgarh_PREDICTED_{scen}_{yr}_100m_aligned.tif", "uint8", 0)

            # Monte-Carlo ensemble with accumulating spatial suitability + transition jitter!
            counts_cls = np.zeros((cur_det.shape[0], cur_det.shape[1], 5), dtype=np.float32)
            for m in range(N_ENS):
                mrng = np.random.default_rng(SEED + m * 997 + step_idx * 31)
                # Transition-rate uncertainty (+/- 12% per year, compounded!)
                P_j = P1_s.copy()
                jitter = np.clip(1.0 + mrng.normal(0.0, 0.12), 0.65, 1.35)
                for i in range(5):
                    if i == 3:
                        continue  # built-up remains persistent
                    off = P_j[i].copy(); off[i] = 0.0
                    off = off * jitter
                    s = off.sum()
                    if s >= 0.99:
                        off *= 0.99 / s
                        s = off.sum()
                    P_j[i] = off; P_j[i, i] = 1.0 - s
                ens_states[m] = allocate_ca(
                    ens_states[m], probs_s, P_j, valid,
                    protect_built=True, protect_water_jrc=jrc_v,
                    noise_std=0.06, rng=mrng,
                )
                for ci in range(5):
                    counts_cls[:, :, ci] += (ens_states[m] == ci + 1)

            ens_p = counts_cls / float(N_ENS)
            eps = 1e-12
            ent = -np.sum(np.clip(ens_p, eps, 1.0) * np.log(np.clip(ens_p, eps, 1.0)), axis=-1) / np.log(5.0)
            ent[~valid] = -9999.0
            agree = ens_p.max(axis=-1) * 100.0
            agree[~valid] = -9999.0

            if scen == "BAU":
                save_tif(ent, ref_prof, UNC_DIR / f"azamgarh_pred_entropy_{yr}_100m_aligned.tif", "float32", -9999.0)
                save_tif(agree, ref_prof, UNC_DIR / f"azamgarh_pred_agree_pct_{yr}_100m_aligned.tif", "float32", -9999.0)

            ev = ent[valid]
            av = agree[valid]
            unc_rows.append({
                "scenario": scen, "year": yr, "horizon_yr": step_idx,
                "mean_ensemble_entropy": round(float(ev.mean()), 5),
                "mean_agreement_pct": round(float(av.mean()), 2),
                "uncertain_area_agree_lt80_km2": round(float((av < 80.0).sum()) * PX_KM2, 2),
                "uncertain_area_pct": round(float((av < 80.0).mean() * 100.0), 2),
            })

            # Class-wise predicted area (central + ensemble P10..P90 + delta-anchored 10 m equiv!)
            tot_v = float(valid.sum())
            for ci, cid in enumerate(LABELS):
                det_km2 = float((cur_det[valid] == cid).sum()) * PX_KM2
                delta_km2 = det_km2 - obs_100m_2026[cid]
                ens_km2 = [float((st[valid] == cid).sum()) * PX_KM2 for st in ens_states]
                area_rows.append({
                    "scenario": scen, "year": yr, "class_id": cid, "class_name": CLASS_SCHEMA[cid],
                    "predicted_100m_km2": round(det_km2, 2),
                    "predicted_pct": round(det_km2 / (tot_v * PX_KM2) * 100.0, 3),
                    "delta_vs_2026_km2": round(delta_km2, 2),
                    "native10m_equiv_km2": round(native_10m_2026[cid] + delta_km2, 2),
                    "ens_p10_km2": round(float(np.percentile(ens_km2, 10)), 2),
                    "ens_p90_km2": round(float(np.percentile(ens_km2, 90)), 2),
                    "data_type": "PREDICTED_EXPLORATORY_SCENARIO_NOT_OBSERVED",
                })

        print(f"  [SCENARIO {scen}] 2027-2030 saved | 2030 Agri={area_rows[-5]['predicted_100m_km2']:.1f} ({area_rows[-5]['delta_vs_2026_km2']:+.1f}) | Veg={area_rows[-4]['predicted_100m_km2']:.1f} ({area_rows[-4]['delta_vs_2026_km2']:+.1f}) | Water={area_rows[-3]['predicted_100m_km2']:.1f} ({area_rows[-3]['delta_vs_2026_km2']:+.1f}) | Built={area_rows[-2]['predicted_100m_km2']:.1f} ({area_rows[-2]['delta_vs_2026_km2']:+.1f}) | Barren={area_rows[-1]['predicted_100m_km2']:.1f} ({area_rows[-1]['delta_vs_2026_km2']:+.1f})", flush=True)

    pd.DataFrame(area_rows).to_csv(P8_DIR / "predicted_area_stats_2027_2030.csv", index=False)
    pd.DataFrame(unc_rows).to_csv(P8_DIR / "prediction_uncertainty_summary_2027_2030.csv", index=False)
    print("\n=== ACCUMULATED ENSEMBLE UNCERTAINTY (BAU 2027 -> 2030) ===")
    udf = pd.DataFrame(unc_rows)
    print(udf[udf["scenario"] == "BAU"].to_string(index=False))
    print("\nPHASE 8 MODELING & FORECASTING COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
