"""
Phase 6: Generate publication-grade LULC maps, RGB+LULC comparisons,
confidence grids, area trends & transition flip diagnostics.

LOCKED LULC PALETTE (consistent across entire project!):
  1. Agriculture / Cropland : #E6C453
  2. Vegetation             : #238B57
  3. Water Bodies           : #2585D8
  4. Built-up Areas         : #D95F59
  5. Barren / Open Land     : #C7A27C
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import rasterio
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import ListedColormap, BoundaryNorm

ROOT = Path(__file__).resolve().parents[2]
LULC_DIR = ROOT / "data" / "outputs" / "lulc_maps"
CONF_DIR = ROOT / "data" / "outputs" / "confidence_maps"
ANN_DIR = ROOT / "data" / "processed" / "annual_composites"
TBL_DIR = ROOT / "data" / "outputs" / "tables"
OUT_DIR = ROOT / "reports" / "figures" / "phase6"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BG = "#0B1120"
PANEL = "#151F32"
GRID = "#26334D"
TXT = "#E2E8F0"
MUTED = "#94A3B8"
AMBER = "#F59E0B"
CORAL = "#D95F59"

CLASS_COLORS = ["#0F172A", "#E6C453", "#238B57", "#2585D8", "#D95F59", "#C7A27C"]
CLASS_NAMES = [
    "Agriculture / Cropland",
    "Vegetation",
    "Water Bodies",
    "Built-up Areas",
    "Barren / Open Land",
]
LULC_CMAP = ListedColormap(CLASS_COLORS)
LULC_NORM = BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5, 4.5, 5.5], LULC_CMAP.N)

YEAR_BADGES = {
    2019: ("2019  [HIGH DRIFT · KS=0.49]", "#D95F59"),
    2020: ("2020  [BARREN CAVEAT]", "#F59E0B"),
    2021: ("2021  [TRAINING BASELINE]", "#10B981"),
    2022: ("2022  [HIGH DRIFT · KS=0.28]", "#D95F59"),
    2023: ("2023  [MOD. DRIFT · KS=0.14]", "#F59E0B"),
    2024: ("2024  [MOD. DRIFT · KS=0.14]", "#F59E0B"),
    2025: ("2025  [LOW DRIFT · KS=0.07]", "#10B981"),
    2026: ("2026* [PARTIAL · thru Dec 23]", "#38BDF8"),
}


def style_ax(ax):
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    for sp in ax.spines.values():
        sp.set_color(GRID)
    ax.grid(color=GRID, linestyle="--", linewidth=0.5, alpha=0.5)


def stretch_rgb(arr: np.ndarray, vmax_cap=0.30) -> np.ndarray:
    out = np.zeros((*arr.shape[1:], 3), dtype=np.float32)
    valid = np.all(arr != -9999.0, axis=0) & np.all(np.isfinite(arr), axis=0)
    for i in range(3):
        b = arr[i]
        lo = max(0.0, float(np.percentile(b[valid], 2)))
        hi = min(vmax_cap, float(np.percentile(b[valid], 98)))
        ch = np.clip((b - lo) / max(hi - lo, 0.05), 0.0, 1.0)
        ch[~valid] = np.nan
        out[:, :, i] = ch
    return out


def make_8year_lulc_grid():
    fig, axes = plt.subplots(2, 4, figsize=(16.5, 9.0), facecolor=BG)
    conf_df = pd.read_csv(TBL_DIR / "lulc_confidence_summary_2019_2026_10m.csv").set_index("year")

    for ax, yr in zip(axes.flat, range(2019, 2027)):
        p = LULC_DIR / f"azamgarh_lulc_{yr}_50m_aligned.tif"
        with rasterio.open(p) as ds:
            arr = ds.read(1)
        ax.set_facecolor(BG)
        ax.imshow(arr, cmap=LULC_CMAP, norm=LULC_NORM, interpolation="nearest")
        lbl, col = YEAR_BADGES[yr]
        mc = conf_df.loc[yr, "mean_max_prob_pct"]
        ax.set_title(f"{lbl}\nMean RF conf: {mc:.1f}%", color=col, fontsize=9.6, fontweight="bold", pad=5)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(GRID)

    handles = [mpatches.Patch(facecolor=CLASS_COLORS[i + 1], label=f"{i+1}. {CLASS_NAMES[i]}") for i in range(5)]
    leg = fig.legend(handles=handles, loc="lower center", ncol=5, facecolor=PANEL, edgecolor=GRID, fontsize=9.5, bbox_to_anchor=(0.5, 0.032))
    for t in leg.get_texts():
        t.set_color(TXT)

    fig.suptitle(
        "AZAMGARH DISTRICT — Actual Annual LULC Maps (2019–2026)\n"
        "Sentinel-2 SR Harmonized + Cloud Score+ (cs_cdf ≥ 0.60)  |  GEE smileRandomForest (10 m Native Classification, 50 m Display Preview)",
        color=TXT, fontsize=13.0, fontweight="bold", y=0.968,
    )
    fig.text(0.02, 0.008, "*2026 = partial-year product (Jan 2–Dec 23, 2026 UTC)  |  2019 & 2022 carry HIGH temporal drift flags — NOT validated against 2021 accuracy  |  EPSG:32644", color=MUTED, fontsize=8.0)
    fig.tight_layout(rect=[0.01, 0.08, 0.99, 0.92])
    out = OUT_DIR / "lulc_maps_2019_2026_grid.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_rgb_vs_lulc_pairs():
    yrs = [2019, 2021, 2025, 2026]
    fig, axes = plt.subplots(2, 4, figsize=(16.5, 8.6), facecolor=BG)
    for col_i, yr in enumerate(yrs):
        with rasterio.open(ANN_DIR / f"azamgarh_s2_annual_{yr}_100m_aligned.tif") as ds:
            rgb = np.stack([ds.read(3), ds.read(2), ds.read(1)], axis=0)
        with rasterio.open(LULC_DIR / f"azamgarh_lulc_{yr}_50m_aligned.tif") as ds:
            lulc = ds.read(1)
        ax_top, ax_bot = axes[0, col_i], axes[1, col_i]
        ax_top.set_facecolor(BG); ax_top.imshow(stretch_rgb(rgb))
        ax_top.set_title(f"{yr}{'*' if yr==2026 else ''} RGB Median (100 m)", color=TXT, fontsize=10, fontweight="bold", pad=5)
        ax_top.set_xticks([]); ax_top.set_yticks([])
        ax_bot.set_facecolor(BG); ax_bot.imshow(lulc, cmap=LULC_CMAP, norm=LULC_NORM, interpolation="nearest")
        ax_bot.set_title(f"{yr}{'*' if yr==2026 else ''} LULC RF (50 m preview)", color=TXT, fontsize=10, fontweight="bold", pad=5)
        ax_bot.set_xticks([]); ax_bot.set_yticks([])
        for sp in list(ax_top.spines.values()) + list(ax_bot.spines.values()):
            sp.set_color(GRID)

    handles = [mpatches.Patch(facecolor=CLASS_COLORS[i + 1], label=f"{i+1}. {CLASS_NAMES[i]}") for i in range(5)]
    leg = fig.legend(handles=handles, loc="lower center", ncol=5, facecolor=PANEL, edgecolor=GRID, fontsize=9.2, bbox_to_anchor=(0.5, 0.028))
    for t in leg.get_texts():
        t.set_color(TXT)
    fig.suptitle("Visual Verification: Genuine Sentinel-2 RGB vs Classified LULC Maps (2019, 2021, 2025, 2026*)", color=TXT, fontsize=12.8, fontweight="bold", y=0.968)
    fig.tight_layout(rect=[0.01, 0.075, 0.99, 0.92])
    out = OUT_DIR / "rgb_vs_lulc_key_years.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_confidence_grid():
    fig, axes = plt.subplots(2, 4, figsize=(16.5, 8.8), facecolor=BG)
    conf_df = pd.read_csv(TBL_DIR / "lulc_confidence_summary_2019_2026_10m.csv").set_index("year")
    im_ref = None
    for ax, yr in zip(axes.flat, range(2019, 2027)):
        with rasterio.open(CONF_DIR / f"azamgarh_conf_{yr}_50m_aligned.tif") as ds:
            arr = ds.read(1).astype(np.float32)
        arr[arr == 0] = np.nan
        ax.set_facecolor(BG)
        im_ref = ax.imshow(arr, cmap="magma", vmin=35, vmax=100)
        lc = conf_df.loc[yr, "low_conf_lt_70_pct"]
        mc = conf_df.loc[yr, "mean_max_prob_pct"]
        ax.set_title(f"{yr}{'*' if yr==2026 else ''}  Mean: {mc:.1f}%  |  <70%: {lc:.1f}%", color=TXT, fontsize=9.6, fontweight="bold", pad=5)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(GRID)

    cbar_ax = fig.add_axes([0.28, 0.055, 0.44, 0.022])
    cb = fig.colorbar(im_ref, cax=cbar_ax, orientation="horizontal")
    cb.set_label("RF Max Class Probability (%)  —  Brighter = Higher Model Confidence", color=TXT, fontsize=9.5)
    cb.ax.tick_params(colors=MUTED)
    fig.suptitle("Pixel-Level Random Forest Confidence Surface (2019–2026, EPSG:32644)", color=TXT, fontsize=13.0, fontweight="bold", y=0.968)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.89, bottom=0.11, wspace=0.08, hspace=0.18)
    out = OUT_DIR / "lulc_confidence_2019_2026_grid.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_area_and_flips_charts():
    comp = pd.read_csv(TBL_DIR / "lulc_area_comparison_km2_10m.csv", index_col=0)
    flips = pd.read_csv(TBL_DIR / "lulc_unexpected_flips_qc.csv")

    fig, axes = plt.subplots(1, 2, figsize=(14.4, 5.6), facecolor=BG)
    ax0, ax1 = axes

    style_ax(ax0)
    years = comp.index.tolist()
    bottom = np.zeros(len(years))
    for i, cname in enumerate(CLASS_NAMES):
        vals = comp[cname].to_numpy()
        ax0.bar(years, vals, bottom=bottom, color=CLASS_COLORS[i + 1], width=0.62, label=cname)
        bottom += vals
    ax0.set_xticks(years)
    ax0.set_xticklabels([f"{y}*" if y == 2026 else str(y) for y in years], color=TXT)
    ax0.set_ylabel("Area (km², Exact Native 10 m)", color=TXT, fontsize=9.6)
    ax0.set_title("Annual LULC Class Area Composition (2019–2026)", color=TXT, fontsize=11.2, fontweight="bold")
    leg0 = ax0.legend(facecolor=BG, edgecolor=GRID, fontsize=7.8, loc="lower center", ncol=2, bbox_to_anchor=(0.5, 0.01))
    for t in leg0.get_texts():
        t.set_color(TXT)

    # Non-agriculture trends (much clearer visually!)
    style_ax(ax1)
    for i in (1, 2, 3, 4):
        cname = CLASS_NAMES[i]
        ax1.plot(years, comp[cname], marker="o", linewidth=2.3, color=CLASS_COLORS[i + 1], label=cname)
    ax1.set_xticks(years)
    ax1.set_xticklabels([f"{y}*" if y == 2026 else str(y) for y in years], color=TXT)
    ax1.set_ylabel("Area (km², Exact Native 10 m)", color=TXT, fontsize=9.6)
    ax1.set_title("Non-Agriculture Class Dynamics (2019–2026)\n(Watch 2019 & 2022 High-Drift Spikes!)", color=TXT, fontsize=11.2, fontweight="bold")
    leg1 = ax1.legend(facecolor=BG, edgecolor=GRID, fontsize=8.2, loc="best")
    for t in leg1.get_texts():
        t.set_color(TXT)

    fig.suptitle("Azamgarh District — Exact Native 10 m Annual LULC Area Statistics (2019–2026)", color=TXT, fontsize=12.8, fontweight="bold")
    fig.tight_layout(rect=[0.01, 0.02, 0.99, 0.93])
    out1 = OUT_DIR / "lulc_area_trends_2019_2026.png"
    fig.savefig(out1, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out1}")

    # Unexpected flips QC chart
    sub = flips[flips["pair"] != "2019->2026"].copy()
    fig, ax = plt.subplots(figsize=(11.2, 5.2), facecolor=BG)
    style_ax(ax)
    x = np.arange(len(sub)); bw = 0.25
    ax.bar(x - bw, sub["agri_to_built_km2"], width=bw, color="#D95F59", label="Agri → Built-up (Expected/Plausible)")
    ax.bar(x, sub["built_to_agri_unlikely_km2"], width=bw, color="#F59E0B", label="Built-up → Agri (Unlikely — Noise/Drift Flag)")
    ax.bar(x + bw, sub["built_to_water_unlikely_km2"] + sub["water_to_built_unlikely_km2"], width=bw, color="#38BDF8", label="Built ↔ Water (Implausible Flip Flag)")
    ax.set_xticks(x); ax.set_xticklabels(sub["pair"], color=TXT, fontsize=9.2)
    ax.set_ylabel("Transition Area (km², Native 10 m)", color=TXT, fontsize=9.6)
    ax.set_title("Year-to-Year Transition & Implausible Flip QC Audit (Native 10 m)\nRaw Unsmoothed Random Forest Outputs — Highlights Drift Years Before Phase 7", color=TXT, fontsize=11.8, fontweight="bold", pad=10)
    leg = ax.legend(facecolor=BG, edgecolor=GRID, fontsize=8.4)
    for t in leg.get_texts():
        t.set_color(TXT)
    fig.tight_layout()
    out2 = OUT_DIR / "lulc_flip_qc_2019_2026.png"
    fig.savefig(out2, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out2}")


def main():
    make_8year_lulc_grid()
    make_rgb_vs_lulc_pairs()
    make_confidence_grid()
    make_area_and_flips_charts()


if __name__ == "__main__":
    main()
