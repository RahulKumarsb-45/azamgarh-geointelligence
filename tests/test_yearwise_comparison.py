"""
Comprehensive unit, integration & AppTest suite for Year-wise LULC Comparison
(src/change_detection/yearwise_comparison.py + dashboard/app_pages/p13_yearwise_comparison.py).

Run with:
    python tests/test_yearwise_comparison.py
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.change_detection.yearwise_comparison import (
    FUTURE_YEARS,
    OBSERVED_YEARS,
    calculate_class_areas,
    calculate_gain_loss,
    classify_period,
    compute_change_detection,
    compute_transition_matrix,
    load_and_check_alignment,
    resolve_raster_path,
    validate_observed_year_pair,
)


def _write_tmp_tif(path: Path, arr: np.ndarray, crs: str = "EPSG:32644", res: float = 50.0, nodata: float = 0.0) -> None:
    transform = from_origin(700000.0, 2900000.0, res, res)
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        height=arr.shape[0],
        width=arr.shape[1],
        count=1,
        dtype=arr.dtype,
        crs=crs,
        transform=transform,
        nodata=nodata,
    ) as dst:
        dst.write(arr, 1)


def test_year_selection_and_period_separation() -> None:
    assert classify_period(2019) == "PAST"
    assert classify_period(2025) == "PAST"
    assert classify_period(2026) == "PRESENT"
    assert classify_period(2027) == "FUTURE"
    assert classify_period(2030) == "FUTURE"
    assert classify_period(2015) == "UNKNOWN"

    # Valid observed pair
    assert validate_observed_year_pair(2020, 2025) == (2020, 2025)
    assert validate_observed_year_pair(2019, 2026) == (2019, 2026)

    # Identical years rejected
    try:
        validate_observed_year_pair(2022, 2022)
        raise AssertionError("Expected ValueError for identical years")
    except ValueError:
        pass

    # Future predicted years strictly rejected from actual comparison
    for fy in FUTURE_YEARS:
        try:
            validate_observed_year_pair(2025, fy)
            raise AssertionError(f"Expected ValueError when mixing predicted year {fy}")
        except ValueError:
            pass
        try:
            resolve_raster_path(fy, product="filtered", resolution="50m")
            raise AssertionError(f"Expected ValueError in resolve_raster_path for future year {fy}")
        except ValueError:
            pass

    # Missing/out-of-range year rejected
    try:
        validate_observed_year_pair(2018, 2025)
        raise AssertionError("Expected ValueError for unavailable year 2018")
    except ValueError:
        pass
    try:
        resolve_raster_path(2018, product="filtered", resolution="50m")
        raise AssertionError("Expected ValueError for missing year 2018")
    except ValueError:
        pass

    # Check missing file handling with an empty temp project root
    with tempfile.TemporaryDirectory() as td:
        try:
            resolve_raster_path(2020, product="filtered", resolution="50m", project_root=Path(td))
            raise AssertionError("Expected FileNotFoundError for missing raster file")
        except FileNotFoundError:
            pass
    print("[PASS] test_year_selection_and_period_separation")


def test_raster_alignment_and_mismatch_detection() -> None:
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        a = np.full((10, 10), 1, dtype=np.uint8)
        b = np.full((10, 10), 2, dtype=np.uint8)
        c_shape = np.full((10, 12), 2, dtype=np.uint8)

        pa = d / "a.tif"
        pb = d / "b.tif"
        pc = d / "c_shape.tif"
        pd_crs = d / "d_crs.tif"
        _write_tmp_tif(pa, a)
        _write_tmp_tif(pb, b)
        _write_tmp_tif(pc, c_shape)
        _write_tmp_tif(pd_crs, b, crs="EPSG:4326")

        _, _, mask, rpt, _ = load_and_check_alignment(pa, pb)
        assert rpt.aligned is True
        assert rpt.common_valid_pixels == 100
        assert mask.sum() == 100

        # Shape mismatch must raise ValueError
        try:
            load_and_check_alignment(pa, pc)
            raise AssertionError("Expected ValueError on shape mismatch")
        except ValueError as e:
            assert "dimension" in str(e).lower()

        # CRS mismatch must raise ValueError
        try:
            load_and_check_alignment(pa, pd_crs)
            raise AssertionError("Expected ValueError on CRS mismatch")
        except ValueError as e:
            assert "crs" in str(e).lower()
    print("[PASS] test_raster_alignment_and_mismatch_detection")


def test_valid_pixel_masking_and_area_gain_loss() -> None:
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        # 5x4 = 20 pixels @ 100 m => 0.01 km²/px = 1.0 ha/px
        a1 = np.array([
            [0, 1, 1, 1],
            [1, 1, 2, 2],
            [2, 3, 3, 4],
            [4, 5, 5, 5],
            [1, 2, 3, 4],
        ], dtype=np.uint8)
        a2 = np.array([
            [0, 1, 1, 4],  # 1->4
            [1, 2, 2, 2],  # 1->2
            [2, 1, 3, 4],  # 3->1
            [4, 4, 5, 0],  # 5->4, and one extra nodata (0) in y2!
            [1, 2, 3, 4],
        ], dtype=np.uint8)
        p1, p2 = d / "y1.tif", d / "y2.tif"
        _write_tmp_tif(p1, a1, res=100.0)
        _write_tmp_tif(p2, a2, res=100.0)

        arr1, arr2, valid, rpt, _ = load_and_check_alignment(p1, p2)
        assert rpt.common_valid_pixels == 18
        assert rpt.excluded_asymmetric_pixels == 1  # (3,3) is nodata only in y2
        assert abs(rpt.pixel_area_km2 - 0.01) < 1e-12

        df1 = calculate_class_areas(arr1, valid, rpt.pixel_area_km2)
        df2 = calculate_class_areas(arr2, valid, rpt.pixel_area_km2)
        assert abs(df1["percentage"].sum() - 100.0) < 0.05
        assert abs(df2["percentage"].sum() - 100.0) < 0.05
        assert abs(df1["area_km2"].sum() - df2["area_km2"].sum()) < 1e-6
        assert abs(df1["area_ha"].sum() - df1["area_km2"].sum() * 100.0) < 0.1

        gl = calculate_gain_loss(df1, df2, 2020, 2025, stable_threshold_km2=0.005)
        assert abs(gl["net_change_km2"].sum()) < 1e-6
        assert abs(gl["pct_pt_change"].sum()) < 0.05
        built = gl[gl["class_code"] == 4].iloc[0]
        assert built["net_change_km2"] > 0 and built["status"] == "Increase"
        agri = gl[gl["class_code"] == 1].iloc[0]
        assert agri["net_change_km2"] < 0 and agri["status"] == "Decrease"
        veg = gl[gl["class_code"] == 2].iloc[0]
        assert veg["status"] == "Increase"

        tr = compute_transition_matrix(arr1, arr2, valid, rpt.pixel_area_km2)
        assert int(tr["counts"].values.sum()) == rpt.common_valid_pixels
        row_probs = tr["probabilities"].sum(axis=1)
        assert np.allclose(row_probs, 1.0, atol=1e-3)
        assert not tr["ranked_changes"]["is_change"].eq(False).any()
        # Verify ha == km² * 100
        assert np.allclose(tr["area_ha"].values, tr["area_km2"].values * 100.0, atol=0.5)

        cd = compute_change_detection(arr1, arr2, valid, rpt.pixel_area_km2, kernel_size=3)
        assert cd["summary"]["changed_pixels"] + cd["summary"]["unchanged_pixels"] == rpt.common_valid_pixels
        assert cd["summary"]["changed_pixels"] == 4
        hs = cd["hotspot_density_pct"]
        assert np.isnan(hs[~valid]).all()
        assert (hs[valid] >= 0.0).all() and (hs[valid] <= 100.001).all()
    print("[PASS] test_valid_pixel_masking_and_area_gain_loss")


def test_real_project_rasters_2019_to_2026() -> None:
    p19 = resolve_raster_path(2019, product="filtered", resolution="50m")
    p26 = resolve_raster_path(2026, product="filtered", resolution="50m")
    arr1, arr2, valid, rpt, _ = load_and_check_alignment(p19, p26)

    assert rpt.crs == "EPSG:32644"
    assert rpt.shape == (1714, 1602)
    assert rpt.res_m == (50.0, 50.0)
    # 2026 has 3 more nodata pixels than 2019 -> strictly excluded from both!
    assert rpt.excluded_asymmetric_pixels == 3

    df19 = calculate_class_areas(arr1, valid, rpt.pixel_area_km2)
    df26 = calculate_class_areas(arr2, valid, rpt.pixel_area_km2)
    assert abs(df19["area_km2"].sum() - df26["area_km2"].sum()) < 0.1
    assert abs(df19["percentage"].sum() - 100.0) < 0.05
    assert abs(df26["percentage"].sum() - 100.0) < 0.05

    gl = calculate_gain_loss(df19, df26, 2019, 2026)
    assert abs(gl["net_change_km2"].sum()) < 0.1

    tr = compute_transition_matrix(arr1, arr2, valid, rpt.pixel_area_km2)
    assert int(tr["counts"].values.sum()) == rpt.common_valid_pixels

    cd = compute_change_detection(arr1, arr2, valid, rpt.pixel_area_km2, kernel_size=15)
    assert cd["summary"]["changed_pixels"] + cd["summary"]["unchanged_pixels"] == rpt.common_valid_pixels
    print(
        f"[PASS] test_real_project_rasters_2019_to_2026 "
        f"(valid={rpt.common_valid_km2:.2f} km², changed={cd['summary']['changed_pct']:.2f}%, asym_nodata={rpt.excluded_asymmetric_pixels})"
    )


def test_dashboard_page_apptest() -> None:
    entry = str(PROJECT_ROOT / "dashboard" / "streamlit_app.py")
    at = AppTest.from_file(entry, default_timeout=45).run()
    at.switch_page("app_pages/p13_yearwise_comparison.py").run()
    assert not at.exception, f"p13 boot exception: {at.exception}"
    assert len(at.metric) >= 9, f"Expected >=9 metrics (4 summary + 5 pathways), got {len(at.metric)}"

    # Switch second year to 2026 -> partial-year warning must appear
    at.selectbox(key="yc_y2").set_value(2026).run()
    assert not at.exception, f"p13 y2=2026 exception: {at.exception}"
    assert any("partial-year" in str(w.value).lower() for w in at.warning), "Expected 2026* partial-year warning"

    # Switch display mode to Swipe comparison
    at.segmented_control(key="yc_view_mode").set_value("Swipe comparison").run()
    assert not at.exception, f"p13 swipe mode exception: {at.exception}"

    # Switch change map mode to hotspot density
    at.segmented_control(key="yc_cd_mode").set_value("Change hotspot density (%)").run()
    assert not at.exception, f"p13 hotspot mode exception: {at.exception}"

    # Identical year pair -> graceful warning, no crash
    at.selectbox(key="yc_y1").set_value(2026).run()
    assert not at.exception, f"p13 identical-year exception: {at.exception}"
    assert any("different years" in str(w.value).lower() for w in at.warning)
    print("[PASS] test_dashboard_page_apptest (all p13 interactive flows)")


def main() -> int:
    tests = [
        test_year_selection_and_period_separation,
        test_raster_alignment_and_mismatch_detection,
        test_valid_pixel_masking_and_area_gain_loss,
        test_real_project_rasters_2019_to_2026,
        test_dashboard_page_apptest,
    ]
    print("=== YEAR-WISE LULC COMPARISON TEST SUITE ===")
    failures = 0
    for t in tests:
        try:
            t()
        except Exception as exc:
            failures += 1
            print(f"[FAIL] {t.__name__}: {exc}")
    print(f"\nSUMMARY: {len(tests) - failures}/{len(tests)} checks passed | failures={failures}")
    return failures


if __name__ == "__main__":
    sys.exit(main())
