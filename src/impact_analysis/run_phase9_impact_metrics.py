"""
Phase 9: Quantitative Environmental, Agricultural, Water/Vegetation,
Expressway Spectral Profile & Scenario Trade-off Metrics.

All outputs derive strictly from genuine Phase 3-8 aligned rasters
(EPSG:32644, 100 m, 801x857 px) and verified OSM expressway vectors.
Never fabricates crop yield, household income, or population statistics.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from scipy.ndimage import distance_transform_edt, label, uniform_filter

ROOT = Path(__file__).resolve().parents[2]
FILT_DIR = ROOT / "data" / "outputs" / "lulc_filtered_maps"
IDX_DIR = ROOT / "data" / "processed" / "indices"
DRV_DIR = ROOT / "data" / "phase8" / "drivers"
PRED_DIR = ROOT / "data" / "outputs" / "predicted_lulc_maps"
P9_DIR = ROOT / "data" / "phase9"
P9_DIR.mkdir(parents=True, exist_ok=True)

CLASS_SCHEMA = {
    1: "Agriculture / Cropland",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up Areas",
    5: "Barren / Open Land",
}
PX_KM2 = 0.01  # 100 m x 100 m
PX_HA = 1.0    # 100 m x 100 m = 1 ha
STRUCT_8 = np.ones((3, 3), dtype=int)


def load_tif(p: Path, band: int = 1):
    with rasterio.open(p) as ds:
        return ds.read(band), ds.profile.copy()


def class_edge_km(mask: np.ndarray) -> float:
    """Total orthogonal boundary length (km) around True pixels (100 m edges = 0.1 km)."""
    m = mask.astype(np.int8)
    edges = 0
    edges += np.abs(np.diff(m, axis=0)).sum()
    edges += np.abs(np.diff(m, axis=1)).sum()
    # Include frame border pixels that are True
    edges += m[0, :].sum() + m[-1, :].sum() + m[:, 0].sum() + m[:, -1].sum()
    return float(edges) * 0.1


def main():
    maps = {}
    ref_prof = None
    for yr in range(2019, 2027):
        arr, prof = load_tif(FILT_DIR / f"azamgarh_lulc_filt_{yr}_100m_aligned.tif")
        maps[yr] = arr.astype(np.uint8)
        if ref_prof is None:
            ref_prof = prof

    valid = maps[2026] > 0
    tot_ha = float(valid.sum()) * PX_HA
    tot_km2 = float(valid.sum()) * PX_KM2

    # Load static drivers
    jrc_occ, _ = load_tif(DRV_DIR / "driver_jrc_water_occ_100m.tif")
    d_purv, _ = load_tif(DRV_DIR / "driver_dist_purvanchal_m_100m.tif")
    d_glink, _ = load_tif(DRV_DIR / "driver_dist_gorakhpur_link_m_100m.tif")
    jrc_occ = np.where(jrc_occ == -9999.0, 0.0, jrc_occ)
    d_purv = np.where(d_purv == -9999.0, np.nan, d_purv)
    d_glink = np.where(d_glink == -9999.0, np.nan, d_glink)

    # 1. Annual Landscape Fragmentation Metrics (2019-2026*, 100 m)
    frag_rows = []
    iface_rows = []
    for yr in range(2019, 2027):
        arr = maps[yr]
        for cid in range(1, 6):
            m = (arr == cid)
            area_km2 = float(m.sum()) * PX_KM2
            lbl, n_pat = label(m, structure=STRUCT_8)
            if n_pat > 0:
                sizes = np.bincount(lbl.ravel())[1:]
                mean_ha = float(sizes.mean()) * PX_HA
                max_km2 = float(sizes.max()) * PX_KM2
            else:
                mean_ha, max_km2 = 0.0, 0.0
            ekm = class_edge_km(m)
            frag_rows.append({
                "year": yr, "class_id": cid, "class_name": CLASS_SCHEMA[cid],
                "area_km2": round(area_km2, 2),
                "n_patches": int(n_pat),
                "mean_patch_ha": round(mean_ha, 2),
                "largest_patch_km2": round(max_km2, 2),
                "lpi_pct": round(max_km2 / tot_km2 * 100.0, 3),
                "edge_km": round(ekm, 1),
                "edge_density_m_per_ha": round(ekm * 1000.0 / tot_ha, 3),
            })

        # Cropland <-> Built-up spatial interface
        agri = (arr == 1)
        dist_b = distance_transform_edt(arr != 4) * 100.0
        iface_rows.append({
            "year": yr,
            "agri_total_km2": round(float(agri.sum()) * PX_KM2, 2),
            "agri_within_100m_built_km2": round(float((agri & (dist_b <= 100.0)).sum()) * PX_KM2, 2),
            "agri_within_200m_built_km2": round(float((agri & (dist_b <= 200.0)).sum()) * PX_KM2, 2),
            "agri_within_500m_built_km2": round(float((agri & (dist_b <= 500.0)).sum()) * PX_KM2, 2),
            "pct_agri_within_200m_built": round(float((agri & (dist_b <= 200.0)).sum() / max(agri.sum(), 1) * 100.0), 2),
            "pct_agri_within_500m_built": round(float((agri & (dist_b <= 500.0)).sum() / max(agri.sum(), 1) * 100.0), 2),
        })

    pd.DataFrame(frag_rows).to_csv(P9_DIR / "landscape_fragmentation_2019_2026_100m.csv", index=False)
    pd.DataFrame(iface_rows).to_csv(P9_DIR / "cropland_built_interface_2019_2026.csv", index=False)
    print("Saved fragmentation & cropland-built interface CSVs.")

    # 2. Pure Optical Sentinel-2 Index Profile across Expressway Rings (2020 -> 2025)
    idx_names = ["NDVI", "NDWI", "MNDWI", "NDBI", "BSI", "NDVI_max", "NDVI_min", "NDVI_range", "MNDWI_max"]
    i20 = {nm: load_tif(IDX_DIR / "azamgarh_indices_2020_100m_aligned.tif", k + 1)[0].astype(np.float32) for k, nm in enumerate(idx_names)}
    i25 = {nm: load_tif(IDX_DIR / "azamgarh_indices_2025_100m_aligned.tif", k + 1)[0].astype(np.float32) for k, nm in enumerate(idx_names)}
    d_any = np.fmin(d_purv, d_glink)
    rings = [
        ("0-500 m (Purvanchal ROW)", valid & (d_purv <= 500)),
        ("500-1000 m (Purvanchal)", valid & (d_purv > 500) & (d_purv <= 1000)),
        ("1000-2000 m (Purvanchal)", valid & (d_purv > 1000) & (d_purv <= 2000)),
        ("2000-5000 m (Purvanchal)", valid & (d_purv > 2000) & (d_purv <= 5000)),
        (">5 km Control (excl. both)", valid & (d_any > 5000)),
    ]
    spec_rows = []
    for rname, rmask in rings:
        row = {"ring": rname, "area_100m_km2": round(float(rmask.sum()) * PX_KM2, 2)}
        for nm in ["NDVI", "MNDWI", "NDBI", "BSI", "NDVI_max"]:
            v20 = i20[nm][rmask]
            v25 = i25[nm][rmask]
            ok = np.isfinite(v20) & np.isfinite(v25) & (np.abs(v20) < 2) & (np.abs(v25) < 2)
            row[f"{nm}_2020"] = round(float(v20[ok].mean()), 4)
            row[f"{nm}_2025"] = round(float(v25[ok].mean()), 4)
            row[f"d_{nm}"] = round(float((v25[ok] - v20[ok]).mean()), 4)
        spec_rows.append(row)
    pd.DataFrame(spec_rows).to_csv(P9_DIR / "expressway_spectral_profile_2020_2025.csv", index=False)
    print("Saved expressway optical spectral profile CSV.")

    # 3. Cropland Spatial Vulnerability Exposure Proxy (2026* Agriculture pixels)
    # Strictly spatial/physical exposure proxy — NOT crop yield or income loss!
    a26 = maps[2026]
    agri26 = (a26 == 1) & valid
    dist_b26 = distance_transform_edt(a26 != 4) * 100.0
    nb5_built = uniform_filter((a26 == 4).astype(np.float32), size=5, mode="nearest")

    s_purv = np.exp(-np.nan_to_num(d_purv, nan=50000.0) / 3000.0)
    s_glink = np.exp(-np.nan_to_num(d_glink, nan=50000.0) / 3000.0)
    s_expr = np.maximum(s_purv, s_glink)
    s_dbuilt = np.exp(-dist_b26 / 800.0)
    s_nb = np.clip(nb5_built / 0.40, 0.0, 1.0)  # saturates at 40% local built-up

    vuln = (0.35 * s_expr + 0.40 * s_dbuilt + 0.25 * s_nb).astype(np.float32)
    vuln_out = np.where(agri26, vuln, -9999.0).astype(np.float32)
    p = ref_prof.copy()
    p.update(dtype="float32", nodata=-9999.0, compress="lzw", count=1)
    with rasterio.open(P9_DIR / "cropland_vulnerability_proxy_2026_100m.tif", "w", **p) as dst:
        dst.write(vuln_out, 1)

    # Check overlap with 2030 Development scenario new-Built-up pixels!
    dev30, _ = load_tif(PRED_DIR / "azamgarh_PREDICTED_Development_2030_100m_aligned.tif")
    bau30, _ = load_tif(PRED_DIR / "azamgarh_PREDICTED_BAU_2030_100m_aligned.tif")
    conv_dev = agri26 & (dev30 == 4)
    conv_bau = agri26 & (bau30 == 4)

    tiers = [
        ("Low (<0.25)", agri26 & (vuln < 0.25)),
        ("Moderate (0.25-0.50)", agri26 & (vuln >= 0.25) & (vuln < 0.50)),
        ("High (0.50-0.70)", agri26 & (vuln >= 0.50) & (vuln < 0.70)),
        ("Very High (>=0.70)", agri26 & (vuln >= 0.70)),
    ]
    v_rows = []
    tot_agri = float(agri26.sum()) * PX_KM2
    for tname, tmask in tiers:
        akm2 = float(tmask.sum()) * PX_KM2
        v_rows.append({
            "vulnerability_tier": tname,
            "cropland_2026_km2": round(akm2, 2),
            "pct_of_cropland": round(akm2 / tot_agri * 100.0, 2),
            "bau_2030_agri_to_built_km2": round(float((tmask & conv_bau).sum()) * PX_KM2, 2),
            "dev_2030_agri_to_built_km2": round(float((tmask & conv_dev).sum()) * PX_KM2, 2),
        })
    pd.DataFrame(v_rows).to_csv(P9_DIR / "cropland_vulnerability_tiers_2026.csv", index=False)
    print("Saved cropland vulnerability proxy GeoTIFF & tier summary CSV.")

    # 4. Riparian / Floodplain vs Inland Vegetation Dynamics (2019-2026*)
    veg_rows = []
    for yr in range(2019, 2027):
        vm = (maps[yr] == 2) & valid
        rip = vm & (jrc_occ > 0.0)
        inl = vm & (jrc_occ == 0.0)
        veg_rows.append({
            "year": yr,
            "veg_total_km2": round(float(vm.sum()) * PX_KM2, 2),
            "veg_riparian_floodplain_km2": round(float(rip.sum()) * PX_KM2, 2),
            "veg_inland_agroforestry_km2": round(float(inl.sum()) * PX_KM2, 2),
            "riparian_share_pct": round(float(rip.sum()) / max(vm.sum(), 1) * 100.0, 2),
        })
    pd.DataFrame(veg_rows).to_csv(P9_DIR / "vegetation_riparian_vs_inland_2019_2026.csv", index=False)
    print("Saved riparian vs inland vegetation CSV.")

    # 5. Scenario Trade-off Matrix (2026* -> 2030, exploratory 100 m)
    p8_df = pd.read_csv(ROOT / "data" / "phase8" / "predicted_area_stats_2027_2030.csv")
    t_rows = []
    for sc in ["BAU", "Development", "Conservation"]:
        sub = p8_df[(p8_df.scenario == sc) & (p8_df.year == 2030)].set_index("class_id")
        row = {
            "scenario": sc,
            "agri_2030_km2": float(sub.loc[1, "predicted_100m_km2"]),
            "agri_delta_km2": float(sub.loc[1, "delta_vs_2026_km2"]),
            "veg_2030_km2": float(sub.loc[2, "predicted_100m_km2"]),
            "veg_delta_km2": float(sub.loc[2, "delta_vs_2026_km2"]),
            "water_2030_km2": float(sub.loc[3, "predicted_100m_km2"]),
            "water_delta_km2": float(sub.loc[3, "delta_vs_2026_km2"]),
            "built_2030_km2": float(sub.loc[4, "predicted_100m_km2"]),
            "built_delta_km2": float(sub.loc[4, "delta_vs_2026_km2"]),
            "barren_2030_km2": float(sub.loc[5, "predicted_100m_km2"]),
            "barren_delta_km2": float(sub.loc[5, "delta_vs_2026_km2"]),
            "built_gain_per_veg_net": round(float(sub.loc[4, "delta_vs_2026_km2"]) / max(abs(float(sub.loc[2, "delta_vs_2026_km2"])), 0.1), 2),
            "data_type": "PREDICTED_EXPLORATORY_SCENARIO",
        }
        t_rows.append(row)
    pd.DataFrame(t_rows).to_csv(P9_DIR / "scenario_tradeoffs_2030.csv", index=False)

    # Print key executive summary to stdout
    print("\n=== CROPLAND VULNERABILITY TIERS (2026*, 100 m) ===")
    print(pd.DataFrame(v_rows).to_string(index=False))
    print("\n=== EXPRESSWAY OPTICAL SPECTRAL PROFILE (2020 -> 2025) ===")
    print(pd.DataFrame(spec_rows)[["ring", "area_100m_km2", "d_NDVI", "d_MNDWI", "d_NDBI", "d_BSI"]].to_string(index=False))
    print("\n=== CROPLAND <-> BUILT-UP INTERFACE (2019-2026*) ===")
    print(pd.DataFrame(iface_rows).to_string(index=False))
    print("\n=== VEGETATION RIPARIAN VS INLAND ===")
    print(pd.DataFrame(veg_rows).to_string(index=False))
    print("\nPHASE 9 METRICS COMPLETE.")


if __name__ == "__main__":
    main()
