"""
Phase 5: Render publication-grade accuracy, uncertainty, calibration,
2020 Barren forensic, spatial block reliability, and 2019-2026 covariate drift plots.
"""
from __future__ import annotations

from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

ROOT = Path(__file__).resolve().parents[2]
P5_DIR = ROOT / "data" / "phase5"
OUT_DIR = ROOT / "reports" / "figures" / "phase5"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BG = "#0B1120"
PANEL = "#151F32"
GRID = "#26334D"
TXT = "#E2E8F0"
MUTED = "#94A3B8"
EMERALD = "#10B981"
TEAL = "#14B8A6"
AMBER = "#F59E0B"
CORAL = "#D95F59"
BLUE = "#38BDF8"
PURPLE = "#A855F7"

LULC_COLORS = {1: "#E6C453", 2: "#238B57", 3: "#2585D8", 4: "#D95F59", 5: "#C7A27C"}


def style_ax(ax):
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    for sp in ax.spines.values():
        sp.set_color(GRID)
    ax.grid(color=GRID, linestyle="--", linewidth=0.5, alpha=0.5)


def make_calibration_and_entropy():
    b21 = pd.read_csv(P5_DIR / "calibration_bins_2021_independent_val.csv")
    b20 = pd.read_csv(P5_DIR / "calibration_bins_2020_transfer_val.csv")
    um = pd.read_csv(P5_DIR / "uncertainty_metrics.csv")

    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.4), facecolor=BG)
    ax0, ax1 = axes

    style_ax(ax0)
    ax0.plot([0, 1], [0, 1], color=MUTED, linestyle="--", linewidth=1.3, label="Perfect Calibration")
    ax0.plot(b21["mean_confidence"], b21["empirical_accuracy"], marker="o", linewidth=2.3, color=EMERALD, label="2021 Independent Val (ECE=0.038)")
    ax0.plot(b20["mean_confidence"], b20["empirical_accuracy"], marker="s", linewidth=2.1, color=AMBER, label="2020 Transfer Val (ECE=0.040)")
    ax0.set_xlim(0.30, 1.02); ax0.set_ylim(0.30, 1.02)
    ax0.set_xlabel("Mean Predicted Max Probability", color=TXT, fontsize=9.6)
    ax0.set_ylabel("Empirical Accuracy (vs Consensus Ref)", color=TXT, fontsize=9.6)
    ax0.set_title("Reliability Diagram (RF Probability Calibration)", color=TXT, fontsize=11, fontweight="bold")
    leg0 = ax0.legend(facecolor=BG, edgecolor=GRID, fontsize=8.3, loc="upper left")
    for t in leg0.get_texts():
        t.set_color(TXT)

    style_ax(ax1)
    s21 = um[(um["evaluation"] == "2021_independent_val") & (um["class_id"] > 0)].sort_values("class_id")
    s20 = um[(um["evaluation"] == "2020_transfer_val") & (um["class_id"] > 0)].sort_values("class_id")
    x = np.arange(5); bw = 0.36
    ax1.bar(x - bw / 2, s21["mean_entropy_norm"], width=bw, color=EMERALD, label="2021 Independent Val")
    ax1.bar(x + bw / 2, s20["mean_entropy_norm"], width=bw, color=CORAL, label="2020 Transfer Val")
    for i, (v1, v2) in enumerate(zip(s21["mean_entropy_norm"], s20["mean_entropy_norm"])):
        ax1.text(i - bw / 2, v1 + 0.008, f"{v1:.2f}", ha="center", color=TXT, fontsize=7.8, fontweight="bold")
        ax1.text(i + bw / 2, v2 + 0.008, f"{v2:.2f}", ha="center", color=TXT, fontsize=7.8, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(["Agri", "Veg", "Water", "Built-up", "Barren"], color=TXT, fontsize=9.2)
    ax1.set_ylim(0, max(s20["mean_entropy_norm"]) + 0.08)
    ax1.set_ylabel("Mean Normalized Shannon Entropy (0–1)", color=TXT, fontsize=9.6)
    ax1.set_title("Class-Wise Predictive Uncertainty (2021 vs 2020 Transfer)", color=TXT, fontsize=11, fontweight="bold")
    leg1 = ax1.legend(facecolor=BG, edgecolor=GRID, fontsize=8.3)
    for t in leg1.get_texts():
        t.set_color(TXT)

    fig.suptitle("Random Forest Calibration & Class-Wise Uncertainty Analysis (Phase 5)", color=TXT, fontsize=12.8, fontweight="bold")
    fig.text(0.02, 0.01, "Measured against ESA WorldCover ∩ Dynamic World consensus — NOT manual field-verified ground truth (HRI audit pending)", color=MUTED, fontsize=8.0)
    fig.tight_layout(rect=[0.01, 0.03, 0.99, 0.93])
    out = OUT_DIR / "calibration_and_class_uncertainty.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_barren_forensic():
    bf = pd.read_csv(P5_DIR / "barren_2020_forensic.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.5), facecolor=BG)
    ax0, ax1 = axes

    labels_short = {
        "2021_Ref_Barren_All": "2021 Ref\nBarren\n(n=250)",
        "2020_Correct_Barren": "2020 Correct\nBarren\n(n=163)",
        "2020_Confused_as_built": "2020 →\nBuilt-up\n(n=17)",
        "2020_Confused_as_agri": "2020 →\nAgri\n(n=12)",
        "2020_Confused_as_water": "2020 →\nWater\n(n=8)",
    }
    cols = [MUTED, EMERALD, CORAL, "#E6C453", BLUE]
    x = np.arange(len(bf))

    # Left: % still Bare(60) in ESA v200 (2021) + Entropy
    style_ax(ax0)
    ax0.bar(x, bf["esa_v200_2021_is_60_pct"], color=cols, width=0.58, alpha=0.9)
    for i, v in enumerate(bf["esa_v200_2021_is_60_pct"]):
        ax0.text(i, v + 2.0, f"{v:.1f}%", ha="center", color=TXT, fontsize=8.4, fontweight="bold")
    ax0.set_xticks(x)
    ax0.set_xticklabels([labels_short.get(g, g) for g in bf["group"]], color=TXT, fontsize=8.2)
    ax0.set_ylim(0, 114)
    ax0.set_ylabel("% Still Labeled Bare (60) in ESA v200 (2021)", color=TXT, fontsize=9.3)
    ax0.set_title("ESA v100→v200 Label Persistence Check", color=TXT, fontsize=11, fontweight="bold")

    # Right: RF Entropy & Key Spectral Driver (post_NDVI vs JRC Occ scaled)
    style_ax(ax1)
    bw = 0.27
    ax1.bar(x - bw, bf["rf_entropy_norm"], width=bw, color=PURPLE, label="Mean RF Entropy (0–1)")
    ax1.bar(x, bf["post_NDVI"], width=bw, color="#E6C453", label="Post-Monsoon NDVI")
    ax1.bar(x + bw, bf["jrc_gsw_occ"] / 100.0, width=bw, color=BLUE, label="JRC Water Occ (÷100)")
    ax1.set_xticks(x)
    ax1.set_xticklabels([labels_short.get(g, g) for g in bf["group"]], color=TXT, fontsize=8.2)
    ax1.axhline(0, color=MUTED, linewidth=0.8)
    ax1.set_ylim(-0.06, 0.78)
    ax1.set_ylabel("Metric Value", color=TXT, fontsize=9.5)
    ax1.set_title("Why 2020 Barren Failed: Entropy, Vegetation & Inundation", color=TXT, fontsize=11, fontweight="bold")
    leg1 = ax1.legend(facecolor=BG, edgecolor=GRID, fontsize=8.0, loc="upper center", ncol=3)
    for t in leg1.get_texts():
        t.set_color(TXT)

    fig.suptitle("Forensic Diagnosis: 2020 Barren / Open Land Transfer Weakness (96.4% → 81.5%)", color=TXT, fontsize=12.6, fontweight="bold")
    fig.text(0.02, 0.01, "0% of 2020→Built-up errors are Built-up in ESA v200 (2021); all error groups show 3–4× elevated RF entropy (0.50–0.61 vs 0.16)", color=MUTED, fontsize=8.0)
    fig.tight_layout(rect=[0.01, 0.03, 0.99, 0.93])
    out = OUT_DIR / "barren_2020_forensic.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_spatial_uncertainty_map():
    blocks = gpd.read_file(P5_DIR / "spatial_block_uncertainty.geojson")
    dist = gpd.read_file(ROOT / "data" / "boundaries" / "verified_boundary_files" / "azamgarh_verified_boundary_epsg32644.geojson")
    val_p = pd.read_csv(P5_DIR / "val21_with_probabilities.csv")
    pts = gpd.GeoDataFrame(val_p, geometry=gpd.points_from_xy(val_p["x_utm44n"], val_p["y_utm44n"]), crs="EPSG:32644")

    fig, axes = plt.subplots(1, 2, figsize=(14.4, 7.2), facecolor=BG)
    ax0, ax1 = axes

    # Left: Validation block reliability tiers
    style_ax(ax0)
    tr = blocks[blocks["split"] == "train"]
    va = blocks[blocks["split"] == "val"]
    tr.plot(ax=ax0, facecolor="#1E293B88", edgecolor="#33415555", linewidth=0.6)
    tier_col = {"RELIABLE": EMERALD, "MODERATE_UNCERTAINTY": AMBER, "HIGH_UNCERTAINTY": CORAL}
    for tier, c in tier_col.items():
        sub = va[va["reliability_tier"] == tier]
        if len(sub):
            sub.plot(ax=ax0, facecolor=c, edgecolor=BG, linewidth=0.9, alpha=0.82)
    dist.boundary.plot(ax=ax0, color=TXT, linewidth=1.4)
    ax0.set_xticks([]); ax0.set_yticks([])
    ax0.set_xlabel(""); ax0.set_ylabel("")
    ax0.set_title("Validation Block Reliability Tiers (64 Blocks)\nReliable: 28  |  Moderate: 29  |  High Uncertainty: 5", color=TXT, fontsize=10.6, fontweight="bold", pad=8)
    handles = [
        mpatches.Patch(facecolor=EMERALD, label="Reliable (Err <5%, H <0.25)"),
        mpatches.Patch(facecolor=AMBER, label="Moderate (Err 5–15% or H 0.25–0.35)"),
        mpatches.Patch(facecolor=CORAL, label="High Uncertainty (Err ≥15% or H ≥0.35)"),
        mpatches.Patch(facecolor="#1E293B", edgecolor="#475569", label="Train Blocks (excluded from eval)"),
    ]
    l0 = ax0.legend(handles=handles, loc="lower left", facecolor=BG, edgecolor=GRID, fontsize=7.9)
    for t in l0.get_texts():
        t.set_color(TXT)

    # Right: Per-sample RF entropy & error markers
    style_ax(ax1)
    dist.boundary.plot(ax=ax1, color=TXT, linewidth=1.3, zorder=1)
    sc = ax1.scatter(pts.geometry.x, pts.geometry.y, c=pts["rf_entropy_norm"], cmap="inferno", s=16, vmin=0, vmax=0.85, alpha=0.88, zorder=2)
    errs = pts[~pts["rf_correct_vs_consensus"]]
    ax1.scatter(errs.geometry.x, errs.geometry.y, facecolors="none", edgecolors="#38BDF8", s=46, linewidths=1.1, label=f"Misclassified vs Consensus (n={len(errs)})", zorder=3)
    ax1.set_xticks([]); ax1.set_yticks([])
    ax1.set_xlabel(""); ax1.set_ylabel("")
    ax1.set_title("Point-Level RF Entropy (H) & Error Hotspots (n=1,250)\nSE Err: 7.78%  |  SW: 7.22%  |  NE: 5.08%  |  NW: 5.00%", color=TXT, fontsize=10.6, fontweight="bold", pad=8)
    cbar = fig.colorbar(sc, ax=ax1, fraction=0.042, pad=0.02)
    cbar.set_label("Normalized Shannon Entropy (H)", color=TXT, fontsize=9)
    cbar.ax.tick_params(colors=MUTED)
    l1 = ax1.legend(loc="lower left", facecolor=BG, edgecolor=GRID, fontsize=8.0)
    for t in l1.get_texts():
        t.set_color(TXT)

    fig.suptitle("Spatial Uncertainty & Unreliable Zone Diagnostics — Azamgarh District (Phase 5)", color=TXT, fontsize=12.8, fontweight="bold", y=0.97)
    fig.tight_layout(rect=[0.01, 0.02, 0.99, 0.93])
    out = OUT_DIR / "spatial_uncertainty_map.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_temporal_drift():
    dr = pd.read_csv(P5_DIR / "temporal_covariate_drift_2019_2026.csv")
    piv = dr.pivot(index="year", columns="index", values="ks_stat_vs_2021")[["NDVI", "NDWI", "MNDWI", "NDBI", "BSI"]]
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.3), facecolor=BG)

    ax0, ax1 = axes
    style_ax(ax0)
    im = ax0.imshow(piv.values, aspect="auto", cmap="magma", vmin=0, vmax=0.70)
    ax0.set_xticks(range(5)); ax0.set_xticklabels(piv.columns, color=TXT, fontsize=9.5)
    ax0.set_yticks(range(len(piv.index)))
    ax0.set_yticklabels([f"{y} ({'ref' if y in (2020,2021) else 'no ref'})" for y in piv.index], color=TXT, fontsize=8.8)
    ax0.grid(False)
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v = piv.values[i, j]
            fg = "#0B1120" if v > 0.40 else TXT
            ax0.text(j, i, f"{v:.2f}", ha="center", va="center", color=fg, fontsize=8.2, fontweight="bold")
    cbar = fig.colorbar(im, ax=ax0, pad=0.02)
    cbar.set_label("KS Statistic vs 2021", color=TXT, fontsize=9)
    cbar.ax.tick_params(colors=MUTED)
    ax0.set_title("Per-Index Distribution Drift vs 2021 (KS Stat)", color=TXT, fontsize=11, fontweight="bold")

    style_ax(ax1)
    means = piv.mean(axis=1)
    colors = [CORAL if v >= 0.25 else (AMBER if v >= 0.12 else EMERALD) for v in means]
    ax1.bar(means.index, means.values, color=colors, width=0.62)
    for yr, v in means.items():
        ax1.text(yr, v + 0.014, f"{v:.3f}", ha="center", color=TXT, fontsize=8.2, fontweight="bold")
    ax1.axhline(0.12, color=AMBER, linestyle="--", linewidth=1.2, label="Moderate drift (0.12)")
    ax1.axhline(0.25, color=CORAL, linestyle="--", linewidth=1.2, label="High drift (0.25)")
    ax1.set_xticks(range(2019, 2027))
    ax1.set_xticklabels([str(y) + ("*" if y == 2026 else "") for y in range(2019, 2027)], color=TXT)
    ax1.set_ylim(0, 0.58)
    ax1.set_ylabel("Mean KS Statistic Across 5 Indices", color=TXT, fontsize=9.5)
    ax1.set_title("Temporal Transfer Risk Proxy (2019–2026 vs 2021)", color=TXT, fontsize=11, fontweight="bold")
    leg = ax1.legend(facecolor=BG, edgecolor=GRID, fontsize=8.2)
    for t in leg.get_texts():
        t.set_color(TXT)

    fig.suptitle("Temporal Transfer Limitations — Genuine Spectral Covariate Drift vs 2021 Baseline", color=TXT, fontsize=12.6, fontweight="bold")
    fig.text(0.02, 0.01, "NOT annual accuracy! Independent ESA WorldCover exists only for 2020–2021. High drift in 2019 & 2022 warns against blind frozen-model transfer.", color=MUTED, fontsize=8.0)
    fig.tight_layout(rect=[0.01, 0.03, 0.99, 0.93])
    out = OUT_DIR / "temporal_covariate_drift_2019_2026.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def main():
    make_calibration_and_entropy()
    make_barren_forensic()
    make_spatial_uncertainty_map()
    make_temporal_drift()


if __name__ == "__main__":
    main()
