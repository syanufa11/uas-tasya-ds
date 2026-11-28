"""Shared chart presentation helpers (Plotly & Altair); calculations remain in src/."""

from __future__ import annotations

import altair as alt
import streamlit as st


def show_chart(figure, label: str, *, height: int = 340) -> None:
    """Render a Plotly figure with cohesive transparent styling and accessible alt text."""
    figure.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=28, b=28),
        legend=dict(orientation="h", y=-0.22, x=0, title_text=""),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
    )
    st.plotly_chart(
        figure,
        width="stretch",
        alt=label,
        config={"displaylogo": False, "scrollZoom": False},
    )


def show_altair_chart(chart: alt.TopLevelMixin, label: str, *, height: int = 280) -> None:
    """Render an Altair chart with consistent sizing, interactive tooltips, and alt text."""
    styled = chart.properties(height=height).configure_view(strokeWidth=0)
    st.altair_chart(styled, width="stretch", alt=label)
