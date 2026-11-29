"""Reusable Card components: Base, KPI, Statistics, Trend, Insight, Chart, and Info cards."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Literal

import pandas as pd
import streamlit as st
from theme.tokens import SIZING

from components.layout.containers import render_section_header
from components.ui.badge import BadgeVariant, render_badge


@dataclass(frozen=True)
class KPIItem:
    """Structured KPI specification for responsive metric grids."""

    label: str
    value: str
    caption: str = ""
    delta: str | None = None
    delta_color: Literal["normal", "inverse", "off"] = "off"
    chart_data: Sequence[float] | None = None
    chart_type: Literal["line", "area", "bar"] = "area"
    help_text: str | None = None


@dataclass(frozen=True)
class TrendItem:
    """Structured trend comparison card specification (recent vs previous window)."""

    label: str
    current_value: str
    delta_text: str
    direction: Literal["up", "down", "flat"] = "flat"
    context: str = ""
    icon: str = ":material/trending_flat:"


@contextmanager
def render_card(
    title: str | None = None,
    *,
    subtitle: str = "",
    icon: str | None = None,
    badge: tuple[str, BadgeVariant, str | None] | None = None,
    border: bool = True,
    height: Literal["content", "stretch"] = "content",
) -> Iterator[None]:
    """Generic reusable Card container with optional header and status badge."""
    with st.container(border=border, height=height):
        if title or badge:
            top_l, top_r = st.columns([3, 1], vertical_alignment="center")
            with top_l:
                if title:
                    prefix = f"{icon} " if icon else ""
                    st.markdown(f"**{prefix}{title}**")
                if subtitle:
                    st.caption(subtitle)
            with top_r:
                if badge:
                    render_badge(badge[0], variant=badge[1], icon=badge[2])
        yield


def render_kpi_card(
    title: str,
    value: str,
    *,
    description: str = "",
    delta: str | None = None,
    delta_color: Literal["normal", "inverse", "off"] = "off",
    icon: str | None = None,
    chart_data: Sequence[float] | None = None,
    chart_type: Literal["line", "area", "bar"] = "area",
    help_text: str | None = None,
) -> None:
    """Render a single standardized KPI Card."""
    label = f"{icon} {title}" if icon else title
    delta_val = delta if delta is not None else (description or None)
    st.metric(
        label=label,
        value=value,
        delta=delta_val,
        delta_color=delta_color,
        help=help_text,
        border=True,
        height="stretch",
        chart_data=list(chart_data) if chart_data is not None else None,
        chart_type=chart_type,
    )


def render_kpi_grid(
    items: Sequence[KPIItem | tuple[str, str] | tuple[str, str, str]],
    *,
    min_column_width: int = SIZING.kpi_min_col_width,
    max_columns: int = 4,
) -> None:
    """Render a balanced responsive KPI card grid using native st.grid and st.metric."""
    normalized: list[KPIItem] = []
    for item in items:
        if isinstance(item, KPIItem):
            normalized.append(item)
        elif len(item) >= 3:
            normalized.append(KPIItem(label=str(item[0]), value=str(item[1]), caption=str(item[2])))
        else:
            normalized.append(KPIItem(label=str(item[0]), value=str(item[1])))

    if not normalized:
        return

    cols = min(len(normalized), max_columns)
    effective_min_w = min(min_column_width, 155) if cols >= 4 else min_column_width
    with st.grid(cols, min_column_width=effective_min_w, gap="medium"):
        for kpi in normalized:
            render_kpi_card(
                title=kpi.label,
                value=kpi.value,
                description=kpi.caption,
                delta=kpi.delta,
                delta_color=kpi.delta_color,
                chart_data=kpi.chart_data,
                chart_type=kpi.chart_type,
                help_text=kpi.help_text,
            )


def render_trend_cards(items: Sequence[TrendItem], *, max_columns: int = 3) -> None:
    """Render a responsive row of Trend Cards comparing recent vs prior periods."""
    if not items:
        return
    badge_map: dict[str, tuple[BadgeVariant, str]] = {
        "up": ("success", ":material/trending_up:"),
        "down": ("warning", ":material/trending_down:"),
        "flat": ("muted", ":material/trending_flat:"),
    }
    cols = min(len(items), max_columns)
    with st.grid(cols, min_column_width=SIZING.trend_min_col_width, gap="medium"):
        for item in items:
            variant, trend_icon = badge_map.get(
                item.direction, ("muted", ":material/trending_flat:")
            )
            with st.container(border=True, height="stretch"):
                st.caption(f"{item.icon} {item.label}")
                st.markdown(f"### {item.current_value}")
                render_badge(item.delta_text, variant=variant, icon=trend_icon)
                if item.context:
                    st.caption(item.context)


def render_statistics_card(
    title: str,
    rows: Sequence[tuple[str, str]],
    *,
    icon: str = ":material/summarize:",
    footnote: str = "",
) -> None:
    """Render a clean key-value statistical Summary / Statistics Card with tabular alignment."""
    with st.container(border=True):
        st.markdown(f"**{icon} {title}**")
        if rows:
            summary_df = pd.DataFrame(rows, columns=["Metrik", "Nilai"])
            st.dataframe(
                summary_df,
                hide_index=True,
                width="stretch",
                alt=f"Ringkasan statistik {title}",
            )
        if footnote:
            st.caption(footnote)


# Backward-compatible alias
render_summary_card = render_statistics_card


def render_info_card(
    title: str,
    items: Sequence[tuple[str, str]],
    *,
    status_badge: tuple[str, BadgeVariant, str | None] | None = None,
    icon: str = ":material/info:",
) -> None:
    """Render a compact Information Card for dataset metadata, period, and sync status."""
    with render_card(title, icon=icon, badge=status_badge):
        if items:
            with st.container(horizontal=True, gap="medium"):
                for label, val in items:
                    st.markdown(f"**{label}:** {val}")


def render_insight_card(
    title: str,
    bullets: Sequence[str],
    *,
    icon: str = ":material/lightbulb:",
    footnote: str = "",
) -> None:
    """Render a structured data-storytelling card grounded in validated observations."""
    with st.container(border=True):
        st.markdown(f"**{icon} {title}**")
        for bullet in bullets:
            st.markdown(f"- {bullet}")
        if footnote:
            st.caption(footnote)


@contextmanager
def render_chart_card(
    title: str,
    description: str = "",
    *,
    icon: str = ":material/show_chart:",
    badge: tuple[str, BadgeVariant, str | None] | None = None,
) -> Iterator[None]:
    """Render a standardized Chart Card container with header and optional status badge."""
    with st.container(border=True):
        if badge:
            top_l, top_r = st.columns([4, 1], vertical_alignment="center")
            with top_l:
                render_section_header(title, description, icon=icon)
            with top_r:
                render_badge(badge[0], variant=badge[1], icon=badge[2])
        else:
            render_section_header(title, description, icon=icon)
        yield
