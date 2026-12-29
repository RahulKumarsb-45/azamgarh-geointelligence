"""
Year-wise LULC Comparison, Transition Matrix & Spatial Change Detection Engine
for AZAMGARH GEOINTELLIGENCE.

Adapted and scientifically upgraded from the author's previous repository
(azamgarh-lulc-ai: src/analysis/area_stats.py & src/analysis/change_detection.py):
  - Computes true pixel area directly from each GeoTIFF affine transform (no hardcoded total area).
  - Verifies CRS, shape, transform, and resolution alignment before pixel-wise comparison.
  - Uses a strict common valid-pixel intersection mask across both years so nodata differences
    never bias area shares, net changes, or transition denominators.
  - Strictly separates ACTUAL observed years (Past: 2019–2025, Present: 2026* partial-year)
    from FUTURE exploratory predicted scenarios (2027–2030).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import rasterio
from scipy.signal import convolve2d

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CLASS_IDS: tuple[int, ...] = (1, 2, 3, 4, 5)
CLASS_NAMES: dict[int, str] = {
    1: "Agriculture / Cropland",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up Areas",
    5: "Barren / Open Land",
}
CLASS_SHORT_NAMES: dict[int, str] = {
    1: "Agriculture",
    2: "Vegetation",
    3: "Water Bodies",
    4: "Built-up",
    5: "Barren Land",
}

OBSERVED_PAST_YEARS: tuple[int, ...] = (2019, 2020, 2021, 2022, 2023, 2024, 2025)
OBSERVED_PRESENT_YEARS: tuple[int, ...] = (2026,)
OBSERVED_YEARS: tuple[int, ...] = OBSERVED_PAST_YEARS + OBSERVED_PRESENT_YEARS
FUTURE_YEARS: tuple[int, ...] = (2027, 2028, 2029, 2030)

VALID_PRODUCTS = ("filtered", "raw")
VALID_RESOLUTIONS = ("50m", "100m")


@dataclass(frozen=True)
class AlignmentReport:
    """Metadata and consistency report produced when aligning two rasters."""

    crs: str
    shape: tuple[int, int]
    res_m: tuple[float, float]
    pixel_area_km2: float
    pixel_area_ha: float
    nodata_y1: int
    nodata_y2: int
    common_valid_pixels: int
    common_valid_km2: float
    common_valid_ha: float
    excluded_asymmetric_pixels: int
    aligned: bool


def classify_period(year: int) -> str:
    """Classify a year into PAST (2019–2025), PRESENT (2026*), FUTURE (2027–2030), or UNKNOWN."""
    y = int(year)
    if y in OBSERVED_PAST_YEARS:
        return "PAST"
    if y in OBSERVED_PRESENT_YEARS:
        return "PRESENT"
    if y in FUTURE_YEARS:
        return "FUTURE"
    return "UNKNOWN"


def format_year_label(year: int) -> str:
    """Human-readable label clearly separating Past, Present (partial), and Future."""
    period = classify_period(year)
    if period == "PAST":
        return f"{year} (Past · Actual)"
    if period == "PRESENT":
        return f"{year}* (Present · Partial-year)"
    if period == "FUTURE":
        return f"{year} (Future · Predicted)"
    return f"{year} (Unknown)"


def validate_observed_year_pair(
    year1: int,
    year2: int,
    available_years: tuple[int, ...] | list[int] = OBSERVED_YEARS,
) -> tuple[int, int]:
    """Validate that both years are actual observed years (never future predictions)."""
    y1, y2 = int(year1), int(year2)
    for y in (y1, y2):
        if y in FUTURE_YEARS:
            raise ValueError(
                f"Year {y} is a FUTURE predicted scenario (2027–2030) and cannot be mixed "
                "with actual Past/Present observations (2019–2026)."
            )
        if y not in available_years:
            raise ValueError(
                f"Year {y} is not available in the observed raster archive. "
                f"Available years: {sorted(available_years)}"
            )
    if y1 == y2:
        raise ValueError("Please select two different years to perform a comparison.")
    return y1, y2


def resolve_raster_path(
    year: int,
    product: str = "filtered",
    resolution: str = "50m",
    project_root: Path = PROJECT_ROOT,
) -> Path:
    """Resolve the local aligned GeoTIFF path for an actual observed year."""
    y = int(year)
    if y in FUTURE_YEARS:
        raise ValueError(
            f"Year {y} is a future predicted scenario; use the Future Prediction module instead."
        )
    if y not in OBSERVED_YEARS:
        raise ValueError(f"Unsupported observed year: {y}. Expected one of {OBSERVED_YEARS}.")
    prod = product.lower().strip()
    if prod not in VALID_PRODUCTS:
        raise ValueError(f"Unsupported product '{product}'. Expected one of {VALID_PRODUCTS}.")
    res = resolution.lower().strip()
    if res not in VALID_RESOLUTIONS:
        raise ValueError(f"Unsupported resolution '{resolution}'. Expected one of {VALID_RESOLUTIONS}.")

    if prod == "filtered":
        path = project_root / "data" / "outputs" / "lulc_filtered_maps" / f"azamgarh_lulc_filt_{y}_{res}_aligned.tif"
    else:
        path = project_root / "data" / "outputs" / "lulc_maps" / f"azamgarh_lulc_{y}_{res}_aligned.tif"

    if not path.exists():
        raise FileNotFoundError(f"Observed LULC raster not found for year {y}: {path}")
    return path


def load_and_check_alignment(
    path1: Path | str,
    path2: Path | str,
    classes: tuple[int, ...] = CLASS_IDS,
    transform_tol: float = 1e-6,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, AlignmentReport, dict[str, Any]]:
    """Load two LULC GeoTIFFs, verify spatial alignment, and build a common valid-pixel mask.

    Raises:
        FileNotFoundError: if either path does not exist.
        ValueError: if CRS, dimensions, pixel size, or affine transform differ.
    """
    p1, p2 = Path(path1), Path(path2)
    if not p1.exists():
        raise FileNotFoundError(f"Missing raster file: {p1}")
    if not p2.exists():
        raise FileNotFoundError(f"Missing raster file: {p2}")

    with rasterio.open(p1) as src1, rasterio.open(p2) as src2:
        if src1.crs != src2.crs:
            raise ValueError(f"CRS mismatch: {src1.crs} vs {src2.crs}")
        if (src1.height, src1.width) != (src2.height, src2.width):
            raise ValueError(
                f"Raster dimension mismatch: {(src1.height, src1.width)} vs {(src2.height, src2.width)}"
            )
        t1 = tuple(src1.transform)[:6]
        t2 = tuple(src2.transform)[:6]
        if any(abs(a - b) > transform_tol for a, b in zip(t1, t2)):
            raise ValueError(f"Affine transform mismatch: {t1} vs {t2}")

        arr1 = src1.read(1)
        arr2 = src2.read(1)
        crs = src1.crs
        transform = src1.transform
        bounds = src1.bounds
        res_x = abs(float(src1.res[0]))
        res_y = abs(float(src1.res[1]))
        nodata_val1 = src1.nodata
        nodata_val2 = src2.nodata

    valid1 = np.isin(arr1, classes)
    valid2 = np.isin(arr2, classes)
    if nodata_val1 is not None and np.isfinite(nodata_val1):
        valid1 &= arr1 != nodata_val1
    if nodata_val2 is not None and np.isfinite(nodata_val2):
        valid2 &= arr2 != nodata_val2

    common_valid = valid1 & valid2
    n_valid = int(np.sum(common_valid))
    if n_valid == 0:
        raise ValueError("Zero common valid LULC pixels found between the two rasters.")

    pixel_area_km2 = (res_x * res_y) / 1e6
    pixel_area_ha = pixel_area_km2 * 100.0
    asymmetric = int(np.sum(valid1 ^ valid2))

    report = AlignmentReport(
        crs=str(crs),
        shape=(int(arr1.shape[0]), int(arr1.shape[1])),
        res_m=(round(res_x, 3), round(res_y, 3)),
        pixel_area_km2=pixel_area_km2,
        pixel_area_ha=pixel_area_ha,
        nodata_y1=int(np.sum(~valid1)),
        nodata_y2=int(np.sum(~valid2)),
        common_valid_pixels=n_valid,
        common_valid_km2=round(n_valid * pixel_area_km2, 4),
        common_valid_ha=round(n_valid * pixel_area_ha, 2),
        excluded_asymmetric_pixels=asymmetric,
        aligned=True,
    )
    geo_meta = {
        "crs": crs,
        "transform": transform,
        "bounds": bounds,
        "shape": arr1.shape,
    }
    return arr1, arr2, common_valid, report, geo_meta


def calculate_class_areas(
    arr: np.ndarray,
    valid_mask: np.ndarray,
    pixel_area_km2: float,
    classes: tuple[int, ...] = CLASS_IDS,
    class_names: dict[int, str] = CLASS_NAMES,
) -> pd.DataFrame:
    """Compute exact class areas (km², ha, and %) strictly over valid_mask."""
    if arr.shape != valid_mask.shape:
        raise ValueError(f"Array shape {arr.shape} does not match valid_mask shape {valid_mask.shape}")
    vals = arr[valid_mask]
    total_valid = int(vals.size)
    if total_valid == 0:
        raise ValueError("Valid pixel mask contains zero pixels.")

    rows = []
    for cid in classes:
        count = int(np.sum(vals == cid))
        area_km2 = count * pixel_area_km2
        area_ha = area_km2 * 100.0
        pct = (count / total_valid) * 100.0
        rows.append(
            {
                "class_code": int(cid),
                "class_name": class_names.get(cid, f"Class {cid}"),
                "class_short": CLASS_SHORT_NAMES.get(cid, f"Class {cid}"),
                "pixel_count": count,
                "area_km2": round(area_km2, 2),
                "area_ha": round(area_ha, 1),
                "percentage": round(pct, 2),
            }
        )
    return pd.DataFrame(rows)


def calculate_gain_loss(
    area_df_t1: pd.DataFrame,
    area_df_t2: pd.DataFrame,
    year_t1: int,
    year_t2: int,
    stable_threshold_km2: float = 0.05,
) -> pd.DataFrame:
    """Compute net area change (km² & ha), percentage-point change, relative %, and status."""
    merged = pd.merge(
        area_df_t1[["class_code", "class_name", "class_short", "pixel_count", "area_km2", "area_ha", "percentage"]],
        area_df_t2[["class_code", "pixel_count", "area_km2", "area_ha", "percentage"]],
        on="class_code",
        suffixes=(f"_{year_t1}", f"_{year_t2}"),
    )
    a1 = merged[f"area_km2_{year_t1}"]
    a2 = merged[f"area_km2_{year_t2}"]
    p1 = merged[f"percentage_{year_t1}"]
    p2 = merged[f"percentage_{year_t2}"]

    merged["net_change_km2"] = (a2 - a1).round(2)
    merged["net_change_ha"] = ((a2 - a1) * 100.0).round(1)
    merged["pct_pt_change"] = (p2 - p1).round(2)
    merged["relative_change_pct"] = np.where(a1 > 0, ((a2 - a1) / a1) * 100.0, 0.0).round(2)
    merged["status"] = merged["net_change_km2"].apply(
        lambda x: "Increase" if x > stable_threshold_km2 else ("Decrease" if x < -stable_threshold_km2 else "Stable")
    )
    return merged


def compute_transition_matrix(
    arr1: np.ndarray,
    arr2: np.ndarray,
    valid_mask: np.ndarray,
    pixel_area_km2: float,
    classes: tuple[int, ...] = CLASS_IDS,
    class_names: dict[int, str] = CLASS_NAMES,
) -> dict[str, pd.DataFrame]:
    """Compute pixel-by-pixel transition counts, areas (km² & ha), probabilities, and ranked table."""
    if arr1.shape != arr2.shape or arr1.shape != valid_mask.shape:
        raise ValueError("Input rasters and valid_mask must have identical shapes.")

    v1 = arr1[valid_mask]
    v2 = arr2[valid_mask]
    total_valid = int(v1.size)
    if total_valid == 0:
        raise ValueError("Common valid pixel mask is empty.")

    n = len(classes)
    counts = np.zeros((n, n), dtype=np.int64)
    idx_map = {c: i for i, c in enumerate(classes)}
    for c1 in classes:
        m1 = v1 == c1
        i = idx_map[c1]
        for c2 in classes:
            counts[i, idx_map[c2]] = int(np.sum(m1 & (v2 == c2)))

    labels = [class_names.get(c, str(c)) for c in classes]
    counts_df = pd.DataFrame(counts, index=labels, columns=labels)
    counts_df.index.name = "From \\ To"

    area_km2_arr = counts * pixel_area_km2
    area_km2_df = pd.DataFrame(np.round(area_km2_arr, 2), index=labels, columns=labels)
    area_km2_df.index.name = "From \\ To"

    area_ha_df = pd.DataFrame(np.round(area_km2_arr * 100.0, 1), index=labels, columns=labels)
    area_ha_df.index.name = "From \\ To"

    row_sums = counts.sum(axis=1, keepdims=True)
    probs = np.divide(counts, row_sums, out=np.zeros_like(counts, dtype=np.float64), where=row_sums > 0)
    prob_df = pd.DataFrame(np.round(probs, 4), index=labels, columns=labels)
    prob_df.index.name = "From \\ To"

    long_rows = []
    for i, c1 in enumerate(classes):
        for j, c2 in enumerate(classes):
            px = int(counts[i, j])
            km2 = px * pixel_area_km2
            long_rows.append(
                {
                    "from_code": int(c1),
                    "from_name": class_names.get(c1, str(c1)),
                    "to_code": int(c2),
                    "to_name": class_names.get(c2, str(c2)),
                    "transition_label": f"{CLASS_SHORT_NAMES.get(c1, str(c1))} → {CLASS_SHORT_NAMES.get(c2, str(c2))}",
                    "pixel_count": px,
                    "area_km2": round(km2, 2),
                    "area_ha": round(km2 * 100.0, 1),
                    "pct_of_valid": round((px / total_valid) * 100.0, 3),
                    "is_change": bool(c1 != c2),
                }
            )
    all_df = pd.DataFrame(long_rows)
    ranked_df = all_df[all_df["is_change"]].sort_values("pixel_count", ascending=False).reset_index(drop=True)

    return {
        "counts": counts_df,
        "area_km2": area_km2_df,
        "area_ha": area_ha_df,
        "probabilities": prob_df,
        "ranked_changes": ranked_df,
        "all_transitions": all_df,
    }


def compute_change_detection(
    arr1: np.ndarray,
    arr2: np.ndarray,
    valid_mask: np.ndarray,
    pixel_area_km2: float,
    kernel_size: int = 15,
) -> dict[str, Any]:
    """Compute binary change raster, destination-class change raster, and hotspot density (%)."""
    if arr1.shape != arr2.shape or arr1.shape != valid_mask.shape:
        raise ValueError("Input rasters and valid_mask must have identical shapes.")
    if kernel_size < 3 or kernel_size % 2 == 0:
        raise ValueError("kernel_size must be an odd integer >= 3.")

    changed = valid_mask & (arr1 != arr2)
    unchanged = valid_mask & (arr1 == arr2)

    # 0 = NoData/Outside, 1 = Unchanged, 2 = Changed
    change_code = np.zeros(arr1.shape, dtype=np.uint8)
    change_code[unchanged] = 1
    change_code[changed] = 2

    # 0 = NoData/Unchanged, 1..5 = Destination LULC class for changed pixels
    to_class_change = np.zeros(arr1.shape, dtype=np.uint8)
    to_class_change[changed] = arr2[changed].astype(np.uint8)

    # Valid-normalized neighborhood density (prevents nodata border dilution)
    kernel = np.ones((kernel_size, kernel_size), dtype=np.float32)
    chg_num = convolve2d(changed.astype(np.float32), kernel, mode="same", boundary="fill", fillvalue=0.0)
    val_den = convolve2d(valid_mask.astype(np.float32), kernel, mode="same", boundary="fill", fillvalue=0.0)
    hotspot_pct = np.full(arr1.shape, np.nan, dtype=np.float32)
    np.divide(chg_num * 100.0, val_den, out=hotspot_pct, where=val_den > 0)
    hotspot_pct[~valid_mask] = np.nan

    n_valid = int(np.sum(valid_mask))
    n_changed = int(np.sum(changed))
    n_unchanged = int(np.sum(unchanged))

    return {
        "change_code": change_code,
        "to_class_change": to_class_change,
        "hotspot_density_pct": hotspot_pct,
        "summary": {
            "valid_pixels": n_valid,
            "changed_pixels": n_changed,
            "unchanged_pixels": n_unchanged,
            "changed_pct": round((n_changed / n_valid) * 100.0, 2) if n_valid else 0.0,
            "unchanged_pct": round((n_unchanged / n_valid) * 100.0, 2) if n_valid else 0.0,
            "changed_km2": round(n_changed * pixel_area_km2, 2),
            "changed_ha": round(n_changed * pixel_area_km2 * 100.0, 1),
        },
    }
