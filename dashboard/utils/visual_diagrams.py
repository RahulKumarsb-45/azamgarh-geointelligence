"""
Reusable light-mode HTML/SVG visual diagrams, timelines, flowcharts, and
clearly labeled illustrative demo visuals for AZAMGARH GEOINTELLIGENCE.

Zero external assets, zero scientific data fabrication.
All scientific statistics continue to come strictly from verified project CSVs/GeoTIFFs.
"""
from __future__ import annotations

import streamlit as st


def render_hero_banner(title: str, subtitle: str) -> None:
    """Clean, airy hero header for the Main Overview (light green/blue GIS accent)."""
    st.html(
        f"""
        <div style="background:linear-gradient(125deg,#FFFFFF 0%,#F0FDFA 55%,#EFF6FF 100%);
                    border:1px solid #CCFBF1;border-left:5px solid #0D9488;border-radius:14px;
                    padding:20px 24px;margin-bottom:14px;box-shadow:0 2px 10px rgba(15,23,42,0.04);">
          <div style="font-size:0.74rem;font-weight:700;letter-spacing:0.06em;color:#0F766E;text-transform:uppercase;margin-bottom:4px;">
            Azamgarh District · Uttar Pradesh · Satellite GIS &amp; AI Research Platform
          </div>
          <div style="font-size:1.6rem;font-weight:800;color:#0F172A;line-height:1.2;margin-bottom:6px;">
            {title}
          </div>
          <div style="font-size:0.95rem;color:#334155;line-height:1.5;max-width:900px;">
            {subtitle}
          </div>
        </div>
        """
    )


def render_lulc_illustration() -> None:
    """Simple side-by-side visual illustration of Land Cover vs Land Use."""
    st.html(
        """
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:6px 0 12px 0;">
          <div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:12px;padding:14px 16px;">
            <div style="font-size:0.76rem;font-weight:700;color:#166534;letter-spacing:0.04em;margin-bottom:4px;">LAND COVER · WHAT IS ON THE GROUND</div>
            <div style="font-size:0.92rem;color:#0F172A;line-height:1.45;margin-bottom:8px;">
              Physical features seen directly by satellites from space.
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:8px;">
              <span style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;font-weight:600;color:#0F172A;">
                <span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:#238B57;margin-right:5px;"></span>Trees
              </span>
              <span style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;font-weight:600;color:#0F172A;">
                <span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:#2585D8;margin-right:5px;"></span>Water
              </span>
              <span style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;font-weight:600;color:#0F172A;">
                <span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:#E6C453;margin-right:5px;"></span>Crops
              </span>
              <span style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;font-weight:600;color:#0F172A;">
                <span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:#C7A27C;margin-right:5px;"></span>Bare Soil
              </span>
            </div>
          </div>
          <div style="background:#EFF6FF;border:1px solid #BFDBFE;border-radius:12px;padding:14px 16px;">
            <div style="font-size:0.76rem;font-weight:700;color:#1E40AF;letter-spacing:0.04em;margin-bottom:4px;">LAND USE · HOW PEOPLE USE IT</div>
            <div style="font-size:0.92rem;color:#0F172A;line-height:1.45;margin-bottom:8px;">
              Human activities that shape the landscape over time.
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:8px;">
              <span style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;font-weight:600;color:#0F172A;">Farming</span>
              <span style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;font-weight:600;color:#0F172A;">Housing</span>
              <span style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;font-weight:600;color:#0F172A;">Roads &amp; Expressways</span>
              <span style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:999px;padding:3px 10px;font-size:0.78rem;font-weight:600;color:#0F172A;">Markets &amp; Industry</span>
            </div>
          </div>
        </div>
        """
    )


def render_benefit_icons_strip() -> None:
    """Clean 5-audience visual benefit strip without heavy nested card borders."""
    groups = [
        ("Farmers", "#238B57", "#F0FDF4", "Track farmland extent, tree cover and local water ponds over time."),
        ("Government", "#0D9488", "#F0FDFA", "Monitor district growth, settlements and expressway zones."),
        ("Environment & Water", "#2585D8", "#EFF6FF", "Watch greenery, seasonal rivers, wetlands and barren patches."),
        ("Urban & Rural Planners", "#D95F59", "#FEF2F2", "See where roads and towns expand near fertile cropland."),
        ("Students & Researchers", "#475569", "#F1F5F9", "Explore open satellite data, GIS maps and AI workflows."),
    ]
    cols = "".join(
        f"<div style='background:{bg};border-top:3px solid {c};border-radius:10px;padding:12px 12px;'>"
        f"<div style='font-size:0.86rem;font-weight:700;color:#0F172A;margin-bottom:4px;'>{t}</div>"
        f"<div style='font-size:0.77rem;color:#334155;line-height:1.4;'>{d}</div></div>"
        for t, c, bg, d in groups
    )
    st.html(f"<div style='display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:6px 0 12px 0;'>{cols}</div>")


def render_timeline_diagram() -> None:
    """Attractive 3-stage horizontal timeline: Past -> Present -> Future."""
    st.html(
        """
        <div style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:14px;padding:18px 20px;margin:8px 0 10px 0;">
          <div style="display:grid;grid-template-columns:1fr auto 1fr auto 1fr;gap:10px;align-items:stretch;">
            <div style="background:#F0FDF4;border:1px solid #BBF7D0;border-top:4px solid #238B57;border-radius:10px;padding:14px 16px;">
              <div style="font-size:0.72rem;font-weight:700;color:#166534;letter-spacing:0.05em;">1 · HISTORICAL OBSERVATIONS</div>
              <div style="font-size:1.3rem;font-weight:800;color:#0F172A;margin:3px 0;">2019 – 2025</div>
              <div style="font-size:0.82rem;color:#334155;line-height:1.45;">7 full years of actual Sentinel-2 satellite maps tracking how Azamgarh's land changed.</div>
            </div>
            <div style="display:flex;align-items:center;font-size:1.5rem;color:#0D9488;font-weight:700;">→</div>
            <div style="background:#FFFBEB;border:1px solid #FDE68A;border-top:4px solid #D97706;border-radius:10px;padding:14px 16px;">
              <div style="font-size:0.72rem;font-weight:700;color:#92400E;letter-spacing:0.05em;">2 · PRESENT-DAY (PARTIAL)</div>
              <div style="font-size:1.3rem;font-weight:800;color:#0F172A;margin:3px 0;">2026*</div>
              <div style="font-size:0.82rem;color:#334155;line-height:1.45;">Genuine observations through <b>2026-12-23 UTC</b> (525 scenes). Incomplete calendar year.</div>
            </div>
            <div style="display:flex;align-items:center;font-size:1.5rem;color:#0D9488;font-weight:700;">→</div>
            <div style="background:#EFF6FF;border:1px solid #BFDBFE;border-top:4px solid #2585D8;border-radius:10px;padding:14px 16px;">
              <div style="font-size:0.72rem;font-weight:700;color:#1E40AF;letter-spacing:0.05em;">3 · FUTURE SCENARIOS</div>
              <div style="font-size:1.3rem;font-weight:800;color:#0F172A;margin:3px 0;">2027 – 2030</div>
              <div style="font-size:0.82rem;color:#334155;line-height:1.45;">3 exploratory "what-if" scenarios (BAU, Conservation, Development). Not actual satellite photos.</div>
            </div>
          </div>
        </div>
        """
    )


def render_workflow_diagram() -> None:
    """Clean 5-step horizontal project workflow."""
    steps = [
        ("1", "Collect Satellite Images", "Gather free 10 m Sentinel-2 photos of Azamgarh", "#2585D8"),
        ("2", "Process & Clean", "Remove clouds & prepare seasonal composites", "#0D9488"),
        ("3", "Identify 5 Classes", "Separate farms, trees, water, built-up & bare land", "#238B57"),
        ("4", "Compare Years", "Track gains, losses, swaps & hotspots (2019–2026*)", "#D97706"),
        ("5", "Explore Future", "Simulate 2027–2030 scenarios & uncertainty", "#D95F59"),
    ]
    cards = []
    for i, (num, title, desc, clr) in enumerate(steps):
        arrow = "<div style='display:flex;align-items:center;color:#94A3B8;font-weight:700;font-size:1.2rem;'>→</div>" if i < len(steps) - 1 else ""
        cards.append(
            f"<div style='flex:1;min-width:135px;background:#FFFFFF;border-top:3px solid {clr};border-radius:10px;padding:12px 10px;text-align:center;box-shadow:0 1px 3px rgba(15,23,42,0.04);'>"
            f"<div style='display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:999px;"
            f"background:{clr};color:#FFFFFF;font-size:0.82rem;font-weight:700;margin-bottom:6px;'>{num}</div>"
            f"<div style='font-size:0.85rem;font-weight:700;color:#0F172A;margin-bottom:3px;'>{title}</div>"
            f"<div style='font-size:0.75rem;color:#475569;line-height:1.35;'>{desc}</div>"
            f"</div>{arrow}"
        )
    st.html(
        f"<div style='display:flex;flex-wrap:nowrap;gap:8px;align-items:stretch;overflow-x:auto;padding:4px 0 8px 0;'>{''.join(cards)}</div>"
    )


def render_five_classes_cards() -> None:
    """Visual 5-class land-cover swatch strip in plain English."""
    classes = [
        ("Agriculture", "#E6C453", "Crop fields", "Wheat, paddy, sugarcane and seasonal farmland."),
        ("Vegetation", "#238B57", "Trees & groves", "Orchards, village trees and riverside greenery."),
        ("Water Bodies", "#2585D8", "Rivers & ponds", "Ghaghara, Tamsa, wetlands (taals) and ponds."),
        ("Built-up Areas", "#D95F59", "Homes & roads", "Towns, villages, markets and expressways."),
        ("Barren / Open", "#C7A27C", "Bare land", "River sand, dry open soil and usar patches."),
    ]
    cols = "".join(
        f"<div style='background:#FFFFFF;border-radius:10px;padding:10px 12px;border-left:5px solid {clr};box-shadow:0 1px 2px rgba(15,23,42,0.04);'>"
        f"<div style='font-size:0.86rem;font-weight:700;color:#0F172A;'>{name}</div>"
        f"<div style='font-size:0.74rem;font-weight:600;color:#0F766E;margin:1px 0 2px 0;'>{tag}</div>"
        f"<div style='font-size:0.76rem;color:#475569;line-height:1.35;'>{desc}</div></div>"
        for name, clr, tag, desc in classes
    )
    st.html(f"<div style='display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:6px 0 10px 0;'>{cols}</div>")


def render_data_source_flowchart() -> None:
    """Simple visual diagram explaining how each open dataset feeds into the platform."""
    sources = [
        ("Sentinel-2 (ESA)", "10 m optical photos (2019–2026*)", "#2585D8"),
        ("Cloud Score+ (Google)", "Finds & removes cloudy pixels", "#0D9488"),
        ("WorldCover + Dynamic World", "Consensus training labels (2021)", "#238B57"),
        ("JRC Water + SRTM DEM", "River history & terrain height", "#D97706"),
        ("OpenStreetMap (ODbL)", "District border & expressways", "#D95F59"),
    ]
    left_html = "".join(
        f"<div style='background:#FFFFFF;border:1px solid #E2E8F0;border-left:4px solid {c};border-radius:8px;padding:7px 10px;margin-bottom:6px;'>"
        f"<div style='font-size:0.8rem;font-weight:700;color:#0F172A;'>{t}</div>"
        f"<div style='font-size:0.73rem;color:#475569;'>{d}</div></div>"
        for t, d, c in sources
    )
    st.html(
        f"""
        <div style="display:grid;grid-template-columns:1.4fr 0.2fr 1.1fr 0.2fr 1.1fr;gap:8px;align-items:center;margin:8px 0 12px 0;">
          <div>{left_html}</div>
          <div style="text-align:center;color:#0D9488;font-size:1.5rem;font-weight:700;">→</div>
          <div style="background:#F0FDFA;border:1px solid #99F6E4;border-radius:10px;padding:16px 14px;text-align:center;">
            <div style="font-size:0.72rem;font-weight:700;color:#0F766E;letter-spacing:0.04em;">PROCESSING PIPELINE</div>
            <div style="font-size:0.95rem;font-weight:700;color:#0F172A;margin:6px 0;">Google Earth Engine + Python</div>
            <div style="font-size:0.78rem;color:#334155;line-height:1.45;">Cloud masking, seasonal composites, spectral indices, AI classification &amp; temporal filtering.</div>
          </div>
          <div style="text-align:center;color:#0D9488;font-size:1.5rem;font-weight:700;">→</div>
          <div style="background:#FFFFFF;border:1px solid #E2E8F0;border-top:4px solid #0D9488;border-radius:10px;padding:14px 12px;text-align:center;">
            <div style="font-size:0.72rem;font-weight:700;color:#0F766E;letter-spacing:0.04em;">FINAL OUTPUTS</div>
            <div style="font-size:0.9rem;font-weight:700;color:#0F172A;margin:6px 0;">Maps, Charts &amp; Reports</div>
            <div style="font-size:0.78rem;color:#475569;line-height:1.45;">Annual LULC maps, change matrices, expressway profiles &amp; 2027–2030 scenarios.</div>
          </div>
        </div>
        """
    )


def render_spectral_indices_diagram() -> None:
    """Plain-English visual guide to the 5 spectral indices used in this project."""
    indices = [
        ("NDVI", "Greenness Clue", "(NIR − Red) / (NIR + Red)", "Highlights healthy crops & trees.", "#238B57"),
        ("NDWI", "Moisture Clue", "(Green − NIR) / (Green + NIR)", "Helps spot wet ground & water.", "#0284C7"),
        ("MNDWI", "Open Water Clue", "(Green − SWIR1) / (Green + SWIR1)", "Clearly picks out rivers & ponds.", "#2585D8"),
        ("NDBI", "Built-up Clue", "(SWIR1 − NIR) / (SWIR1 + NIR)", "Highlights concrete, roofs & roads.", "#D95F59"),
        ("BSI", "Bare Soil Clue", "((SWIR+Red)−(NIR+Blue)) / sum", "Highlights sand, fallow & bare soil.", "#C7A27C"),
    ]
    cards = "".join(
        f"<div style='background:#FFFFFF;border:1px solid #E2E8F0;border-top:4px solid {c};border-radius:10px;padding:10px 11px;'>"
        f"<div style='font-size:0.95rem;font-weight:700;color:#0F172A;'>{code}</div>"
        f"<div style='font-size:0.73rem;font-weight:600;color:{c};margin-bottom:4px;'>{tag}</div>"
        f"<div style='font-size:0.68rem;font-family:monospace;color:#334155;background:#F1F5F9;padding:3px 6px;border-radius:4px;margin-bottom:5px;'>{fml}</div>"
        f"<div style='font-size:0.76rem;color:#475569;line-height:1.35;'>{desc}</div></div>"
        for code, tag, fml, desc, c in indices
    )
    st.html(f"<div style='display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:6px 0 12px 0;'>{cards}</div>")


def render_methodology_flowchart() -> None:
    """Simple 5-stage research methodology flowchart."""
    stages = [
        ("Stage 1", "Literature & Boundary", "22 Azamgarh papers + verified OSM border", "#0F172A"),
        ("Stage 2", "Clean Satellite Stack", "Sentinel-2 + Cloud Score+ + 35 seasonal features", "#2585D8"),
        ("Stage 3", "AI Training & Testing", "Spatial-block RF + 95.52% ensemble benchmark", "#0D9488"),
        ("Stage 4", "Change & Corridor", "Temporal filtering + expressway ring checks", "#238B57"),
        ("Stage 5", "Future Scenarios", "RF-CA (NetSwap) hindcast + 2027–2030 outlook", "#D97706"),
    ]
    parts = []
    for i, (st_lbl, title, desc, clr) in enumerate(stages):
        arrow = "<div style='display:flex;align-items:center;color:#94A3B8;font-weight:700;font-size:1.1rem;'>→</div>" if i < len(stages) - 1 else ""
        parts.append(
            f"<div style='flex:1;min-width:130px;background:#FFFFFF;border:1px solid #E2E8F0;border-top:4px solid {clr};border-radius:10px;padding:10px 10px;'>"
            f"<div style='font-size:0.68rem;font-weight:700;color:{clr};text-transform:uppercase;'>{st_lbl}</div>"
            f"<div style='font-size:0.84rem;font-weight:700;color:#0F172A;margin:2px 0;'>{title}</div>"
            f"<div style='font-size:0.74rem;color:#475569;line-height:1.35;'>{desc}</div></div>{arrow}"
        )
    st.html(f"<div style='display:flex;flex-wrap:nowrap;gap:6px;align-items:stretch;overflow-x:auto;padding:4px 0 10px 0;'>{''.join(parts)}</div>")


def render_limitations_diagram() -> None:
    """4-pillar visual limitations summary card row."""
    pillars = [
        ("Clouds & Drift", "Monsoon clouds & haze affect 2019 (KS=0.488) and 2022 (KS=0.277).", "#D97706"),
        ("Similar Classes", "Orchards look like crops; salty soil looks like concrete roofs.", "#D95F59"),
        ("No Field GPS Yet", "Accuracy uses consensus satellite labels; 0/100 HRI audit pending.", "#2585D8"),
        ("Future Uncertainty", "2027–2030 maps are exploratory scenarios, not sure forecasts.", "#475569"),
    ]
    cards = "".join(
        f"<div style='background:#FFFFFF;border-left:4px solid {c};border-radius:10px;padding:11px 12px;box-shadow:0 1px 2px rgba(15,23,42,0.04);'>"
        f"<div style='font-size:0.86rem;font-weight:700;color:#0F172A;margin-bottom:4px;'>{t}</div>"
        f"<div style='font-size:0.78rem;color:#475569;line-height:1.4;'>{d}</div></div>"
        for t, d, c in pillars
    )
    st.html(f"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:6px 0 12px 0;'>{cards}</div>")


def render_future_roadmap() -> None:
    """Clean 3-phase future development roadmap."""
    phases = [
        ("NEAR TERM", "Field GPS & Human Audit", "Finish the 100-point manual check & collect local block-level GPS samples.", "#0D9488"),
        ("MEDIUM TERM", "Radar, Soil & Weather", "Add cloud-proof Sentinel-1 radar, IMD rainfall, soil pH & CGWB water wells.", "#2585D8"),
        ("LONG TERM", "Farmer Decision Tools", "Build Hindi/English mobile alerts, pond watch & crop-type mapping.", "#238B57"),
    ]
    cards = "".join(
        f"<div style='background:#FFFFFF;border-top:4px solid {c};border-radius:10px;padding:12px 14px;box-shadow:0 1px 3px rgba(15,23,42,0.04);'>"
        f"<div style='font-size:0.7rem;font-weight:700;color:{c};letter-spacing:0.04em;'>{tag}</div>"
        f"<div style='font-size:0.95rem;font-weight:700;color:#0F172A;margin:3px 0;'>{title}</div>"
        f"<div style='font-size:0.8rem;color:#475569;line-height:1.42;'>{desc}</div></div>"
        for tag, title, desc, c in phases
    )
    st.html(f"<div style='display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:6px 0 14px 0;'>{cards}</div>")


def render_demo_transition_concept() -> None:
    """Clearly labeled illustrative 4x4 grid showing how pixel-by-pixel change works."""
    def _grid(cells: list[tuple[str, str]]) -> str:
        items = "".join(
            f"<div style='background:{clr};border:1px solid rgba(15,23,42,0.16);border-radius:4px;"
            f"height:30px;display:flex;align-items:center;justify-content:center;font-size:0.65rem;"
            f"font-weight:700;color:#0F172A;'>{lbl}</div>"
            for lbl, clr in cells
        )
        return f"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:4px;'>{items}</div>"

    A, V, W, B, O = ("Agri", "#E6C453"), ("Veg", "#238B57"), ("Water", "#2585D8"), ("Built", "#D95F59"), ("Bare", "#C7A27C")
    y1 = [A, A, A, V, A, O, B, V, W, A, B, A, W, A, A, A]
    y2 = [A, A, V, V, A, B, B, V, W, A, B, B, W, A, A, B]
    chg = [
        ("Same", "#E2E8F0"), ("Same", "#E2E8F0"), ("A→V", "#238B57"), ("Same", "#E2E8F0"),
        ("Same", "#E2E8F0"), ("O→B", "#D95F59"), ("Same", "#E2E8F0"), ("Same", "#E2E8F0"),
        ("Same", "#E2E8F0"), ("Same", "#E2E8F0"), ("Same", "#E2E8F0"), ("A→B", "#D95F59"),
        ("Same", "#E2E8F0"), ("Same", "#E2E8F0"), ("Same", "#E2E8F0"), ("A→B", "#D95F59"),
    ]
    st.html(
        f"""
        <div style="background:#FFFBEB;border:1px solid #FDE68A;border-left:4px solid #D97706;border-radius:8px;padding:8px 12px;margin-bottom:10px;font-size:0.78rem;color:#92400E;">
          <b>Illustrative Demo — Not Actual Satellite Data.</b> This toy 4×4 grid only explains how pixel-by-pixel comparison works. It is never used for any real area or accuracy result.
        </div>
        <div style="display:grid;grid-template-columns:1fr auto 1fr auto 1fr;gap:10px;align-items:center;">
          <div><div style="font-size:0.76rem;font-weight:700;color:#0F172A;margin-bottom:4px;">Year 1 (Example)</div>{_grid(y1)}</div>
          <div style="font-size:1.3rem;color:#64748B;font-weight:700;">→</div>
          <div><div style="font-size:0.76rem;font-weight:700;color:#0F172A;margin-bottom:4px;">Year 2 (Example)</div>{_grid(y2)}</div>
          <div style="font-size:1.3rem;color:#64748B;font-weight:700;">=</div>
          <div><div style="font-size:0.76rem;font-weight:700;color:#0F172A;margin-bottom:4px;">Detected Changes (4 of 16)</div>{_grid(chg)}</div>
        </div>
        """
    )
