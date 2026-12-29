"""
Central configuration, paths, locked 5-class LULC palette, GEE asset IDs,
and mandatory scientific disclosures for AZAMGARH GEOINTELLIGENCE.
"""
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RESEARCH_DIR = PROJECT_ROOT / "research"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
BOUNDARIES_DIR = DATA_DIR / "boundaries" / "verified_boundary_files"

# Exact GEE asset locations (documented only; dashboard reads local exports!)
GEE_PROJECT_ID = "azamgarh-lulc"
GEE_RAW_ASSET_PREFIX = "projects/azamgarh-lulc/assets/lulc_10m/azamgarh_lulc_"
GEE_FILT_ASSET_PREFIX = "projects/azamgarh-lulc/assets/lulc_filtered_10m/azamgarh_lulc_filt_"

# Locked 5-class schema & palette (strictly consistent across Phases 1–10)
LULC_CLASSES: dict[int, dict[str, object]] = {
    1: {
        "name": "Agriculture / Cropland",
        "short": "Agriculture",
        "color": "#E6C453",
        "rgb": (230, 196, 83),
        "desc": "Irrigated & rainfed cropland, paddy, wheat, sugarcane, and seasonal agricultural fields.",
    },
    2: {
        "name": "Vegetation",
        "short": "Vegetation",
        "color": "#238B57",
        "rgb": (35, 139, 87),
        "desc": "Trees, orchards, village groves, agroforestry canopy, shrubs, and dense riparian flora.",
    },
    3: {
        "name": "Water Bodies",
        "short": "Water Bodies",
        "color": "#2585D8",
        "rgb": (37, 133, 216),
        "desc": "Rivers (Ghaghara/Saryu, Tamsa), seasonal wetlands, taals, canals, and village ponds.",
    },
    4: {
        "name": "Built-up Areas",
        "short": "Built-up",
        "color": "#D95F59",
        "rgb": (217, 95, 89),
        "desc": "Urban settlements, rural hamlets (purvas), roads, expressway pavement, and built infrastructure.",
    },
    5: {
        "name": "Barren / Open Land",
        "short": "Barren Land",
        "color": "#C7A27C",
        "rgb": (199, 162, 124),
        "desc": "Exposed riverine sandbars, alkaline/saline (usar) patches, bare earthworks, and dry fallow.",
    },
}

CLASS_IDS = [1, 2, 3, 4, 5]
CLASS_NAMES = [str(LULC_CLASSES[i]["name"]) for i in CLASS_IDS]
CLASS_COLOR_MAP = {str(LULC_CLASSES[i]["name"]): str(LULC_CLASSES[i]["color"]) for i in CLASS_IDS}

# Light-mode modern SaaS UI theme tokens (match .streamlit/config.toml)
THEME_BG = "#F8FAFC"
THEME_SIDEBAR = "#FFFFFF"
THEME_PANEL = "#FFFFFF"
THEME_SUBTLE = "#F1F5F9"
THEME_GRID = "#E2E8F0"
THEME_BORDER = "#E2E8F0"
THEME_TEXT = "#0F172A"
THEME_MUTED = "#64748B"
THEME_ACCENT = "#0D9488"
THEME_EMERALD = "#0D9488"
THEME_TEAL = "#0F766E"
THEME_AMBER = "#D97706"
THEME_ROSE = "#E11D48"
THEME_SKY = "#0284C7"

# Verified project metadata & key constants
CUTOFF_2026_UTC = "2026-12-23 UTC"
HISTORICAL_YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025]
ALL_OBSERVED_YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
FUTURE_YEARS = [2027, 2028, 2029, 2030]
SCENARIOS = ["BAU", "Development", "Conservation"]

AZAMGARH_CENTER = [26.0686, 83.1836]

SCIENTIFIC_DISCLOSURES = [
    "2026* is a **partial-year** observation product through **2026-12-23 UTC**.",
    "**2019** (KS = 0.488) and **2022** (KS = 0.277) exhibit **high temporal spectral drift** vs 2021.",
    "Phase 5 manual 100-point HRI audit remains **0/100 PENDING_HUMAN_AUDIT**.",
    "Consensus-label accuracy (**ESA WorldCover ∩ Dynamic World**) is **not** field-GPS accuracy.",
    "Phase 8 **2027–2030** maps are **EXPLORATORY scenarios**, not deterministic forecasts.",
    "`Persistence_Null` outperformed transition models on **OA, Macro-F1, and Kappa**; `RF_CA_NetSwap` won **FoM** but absolute FoM is low (**2.04%–3.49%**).",
    "Expressway buffer-ring differences show **spatial association**, not proof of sole causation.",
    "No unsupported crop-yield, household income, wage, or groundwater-depletion claims are made.",
]
