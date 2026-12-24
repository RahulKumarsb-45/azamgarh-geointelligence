"""
Phase 4: Render publication-grade sampling, spatial-split, feature-importance,
and independent validation diagnostic charts.
"""
from __future__ import annotations

from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

ROOT = Path(__file__).resolve().parents[2]
REF_DIR = ROOT / "data" / "reference_samples"
VAL_DIR = ROOT / "data" / "validation"
OUT_DIR = ROOT / "reports" / "figures" / "phase4"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BG = "#0B1120"
PANEL = "#151F32"
GRID = "#26334D"
TXT = "#E2E8F0"
MUTED = "#94A3B8"
EMERALD = "#10B981"
BLUE = "#38BDF8"
AMBER = "#F59E0B"
CORAL = "#D95F59"

LULC_COLORS = {
    1: "#E6C453",  # Agriculture / Cropland
    2: "#238B57",  # Vegetation
    3: "#2585D8",  # Water Bodies
    4: "#D95F59",  # Built-up Areas
    5: "#C7A27C",  # Barren / Open Land
}
LULC_NAMES = {
    1: "Agriculture / Cropland",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up Areas",
    5: "Barren / Open Land",
}


def style_ax(ax):
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    for sp in ax.spines.values():
        sp.set_color(GRID)
    ax.grid(color=GRID, linestyle="--", linewidth=0.5, alpha=0.5)


def make_spatial_map():
    blocks = gpd.read_file(REF_DIR / "spatial_blocks_5km_epsg32644.geojson")
    dist = gpd.read_file(ROOT / "data" / "boundaries" / "verified_boundary_files" / "azamgarh_verified_boundary_epsg32644.geojson")
    pts = gpd.read_file(REF_DIR / "reference_samples_2021.geojson").to_crs("EPSG:32644")

    fig, axes = plt.subplots(1, 2, figsize=(14.4, 7.2), facecolor=BG)
    ax0, ax1 = axes

    # Left: 5 km x 5 km Train vs Val spatial blocks
    style_ax(ax0)
    blocks[blocks["split"] == "train"].plot(ax=ax0, facecolor="#10B98128", edgecolor="#10B98188", linewidth=0.8)
    blocks[blocks["split"] == "val"].plot(ax=ax0, facecolor="#A855F738", edgecolor="#A855F7CC", linewidth=1.0)
    dist.boundary.plot(ax=ax0, color=TXT, linewidth=1.4)
    ax0.set_title(f"5 km × 5 km Spatial Block Split (EPSG:32644)\nTrain: {(blocks['split']=='train').sum()} blocks (70%)  |  Val: {(blocks['split']=='val').sum()} blocks (30%)", color=TXT, fontsize=10.8, fontweight="bold", pad=8)
    ax0.set_xlabel(""); ax0.set_ylabel("")
    ax0.set_xticks([]); ax0.set_yticks([])
    handles0 = [
        mpatches.Patch(facecolor="#10B98144", edgecolor="#10B981", label="TRAIN Blocks (148)"),
        mpatches.Patch(facecolor="#A855F755", edgecolor="#A855F7", label="VALIDATION Blocks (64) — Untouched"),
    ]
    l0 = ax0.legend(handles=handles0, loc="lower left", facecolor=BG, edgecolor=GRID, fontsize=8.4)
    for t in l0.get_texts():
        t.set_color(TXT)

    # Right: Reference samples colored by 5 LULC classes
    style_ax(ax1)
    dist.boundary.plot(ax=ax1, color=TXT, linewidth=1.4, zorder=1)
    for cid, col in LULC_COLORS.items():
        sub = pts[pts["class_id"] == cid]
        ax1.scatter(sub.geometry.x, sub.geometry.y, s=7, c=col, alpha=0.82, edgecolors="none", label=f"{cid}. {LULC_NAMES[cid]} (n={len(sub)})", zorder=2)
    ax1.set_title(f"2021 Consensus Reference Samples (n={len(pts)})\nRound-Robin De-clustered Across All Blocks", color=TXT, fontsize=10.8, fontweight="bold", pad=8)
    ax1.set_xlabel(""); ax1.set_ylabel("")
    ax1.set_xticks([]); ax1.set_yticks([])
    l1 = ax1.legend(loc="lower left", facecolor=BG, edgecolor=GRID, fontsize=8.0, markerscale=2.0)
    for t in l1.get_texts():
        t.set_color(TXT)

    fig.suptitle("Azamgarh District — Spatial-Block Leakage-Free Sampling Design (Phase 4)", color=TXT, fontsize=13, fontweight="bold", y=0.97)
    fig.text(0.02, 0.01, "Provenance: ESA WorldCover v200 (2021) ∩ Google Dynamic World V1 (2021 mode)  |  NOT manual field-GPS ground truth", color=MUTED, fontsize=8.1)
    fig.tight_layout(rect=[0.01, 0.025, 0.99, 0.93])
    out = OUT_DIR / "spatial_blocks_and_samples.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_confusion_matrices():
    tags = [
        ("2021_val_gee_smilerf_10m", "2021 Independent Val\n(GEE smileRF @ 10 m)"),
        ("2021_val_sklearn_rf", "2021 Independent Val\n(scikit-learn RF)"),
        ("2020_transfer_val_sklearn_rf", "2020 Cross-Year Transfer\n(Trained on 2021)*"),
    ]
    summ = pd.read_csv(VAL_DIR / "validation_metrics_summary.csv").set_index("evaluation")
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.8), facecolor=BG)
    short = ["Agri", "Veg", "Water", "Built", "Barren"]

    for ax, (tag, title) in zip(axes, tags):
        p = VAL_DIR / f"confusion_matrix_{tag}.csv"
        if not p.exists():
            continue
        cm = pd.read_csv(p, index_col=0).to_numpy()
        row_norm = cm / np.maximum(cm.sum(axis=1, keepdims=True), 1) * 100.0
        im = ax.imshow(row_norm, cmap="viridis", vmin=0, vmax=100)
        ax.set_xticks(range(5)); ax.set_xticklabels(short, color=TXT, fontsize=8.8)
        ax.set_yticks(range(5)); ax.set_yticklabels(short, color=TXT, fontsize=8.8)
        ax.set_xlabel("Predicted Class", color=TXT, fontsize=9.2)
        ax.set_ylabel("Reference Class", color=TXT, fontsize=9.2)
        for i in range(5):
            for j in range(5):
                fg = "#0B1120" if row_norm[i, j] > 55 else TXT
                ax.text(j, i, f"{int(cm[i,j])}\n({row_norm[i,j]:.0f}%)", ha="center", va="center", color=fg, fontsize=7.6, fontweight="bold")
        s = summ.loc[tag]
        ax.set_title(f"{title}\nOA={s['overall_accuracy_pct']:.2f}%  |  F1={s['macro_f1']:.3f}  |  κ={s['cohens_kappa']:.3f}", color=TXT, fontsize=10, fontweight="bold", pad=8)

    fig.suptitle("Independent Spatial-Block Validation Confusion Matrices (Row % = Producer's Accuracy)", color=TXT, fontsize=12.8, fontweight="bold", y=0.98)
    fig.text(0.02, 0.01, "*2020 transfer tested against ESA WorldCover v100 (2020) ∩ DW 2020 — note documented v100→v200 Bare/Tree class shift caveat  |  Agreement vs consensus ref, NOT field GPS", color=MUTED, fontsize=8.0)
    fig.tight_layout(rect=[0.01, 0.07, 0.99, 0.91])
    out = OUT_DIR / "confusion_matrices_phase4.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_feature_importance():
    fi = pd.read_csv(VAL_DIR / "rf_feature_importance.csv").head(18).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10.5, 6.8), facecolor=BG)
    style_ax(ax)
    y = np.arange(len(fi))
    ax.barh(y, fi["perm_macro_f1_drop_mean"], xerr=fi["perm_macro_f1_drop_std"], color=EMERALD, alpha=0.88, ecolor=AMBER, capsize=3, label="Permutation Drop (Macro-F1)")
    ax.set_yticks(y); ax.set_yticklabels(fi["feature"], color=TXT, fontsize=9)
    ax.set_xlabel("Mean Macro-F1 Drop When Permuted (Independent Diagnostic)", color=TXT, fontsize=9.8)
    ax.set_title("Top 18 Sentinel-2 Features Driving 5-Class Separation (Random Forest)\nMulti-Season + Phenology Stack (35 Pure Spectral Features)", color=TXT, fontsize=12, fontweight="bold", pad=10)
    fig.tight_layout()
    out = OUT_DIR / "rf_feature_importance.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_class_metrics():
    pc = pd.read_csv(VAL_DIR / "validation_metrics_per_class.csv")
    sub = pc[pc["evaluation"] == "2021_val_gee_smilerf_10m"].sort_values("class_id")
    fig, ax = plt.subplots(figsize=(10.6, 5.2), facecolor=BG)
    style_ax(ax)
    x = np.arange(len(sub))
    bw = 0.25
    ax.bar(x - bw, sub["producers_accuracy_pct"], width=bw, color=BLUE, label="Producer's Accuracy (Recall %)")
    ax.bar(x, sub["users_accuracy_pct"], width=bw, color=EMERALD, label="User's Accuracy (Precision %)")
    ax.bar(x + bw, sub["f1_score"] * 100.0, width=bw, color=AMBER, label="F1-Score (×100)")
    for i, r in enumerate(sub.itertuples()):
        ax.text(i + bw, r.f1_score * 100 + 1.2, f"{r.f1_score:.2f}", ha="center", color=TXT, fontsize=8.2, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{c}\n(n={n})" for c, n in zip(sub["class_name"], sub["support_val_n"])], color=TXT, fontsize=8.8)
    ax.set_ylim(0, 110)
    ax.set_ylabel("Score (%)", color=TXT, fontsize=9.8)
    ax.set_title("Per-Class Independent Validation Performance — GEE smileRandomForest @ Native 10 m\n(2021 Untouched 5 km Spatial Validation Blocks)", color=TXT, fontsize=11.8, fontweight="bold", pad=10)
    leg = ax.legend(facecolor=BG, edgecolor=GRID, fontsize=8.5, loc="lower right")
    for t in leg.get_texts():
        t.set_color(TXT)
    fig.tight_layout()
    out = OUT_DIR / "class_metrics_gee_10m.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def main():
    make_spatial_map()
    make_confusion_matrices()
    make_feature_importance()
    make_class_metrics()


if __name__ == "__main__":
    main()
