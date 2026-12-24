"""
Consistent dark-navy Plotly styling helpers for AZAMGARH GEOINTELLIGENCE.
"""
from __future__ import annotations

import plotly.graph_objects as go

from utils.config import (
    THEME_BG,
    THEME_GRID,
    THEME_MUTED,
    THEME_PANEL,
    THEME_TEXT,
)


def apply_dark_layout(fig: go.Figure, title: str = "", height: int = 380, margin: dict | None = None, **kwargs) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color=THEME_TEXT, family="Inter, sans-serif"), x=0.01),
        paper_bgcolor=THEME_PANEL,
        plot_bgcolor=THEME_BG,
        font=dict(color=THEME_TEXT, family="Inter, sans-serif", size=12),
        height=height,
        margin=margin if margin is not None else dict(l=48, r=24, t=48 if title else 24, b=44),
        xaxis=dict(gridcolor=THEME_GRID, linecolor=THEME_GRID, tickfont=dict(color=THEME_MUTED)),
        yaxis=dict(gridcolor=THEME_GRID, linecolor=THEME_GRID, tickfont=dict(color=THEME_MUTED)),
        legend=dict(
            bgcolor="rgba(11,17,32,0.75)",
            bordercolor=THEME_GRID,
            borderwidth=1,
            font=dict(size=11, color=THEME_TEXT),
        ),
        hoverlabel=dict(bgcolor=THEME_BG, bordercolor=THEME_GRID, font=dict(color=THEME_TEXT)),
        **kwargs,
    )
    return fig
