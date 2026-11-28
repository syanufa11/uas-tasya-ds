"""Shared chart presentation helpers (Plotly & Altair); calculations remain in src/."""

from __future__ import annotations

import altair as alt
import streamlit as st

CHART_FONT = "Plus Jakarta Sans, Inter, system-ui, sans-serif"
GRID_COLOR = "rgba(148, 163, 184, 0.16)"


def show_chart(figure, label: str, *, height: int = 350) -> None:
    """Render a Plotly figure with cohesive typography, subtle gridlines, and alt text."""
    figure.update_layout(
        height=height,
        margin=dict(l=8, r=12, t=24, b=28),
        font=dict(family=CHART_FONT, size=12),
        legend=dict(
            orientation="h",
            y=-0.20,
            x=0,
            title_text="",
            font=dict(size=12),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        hoverlabel=dict(
            font_family=CHART_FONT,
            font_size=12,
            namelength=-1,
        ),
    )
    figure.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=GRID_COLOR,
        tickfont=dict(size=11),
    )
    figure.update_yaxes(
        showgrid=True,
        gridcolor=GRID_COLOR,
        griddash="dot",
        zeroline=False,
        tickfont=dict(size=11),
    )
    st.plotly_chart(
        figure,
        width="stretch",
        alt=label,
        config={"displaylogo": False, "scrollZoom": False},
    )


def show_altair_chart(chart: alt.TopLevelMixin, label: str, *, height: int = 280) -> None:
    """Render an Altair chart with consistent typography, subtle gridlines, and alt text."""
    styled = (
        chart.properties(height=height)
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelFont=CHART_FONT,
            titleFont=CHART_FONT,
            labelFontSize=11,
            titleFontSize=12,
            gridColor=GRID_COLOR,
            gridDash=[2, 3],
            domainColor=GRID_COLOR,
            tickColor=GRID_COLOR,
        )
        .configure_legend(
            labelFont=CHART_FONT,
            titleFont=CHART_FONT,
            labelFontSize=11,
        )
    )
    st.altair_chart(styled, width="stretch", alt=label)
