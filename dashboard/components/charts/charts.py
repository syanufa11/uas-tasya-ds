"""Reusable Data Visualization components with centralized theme tokens and chart configs."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import altair as alt
import pandas as pd
import plotly.express as px
import streamlit as st
from theme.tokens import SIZING, TYPOGRAPHY, get_color_tokens

from components.layout.containers import render_section_header
from components.ui.feedback import render_empty_state


@dataclass(frozen=True)
class ChartConfig:
    """Reusable chart legend, tooltip, and layout configuration."""

    height: int = SIZING.chart_height_md
    show_legend: bool = True
    legend_orientation: str = "h"
    hovermode: str = "x unified"
    show_x_grid: bool = False
    show_y_grid: bool = True
    color_sequence: Sequence[str] | None = None


def render_chart_header(
    title: str,
    description: str = "",
    *,
    icon: str = ":material/show_chart:",
) -> None:
    """Render a consistent chart header."""
    render_section_header(title, description, icon=icon)


def render_chart_empty_state(
    message: str = "Data grafik tidak tersedia untuk filter yang dipilih.",
    *,
    title: str = "Grafik kosong",
) -> None:
    """Render a standardized empty state inside chart cards."""
    render_empty_state(message, title=title, icon=":material/insert_chart:")


def apply_chart_theme(figure: Any, *, config: ChartConfig | None = None) -> Any:
    """Apply centralized design tokens, legend, and tooltip configuration to a Plotly figure."""
    cfg = config or ChartConfig()
    tokens = get_color_tokens()
    figure.update_layout(
        height=cfg.height,
        margin=dict(l=12, r=16, t=24, b=32),
        font=dict(family=TYPOGRAPHY.font_sans, size=12, color=tokens.text_primary),
        showlegend=cfg.show_legend,
        legend=dict(
            orientation=cfg.legend_orientation,
            y=-0.22 if cfg.legend_orientation == "h" else 1.0,
            x=0 if cfg.legend_orientation == "h" else 1.02,
            title_text="",
            font=dict(size=12, color=tokens.text_secondary),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode=cfg.hovermode,
        hoverlabel=dict(
            font_family=TYPOGRAPHY.font_sans,
            font_size=12,
            namelength=-1,
        ),
    )
    figure.update_xaxes(
        showgrid=cfg.show_x_grid,
        gridcolor=tokens.grid,
        zeroline=False,
        linecolor=tokens.grid,
        tickfont=dict(size=11, color=tokens.text_muted),
        title_font=dict(size=12, color=tokens.text_secondary),
    )
    figure.update_yaxes(
        showgrid=cfg.show_y_grid,
        gridcolor=tokens.grid,
        griddash="dot",
        zeroline=False,
        tickfont=dict(size=11, color=tokens.text_muted),
        title_font=dict(size=12, color=tokens.text_secondary),
    )
    return figure


def render_plotly_chart(
    figure: Any,
    *,
    alt_text: str,
    height: int = SIZING.chart_height_md,
    config: ChartConfig | None = None,
) -> None:
    """Apply global theme and render a Plotly figure with accessible alt text."""
    cfg = config or ChartConfig(height=height)
    apply_chart_theme(figure, config=cfg)
    st.plotly_chart(
        figure,
        width="stretch",
        alt=alt_text,
        config={"displaylogo": False, "scrollZoom": False, "displayModeBar": "hover"},
    )


def render_altair_chart(
    chart: alt.TopLevelMixin,
    *,
    alt_text: str,
    height: int = 280,
) -> None:
    """Render an Altair chart with centralized design tokens and alt text."""
    tokens = get_color_tokens()
    styled = (
        chart.properties(height=height)
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelFont=TYPOGRAPHY.font_sans,
            titleFont=TYPOGRAPHY.font_sans,
            labelFontSize=11,
            titleFontSize=12,
            labelColor=tokens.text_muted,
            titleColor=tokens.text_secondary,
            gridColor=tokens.grid,
            gridDash=[2, 3],
            domainColor=tokens.grid,
            tickColor=tokens.grid,
        )
        .configure_legend(
            labelFont=TYPOGRAPHY.font_sans,
            titleFont=TYPOGRAPHY.font_sans,
            labelFontSize=11,
            labelColor=tokens.text_secondary,
            titleColor=tokens.text_secondary,
        )
    )
    st.altair_chart(styled, width="stretch", alt=alt_text)


def render_line_chart(
    df: pd.DataFrame,
    *,
    x: str,
    y: str | Sequence[str],
    alt_text: str,
    color: str | None = None,
    labels: Mapping[str, str] | None = None,
    markers: bool = False,
    height: int = SIZING.chart_height_md,
) -> None:
    """Reusable Line Chart component."""
    if df.empty:
        render_chart_empty_state()
        return
    tokens = get_color_tokens()
    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        labels=dict(labels) if labels else None,
        markers=markers,
        color_discrete_sequence=list(tokens.chart_series),
    )
    render_plotly_chart(fig, alt_text=alt_text, height=height)


def render_bar_chart(
    df: pd.DataFrame,
    *,
    x: str,
    y: str,
    alt_text: str,
    color: str | None = None,
    color_discrete_map: Mapping[str, str] | None = None,
    labels: Mapping[str, str] | None = None,
    barmode: str = "relative",
    height: int = SIZING.chart_height_md,
) -> None:
    """Reusable Bar Chart component."""
    if df.empty:
        render_chart_empty_state()
        return
    tokens = get_color_tokens()
    fig = px.bar(
        df,
        x=x,
        y=y,
        color=color,
        color_discrete_map=dict(color_discrete_map) if color_discrete_map else None,
        color_discrete_sequence=list(tokens.chart_series),
        labels=dict(labels) if labels else None,
        barmode=barmode,
    )
    render_plotly_chart(fig, alt_text=alt_text, height=height)


def render_area_chart(
    df: pd.DataFrame,
    *,
    x: str,
    y: str | Sequence[str],
    alt_text: str,
    color: str | None = None,
    labels: Mapping[str, str] | None = None,
    height: int = SIZING.chart_height_md,
) -> None:
    """Reusable Area Chart component."""
    if df.empty:
        render_chart_empty_state()
        return
    tokens = get_color_tokens()
    fig = px.area(
        df,
        x=x,
        y=y,
        color=color,
        labels=dict(labels) if labels else None,
        color_discrete_sequence=list(tokens.chart_series),
    )
    render_plotly_chart(fig, alt_text=alt_text, height=height)


def render_histogram(
    df: pd.DataFrame,
    *,
    x: str,
    alt_text: str,
    nbins: int = 24,
    color: str | None = None,
    labels: Mapping[str, str] | None = None,
    height: int = SIZING.chart_height_md,
) -> None:
    """Reusable Histogram component."""
    if df.empty or df[x].dropna().empty:
        render_chart_empty_state()
        return
    tokens = get_color_tokens()
    fig = px.histogram(
        df,
        x=x,
        nbins=nbins,
        color=color,
        labels=dict(labels) if labels else None,
        color_discrete_sequence=list(tokens.chart_series),
    )
    render_plotly_chart(fig, alt_text=alt_text, height=height)


def render_box_plot(
    df: pd.DataFrame,
    *,
    x: str | None = None,
    y: str,
    alt_text: str,
    color: str | None = None,
    labels: Mapping[str, str] | None = None,
    points: str | bool = "outliers",
    height: int = SIZING.chart_height_md,
) -> None:
    """Reusable Box Plot component."""
    if df.empty or df[y].dropna().empty:
        render_chart_empty_state()
        return
    tokens = get_color_tokens()
    fig = px.box(
        df,
        x=x,
        y=y,
        color=color,
        labels=dict(labels) if labels else None,
        points=points,
        color_discrete_sequence=list(tokens.chart_series),
    )
    render_plotly_chart(fig, alt_text=alt_text, height=height)


def render_scatter_plot(
    df: pd.DataFrame,
    *,
    x: str,
    y: str,
    alt_text: str,
    color: str | None = None,
    color_discrete_map: Mapping[str, str] | None = None,
    labels: Mapping[str, str] | None = None,
    height: int = SIZING.chart_height_md,
) -> None:
    """Reusable Scatter Plot component."""
    if df.empty or df[[x, y]].dropna().empty:
        render_chart_empty_state()
        return
    tokens = get_color_tokens()
    fig = px.scatter(
        df,
        x=x,
        y=y,
        color=color,
        color_discrete_map=dict(color_discrete_map) if color_discrete_map else None,
        color_discrete_sequence=list(tokens.chart_series),
        labels=dict(labels) if labels else None,
    )
    render_plotly_chart(
        fig,
        alt_text=alt_text,
        config=ChartConfig(height=height, hovermode="closest"),
    )


def render_heatmap(
    matrix_df: pd.DataFrame,
    *,
    alt_text: str,
    color_scale: str = "Blues",
    text_auto: bool | str = ".2f",
    height: int = SIZING.chart_height_md,
) -> None:
    """Reusable Heatmap component for 2D pivoted or correlation matrices."""
    if matrix_df.empty:
        render_chart_empty_state()
        return
    fig = px.imshow(
        matrix_df,
        text_auto=text_auto,
        aspect="auto",
        color_continuous_scale=color_scale,
    )
    render_plotly_chart(
        fig,
        alt_text=alt_text,
        config=ChartConfig(
            height=height, show_legend=False, hovermode="closest", show_y_grid=False
        ),
    )
