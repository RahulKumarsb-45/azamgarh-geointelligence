"""
Comprehensive verification suite for the Complete Project Upgrade:
  - Python compilation checks on all dashboard & new src modules
  - Navigation uniqueness & completeness checks
  - AppTest smoke test on all 14 new pages (5 Land Cover + 5 Benefits + 4 Insights)
  - Accuracy improvement CSV validation (real metrics, zero NaN, never hardcoded 97%)

Run with:
    python tests/test_upgrade_pages.py
"""
from __future__ import annotations

import py_compile
import re
import sys
import time
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENTRY = PROJECT_ROOT / "dashboard" / "streamlit_app.py"

NEW_PAGES = [
    ("p_lc_agriculture", "app_pages/p_lc_agriculture.py"),
    ("p_lc_vegetation", "app_pages/p_lc_vegetation.py"),
    ("p_lc_water", "app_pages/p_lc_water.py"),
    ("p_lc_builtup", "app_pages/p_lc_builtup.py"),
    ("p_lc_barren", "app_pages/p_lc_barren.py"),
    ("p_ben_farmer", "app_pages/p_ben_farmer.py"),
    ("p_ben_govt", "app_pages/p_ben_govt.py"),
    ("p_ben_environment", "app_pages/p_ben_environment.py"),
    ("p_ben_planning", "app_pages/p_ben_planning.py"),
    ("p_ben_research", "app_pages/p_ben_research.py"),
    ("p_res_methodology", "app_pages/p_res_methodology.py"),
    ("p_res_advantages", "app_pages/p_res_advantages.py"),
    ("p_res_limitations", "app_pages/p_res_limitations.py"),
    ("p_res_future_scope", "app_pages/p_res_future_scope.py"),
]


def test_compile_all() -> None:
    targets = list((PROJECT_ROOT / "dashboard").rglob("*.py")) + [
        PROJECT_ROOT / "src" / "change_detection" / "yearwise_comparison.py",
        PROJECT_ROOT / "src" / "classification" / "accuracy_improvement_experiment.py",
    ]
    for p in targets:
        py_compile.compile(str(p), doraise=True)
    print(f"[PASS] py_compile passed on {len(targets)} Python files")


def test_navigation_integrity() -> None:
    src = ENTRY.read_text(encoding="utf-8")
    paths = re.findall(r'st\.Page\("([^"]+)"', src)
    assert len(paths) == len(set(paths)), f"Duplicate pages in navigation: {paths}"
    for rel in paths:
        full = PROJECT_ROOT / "dashboard" / rel
        assert full.exists(), f"Missing registered page file: {full}"
    print(f"[PASS] Navigation integrity verified ({len(paths)} unique pages, 0 duplicates, 0 broken links)")


def test_accuracy_experiment_outputs() -> None:
    exp = pd.read_csv(PROJECT_ROOT / "data" / "validation" / "accuracy_upgrade_experiments.csv")
    pc = pd.read_csv(PROJECT_ROOT / "data" / "validation" / "accuracy_upgrade_best_per_class.csv")
    assert len(exp) >= 5, "Expected >=5 benchmark models"
    assert not exp[["val_2021_oa_pct", "val_2020_transfer_oa_pct", "spatial_cv_oa_mean_pct"]].isna().any().any()
    assert (exp["val_2021_oa_pct"].between(70.0, 100.0)).all()
    assert not (exp["val_2021_oa_pct"] == 97.0).all(), "Accuracy values must never be hardcoded to 97%"
    assert len(pc) == 10, "Expected 5 classes × 2 evaluations (2021_val + 2020_transfer)"
    best = exp.iloc[0]
    print(
        f"[PASS] Accuracy outputs validated: best CV model={best['model']} "
        f"(CV={best['spatial_cv_oa_mean_pct']}%, VAL21={best['val_2021_oa_pct']}%, VAL20={best['val_2020_transfer_oa_pct']}%)"
    )


def main() -> int:
    print("=== COMPLETE UPGRADE VERIFICATION SUITE ===")
    failures = 0
    for fn in (test_compile_all, test_navigation_integrity, test_accuracy_experiment_outputs):
        try:
            fn()
        except Exception as exc:
            failures += 1
            print(f"[FAIL] {fn.__name__}: {exc}")

    for label, rel_page in NEW_PAGES:
        t0 = time.perf_counter()
        try:
            at = AppTest.from_file(str(ENTRY), default_timeout=45).run()
            at.switch_page(rel_page).run()
            dt = time.perf_counter() - t0
            if at.exception:
                failures += 1
                print(f"[FAIL] {label}: {at.exception[0].type}: {at.exception[0].message}")
            else:
                print(f"[PASS] {label} — {dt:.2f}s | metrics={len(at.metric)} | dfs={len(at.dataframe)}")
        except Exception as exc:
            failures += 1
            print(f"[FAIL] {label}: {exc}")

    total = 3 + len(NEW_PAGES)
    print(f"\nSUMMARY: {total - failures}/{total} checks passed | failures={failures}")
    return failures


if __name__ == "__main__":
    sys.exit(main())
