"""
Generate publication-grade Phase 9 visualizations for AZAMGARH GEOINTELLIGENCE.
Consistent dark-navy aesthetic (#0B1120 / #151F32) and locked 5-class LULC palette.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio

ROOT = Path(__file__).resolve().parents[2]
P9_DIR = ROOT / "data" / "phase9"
P7_DIR = ROOT / "data" / "phase7"
BND_DIR = ROOT / "data" / "boundaries" / "verified_boundary_files"
FIG_DIR = ROOT / "reports" / "figures" / "phase9"
FIG_DIR.mkdir(parents=True, exist_ok=True)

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

AGRI_C = "#E6C453"
VEG_C = "#238B57"
WAT_C = "#2585D8"
BLT_C = "#D95F59"
BAR_C = "#C7A27C"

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


def load_vectors():
    bnd = gpd.read_file(BND_DIR / "azamgarh_verified_boundary_epsg32644.geojson")
    exp = gpd.read_file(BND_DIR / "azamgarh_expressways_epsg32644.geojson")
    return bnd, exp


def make_cropland_vulnerability():
    bnd, exp = load_vectors()
    with rasterio.open(P9_DIR / "cropland_vulnerability_proxy_2026_100m.tif") as ds:
        arr = ds.read(1)
        b = ds.bounds
        ext = [b.left, b.right, b.bottom, b.top]
    masked = np.ma.masked_where(arr < 0, arr)

    vdf = pd.read_csv(P9_DIR / "cropland_vulnerability_tiers_2026.csv")
    fdf = pd.read_csv(P9_DIR / "landscape_fragmentation_2019_2026_100m.csv")

    fig = plt.figure(figsize=(15.8, 7.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0], left=0.04, right=0.96, top=0.84, bottom=0.10, wspace=0.22, hspace=0.36)

    # Left: Map
    axm = fig.add_subplot(gs[:, 0])
    axm.set_facecolor(BG)
    im = axm.imshow(masked, extent=ext, cmap="YlOrRd", vmin=0.0, vmax=0.90, interpolation="nearest", zorder=2)
    bnd.boundary.plot(ax=axm, color="#CBD5E1", lw=0.9, zorder=4)
    exp.plot(ax=axm, color="#38BDF8", lw=1.3, linestyle="--", zorder=5, label="Expressways (OSM)")
    minx, miny, maxx, maxy = bnd.total_bounds
    pad = 2500
    axm.set_xlim(minx - pad, maxx + pad); axm.set_ylim(miny - pad, maxy + pad)
    axm.set_aspect("equal"); axm.set_xticks([]); axm.set_yticks([])
    axm.set_title("2026* Cropland Spatial Vulnerability Exposure Proxy (0–1)\nProximity to expressways + Built-up edges + local density", fontsize=10.2, fontweight="bold", pad=8)
    cb = fig.colorbar(im, ax=axm, fraction=0.036, pad=0.02)
    cb.set_label("Exposure Score (NOT yield/income loss)", fontsize=8.5, color=TXT)
    cb.ax.yaxis.set_tick_params(color=MUTED)
    plt.setp(cb.ax.get_yticklabels(), color=MUTED, fontsize=8)
    axm.legend(loc="lower left", fontsize=8.2, facecolor=PANEL, edgecolor=GRID)

    # Top right: Tier area + 2030 Dev overlap
    axt = fig.add_subplot(gs[0, 1])
    x = np.arange(len(vdf))
    tiers_short = ["Low\n(<0.25)", "Moderate\n(0.25–0.50)", "High\n(0.50–0.70)", "Very High\n(≥0.70)"]
    bars = axt.bar(x, vdf["cropland_2026_km2"], color=["#238B57", "#E6C453", "#F59E0B", "#D95F59"], edgecolor=BG, width=0.58)
    for b, km, pct, devc in zip(bars, vdf["cropland_2026_km2"], vdf["pct_of_cropland"], vdf["dev_2030_agri_to_built_km2"]):
        axt.text(b.get_x() + b.get_width() / 2, km + 55, f"{km:.0f} km²\n({pct:.1f}%)", ha="center", va="bottom", fontsize=7.5, color=TXT, fontweight="bold")
        if devc >= 1.0:
            axt.text(b.get_x() + b.get_width() / 2, max(km * 0.45, 130), f"Dev '30:\n{devc:.1f} km²", ha="center", va="center", fontsize=6.6, color="#FEF3C7",
                     bbox=dict(boxstyle="round,pad=0.2", facecolor="#0B1120", edgecolor="#F59E0B", lw=0.7, alpha=0.88))
    axt.set_ylim(0, 2700)
    axt.set_xticks(x); axt.set_xticklabels(tiers_short, fontsize=8.5)
    axt.set_ylabel("2026* Cropland (km² · 100 m)", fontsize=8.8)
    axt.set_title("Cropland Exposure Tiers & Exploratory Dev 2030 Conversion", fontsize=9.8, fontweight="bold", pad=6)
    axt.grid(axis="y", color=GRID, linestyle="--", alpha=0.5)

    # Bottom right: Patch count trends (Water vs Built-up vs Veg)
    axb = fig.add_subplot(gs[1, 1])
    for cid, nm, col in [(2, "Vegetation patches", VEG_C), (4, "Built-up patches", BLT_C)]:
        sub = fdf[fdf.class_id == cid].sort_values("year")
        axb.plot(sub["year"], sub["n_patches"] / 1000.0, marker="o", lw=2.2, color=col, label=f"{nm} (left, ×1k)")
    axb.set_ylabel("Veg / Built Patches (×1,000)", fontsize=8.6, color=TXT)
    axb.set_ylim(8.5, 13.8)
    axb.set_xticks(range(2019, 2027))
    axb.set_xticklabels(["'19", "'20", "'21", "'22", "'23", "'24", "'25", "'26*"], fontsize=8.2)
    axb.grid(color=GRID, linestyle="--", alpha=0.5)

    axb2 = axb.twinx()
    subw = fdf[fdf.class_id == 3].sort_values("year")
    axb2.plot(subw["year"], subw["n_patches"], marker="s", lw=2.1, linestyle="--", color=WAT_C, label="Water patches (right)")
    axb2.set_ylabel("Water Body Patches", fontsize=8.6, color=WAT_C)
    axb2.tick_params(axis="y", colors=WAT_C)
    axb2.set_ylim(750, 2150)
    axb2.spines["right"].set_edgecolor(WAT_C)
    axb.set_title("Landscape Fragmentation Dynamics (8-Conn. Patches, 100 m)", fontsize=9.8, fontweight="bold", pad=6)

    h1, l1 = axb.get_legend_handles_labels()
    h2, l2 = axb2.get_legend_handles_labels()
    axb.legend(h1 + h2, l1 + l2, loc="lower left", fontsize=7.5, facecolor=BG, edgecolor=GRID)

    fig.suptitle("Phase 9 · Agricultural Spatial Exposure & Landscape Fragmentation (Azamgarh District)", fontsize=13.5, fontweight="bold", y=0.955)
    fig.text(0.5, 0.905, "Physical exposure proxy only — satellite imagery does NOT measure crop yields, farm income, or household livelihoods (see REF-05 for survey evidence).", ha="center", fontsize=8.8, color=AMBER)
    out = FIG_DIR / "cropland_vulnerability_and_fragmentation.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"Saved {out.name}")


def make_water_veg():
    wdf = pd.read_csv(P7_DIR / "water_body_verification_2019_2026.csv")
    vdf = pd.read_csv(P9_DIR / "vegetation_riparian_vs_inland_2019_2026.csv")
    yrs = wdf["year"].values
    xl = [f"'{str(y)[2:]}" + ("*" if y == 2026 else "") for y in yrs]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 6.0))
    fig.subplots_adjust(left=0.06, right=0.97, top=0.81, bottom=0.14, wspace=0.22)

    # Left: Multi-source water verification
    ax1.plot(yrs, wdf["rf_filt_water_km2"], marker="o", lw=2.5, color=WAT_C, label="RF Filtered (10 m)")
    ax1.plot(yrs, wdf["dw_annual_mode_water_km2"], marker="s", lw=2.0, linestyle="--", color=SKY, label="Google Dynamic World V1")
    ax1.plot(yrs, wdf["mndwi_med_gt0_km2"], marker="^", lw=2.0, linestyle="-.", color=TEAL, label="S2 MNDWI Med > 0 (optical)")
    ax1.axhline(42.17, color=AMBER, linestyle=":", lw=1.6, label="JRC Seasonal Baseline (42.2 km²)")
    for y, v in zip(yrs, wdf["rf_filt_water_km2"]):
        if y in (2020, 2023, 2025, 2026):
            ax1.text(y, v - 5.2, f"{v:.1f}", ha="center", fontsize=7.4, color=TXT, fontweight="bold")
    ax1.set_xticks(yrs); ax1.set_xticklabels(xl, fontsize=8.8)
    ax1.set_ylim(0, 118)
    ax1.set_ylabel("Surface Water Area (km²)", fontsize=9.6)
    ax1.set_title("(a) Independent Surface-Water Verification (2019–2026*)\n2020→2025 drop matches across all 3 products (−45% to −49%)", fontsize=10.0, fontweight="bold", pad=8)
    ax1.grid(color=GRID, linestyle="--", alpha=0.5)
    ax1.legend(loc="upper right", fontsize=8.0, facecolor=BG, edgecolor=GRID)

    # Right: Stacked Riparian vs Inland Vegetation
    x = np.arange(len(vdf))
    inl = vdf["veg_inland_agroforestry_km2"].values
    rip = vdf["veg_riparian_floodplain_km2"].values
    ax2.bar(x, inl, 0.62, color=VEG_C, edgecolor=BG, label="Inland Agroforestry / Groves (JRC = 0%)")
    ax2.bar(x, rip, 0.62, bottom=inl, color=TEAL, edgecolor=BG, label="Riparian / Floodplain Belt (JRC > 0%)")
    for i, (iv, rv) in enumerate(zip(inl, rip)):
        ax2.text(i, iv + rv + 7, f"{iv+rv:.0f}", ha="center", fontsize=7.6, color=TXT, fontweight="bold")
        ax2.text(i, iv + rv / 2, f"{rv:.0f}", ha="center", va="center", fontsize=6.6, color="#0B1120", fontweight="bold")
    ax2.set_xticks(x); ax2.set_xticklabels(xl, fontsize=8.8)
    ax2.set_ylim(0, 540)
    ax2.set_ylabel("Vegetation Area (km² · 100 m)", fontsize=9.6)
    ax2.set_title("(b) Riparian vs Inland Vegetation Decomposition (100 m)\n~90% inland orchards/agroforestry; ~10% riverine margin", fontsize=10.0, fontweight="bold", pad=8)
    ax2.grid(axis="y", color=GRID, linestyle="--", alpha=0.5)
    ax2.legend(loc="upper left", fontsize=8.0, facecolor=BG, edgecolor=GRID)

    fig.suptitle("Phase 9 · Water-Body Regimes & Vegetation Dynamics (Azamgarh District)", fontsize=13.5, fontweight="bold", y=0.945)
    fig.text(0.5, 0.892, "Note: Surface-water classification reflects hydro-climatic inundation ONLY — do NOT infer groundwater storage or depletion from Sentinel-2 surface water.", ha="center", fontsize=8.6, color=AMBER)
    out = FIG_DIR / "water_vegetation_dynamics.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"Saved {out.name}")


def make_expressway_synthesis():
    sdf = pd.read_csv(P9_DIR / "expressway_spectral_profile_2020_2025.csv")
    edf = pd.read_csv(P7_DIR / "purvanchal_expressway_buffer_analysis_10m.csv")

    rlabels = ["0–500 m\n(ROW)", "500–1000 m", "1–2 km", "2–5 km", ">5 km\n(Control)"]
    x = np.arange(len(rlabels))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.6, 6.2))
    fig.subplots_adjust(left=0.065, right=0.97, top=0.80, bottom=0.17, wspace=0.22)

    # Left: Pure optical Sentinel-2 spectral deltas (ZERO ML!)
    bw = 0.20
    specs = [("d_NDVI", "ΔNDVI", VEG_C), ("d_MNDWI", "ΔMNDWI", WAT_C), ("d_NDBI", "ΔNDBI", BLT_C), ("d_BSI", "ΔBSI", BAR_C)]
    for k, (col, lbl, clr) in enumerate(specs):
        vals = sdf[col].values
        bars = ax1.bar(x + (k - 1.5) * bw, vals, bw, color=clr, edgecolor=BG, lw=0.5, label=lbl)
        for b, v in zip(bars, vals):
            off = 0.0018 if v >= 0 else -0.0018
            va = "bottom" if v >= 0 else "top"
            ax1.text(b.get_x() + b.get_width() / 2, v + off, f"{v:+.3f}", ha="center", va=va, fontsize=6.0, rotation=90, color=TXT)
    ax1.axhline(0, color="#CBD5E1", lw=0.9)
    ax1.set_ylim(-0.056, 0.052)
    ax1.set_xticks(x); ax1.set_xticklabels(rlabels, fontsize=8.6)
    ax1.set_ylabel("Mean Optical Index Change (2025 − 2020)", fontsize=9.2)
    ax1.set_title("(a) Independent Optical S2 Spectral Profile (Zero ML)\n500 m–5 km ΔNDBI/ΔBSI elevated vs >5 km control", fontsize=9.9, fontweight="bold", pad=8)
    ax1.grid(axis="y", color=GRID, linestyle="--", alpha=0.5)
    ax1.legend(loc="upper right", ncol=2, fontsize=8.0, facecolor=BG, edgecolor=GRID)

    # Right: Native 10 m corridor conversion rates (Barren->Built, Agri->Built, Net Built DiD!)
    # Match exact ordering
    barren_b = edf["barren_to_built_rate_pct"].values
    agri_b = edf["agri_to_built_rate_pct"].values
    built_did = edf["built_net_delta_pp_20_25"].values - edf["built_net_delta_pp_20_25"].values[-1]

    bw2 = 0.25
    b1 = ax2.bar(x - bw2, barren_b, bw2, color=BAR_C, edgecolor=BG, label="Barren → Built (%)")
    b2 = ax2.bar(x, agri_b, bw2, color=AGRI_C, edgecolor=BG, label="Agri → Built (%)")
    b3 = ax2.bar(x + bw2, built_did, bw2, color=BLT_C, edgecolor=BG, label="Net Built DiD vs Control (pp)")
    for grp in (b1, b2, b3):
        for b in grp:
            v = b.get_height()
            ax2.text(b.get_x() + b.get_width() / 2, v + 0.22, f"{v:.2f}", ha="center", va="bottom", fontsize=6.8, color=TXT, fontweight="bold")
    ax2.set_ylim(0, 11.4)
    ax2.set_xticks(x); ax2.set_xticklabels(rlabels, fontsize=8.6)
    ax2.set_ylabel("Transition Rate (%) / DiD (percentage points)", fontsize=9.2)
    ax2.set_title("(b) Native 10 m RF Transition Rates (2020 → 2025)\nBarren→Built inside 0–500 m is 33× the >5 km control", fontsize=9.9, fontweight="bold", pad=8)
    ax2.grid(axis="y", color=GRID, linestyle="--", alpha=0.5)
    ax2.legend(loc="upper right", fontsize=8.0, facecolor=BG, edgecolor=GRID)

    fig.suptitle("Phase 9 · Purvanchal Expressway Corridor Evidence Synthesis (2020 → 2025)", fontsize=13.5, fontweight="bold", y=0.945)
    fig.text(0.5, 0.892, "Spatial association — NOT proof of sole causation · Livelihood/income disruptions derive strictly from survey evidence (REF-05, n=330), not satellite indices.", ha="center", fontsize=8.6, color=AMBER)
    out = FIG_DIR / "expressway_corridor_impact_synthesis.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"Saved {out.name}")


def make_scenario_tradeoffs():
    tdf = pd.read_csv(P9_DIR / "scenario_tradeoffs_2030.csv")
    scens = tdf["scenario"].tolist()
    scols = [EMERALD, ROSE, SKY]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 5.9))
    fig.subplots_adjust(left=0.065, right=0.97, top=0.80, bottom=0.16, wspace=0.22)

    # Left: Grouped delta vs 2026* across 4 key ecosystem/land classes
    metrics = [("agri_delta_km2", "Agriculture\nΔ (km²)"), ("veg_delta_km2", "Vegetation\nΔ (km²)"),
               ("water_delta_km2", "Water Bodies\nΔ (km²)"), ("built_delta_km2", "Built-up\nΔ (km²)"),
               ("barren_delta_km2", "Barren\nΔ (km²)")]
    x = np.arange(len(metrics))
    bw = 0.25
    for i, (sc, col) in enumerate(zip(scens, scols)):
        row = tdf[tdf.scenario == sc].iloc[0]
        vals = [float(row[m[0]]) for m in metrics]
        bars = ax1.bar(x + (i - 1) * bw, vals, bw, color=col, edgecolor=BG, label=sc)
        for b, v in zip(bars, vals):
            va = "bottom" if v >= 0 else "top"
            off = 1.0 if v >= 0 else -1.0
            ax1.text(b.get_x() + b.get_width() / 2, v + off, f"{v:+.1f}", ha="center", va=va, fontsize=6.9, color=TXT, fontweight="bold")
    ax1.axhline(0, color="#CBD5E1", lw=0.9)
    ax1.set_ylim(-36, 46)
    ax1.set_xticks(x); ax1.set_xticklabels([m[1] for m in metrics], fontsize=8.6)
    ax1.set_ylabel("Net Area Change 2026* → 2030 (km² · 100 m)", fontsize=9.2)
    ax1.set_title("(a) Class-Wise Area Trade-offs (2026* → 2030)\nRelative scenario envelopes (zero-ratchet RF-CA)", fontsize=9.9, fontweight="bold", pad=8)
    ax1.grid(axis="y", color=GRID, linestyle="--", alpha=0.5)
    ax1.legend(loc="upper left", ncol=3, fontsize=8.0, facecolor=BG, edgecolor=GRID)

    # Right: Built-up expansion vs Net Vegetation Gain tradeoff scatter!
    ax2.plot(tdf["built_delta_km2"], tdf["veg_delta_km2"], color=MUTED, linestyle=":", lw=1.2, zorder=2)
    for _, r in tdf.iterrows():
        col = {"BAU": EMERALD, "Development": ROSE, "Conservation": SKY}[r["scenario"]]
        ax2.scatter(r["built_delta_km2"], r["veg_delta_km2"], s=240, color=col, edgecolor="#F8FAFC", linewidth=1.4, zorder=5)
        dx, dy = 0.0, 2.8
        if r["scenario"] == "BAU":
            dx, dy = 3.2, 2.5
        elif r["scenario"] == "Development":
            dx, dy = -4.0, 3.6
        ax2.text(r["built_delta_km2"] + dx, r["veg_delta_km2"] + dy,
                 f"{r['scenario']}\n(+{r['built_delta_km2']:.1f} Built / +{r['veg_delta_km2']:.1f} Veg\nΔWater {r['water_delta_km2']:+.1f} km²)",
                 ha="center", va="bottom", fontsize=7.6, color=TXT, zorder=8,
                 bbox=dict(boxstyle="round,pad=0.28", facecolor=BG, edgecolor=col, lw=1.0, alpha=0.98))
    ax2.set_xlim(0, 44)
    ax2.set_ylim(-2.5, 41)
    ax2.set_xlabel("Projected Built-up Expansion: 2026* → 2030 (km²)", fontsize=9.2)
    ax2.set_ylabel("Projected Net Vegetation Gain: 2026* → 2030 (km²)", fontsize=9.2)
    ax2.set_title("(b) Urban Expansion vs Green-Cover Trade-off Frontier\nRatio = Built-up gain / Net Vegetation gain", fontsize=9.9, fontweight="bold", pad=8)
    ax2.grid(color=GRID, linestyle="--", alpha=0.5)
    ax2.text(0.42, 0.03, "EXPLORATORY SCENARIOS · Phase 8 Hindcast FoM = 2.04%–3.49% (LOW)",
             transform=ax2.transAxes, ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#FEF3C7", zorder=9,
             bbox=dict(boxstyle="round,pad=0.26", facecolor="#92400E", edgecolor=AMBER, lw=0.9))

    fig.suptitle("Phase 9 · Exploratory 2030 Scenario Impact Trade-offs (Zero-Ratchet Model)", fontsize=13.5, fontweight="bold", y=0.945)
    fig.text(0.5, 0.892, "PREDICTED — NOT ACTUAL OBSERVATIONS · Persistence_Null beat transition models on OA/F1/κ; use scenarios for directional planning comparison only.", ha="center", fontsize=8.6, color=AMBER)
    out = FIG_DIR / "scenario_tradeoffs_2030.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"Saved {out.name}")


if __name__ == "__main__":
    make_cropland_vulnerability()
    make_water_veg()
    make_expressway_synthesis()
    make_scenario_tradeoffs()
    print("ALL PHASE 9 VISUALS GENERATED.")
