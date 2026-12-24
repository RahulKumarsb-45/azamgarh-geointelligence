"""
Generate publication-grade Phase 8 visualizations for AZAMGARH GEOINTELLIGENCE.
All figures use the locked dark-navy dashboard aesthetic (#0B1120 / #151F32)
and locked 5-class LULC palette, with persistent PREDICTED badges on all
2027-2030 maps.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import ListedColormap, BoundaryNorm
import numpy as np
import pandas as pd
import rasterio

ROOT = Path(__file__).resolve().parents[2]
FILT_DIR = ROOT / "data" / "outputs" / "lulc_filtered_maps"
PRED_DIR = ROOT / "data" / "outputs" / "predicted_lulc_maps"
UNC_DIR = ROOT / "data" / "outputs" / "prediction_uncertainty"
P8_DIR = ROOT / "data" / "phase8"
BND_DIR = ROOT / "data" / "boundaries" / "verified_boundary_files"
FIG_DIR = ROOT / "reports" / "figures" / "phase8"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Theme palette
BG = "#0B1120"
PANEL = "#151F32"
GRID = "#26334D"
TXT = "#E2E8F0"
MUTED = "#94A3B8"
EMERALD = "#10B981"
TEAL = "#14B8A6"
AMBER = "#F59E0B"
ROSE = "#F43F5E"
SKY = "#38BDF8"
VIOLET = "#A78BFA"

# Locked 5-class LULC palette
CLASS_INFO = {
    1: ("Agriculture / Cropland", "#E6C453"),
    2: ("Vegetation", "#238B57"),
    3: ("Water Bodies", "#2585D8"),
    4: ("Built-up Areas", "#D95F59"),
    5: ("Barren / Open Land", "#C7A27C"),
}
LULC_CMAP = ListedColormap([BG] + [CLASS_INFO[i][1] for i in range(1, 6)])
LULC_NORM = BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5, 4.5, 5.5], LULC_CMAP.N)

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": PANEL,
    "axes.edgecolor": GRID,
    "axes.labelcolor": TXT,
    "text.color": TXT,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "font.family": "DejaVu Sans",
    "savefig.facecolor": BG,
    "savefig.dpi": 200,
})


def load_tif_with_extent(path: Path):
    with rasterio.open(path) as ds:
        arr = ds.read(1)
        b = ds.bounds
        extent = [b.left, b.right, b.bottom, b.top]
    return arr, extent


def load_vectors():
    bnd = gpd.read_file(BND_DIR / "azamgarh_verified_boundary_epsg32644.geojson")
    exp = gpd.read_file(BND_DIR / "azamgarh_expressways_epsg32644.geojson")
    return bnd, exp


def add_predicted_badge(ax, text="PREDICTED (EXPLORATORY) · NOT OBSERVED"):
    ax.text(
        0.5, 0.03, text,
        transform=ax.transAxes,
        ha="center", va="bottom",
        fontsize=6.8, fontweight="bold", color="#FEF3C7",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#92400E", edgecolor="#F59E0B", linewidth=0.9, alpha=0.93),
        zorder=10,
    )


def style_map_ax(ax, bnd, exp, title, xlim, ylim):
    ax.set_facecolor(BG)
    bnd.boundary.plot(ax=ax, color="#CBD5E1", linewidth=0.85, zorder=4)
    exp.plot(ax=ax, color="#F8FAFC", linewidth=0.95, linestyle="--", alpha=0.9, zorder=5)
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_edgecolor(GRID)
        sp.set_linewidth(0.8)
    ax.set_title(title, fontsize=10.5, fontweight="bold", color=TXT, pad=6)


def make_hindcast_comparison():
    df = pd.read_csv(P8_DIR / "hindcast_summary_metrics.csv")
    windows = ["W1_2020_2022_to_2024", "W2_2020_2023_to_2025", "W3_2021_2023_to_2025"]
    wlabels = ["W1\n2020→2022→2024", "W2 (Primary)\n2020→2023→2025", "W3\n2021→2023→2025"]
    models = ["Persistence_Null", "CA_Markov", "RF_CA_Unconstrained", "RF_CA_Constrained_Gross", "RF_CA_NetSwap"]
    mlabels = ["Persistence (Null)", "CA-Markov", "RF-CA (Unconst.)", "RF-CA (Gross*)", "RF-CA (NetSwap)"]
    mcolors = ["#64748B", "#38BDF8", "#A78BFA", "#F43F5E", "#10B981"]

    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.8))
    fig.subplots_adjust(left=0.055, right=0.985, top=0.77, bottom=0.19, wspace=0.22)

    x = np.arange(len(windows))
    bw = 0.16

    # Panel 1: Figure of Merit (FoM %)
    ax = axes[0]
    for i, (m, ml, mc) in enumerate(zip(models, mlabels, mcolors)):
        vals = [float(df[(df.window == w) & (df.model == m)]["figure_of_merit_pct"].iloc[0]) for w in windows]
        bars = ax.bar(x + (i - 2) * bw, vals, bw, color=mc, edgecolor=BG, linewidth=0.5, label=ml)
        for b, v in zip(bars, vals):
            if v > 0:
                ax.text(b.get_x() + b.get_width() / 2, v + 0.06, f"{v:.2f}", ha="center", va="bottom", fontsize=6.4, color=TXT, rotation=90)
    ax.set_ylim(0, 4.55)
    ax.set_xticks(x); ax.set_xticklabels(wlabels, fontsize=8.5)
    ax.set_ylabel("Figure of Merit (%)", fontsize=9.5)
    ax.set_title("(a) Change Allocation Skill — FoM (%)\nHigher = better; typical urban 10-yr ref: 10–30%", fontsize=9.8, fontweight="bold", pad=8)
    ax.grid(axis="y", color=GRID, linestyle="--", alpha=0.5)
    ax.axhline(10.0, color=AMBER, linestyle=":", linewidth=1.0, alpha=0.7)

    # Panel 2: Overall Accuracy (%)
    ax = axes[1]
    for i, (m, ml, mc) in enumerate(zip(models, mlabels, mcolors)):
        vals = [float(df[(df.window == w) & (df.model == m)]["oa_pct"].iloc[0]) for w in windows]
        bars = ax.bar(x + (i - 2) * bw, vals, bw, color=mc, edgecolor=BG, linewidth=0.5)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.08, f"{v:.1f}", ha="center", va="bottom", fontsize=6.2, color=TXT, rotation=90)
    ax.set_ylim(89.0, 93.8)
    ax.set_xticks(x); ax.set_xticklabels(wlabels, fontsize=8.5)
    ax.set_ylabel("Overall Accuracy (%)", fontsize=9.5)
    ax.set_title("(b) Overall Map Accuracy — OA (%)\nPersistence leads due to ~92% static landscape", fontsize=9.8, fontweight="bold", pad=8)
    ax.grid(axis="y", color=GRID, linestyle="--", alpha=0.5)

    # Panel 3: Quantity vs Allocation Disagreement (W2 stacked!)
    ax = axes[2]
    w2 = df[df.window == "W2_2020_2023_to_2025"]
    idx = np.arange(len(models))
    qvals = [float(w2[w2.model == m]["quantity_disagreement_pct"].iloc[0]) for m in models]
    avals = [float(w2[w2.model == m]["allocation_disagreement_pct"].iloc[0]) for m in models]
    ax.bar(idx, qvals, 0.56, color=AMBER, edgecolor=BG, label="Quantity Disagreement (%)")
    ax.bar(idx, avals, 0.56, bottom=qvals, color=SKY, edgecolor=BG, label="Allocation Disagreement (%)")
    for k, (qv, av) in enumerate(zip(qvals, avals)):
        ax.text(k, qv + av + 0.14, f"{qv+av:.2f}%", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=TXT)
        ax.text(k, qv / 2, f"{qv:.1f}", ha="center", va="center", fontsize=6.8, color="#0B1120", fontweight="bold")
    ax.set_ylim(0, 10.1)
    ax.set_xticks(idx); ax.set_xticklabels(["Persist.", "CA-\nMarkov", "RF-CA\nUnconst.", "RF-CA\nGross*", "RF-CA\nNetSwap"], fontsize=8.2)
    ax.set_ylabel("Disagreement (% of District)", fontsize=9.5)
    ax.set_title("(c) W2 Pontius Q/A Disagreement (%)\nGross* lock raises Q via urban ratchet", fontsize=9.8, fontweight="bold", pad=8)
    ax.grid(axis="y", color=GRID, linestyle="--", alpha=0.5)
    ax.legend(loc="upper left", fontsize=7.6, facecolor=BG, edgecolor=GRID)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.895), ncol=5, fontsize=8.5, facecolor=PANEL, edgecolor=GRID)

    fig.suptitle("Phase 8 · Multi-Window Historical Hindcast Validation (100 m Aligned, Zero Tuning on W2)", fontsize=13.5, fontweight="bold", color=TXT, y=0.965)
    fig.text(
        0.5, 0.035,
        "Scientific Note: RF-CA (NetSwap) achieves highest FoM on all 3 windows (2.04%–3.49%), yet absolute FoM remains LOW due to 2-year swap noise. "
        "Only RF-CA (Gross*) captures positive NewBuilt-FoM (4.92%–5.89%) — via an urban permanence lock that creates a gross-rate ratchet artifact.",
        ha="center", va="center", fontsize=8.1, color=MUTED, style="italic",
    )
    out = FIG_DIR / "hindcast_model_comparison.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"Saved {out.name}")


def make_bau_grid():
    bnd, exp = load_vectors()
    minx, miny, maxx, maxy = bnd.total_bounds
    pad = 2500
    xlim, ylim = (minx - pad, maxx + pad), (miny - pad, maxy + pad)

    years = [2027, 2028, 2029, 2030]
    fig, axes = plt.subplots(2, 2, figsize=(13.6, 12.2))
    fig.subplots_adjust(left=0.03, right=0.97, top=0.895, bottom=0.10, wspace=0.05, hspace=0.10)

    df = pd.read_csv(P8_DIR / "predicted_area_stats_2027_2030.csv")
    for ax, yr in zip(axes.ravel(), years):
        arr, ext = load_tif_with_extent(PRED_DIR / f"azamgarh_PREDICTED_BAU_{yr}_100m_aligned.tif")
        ax.imshow(arr, extent=ext, cmap=LULC_CMAP, norm=LULC_NORM, interpolation="nearest", zorder=2)
        sub = df[(df.scenario == "BAU") & (df.year == yr)]
        built = float(sub[sub.class_id == 4]["predicted_100m_km2"].iloc[0])
        agri = float(sub[sub.class_id == 1]["predicted_100m_km2"].iloc[0])
        style_map_ax(ax, bnd, exp, f"BAU {yr}  |  Agri {agri:.1f} km² · Built {built:.1f} km²", xlim, ylim)
        add_predicted_badge(ax)

    patches = [mpatches.Patch(color=CLASS_INFO[i][1], label=f"{i}. {CLASS_INFO[i][0]}") for i in range(1, 6)]
    patches.append(plt.Line2D([0], [0], color="#F8FAFC", linestyle="--", lw=1.2, label="Expressways (OSM)"))
    fig.legend(handles=patches, loc="lower center", bbox_to_anchor=(0.5, 0.035), ncol=6, fontsize=8.8, facecolor=PANEL, edgecolor=GRID)

    fig.suptitle("Azamgarh District · BAU Exploratory Scenario Maps (2027–2030, 100 m Aligned)", fontsize=14, fontweight="bold", y=0.962)
    fig.text(0.5, 0.928, "Zero-ratchet RF-CA anchored on actual 2026* (partial thru 2026-12-23 UTC) & 2020–2025 net rates · PREDICTED — NOT ACTUAL OBSERVATIONS", ha="center", fontsize=9.2, color=AMBER)
    out = FIG_DIR / "predicted_lulc_bau_2027_2030.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"Saved {out.name}")


def make_scenario_comparison_2030():
    bnd, exp = load_vectors()
    minx, miny, maxx, maxy = bnd.total_bounds
    pad = 2500
    xlim, ylim = (minx - pad, maxx + pad), (miny - pad, maxy + pad)

    df = pd.read_csv(P8_DIR / "predicted_area_stats_2027_2030.csv")
    scens = ["BAU", "Development", "Conservation"]
    slabels = ["BAU (2030)", "Development (2030)", "Conservation (2030)"]
    scols = [EMERALD, ROSE, SKY]

    fig = plt.figure(figsize=(15.5, 10.0))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.35, 0.95], left=0.05, right=0.975, top=0.845, bottom=0.08, hspace=0.25, wspace=0.08)

    for j, (sc, sl) in enumerate(zip(scens, slabels)):
        ax = fig.add_subplot(gs[0, j])
        arr, ext = load_tif_with_extent(PRED_DIR / f"azamgarh_PREDICTED_{sc}_2030_100m_aligned.tif")
        ax.imshow(arr, extent=ext, cmap=LULC_CMAP, norm=LULC_NORM, interpolation="nearest", zorder=2)
        built = float(df[(df.scenario == sc) & (df.year == 2030) & (df.class_id == 4)]["predicted_100m_km2"].iloc[0])
        veg = float(df[(df.scenario == sc) & (df.year == 2030) & (df.class_id == 2)]["predicted_100m_km2"].iloc[0])
        style_map_ax(ax, bnd, exp, f"{sl}\nBuilt {built:.1f} km² · Veg {veg:.1f} km²", xlim, ylim)
        add_predicted_badge(ax, "PREDICTED 2030 · NOT OBSERVED")

    # Bottom wide bar chart: Delta vs 2026* (km2) with P10-P90 ensemble error bars!
    axb = fig.add_subplot(gs[1, :])
    classes = [1, 2, 3, 4, 5]
    clabels = [CLASS_INFO[c][0].replace(" / ", " /\n") for c in classes]
    x = np.arange(len(classes))
    bw = 0.25
    for j, (sc, mc) in enumerate(zip(scens, scols)):
        sub = df[(df.scenario == sc) & (df.year == 2030)].sort_values("class_id")
        deltas = sub["delta_vs_2026_km2"].values
        cent = sub["predicted_100m_km2"].values
        err_lo = np.maximum(0, cent - sub["ens_p10_km2"].values)
        err_hi = np.maximum(0, sub["ens_p90_km2"].values - cent)
        bars = axb.bar(x + (j - 1) * bw, deltas, bw, color=mc, edgecolor=BG, linewidth=0.6, label=f"{sc} Scenario",
                       yerr=[err_lo, err_hi], capsize=3, error_kw=dict(ecolor=TXT, lw=1.0))
        for b, d, el, eh in zip(bars, deltas, err_lo, err_hi):
            if d >= 0:
                axb.text(b.get_x() + b.get_width() / 2, d + eh + 1.4, f"{d:+.1f}", ha="center", va="bottom", fontsize=7.6, color=TXT, fontweight="bold")
            else:
                axb.text(b.get_x() + b.get_width() / 2, d - el - 1.4, f"{d:+.1f}", ha="center", va="top", fontsize=7.6, color=TXT, fontweight="bold")
    axb.axhline(0, color="#CBD5E1", linewidth=0.9)
    axb.set_ylim(-40, 56)
    axb.set_xticks(x); axb.set_xticklabels(clabels, fontsize=9.0)
    axb.set_ylabel("Projected Δ Area vs 2026* (km²)", fontsize=9.6)
    axb.set_title("Projected Net Class-Area Change: 2026* → 2030 (100 m Domain; Error Bars = N=20 Ensemble P10–P90)", fontsize=10.2, fontweight="bold", pad=6)
    axb.grid(axis="y", color=GRID, linestyle="--", alpha=0.5)
    axb.legend(loc="upper left", fontsize=8.8, ncol=3, facecolor=BG, edgecolor=GRID)

    fig.suptitle("Azamgarh District · 2030 Multi-Scenario Comparison (Exploratory, Zero-Ratchet)", fontsize=14, fontweight="bold", y=0.958)
    fig.text(0.5, 0.922, "Contrasting BAU, Expressway-Led Development, and Farmland/Wetland/Agroforestry Conservation Hypotheses", ha="center", fontsize=9.2, color=MUTED)
    out = FIG_DIR / "scenario_comparison_2030.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"Saved {out.name}")


def make_uncertainty_fig():
    bnd, exp = load_vectors()
    minx, miny, maxx, maxy = bnd.total_bounds
    pad = 2500
    xlim, ylim = (minx - pad, maxx + pad), (miny - pad, maxy + pad)

    udf = pd.read_csv(P8_DIR / "prediction_uncertainty_summary_2027_2030.csv")
    fig = plt.figure(figsize=(15.8, 10.4))
    gs_top = fig.add_gridspec(1, 4, left=0.045, right=0.925, top=0.87, bottom=0.455, wspace=0.07)
    gs_bot = fig.add_gridspec(1, 2, left=0.075, right=0.965, top=0.355, bottom=0.075, wspace=0.22)

    im_ref = None
    years = [2027, 2028, 2029, 2030]
    for j, yr in enumerate(years):
        ax = fig.add_subplot(gs_top[0, j])
        arr, ext = load_tif_with_extent(UNC_DIR / f"azamgarh_pred_entropy_{yr}_100m_aligned.tif")
        masked = np.ma.masked_where(arr < 0, arr)
        im_ref = ax.imshow(masked, extent=ext, cmap="inferno", vmin=0.0, vmax=0.45, interpolation="nearest", zorder=2)
        row = udf[(udf.scenario == "BAU") & (udf.year == yr)].iloc[0]
        style_map_ax(ax, bnd, exp, f"BAU {yr}\nMean H={row['mean_ensemble_entropy']:.4f}", xlim, ylim)
        add_predicted_badge(ax, f"<80% agree: {row['uncertain_area_agree_lt80_km2']:.1f} km²")

    cax = fig.add_axes([0.938, 0.465, 0.013, 0.39])
    cb = fig.colorbar(im_ref, cax=cax)
    cb.set_label("Normalized Ensemble Entropy H (0–0.45+)", fontsize=8.5, color=TXT)
    cb.ax.yaxis.set_tick_params(color=MUTED)
    plt.setp(cb.ax.get_yticklabels(), color=MUTED, fontsize=8)

    # Bottom left: Mean Entropy Growth
    ax1 = fig.add_subplot(gs_bot[0, 0])
    offsets_h = {"Development": 0.00028, "BAU": -0.00050, "Conservation": -0.00052}
    for sc, col in [("BAU", EMERALD), ("Development", ROSE), ("Conservation", SKY)]:
        sub = udf[udf.scenario == sc]
        ax1.plot(sub["year"], sub["mean_ensemble_entropy"], marker="o", lw=2.2, color=col, label=sc)
        for yr, val in zip(sub["year"], sub["mean_ensemble_entropy"]):
            dy = offsets_h[sc] if yr == 2027 else (0.00026 if sc != "BAU" else -0.00055)
            ax1.text(yr, val + dy, f"{val:.4f}", ha="center", fontsize=6.9, color=TXT)
    ax1.set_xticks(years)
    ax1.set_xlim(2026.82, 2030.18)
    ax1.set_ylim(0.0, 0.0085)
    ax1.set_ylabel("Mean Normalized Entropy (H)", fontsize=9.2)
    ax1.set_title("Accumulating Mean Ensemble Entropy (2027 → 2030)", fontsize=10.0, fontweight="bold")
    ax1.grid(color=GRID, linestyle="--", alpha=0.5)
    ax1.legend(fontsize=8.3, facecolor=BG, edgecolor=GRID, loc="upper left")

    # Bottom right: Uncertain Area (<80% agreement)
    ax2 = fig.add_subplot(gs_bot[0, 1])
    for sc, col in [("BAU", EMERALD), ("Development", ROSE), ("Conservation", SKY)]:
        sub = udf[udf.scenario == sc]
        ax2.plot(sub["year"], sub["uncertain_area_agree_lt80_km2"], marker="s", lw=2.2, color=col, label=sc)
        for yr, val in zip(sub["year"], sub["uncertain_area_agree_lt80_km2"]):
            if sc == "BAU":
                dy = -2.6
            elif sc == "Conservation" and yr == 2027:
                dy = -2.6 if False else 1.2
            else:
                dy = 1.2
            ax2.text(yr, val + dy, f"{val:.1f}", ha="center", fontsize=6.9, color=TXT)
    ax2.set_xticks(years)
    ax2.set_xlim(2026.82, 2030.18)
    ax2.set_ylim(0, 42)
    ax2.set_ylabel("Area with <80% Ensemble Agreement (km²)", fontsize=9.2)
    ax2.set_title("Growth of Low-Agreement Frontier Area (km²)", fontsize=10.0, fontweight="bold")
    ax2.grid(color=GRID, linestyle="--", alpha=0.5)
    ax2.legend(fontsize=8.3, facecolor=BG, edgecolor=GRID, loc="upper left")

    fig.suptitle("Phase 8 · Spatial & Accumulated Prediction Uncertainty (N=20 Monte-Carlo Ensemble)", fontsize=13.8, fontweight="bold", y=0.958)
    fig.text(
        0.5, 0.922,
        "Note: Measures stochastic allocation + ±12%/yr rate jitter ONLY. Epistemic classification/model uncertainty (FoM 2.0–3.5%) is substantially larger.",
        ha="center", fontsize=8.8, color=AMBER,
    )
    out = FIG_DIR / "prediction_uncertainty_2027_2030.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"Saved {out.name}")


def make_trajectory_2019_2030():
    # Strictly consistent 100 m aligned modeling domain (4,240.97 km2) — ZERO resampling step jump!
    hist_rows = []
    for yr in range(2019, 2027):
        arr, _ = load_tif_with_extent(FILT_DIR / f"azamgarh_lulc_filt_{yr}_100m_aligned.tif")
        v = arr > 0
        row = {"year": yr}
        for c in range(1, 6):
            row[c] = float((arr[v] == c).sum()) * 0.01
        hist_rows.append(row)
    hdf = pd.DataFrame(hist_rows)
    pdf = pd.read_csv(P8_DIR / "predicted_area_stats_2027_2030.csv")
    idf = pd.read_csv(P8_DIR / "rf_ca_driver_importance.csv").sort_values("importance", ascending=True)

    fig, axes = plt.subplots(2, 3, figsize=(16.5, 9.8))
    fig.subplots_adjust(left=0.06, right=0.975, top=0.875, bottom=0.115, hspace=0.31, wspace=0.22)

    sc_styles = [("BAU", EMERALD, "-"), ("Development", ROSE, "--"), ("Conservation", SKY, "-.")]

    for ci, ax in enumerate(axes.ravel()[:5], 1):
        cname, ccol = CLASS_INFO[ci]
        # Actual historical (solid)
        ax.plot(hdf["year"], hdf[ci], color=ccol, lw=2.5, marker="o", markersize=4.5, label="Actual 2019–2026* (100 m)")
        # Bridge from 2026* to 2027..2030
        base_26 = float(hdf[hdf.year == 2026][ci].iloc[0])
        for sc, scol, lsty in sc_styles:
            sub = pdf[(pdf.scenario == sc) & (pdf.class_id == ci)].sort_values("year")
            ys = np.concatenate([[base_26], sub["predicted_100m_km2"].values])
            xs = np.concatenate([[2026], sub["year"].values])
            ax.plot(xs, ys, color=scol, lw=1.8, linestyle=lsty, marker="s", markersize=3.2, label=sc)
            if sc == "BAU":
                p10 = np.concatenate([[base_26], sub["ens_p10_km2"].values])
                p90 = np.concatenate([[base_26], sub["ens_p90_km2"].values])
                ax.fill_between(xs, p10, p90, color=scol, alpha=0.18, label="BAU P10–P90")
        ax.axvline(2026, color=AMBER, linestyle=":", lw=1.25)
        ax.axvspan(2026, 2030.2, color="#1E293B", alpha=0.35, zorder=0)
        ax.set_title(f"{ci}. {cname}", fontsize=10.5, fontweight="bold", color=ccol, pad=6)
        ax.set_xlim(2018.8, 2030.2)
        ax.set_xticks([2019, 2021, 2023, 2025, 2026, 2028, 2030])
        ax.set_xticklabels(["'19", "'21", "'23", "'25", "'26*", "'28", "'30"], fontsize=8.0)
        ax.set_ylabel("Area (km² · 100 m)", fontsize=8.7)
        ax.grid(color=GRID, linestyle="--", alpha=0.45)
        ax.text(2028.1, ax.get_ylim()[1] - 0.06 * (ax.get_ylim()[1] - ax.get_ylim()[0]), "PREDICTED", fontsize=6.5, fontweight="bold", color="#FDE68A", ha="center", va="top")

    # Shared figure-level legend cleanly at the bottom
    h_leg = [
        plt.Line2D([0], [0], color=TXT, lw=2.4, marker="o", markersize=4.5, label="Actual 2019–2026* (filtered 100 m)"),
        plt.Line2D([0], [0], color=EMERALD, lw=1.9, linestyle="-", marker="s", markersize=3.5, label="BAU (2027–2030)"),
        mpatches.Patch(color=EMERALD, alpha=0.25, label="BAU Ensemble P10–P90"),
        plt.Line2D([0], [0], color=ROSE, lw=1.9, linestyle="--", marker="s", markersize=3.5, label="Development (2027–2030)"),
        plt.Line2D([0], [0], color=SKY, lw=1.9, linestyle="-.", marker="s", markersize=3.5, label="Conservation (2027–2030)"),
    ]
    fig.legend(handles=h_leg, loc="lower center", bbox_to_anchor=(0.5, 0.025), ncol=5, fontsize=8.4, facecolor=PANEL, edgecolor=GRID)

    # Panel 6: RF-CA Spatial Driver Importance
    axd = axes.ravel()[5]
    axd.barh(idf["driver"], idf["importance"], color=TEAL, edgecolor=BG, linewidth=0.5)
    for k, (_, r) in enumerate(idf.iterrows()):
        axd.text(r["importance"] + 0.003, k, f"{r['importance']:.3f}", va="center", fontsize=6.8, color=TXT)
    axd.set_xlim(0, 0.225)
    axd.set_xlabel("Gini Feature Importance (2022→2025 RF)", fontsize=8.8)
    axd.set_title("6. RF-CA Spatial Driver Importance", fontsize=10.5, fontweight="bold", color=TEAL, pad=6)
    axd.tick_params(axis="y", labelsize=7.4)
    axd.grid(axis="x", color=GRID, linestyle="--", alpha=0.45)

    fig.suptitle("Azamgarh District · Actual (2019–2026*) vs Exploratory Predicted Trajectories (2027–2030)", fontsize=13.8, fontweight="bold", y=0.958)
    fig.text(
        0.5, 0.919,
        "Consistent 100 m aligned modeling domain (4,240.97 km²) — eliminates native 10 m→100 m majority-resampling offset · 2026* = partial thru 2026-12-23 UTC",
        ha="center", fontsize=8.8, color=AMBER,
    )
    out = FIG_DIR / "future_area_trajectory_2019_2030.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"Saved {out.name}")


if __name__ == "__main__":
    make_hindcast_comparison()
    make_bau_grid()
    make_scenario_comparison_2030()
    make_uncertainty_fig()
    make_trajectory_2019_2030()
    print("ALL PHASE 8 VISUALS GENERATED.")
