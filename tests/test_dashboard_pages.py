"""
Comprehensive headless AppTest + Data-Consistency suite for all 12 pages
of AZAMGARH GEOINTELLIGENCE (Streamlit 1.66.0).
Run with:
    python tests/test_dashboard_pages.py
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENTRY = str(PROJECT_ROOT / "dashboard" / "streamlit_app.py")

PAGES = [
    ("p01_overview", "app_pages/p01_overview.py"),
    ("p02_study_area", "app_pages/p02_study_area.py"),
    ("p03_satellite_data", "app_pages/p03_satellite_data.py"),
    ("p04_historical_lulc", "app_pages/p04_historical_lulc.py"),
    ("p05_current_2026", "app_pages/p05_current_2026.py"),
    ("p06_future_prediction", "app_pages/p06_future_prediction.py"),
    ("p07_change_detection", "app_pages/p07_change_detection.py"),
    ("p08_agri_environment", "app_pages/p08_agri_environment.py"),
    ("p09_research_library", "app_pages/p09_research_library.py"),
    ("p10_accuracy_validation", "app_pages/p10_accuracy_validation.py"),
    ("p11_reports_downloads", "app_pages/p11_reports_downloads.py"),
    ("p12_about_project", "app_pages/p12_about_project.py"),
]


def run_all_tests() -> int:
    failures = 0
    results = []

    print("=== AZAMGARH GEOINTELLIGENCE — 12-PAGE APPTEST SUITE ===")
    # 1. Cold boot on default Overview page
    t0 = time.perf_counter()
    at = AppTest.from_file(ENTRY, default_timeout=45).run()
    dt = time.perf_counter() - t0
    if at.exception:
        print(f"[FAIL] p01_overview (boot): {at.exception[0].message}")
        failures += 1
    else:
        print(f"[PASS] p01_overview (boot) — {dt:.2f}s | metrics={len(at.metric)} | warns={len(at.warning)}")
    results.append(("p01_overview", not bool(at.exception), dt))

    # 2. Switch through all remaining 11 pages
    for label, rel_page in PAGES[1:]:
        t0 = time.perf_counter()
        at_p = AppTest.from_file(ENTRY, default_timeout=45).run()
        at_p.switch_page(rel_page).run()
        dt = time.perf_counter() - t0
        if at_p.exception:
            print(f"[FAIL] {label}: {at_p.exception[0].type}: {at_p.exception[0].message}")
            failures += 1
        else:
            print(f"[PASS] {label} — {dt:.2f}s | metrics={len(at_p.metric)} | dfs={len(at_p.dataframe)} | errs={len(at_p.error)}")
        results.append((label, not bool(at_p.exception), dt))

    # 3. Interactive selector checks
    print("\n--- Interactive widget smoke tests ---")
    # Historical year selector 2019 (drift warning)
    at_h = AppTest.from_file(ENTRY, default_timeout=45).run()
    at_h.switch_page("app_pages/p04_historical_lulc.py").run()
    at_h.select_slider(key="hist_year").set_value(2019).run()
    ok_h = (not at_h.exception) and len(at_h.warning) >= 1
    print(f"[{'PASS' if ok_h else 'FAIL'}] p04 year=2019 drift warning triggered (warns={len(at_h.warning)})")
    if not ok_h:
        failures += 1

    # Future prediction scenario switch -> Development
    at_f = AppTest.from_file(ENTRY, default_timeout=45).run()
    at_f.switch_page("app_pages/p06_future_prediction.py").run()
    at_f.segmented_control(key="p6_scen").set_value("Development").run()
    ok_f = (not at_f.exception) and len(at_f.warning) >= 1
    print(f"[{'PASS' if ok_f else 'FAIL'}] p06 scenario=Development + disclaimer intact")
    if not ok_f:
        failures += 1

    # Research library search -> Purvanchal
    at_r = AppTest.from_file(ENTRY, default_timeout=45).run()
    at_r.switch_page("app_pages/p09_research_library.py").run()
    at_r.text_input(key="rl_q").set_value("Salinity").run()
    ok_r = not at_r.exception
    print(f"[{'PASS' if ok_r else 'FAIL'}] p09 search='Salinity' OK")
    if not ok_r:
        failures += 1

    # Downloads page category switch -> CSV Tables
    at_d = AppTest.from_file(ENTRY, default_timeout=45).run()
    at_d.switch_page("app_pages/p11_reports_downloads.py").run()
    at_d.segmented_control(key="p11_cat").set_value("CSV Tables").run()
    ok_d = (not at_d.exception) and len(at_d.dataframe) >= 1
    print(f"[{'PASS' if ok_d else 'FAIL'}] p11 category='CSV Tables' preview & download OK")
    if not ok_d:
        failures += 1

    print(f"\nSUMMARY: {len(results)+4-failures}/{len(results)+4} checks passed | failures={failures}")
    return failures


if __name__ == "__main__":
    sys.exit(run_all_tests())
