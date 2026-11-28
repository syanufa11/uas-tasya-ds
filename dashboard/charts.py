"""Shared chart presentation helpers delegating to the global chart component system."""

from __future__ import annotations

import altair as alt
from components.charts import render_altair_chart, render_plotly_chart
from theme.tokens import DARK_COLORS, TYPOGRAPHY

CHART_FONT = TYPOGRAPHY.font_sans
GRID_COLOR = DARK_COLORS.grid


def show_chart(figure, label: str, *, height: int = 350) -> None:
    """Render a Plotly figure with cohesive typography, subtle gridlines, and alt text."""
    render_plotly_chart(figure, alt_text=label, height=height)


def show_altair_chart(chart: alt.TopLevelMixin, label: str, *, height: int = 280) -> None:
    """Render an Altair chart with consistent typography, subtle gridlines, and alt text."""
    render_altair_chart(chart, alt_text=label, height=height)
