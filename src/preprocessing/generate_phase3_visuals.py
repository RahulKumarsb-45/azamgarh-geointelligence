"""
Phase 3: Render publication-grade visual previews directly from GENUINE
GEE-exported GeoTIFFs and QC CSVs.

STRICT RULE: These are satellite composite, spectral index, and QC previews —
NOT LULC classification maps!
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import rasterio
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

ROOT = Path(__file__).resolve().parents[2]
SEAS_DIR = ROOT / "data" / "processed" / "seasonal_composites"
ANN_DIR = ROOT / "data" / "processed" / "annual_composites"
IDX_DIR = ROOT / "data" / "processed" / "indices"
QC_DIR = ROOT / "data" / "processed" / "qc"
OUT_DIR = ROOT / "reports" / "figures" / "phase3"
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


def stretch_rgb(arr: np.ndarray, p_low=2, p_high=98, vmax_cap=0.35) -> np.ndarray:
    """Apply clean perceptual stretch for RGB display without altering raw rasters."""
    out = np.zeros((*arr.shape[1:], 3), dtype=np.float32)
    valid = np.all(arr != -9999.0, axis=0) & np.all(np.isfinite(arr), axis=0)
    for i in range(3):
        b = arr[i]
        if valid.any():
            lo = max(0.0, float(np.percentile(b[valid], p_low)))
            hi = min(vmax_cap, float(np.percentile(b[valid], p_high)))
            if hi <= lo:
                hi = lo + 0.1
            ch = np.clip((b - lo) / (hi - lo), 0.0, 1.0)
        else:
            ch = np.zeros_like(b)
        ch[~valid] = np.nan
        out[:, :, i] = ch
    return out


def make_seasonal_rgb_panel(year: int = 2025):
    seasons = [("rabi", "Rabi / Winter (Jan–Mar)"), ("zaid", "Zaid / Pre-Monsoon (Apr–Jun)"),
               ("kharif", "Kharif / Monsoon (Jul–Sep)"), ("post_monsoon", "Post-Monsoon (Oct–Dec)")]
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 11.4), facecolor=BG)
    qc = pd.read_csv(QC_DIR / "seasonal_composite_qc.csv")

    for ax, (sk, title) in zip(axes.flat, seasons):
        p = SEAS_DIR / f"azamgarh_s2_{year}_{sk}_100m_aligned.tif"
        if not p.exists():
            continue
        with rasterio.open(p) as ds:
            # Saved band order: B2(1), B3(2), B4(3), B8(4), B11(5), B12(6)
            rgb = np.stack([ds.read(3), ds.read(2), ds.read(1)], axis=0)
        img = stretch_rgb(rgb, vmax_cap=0.32)
        ax.set_facecolor(PANEL)
        ax.imshow(img)
        row = qc[(qc["year"] == year) & (qc["season"] == sk)].iloc[0]
        ax.set_title(
            f"{title}\nValid: {row['valid_pixel_pct']:.1f}%  |  Mean clear obs/px: {row['mean_clear_obs_per_pixel']:.1f}  |  Scenes: {int(row['scene_count'])}",
            color=TXT, fontsize=10.2, fontweight="bold", pad=8,
        )
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(GRID)

    fig.suptitle(
        f"Azamgarh District — Genuine Sentinel-2 SR Harmonized Seasonal RGB Composites ({year})\n"
        "True Color (B4, B3, B2)  |  Cloud Score+ cs_cdf ≥ 0.60  |  100 m Aligned Preview (EPSG:32644)",
        color=TXT, fontsize=12.8, fontweight="bold", y=0.975,
    )
    fig.text(0.02, 0.01, "Source: COPERNICUS/S2_SR_HARMONIZED + GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED  |  Dark background = NoData (unobserved/masked, NOT fabricated)", color=MUTED, fontsize=8.2)
    fig.tight_layout(rect=[0.01, 0.025, 0.99, 0.93])
    out = OUT_DIR / f"seasonal_rgb_{year}.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_indices_panel(year: int = 2025):
    p = IDX_DIR / f"azamgarh_indices_{year}_100m_aligned.tif"
    if not p.exists():
        return
    # Band order: NDVI(1), NDWI(2), MNDWI(3), NDBI(4), BSI(5), NDVI_max(6), NDVI_min(7), NDVI_range(8), MNDWI_max(9)
    specs = [
        (1, "NDVI  [(B8−B4)/(B8+B4)]", "RdYlGn", -0.1, 0.75),
        (2, "NDWI  [(B3−B8)/(B3+B8)]", "Blues", -0.5, 0.4),
        (3, "MNDWI [(B3−B11)/(B3+B11)]", "PuBu", -0.5, 0.4),
        (4, "NDBI  [(B11−B8)/(B11+B8)]", "magma_r", -0.4, 0.35),
        (5, "BSI   Bare Soil Index", "YlOrBr", -0.4, 0.35),
        (8, "NDVI Range (Phenology Amp.)", "viridis", 0.0, 0.75),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(14.6, 9.8), facecolor=BG)
    with rasterio.open(p) as ds:
        for ax, (bidx, title, cmap, vmin, vmax) in zip(axes.flat, specs):
            arr = ds.read(bidx).astype(np.float32)
            arr[arr == -9999.0] = np.nan
            ax.set_facecolor(PANEL)
            im = ax.imshow(arr, cmap=cmap, vmin=vmin, vmax=vmax)
            ax.set_title(title, color=TXT, fontsize=10.2, fontweight="bold", pad=6)
            ax.set_xticks([])
            ax.set_yticks([])
            for sp in ax.spines.values():
                sp.set_color(GRID)
            cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.025)
            cbar.ax.tick_params(colors=MUTED, labelsize=8)

    yr_lbl = f"{year} (thru 2026-12-23 UTC)" if year == 2026 else str(year)
    fig.suptitle(
        f"Azamgarh District — Spectral Indices & Phenology Features ({yr_lbl})\n"
        "Computed on Scaled Harmonized Surface Reflectance (cs_cdf ≥ 0.60)  |  100 m Aligned Grid (EPSG:32644)",
        color=TXT, fontsize=13, fontweight="bold", y=0.975,
    )
    fig.text(0.02, 0.01, "AZAMGARH GEOINTELLIGENCE Phase 3 Feature Engineering  |  NOT a LULC Classification Map", color=MUTED, fontsize=8.2)
    fig.tight_layout(rect=[0.01, 0.025, 0.99, 0.93])
    out = OUT_DIR / f"spectral_indices_{year}.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_annual_rgb_grid():
    years = list(range(2019, 2027))
    fig, axes = plt.subplots(2, 4, figsize=(15.5, 8.2), facecolor=BG)
    qc = pd.read_csv(QC_DIR / "annual_composite_qc.csv")

    for ax, yr in zip(axes.flat, years):
        p = ANN_DIR / f"azamgarh_s2_annual_{yr}_100m_aligned.tif"
        if not p.exists():
            continue
        with rasterio.open(p) as ds:
            rgb = np.stack([ds.read(3), ds.read(2), ds.read(1)], axis=0)
        img = stretch_rgb(rgb, vmax_cap=0.30)
        ax.set_facecolor(PANEL)
        ax.imshow(img)
        r = qc[qc["year"] == yr].iloc[0]
        tag = "*" if yr == 2026 else ""
        ax.set_title(
            f"{yr}{tag}  (seasons: {r['mean_valid_seasons_per_pixel']:.2f}/4)\nValid: {r['valid_pixel_pct']:.1f}%",
            color=TXT, fontsize=10, fontweight="bold", pad=5,
        )
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(GRID)

    fig.suptitle(
        "Azamgarh District — Annual Sentinel-2 SR Harmonized RGB Median Composites (2019–2026)\n"
        "Aligned 801×857 Grid @ 100 m (EPSG:32644)  |  cs_cdf ≥ 0.60  |  *2026 thru 2026-12-23 UTC",
        color=TXT, fontsize=13, fontweight="bold", y=0.975,
    )
    fig.text(0.02, 0.01, "Source: COPERNICUS/S2_SR_HARMONIZED + Cloud Score+  |  Annual median composites (visual QC only)", color=MUTED, fontsize=8.2)
    fig.tight_layout(rect=[0.01, 0.025, 0.99, 0.92])
    out = OUT_DIR / "annual_rgb_2019_2026.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_qc_charts():
    # 1. cs_cdf Sensitivity Curves (MUCH more informative: Clear Obs/Pixel & Kharif NDVI haze stripping!)
    sens = pd.read_csv(QC_DIR / "cs_cdf_sensitivity.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.2), facecolor=BG)
    scolors = {"rabi": EMERALD, "zaid": AMBER, "kharif": BLUE, "post_monsoon": TEAL}
    ax0, ax1 = axes
    style_ax(ax0)
    sub_25 = sens[sens["year"] == 2025]
    for sk, col in scolors.items():
        s = sub_25[sub_25["season"] == sk].sort_values("cs_cdf_threshold")
        ax0.plot(s["cs_cdf_threshold"], s["mean_clear_obs_per_pixel"], marker="o", linewidth=2.2, color=col, label=sk.replace("_", "-").title())
    ax0.axvline(0.60, color=CORAL, linestyle="--", linewidth=1.6, label="Selected (0.60)")
    ax0.set_xlabel("Cloud Score+ cs_cdf Threshold", color=TXT, fontsize=9.8)
    ax0.set_ylabel("Mean Clear Observations / Pixel (2025)", color=TXT, fontsize=9.6)
    ax0.set_title("2025 Clear Observations Retained vs cs_cdf", color=TXT, fontsize=11, fontweight="bold")
    leg = ax0.legend(facecolor=BG, edgecolor=GRID, fontsize=8.2)
    for t in leg.get_texts():
        t.set_color(TXT)

    style_ax(ax1)
    for yr, col, mk in ((2025, BLUE, "o"), (2026, PURPLE, "s")):
        s = sens[(sens["year"] == yr) & (sens["season"] == "kharif")].sort_values("cs_cdf_threshold")
        ax1.plot(s["cs_cdf_threshold"], s["mean_ndvi"], marker=mk, linewidth=2.3, color=col, label=f"Kharif {yr} Mean NDVI")
    ax1.axvline(0.60, color=CORAL, linestyle="--", linewidth=1.6, label="Selected (0.60)")
    ax1.set_xlabel("Cloud Score+ cs_cdf Threshold", color=TXT, fontsize=9.8)
    ax1.set_ylabel("Mean Kharif NDVI (haze sensitivity)", color=TXT, fontsize=9.6)
    ax1.set_title("Monsoon Haze Removal Signal (Kharif NDVI ↑)", color=TXT, fontsize=11, fontweight="bold")
    leg2 = ax1.legend(facecolor=BG, edgecolor=GRID, fontsize=8.2)
    for t in leg2.get_texts():
        t.set_color(TXT)
    fig.suptitle("Cloud Score+ (cs_cdf) Threshold Sensitivity — All Seasons Retain 99.9–100% Spatial Coverage", color=TXT, fontsize=12.4, fontweight="bold")
    fig.tight_layout(rect=[0, 0.02, 1, 0.93])
    out1 = OUT_DIR / "cs_cdf_sensitivity.png"
    fig.savefig(out1, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out1}")

    # 2. Sentinel-2A/2B/2C Parity Chart
    par = pd.read_csv(QC_DIR / "s2_platform_parity.csv")
    bands = ["B2", "B3", "B4", "B5", "B8", "B11", "B12", "NDVI"]
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.2), facecolor=BG)
    pcols = {"Sentinel-2A": BLUE, "Sentinel-2B": EMERALD, "Sentinel-2C": PURPLE}
    for ax, yr in zip(axes, (2025, 2026)):
        style_ax(ax)
        sub = par[par["year"] == yr]
        x = np.arange(len(bands))
        bw = 0.26
        for i, plat in enumerate(("Sentinel-2A", "Sentinel-2B", "Sentinel-2C")):
            row = sub[sub["platform"] == plat]
            if len(row) == 0:
                continue
            vals = [row[f"mean_{b}"].iloc[0] for b in bands]
            n_sc = int(row["scene_count"].iloc[0])
            ax.bar(x + (i - 1) * bw, vals, width=bw, color=pcols[plat], label=f"{plat} (n={n_sc})")
        ax.set_xticks(x)
        ax.set_xticklabels(bands, color=TXT, fontsize=9)
        ax.set_ylabel("Mean Reflectance / NDVI (common clear px)", color=TXT, fontsize=9.2)
        ax.set_title(f"Post-Monsoon {yr} (Oct 15–Dec 20) Parity", color=TXT, fontsize=11, fontweight="bold")
        leg = ax.legend(facecolor=BG, edgecolor=GRID, fontsize=8.2)
        for t in leg.get_texts():
            t.set_color(TXT)
    fig.suptitle("Empirical Sentinel-2A vs 2B vs 2C Reflectance & NDVI Parity (Common Clear Pixels)", color=TXT, fontsize=12.6, fontweight="bold")
    fig.tight_layout(rect=[0, 0.02, 1, 0.93])
    out2 = OUT_DIR / "s2_platform_parity.png"
    fig.savefig(out2, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out2}")

    # 3. Seasonal Valid Pixel % Heatmap (2019-2026)
    sqc = pd.read_csv(QC_DIR / "seasonal_composite_qc.csv")
    order = ["rabi", "zaid", "kharif", "post_monsoon"]
    piv = sqc.pivot(index="year", columns="season", values="valid_pixel_pct").reindex(columns=order)
    obs = sqc.pivot(index="year", columns="season", values="mean_clear_obs_per_pixel").reindex(columns=order)
    fig, ax = plt.subplots(figsize=(9.5, 5.4), facecolor=BG)
    style_ax(ax)
    im = ax.imshow(piv.values, aspect="auto", cmap="YlGn", vmin=0, vmax=100)
    ax.set_xticks(range(4))
    ax.set_xticklabels(["Rabi\n(Jan–Mar)", "Zaid\n(Apr–Jun)", "Kharif\n(Jul–Sep)", "Post-Monsoon\n(Oct–Dec)"], color=TXT, fontsize=9.5)
    ax.set_yticks(range(len(piv.index)))
    ax.set_yticklabels([str(y) + ("*" if y == 2026 else "") for y in piv.index], color=TXT, fontsize=9.5)
    ax.grid(False)
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v = piv.values[i, j]
            o = obs.values[i, j]
            fg = "#0B1120" if v > 55 else TXT
            ax.text(j, i, f"{v:.1f}%\n({o:.1f} obs)", ha="center", va="center", color=fg, fontsize=8.3, fontweight="bold")
    cbar = fig.colorbar(im, ax=ax, pad=0.025)
    cbar.set_label("Valid Pixel Coverage (%)", color=TXT, fontsize=9.5)
    cbar.ax.tick_params(colors=MUTED)
    ax.set_title("Seasonal Cloud-Free Valid Pixel Coverage (cs_cdf ≥ 0.60, 2019–2026)\nCell: Valid % (Mean Clear Observations / Pixel)", color=TXT, fontsize=11.8, fontweight="bold", pad=12)
    fig.tight_layout()
    out3 = OUT_DIR / "seasonal_valid_pixel_heatmap.png"
    fig.savefig(out3, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out3}")

    # 4. Annual Index Consistency Plot (2019-2026)
    ix = pd.read_csv(QC_DIR / "index_stats_summary.csv")
    icols = {"NDVI": EMERALD, "NDWI": BLUE, "MNDWI": TEAL, "NDBI": CORAL, "BSI": AMBER}
    fig, ax = plt.subplots(figsize=(10.5, 5.2), facecolor=BG)
    style_ax(ax)
    for name, col in icols.items():
        s = ix[ix["index"] == name].sort_values("year")
        ax.plot(s["year"], s["median"], marker="o", linewidth=2.2, color=col, label=f"{name} (median)")
        ax.fill_between(s["year"], s["p05"], s["p95"], color=col, alpha=0.08)
    ax.set_xticks(range(2019, 2027))
    ax.set_xticklabels([str(y) + ("*" if y == 2026 else "") for y in range(2019, 2027)], color=TXT)
    ax.axhline(0, color=MUTED, linewidth=0.8, linestyle=":")
    ax.set_ylabel("Spectral Index Value (median ± p05–p95)", color=TXT, fontsize=9.8)
    ax.set_title("Cross-Year Spectral Index Stability Check (2019–2026)\nAnnual Median Composites — Harmonized S2 Reflectance (cs_cdf ≥ 0.60)", color=TXT, fontsize=12, fontweight="bold", pad=12)
    leg = ax.legend(facecolor=BG, edgecolor=GRID, fontsize=8.5, ncol=3, loc="upper right")
    for t in leg.get_texts():
        t.set_color(TXT)
    fig.tight_layout()
    out4 = OUT_DIR / "annual_index_consistency.png"
    fig.savefig(out4, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out4}")


def main():
    make_seasonal_rgb_panel(2025)
    make_seasonal_rgb_panel(2026)
    make_indices_panel(2025)
    make_indices_panel(2026)
    make_annual_rgb_grid()
    make_qc_charts()


if __name__ == "__main__":
    main()
