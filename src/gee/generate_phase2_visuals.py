"""
Phase 2: Generate genuine boundary preview maps & Sentinel-2 data-inventory charts.
NOTE: These are STRICTLY boundary-verification and data-inventory visualizations —
NOT LULC classification maps!
"""
from __future__ import annotations

from pathlib import Path
import geopandas as gpd
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import folium

ROOT = Path(__file__).resolve().parents[2]
ORIG_DIR = ROOT / "data" / "boundaries" / "original_boundary_files"
VER_DIR = ROOT / "data" / "boundaries" / "verified_boundary_files"
INV_DIR = ROOT / "data" / "inventory"
FIG_DIR = ROOT / "reports" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Dark SaaS theme palette matching project blueprint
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
    ax.tick_params(colors=MUTED, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.grid(color=GRID, linestyle="--", linewidth=0.5, alpha=0.6)


def make_boundary_comparison_png():
    osm = gpd.read_file(ORIG_DIR / "osm_azamgarh_district_original.geojson").to_crs("EPSG:4326")
    gb = gpd.read_file(ORIG_DIR / "geoboundaries_azamgarh_original.geojson").to_crs("EPSG:4326")
    imd = gpd.read_file(ORIG_DIR / "india_maps_data_azamgarh_original.geojson").to_crs("EPSG:4326")
    gadm = gpd.read_file(ORIG_DIR / "geohacker_gadm_azamgarh_original.geojson").to_crs("EPSG:4326")

    fig, ax = plt.subplots(figsize=(10.5, 8.2), facecolor=BG)
    style_ax(ax)

    # Plot filled working boundary first
    osm.plot(ax=ax, facecolor="#10B98122", edgecolor=EMERALD, linewidth=2.2, label="OSM Relation 1959868 (Selected, 4,214.8 km², 6,493 pts)", zorder=4)
    gb.plot(ax=ax, facecolor="none", edgecolor=BLUE, linewidth=1.6, linestyle="-", label="geoBoundaries IND ADM2 / LGD (4,370.7 km², 2,750 pts)", zorder=3)
    imd.plot(ax=ax, facecolor="none", edgecolor=AMBER, linewidth=1.6, linestyle="--", label="Census-2011 Mirror dt_code=191 (4,218.8 km², 159 pts)", zorder=5)
    gadm.plot(ax=ax, facecolor="none", edgecolor=CORAL, linewidth=1.5, linestyle=":", label="Legacy GADM geohacker (3,896.6 km², IoU 0.84–0.87)", zorder=2)

    # North arrow
    ax.annotate("N", xy=(0.95, 0.93), xytext=(0.95, 0.83),
                arrowprops=dict(facecolor=TXT, edgecolor=TXT, width=2, headwidth=8),
                ha="center", va="center", fontsize=12, fontweight="bold", color=TXT,
                xycoords="axes fraction")

    # Approx 20 km scale bar (at ~26°N, 1 deg lon ≈ 100.1 km -> 20 km ≈ 0.20 deg lon)
    minx, miny, maxx, maxy = gb.total_bounds
    sx0, sy0 = minx - 0.01, miny - 0.032
    ax.plot([sx0, sx0 + 0.20], [sy0, sy0], color=TXT, linewidth=3)
    ax.plot([sx0, sx0], [sy0 - 0.008, sy0 + 0.008], color=TXT, linewidth=2)
    ax.plot([sx0 + 0.20, sx0 + 0.20], [sy0 - 0.008, sy0 + 0.008], color=TXT, linewidth=2)
    ax.text(sx0 + 0.10, sy0 + 0.014, "≈ 20 km", color=TXT, ha="center", fontsize=9, fontweight="bold")

    ax.set_xlim(minx - 0.04, maxx + 0.04)
    ax.set_ylim(miny - 0.06, maxy + 0.05)
    ax.set_xlabel("Longitude (°E, WGS 84 / EPSG:4326)", color=TXT, fontsize=10)
    ax.set_ylabel("Latitude (°N, WGS 84 / EPSG:4326)", color=TXT, fontsize=10)
    ax.set_title("AZAMGARH DISTRICT — Administrative Boundary Comparison (Phase 2 QA)\nReference Official Area (azamgarh.nic.in / Census 2011): 4,054 km²  |  CRS: EPSG:32644 (UTM 44N)",
                 color=TXT, fontsize=10.8, fontweight="bold", pad=12)

    handles = [
        mpatches.Patch(edgecolor=EMERALD, facecolor="#10B98133", linewidth=2, label="OSM Relation 1959868 — Selected Working (4,214.8 km², 6,493 pts)"),
        mpatches.Patch(edgecolor=AMBER, facecolor="none", linestyle="--", linewidth=1.8, label="Census-2011 Mirror dt_code=191 (4,218.8 km², IoU vs OSM = 0.982)"),
        mpatches.Patch(edgecolor=BLUE, facecolor="none", linewidth=1.8, label="geoBoundaries IND ADM2 / LGD (4,370.7 km², IoU vs OSM = 0.948)"),
        mpatches.Patch(edgecolor=CORAL, facecolor="none", linestyle=":", linewidth=1.8, label="Legacy GADM geohacker (3,896.6 km², IoU vs OSM = 0.870 — Rejected)"),
    ]
    leg = ax.legend(handles=handles, loc="lower right", facecolor=BG, edgecolor=GRID, fontsize=7.6)
    for text in leg.get_texts():
        text.set_color(TXT)

    fig.text(0.02, 0.01, "AZAMGARH GEOINTELLIGENCE  |  Data Inventory Visualization (Not a LULC Map)  |  Verified: 2026-12-24", color=MUTED, fontsize=8)
    fig.tight_layout(rect=[0.01, 0.025, 0.99, 0.98])
    out = FIG_DIR / "boundary_comparison_map.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out}")


def make_folium_preview():
    osm = gpd.read_file(VER_DIR / "azamgarh_verified_boundary_epsg4326.geojson").to_crs("EPSG:4326")
    gb = gpd.read_file(ORIG_DIR / "geoboundaries_azamgarh_original.geojson").to_crs("EPSG:4326")
    imd = gpd.read_file(ORIG_DIR / "india_maps_data_azamgarh_original.geojson").to_crs("EPSG:4326")
    gadm = gpd.read_file(ORIG_DIR / "geohacker_gadm_azamgarh_original.geojson").to_crs("EPSG:4326")

    c = osm.geometry.iloc[0].centroid
    m = folium.Map(location=[c.y, c.x], zoom_start=10, tiles="OpenStreetMap", control_scale=True)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri World Imagery",
        name="Esri Satellite Imagery",
    ).add_to(m)

    folium.GeoJson(
        osm,
        name="Selected: OSM Relation 1959868 (4,214.8 km²)",
        style_function=lambda x: {"color": "#10B981", "weight": 3, "fillColor": "#10B981", "fillOpacity": 0.12},
        tooltip="Azamgarh District — OSM Relation 1959868 (Working Verified Boundary)",
    ).add_to(m)
    folium.GeoJson(
        gb,
        name="Compare: geoBoundaries LGD (4,370.7 km²)",
        show=False,
        style_function=lambda x: {"color": "#38BDF8", "weight": 2, "fillOpacity": 0},
        tooltip="geoBoundaries gbOpen IND ADM2 (2021, 4,370.7 km²)",
    ).add_to(m)
    folium.GeoJson(
        imd,
        name="Compare: Census-2011 Mirror dt_code=191 (4,218.8 km²)",
        show=False,
        style_function=lambda x: {"color": "#F59E0B", "weight": 2, "dashArray": "5,5", "fillOpacity": 0},
        tooltip="india-maps-data UP Census 2011 Mirror (4,218.8 km²)",
    ).add_to(m)
    folium.GeoJson(
        gadm,
        name="Compare: Legacy GADM (3,896.6 km² — Rejected)",
        show=False,
        style_function=lambda x: {"color": "#D95F59", "weight": 2, "dashArray": "2,4", "fillOpacity": 0},
        tooltip="Legacy GADM geohacker (3,896.6 km², misaligned)",
    ).add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)
    out = FIG_DIR / "azamgarh_boundary_preview.html"
    m.save(str(out))
    print(f"Saved {out}")


def make_inventory_charts():
    monthly_path = INV_DIR / "monthly_coverage.csv"
    yearly_path = INV_DIR / "yearly_scene_summary.csv"
    if not monthly_path.exists() or not yearly_path.exists():
        print("Inventory CSVs not yet present — skipping chart generation.")
        return

    dm = pd.read_csv(monthly_path)
    dy = pd.read_csv(yearly_path)

    # 1. Monthly Heatmap (clear scenes CC < 30%)
    piv_clear = dm.pivot(index="year", columns="month", values="scenes_cc_lt_30pct")
    piv_total = dm.pivot(index="year", columns="month", values="total_scenes")
    month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    fig, ax = plt.subplots(figsize=(11.5, 5.6), facecolor=BG)
    style_ax(ax)
    im = ax.imshow(piv_clear.values, aspect="auto", cmap="viridis", vmin=0, vmax=max(1, piv_clear.values.max()))
    ax.set_xticks(range(12))
    ax.set_xticklabels(month_labels, color=TXT, fontsize=9.5)
    ax.set_yticks(range(len(piv_clear.index)))
    ax.set_yticklabels(piv_clear.index, color=TXT, fontsize=9.5)
    ax.grid(False)

    for i in range(piv_clear.shape[0]):
        for j in range(piv_clear.shape[1]):
            c_val = int(piv_clear.values[i, j])
            t_val = int(piv_total.values[i, j])
            fg = "#0B1120" if c_val > piv_clear.values.max() * 0.55 else TXT
            ax.text(j, i, f"{c_val}\n({t_val})", ha="center", va="center", color=fg, fontsize=7.6, fontweight="bold")

    cbar = fig.colorbar(im, ax=ax, pad=0.02)
    cbar.set_label("Scenes with Cloud Cover < 30%", color=TXT, fontsize=9.5)
    cbar.ax.tick_params(colors=MUTED)
    ax.set_title("Sentinel-2 L2A Monthly Availability Over Azamgarh (2019–2026)\nCell Value: Clear Scenes CC < 30%  (Total Intersecting Scenes in Parentheses)",
                 color=TXT, fontsize=12, fontweight="bold", pad=12)
    fig.text(0.02, 0.01, "Source: ESA Copernicus Data Space Ecosystem (CDSE) OData v1 — S2MSI2A  |  Cloud Score+ (cs_cdf) pixel check pending GEE Project ID", color=MUTED, fontsize=8)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    out1 = FIG_DIR / "sentinel2_monthly_heatmap.png"
    fig.savefig(out1, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out1}")

    # 2. Yearly Platform Breakdown (S2A / S2B / S2C) + Clear Line
    fig, ax = plt.subplots(figsize=(10.5, 5.4), facecolor=BG)
    style_ax(ax)
    x = np.arange(len(dy))
    w = 0.58
    ax.bar(x, dy["s2a_scenes"], width=w, color=BLUE, label="Sentinel-2A")
    ax.bar(x, dy["s2b_scenes"], width=w, bottom=dy["s2a_scenes"], color=EMERALD, label="Sentinel-2B")
    ax.bar(x, dy["s2c_scenes"], width=w, bottom=dy["s2a_scenes"] + dy["s2b_scenes"], color=PURPLE, label="Sentinel-2C (Operational Jan 2025)")

    ax.plot(x, dy["scenes_cc_lt_30pct"], color=AMBER, marker="o", linewidth=2.2, markersize=6, label="Cloud Cover < 30% (tile metadata)")
    ax.plot(x, dy["scenes_cc_lt_20pct"], color=CORAL, marker="s", linewidth=1.8, linestyle="--", markersize=5, label="Cloud Cover < 20% (tile metadata)")

    for i, row in dy.iterrows():
        tot = int(row["unique_tile_date_scenes"])
        ax.text(i, tot + max(dy["unique_tile_date_scenes"]) * 0.018, str(tot), ha="center", color=TXT, fontsize=8.5, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels([str(y) + ("*" if y == 2026 else "") for y in dy["year"]], color=TXT, fontsize=10)
    ax.set_ylim(0, 640)
    ax.set_ylabel("Number of Sentinel-2 L2A Scenes", color=TXT, fontsize=10)
    ax.set_title("Annual Sentinel-2 L2A Constellation & Clear-Scene Availability (2019–2026)\n*2026 reflects actual archive acquisitions through 2026-12-23 UTC",
                 color=TXT, fontsize=12, fontweight="bold", pad=12)
    leg = ax.legend(facecolor=BG, edgecolor=GRID, fontsize=8.3, loc="upper center", ncol=3)
    for text in leg.get_texts():
        text.set_color(TXT)
    fig.text(0.02, 0.01, "Source: ESA Copernicus Data Space Ecosystem (CDSE) OData v1 — S2MSI2A  |  S2C replaced S2A operationally on 2025-01-21", color=MUTED, fontsize=8)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    out2 = FIG_DIR / "sentinel2_yearly_platforms.png"
    fig.savefig(out2, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out2}")

    # 3. Seasonal Clear-Scene Coverage
    seas_order = [
        "Rabi / Winter (Jan-Mar)",
        "Zaid / Pre-Monsoon (Apr-Jun)",
        "Monsoon / Kharif (Jul-Sep)",
        "Post-Monsoon (Oct-Dec)",
    ]
    seas_df = dm.groupby(["year", "season"])["scenes_cc_lt_30pct"].sum().unstack(fill_value=0).reindex(columns=seas_order, fill_value=0)
    fig, ax = plt.subplots(figsize=(11, 5.2), facecolor=BG)
    style_ax(ax)
    colors = [EMERALD, AMBER, BLUE, TEAL]
    x = np.arange(len(seas_df.index))
    bw = 0.19
    for idx, (col, c) in enumerate(zip(seas_order, colors)):
        ax.bar(x + (idx - 1.5) * bw, seas_df[col], width=bw, color=c, label=col)
    ax.set_xticks(x)
    ax.set_xticklabels([str(y) + ("*" if y == 2026 else "") for y in seas_df.index], color=TXT, fontsize=10)
    ax.set_ylabel("Clear Scenes (Cloud Cover < 30%)", color=TXT, fontsize=10)
    ax.set_title("Seasonal Clear-Scene Availability Over Azamgarh District (2019–2026)\nMonsoon Cloud Drop Clearly Visible Across Jul–Sep Every Year",
                 color=TXT, fontsize=12, fontweight="bold", pad=12)
    leg = ax.legend(facecolor=BG, edgecolor=GRID, fontsize=8.8, ncol=2)
    for text in leg.get_texts():
        text.set_color(TXT)
    fig.text(0.02, 0.01, "Source: ESA Copernicus Data Space Ecosystem (CDSE) OData v1 — S2MSI2A  |  Not a LULC classification chart", color=MUTED, fontsize=8)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    out3 = FIG_DIR / "sentinel2_seasonal_coverage.png"
    fig.savefig(out3, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out3}")


def main():
    make_boundary_comparison_png()
    make_folium_preview()
    make_inventory_charts()


if __name__ == "__main__":
    main()
