"""
Phase 7: Render publication-grade visualizations for:
1. Raw vs Filtered Flip Reduction QC (`raw_vs_filtered_flips.png`)
2. Independent Water-Body Verification (`water_body_verification.png`)
3. Spatial Change Map 2020->2025 + Purvanchal Expressway Overlay (`change_map_2020_2025_expressway.png`)
4. Purvanchal Expressway Buffer Gradient (`expressway_buffer_gradient.png`)
5. Transition Matrix Heatmap 2020->2025 (`transition_matrix_2020_2025.png`)
"""
from __future__ import annotations

from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import ListedColormap, BoundaryNorm

ROOT = Path(__file__).resolve().parents[2]
P7_DIR = ROOT / "data" / "phase7"
VER_DIR = ROOT / "data" / "boundaries" / "verified_boundary_files"
CHG_DIR = ROOT / "data" / "outputs" / "change_maps"
OUT_DIR = ROOT / "reports" / "figures" / "phase7"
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


def style_ax(ax):
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    for sp in ax.spines.values():
        sp.set_color(GRID)
    ax.grid(color=GRID, linestyle="--", linewidth=0.5, alpha=0.5)


def make_raw_vs_filtered():
    raw_f = pd.read_csv(ROOT / "data" / "outputs" / "tables" / "lulc_unexpected_flips_qc.csv")
    flt_f = pd.read_csv(P7_DIR / "filtered_flip_qc.csv")
    pairs = [f"{y}->{y+1}" for y in range(2019, 2026)]
    r_sub = raw_f[raw_f["pair"].isin(pairs)].set_index("pair").reindex(pairs)
    f_sub = flt_f[flt_f["pair"].isin(pairs)].set_index("pair").reindex(pairs)

    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.2), facecolor=BG)
    x = np.arange(len(pairs)); bw = 0.36

    style_ax(axes[0])
    axes[0].bar(x - bw / 2, r_sub["change_pct"], width=bw, color=CORAL, label="Raw Unsmoothed (Phase 6)")
    axes[0].bar(x + bw / 2, f_sub["change_pct"], width=bw, color=EMERALD, label="Temporally Filtered (Phase 7)")
    axes[0].set_xticks(x); axes[0].set_xticklabels(pairs, color=TXT, fontsize=8.4, rotation=15)
    axes[0].set_ylabel("Annual Total Change (% of district)", color=TXT, fontsize=9.4)
    axes[0].set_title("Annual Pixel Turnover: Raw vs Filtered", color=TXT, fontsize=11, fontweight="bold")
    l0 = axes[0].legend(facecolor=BG, edgecolor=GRID, fontsize=8.2)
    for t in l0.get_texts():
        t.set_color(TXT)

    style_ax(axes[1])
    axes[1].bar(x - bw / 2, r_sub["built_to_agri_unlikely_km2"], width=bw, color=AMBER, label="Raw Built-up → Agri (Noise)")
    axes[1].bar(x + bw / 2, f_sub["built_to_agri_unlikely_km2"], width=bw, color=BLUE, label="Filtered Built-up → Agri")
    axes[1].set_xticks(x); axes[1].set_xticklabels(pairs, color=TXT, fontsize=8.4, rotation=15)
    axes[1].set_ylabel("Area (km², Native 10 m)", color=TXT, fontsize=9.4)
    axes[1].set_title("Unlikely Built-up → Agriculture Flip Reduction", color=TXT, fontsize=11, fontweight="bold")
    l1 = axes[1].legend(facecolor=BG, edgecolor=GRID, fontsize=8.2)
    for t in l1.get_texts():
        t.set_color(TXT)

    fig.suptitle("Phase 7 Temporal Consistency Filtering Impact (Native 10 m — Raw Assets Preserved)", color=TXT, fontsize=12.6, fontweight="bold")
    fig.tight_layout(rect=[0.01, 0.02, 0.99, 0.93])
    out = OUT_DIR / "raw_vs_filtered_flips.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_water_verification():
    wf = pd.read_csv(P7_DIR / "water_body_verification_2019_2026.csv")
    jrc = pd.read_csv(P7_DIR / "jrc_water_regimes.csv")
    fig, axes = plt.subplots(1, 2, figsize=(14.4, 5.4), facecolor=BG)

    ax0, ax1 = axes
    style_ax(ax0)
    yrs = wf["year"]
    ax0.plot(yrs, wf["rf_raw_water_km2"], marker="o", linewidth=2.2, color=BLUE, label="RF Raw Water (10 m)")
    ax0.plot(yrs, wf["rf_filt_water_km2"], marker="s", linewidth=2.2, color=TEAL, linestyle="--", label="RF Filtered Water (10 m)")
    ax0.plot(yrs, wf["dw_annual_mode_water_km2"], marker="^", linewidth=2.0, color=AMBER, label="Dynamic World Annual Mode (30 m check)")
    ax0.plot(yrs, wf["mndwi_med_gt0_km2"], marker="d", linewidth=2.0, color=PURPLE, label="S2 MNDWI Median > 0.0 (100 m)")
    ax0.plot(yrs, wf["mndwi_max_gt0_km2"], marker="v", linewidth=1.6, color=EMERALD, linestyle=":", label="S2 MNDWI Seasonal Max > 0.0")
    ax0.set_xticks(yrs); ax0.set_xticklabels([f"{y}*" if y == 2026 else str(y) for y in yrs], color=TXT)
    ax0.set_ylabel("Water Area (km²)", color=TXT, fontsize=9.6)
    ax0.set_title("Independent Multi-Source Water Area Check (2019–2026)", color=TXT, fontsize=11, fontweight="bold")
    l0 = ax0.legend(facecolor=BG, edgecolor=GRID, fontsize=7.6, loc="upper right")
    for t in l0.get_texts():
        t.set_color(TXT)

    style_ax(ax1)
    j_sub = jrc[jrc["jrc_code"] > 0].sort_values("jrc_code", ascending=False)
    bars = ax1.bar(["Permanent\n(occ 80–100%)", "Seasonal\n(occ 20–79%)", "Ephemeral /\nSandbar (1–19%)"], j_sub["area_km2"], color=["#1D4ED8", "#38BDF8", "#C7A27C"], width=0.56)
    for b, v in zip(bars, j_sub["area_km2"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 3, f"{v:.1f} km²", ha="center", color=TXT, fontsize=8.8, fontweight="bold")
    ax1.set_ylabel("JRC GSW v1.4 Historical Area (km²)", color=TXT, fontsize=9.5)
    ax1.set_title("JRC Global Surface Water Regimes (1984–2021)\n(Separates Permanent vs Floodplain/Sandbar)", color=TXT, fontsize=11, fontweight="bold")

    fig.suptitle("Independent Water-Body Verification: RF vs Dynamic World vs S2 MNDWI vs JRC GSW", color=TXT, fontsize=12.6, fontweight="bold")
    fig.text(0.02, 0.01, "No forced agreement — discrepancies shown transparently to investigate the apparent 2019–2026 RF water drop", color=MUTED, fontsize=8.0)
    fig.tight_layout(rect=[0.01, 0.03, 0.99, 0.93])
    out = OUT_DIR / "water_body_verification.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_change_map_and_expressway():
    chg_p = CHG_DIR / "azamgarh_change_map_2020_2025_50m_aligned.tif"
    exp_p = VER_DIR / "azamgarh_expressways_epsg32644.geojson"
    if not chg_p.exists() or not exp_p.exists():
        print("Skipping change map — missing raster or expressway vector.")
        return

    codes = [
        "#0F172A",  # 0 NoData
        "#4B4527",  # 1 Persist Agri (muted warm)
        "#184E36",  # 2 Persist Veg (muted green)
        "#1D4ED8",  # 3 Persist Water
        "#7F3431",  # 4 Persist Built (muted red)
        "#6B5642",  # 5 Persist Barren
        "#FF3B30",  # 6 Agri -> Built (bright red!)
        "#FACC15",  # 7 Barren -> Built (bright yellow — expressway paving!)
        "#2DD4BF",  # 8 Agri <-> Veg
        "#38BDF8",  # 9 Water Change
        "#C084FC",  # 10 Other Change
    ]
    cmap = ListedColormap(codes)
    norm = BoundaryNorm(np.arange(-0.5, 11.5, 1.0), cmap.N)

    with rasterio.open(chg_p) as ds:
        arr = ds.read(1)
        b = ds.bounds
        extent = [b.left, b.right, b.bottom, b.top]

    exp = gpd.read_file(exp_p).to_crs("EPSG:32644")
    purv = exp[exp["corridor"] == "Purvanchal Expressway"]
    glink = exp[exp["corridor"] == "Gorakhpur Link Expressway"]

    fig, ax = plt.subplots(figsize=(11.8, 9.2), facecolor=BG)
    ax.set_facecolor(BG)
    ax.imshow(arr, cmap=cmap, norm=norm, extent=extent, interpolation="nearest")
    purv.plot(ax=ax, color="#FFFFFF", linewidth=1.7, label="Purvanchal Expressway (OSM verified)")
    if len(glink):
        glink.plot(ax=ax, color="#38BDF8", linewidth=1.5, linestyle="--", label="Gorakhpur Link Expressway (OSM)")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color(GRID)

    handles = [
        mpatches.Patch(facecolor="#4B4527", label="Persist Agriculture"),
        mpatches.Patch(facecolor="#184E36", label="Persist Vegetation"),
        mpatches.Patch(facecolor="#1D4ED8", label="Persist Water"),
        mpatches.Patch(facecolor="#7F3431", label="Persist Built-up"),
        mpatches.Patch(facecolor="#FF3B30", label="Agri → Built-up"),
        mpatches.Patch(facecolor="#FACC15", label="Barren → Built-up (Expressway!)"),
        mpatches.Patch(facecolor="#2DD4BF", label="Agri ↔ Vegetation"),
        mpatches.Patch(facecolor="#38BDF8", label="Water Change"),
        mpatches.Patch(facecolor="#C084FC", label="Other Change"),
    ]
    l = ax.legend(handles=handles, loc="lower left", facecolor=BG, edgecolor=GRID, fontsize=8.0, ncol=2)
    for t in l.get_texts():
        t.set_color(TXT)

    ax.set_title("Azamgarh District — Verified Filtered LULC Change Map (2020 → 2025, Low-Drift Span)\nWith OSM-Verified Purvanchal & Gorakhpur Link Expressways  |  EPSG:32644 (50 m Display)", color=TXT, fontsize=11.8, fontweight="bold", pad=10)
    fig.text(0.02, 0.01, "White solid line = Purvanchal Expressway | Dashed cyan = Gorakhpur Link Expressway | Yellow = Barren→Built-up (expressway paving clearly visible!)", color=MUTED, fontsize=8.0)
    fig.tight_layout(rect=[0.01, 0.025, 0.99, 0.98])
    out = OUT_DIR / "change_map_2020_2025_expressway.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_expressway_gradient():
    p = P7_DIR / "purvanchal_expressway_buffer_analysis_10m.csv"
    if not p.exists():
        return
    df = pd.read_csv(p)
    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.2), facecolor=BG)
    lbls = [l.replace(" (Non-Corridor Control)", "\n(Control)") for l in df["ring_label"]]
    x = np.arange(len(df)); bw = 0.36

    style_ax(axes[0])
    axes[0].bar(x - bw / 2, df["barren_to_built_rate_pct"], width=bw, color="#FACC15", label="Barren → Built-up (% of ring)")
    axes[0].bar(x + bw / 2, df["agri_to_built_rate_pct"], width=bw, color=CORAL, label="Agri → Built-up (% of ring)")
    axes[0].set_xticks(x); axes[0].set_xticklabels(lbls, color=TXT, fontsize=8.3)
    axes[0].set_ylabel("Conversion Rate (% of Ring Area, 2020→2025)", color=TXT, fontsize=9.2)
    axes[0].set_title("Gross Conversion to Built-up by Distance Ring", color=TXT, fontsize=11, fontweight="bold")
    l0 = axes[0].legend(facecolor=BG, edgecolor=GRID, fontsize=8.2)
    for t in l0.get_texts():
        t.set_color(TXT)

    style_ax(axes[1])
    cols = [CORAL if v > 0 else EMERALD for v in df["built_net_delta_pp_20_25"]]
    axes[1].bar(x, df["built_net_delta_pp_20_25"], width=0.55, color=cols)
    for i, v in enumerate(df["built_net_delta_pp_20_25"]):
        va = "bottom" if v >= 0 else "top"
        axes[1].text(i, v + (0.12 if v >= 0 else -0.15), f"{v:+.2f} pp", ha="center", va=va, color=TXT, fontsize=8.3, fontweight="bold")
    axes[1].axhline(0, color=MUTED, linewidth=1.0)
    axes[1].set_xticks(x); axes[1].set_xticklabels(lbls, color=TXT, fontsize=8.3)
    axes[1].set_ylabel("Net Built-up Share Change (pct. points, 2020→2025)", color=TXT, fontsize=9.2)
    axes[1].set_title("Corridor vs Non-Corridor Net Built-up Shift", color=TXT, fontsize=11, fontweight="bold")

    fig.suptitle("Purvanchal Expressway Corridor Buffer Analysis (Native 10 m, Spatial Association Only)", color=TXT, fontsize=12.6, fontweight="bold")
    fig.text(0.02, 0.01, "Spatial association ONLY — does not prove sole causation (expressway opening, existing towns & rural-fringe noise confound raw net Δ)", color=MUTED, fontsize=8.0)
    fig.tight_layout(rect=[0.01, 0.03, 0.99, 0.93])
    out = OUT_DIR / "expressway_buffer_gradient.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_transition_heatmap():
    p = P7_DIR / "transition_matrix_filt_2020_2025_km2.csv"
    df = pd.read_csv(p, index_col=0)
    mat = df.to_numpy()
    row_pct = mat / np.maximum(mat.sum(axis=1, keepdims=True), 1e-9) * 100.0
    short = ["Agri", "Veg", "Water", "Built-up", "Barren"]
    fig, ax = plt.subplots(figsize=(8.6, 6.8), facecolor=BG)
    im = ax.imshow(row_pct, cmap="viridis", vmin=0, vmax=100)
    ax.set_xticks(range(5)); ax.set_xticklabels(short, color=TXT, fontsize=9.5)
    ax.set_yticks(range(5)); ax.set_yticklabels(short, color=TXT, fontsize=9.5)
    ax.set_xlabel("To Class (2025 Filtered)", color=TXT, fontsize=10)
    ax.set_ylabel("From Class (2020 Filtered)", color=TXT, fontsize=10)
    for i in range(5):
        for j in range(5):
            fg = "#0B1120" if row_pct[i, j] > 55 else TXT
            ax.text(j, i, f"{mat[i,j]:.1f} km²\n({row_pct[i,j]:.1f}%)", ha="center", va="center", color=fg, fontsize=8.0, fontweight="bold")
    cbar = fig.colorbar(im, ax=ax, pad=0.025)
    cbar.set_label("Row Share (% of 2020 Class Area)", color=TXT, fontsize=9.2)
    cbar.ax.tick_params(colors=MUTED)
    ax.set_title("Filtered Native 10 m LULC Transition Matrix (2020 → 2025)\nPrimary Low-Drift Historical Span", color=TXT, fontsize=12, fontweight="bold", pad=10)
    fig.tight_layout()
    out = OUT_DIR / "transition_matrix_2020_2025.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def main():
    make_raw_vs_filtered()
    make_water_verification()
    make_change_map_and_expressway()
    make_expressway_gradient()
    make_transition_heatmap()


if __name__ == "__main__":
    main()
