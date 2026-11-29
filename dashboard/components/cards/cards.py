"""Reusable Card components: Base, KPI, Statistics, Trend, Insight, Chart, and Info cards."""

from __future__ import annotations

import base64
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from html import escape
from typing import Literal

import pandas as pd
import streamlit as st
from theme.tokens import SIZING, get_active_theme_mode

from components.layout.containers import render_card_header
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
    progress: float | None = None
    accent: Literal["cyan", "purple", "emerald", "blue"] | None = None
    unit: str = ""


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
    """Generic reusable Card container using the global icon+title card header."""
    with st.container(border=border, height=height):
        if title and badge:
            top_l, top_r = st.columns([4, 1], vertical_alignment="center")
            with top_l:
                render_card_header(title, description=subtitle, icon=icon, accent=None)
            with top_r:
                render_badge(badge[0], variant=badge[1], icon=badge[2])
        elif title:
            render_card_header(title, description=subtitle, icon=icon, accent=None)
        elif badge:
            render_badge(badge[0], variant=badge[1], icon=badge[2])
        yield


def _build_kpi_visual_html(
    *,
    chart_data: Sequence[float] | None,
    chart_type: Literal["line", "area", "bar"],
    accent: Literal["cyan", "purple", "emerald", "blue"],
    progress: float | None,
    is_dark: bool,
) -> str:
    """Build theme-aware SVG sparkline, bar chart, or gradient progress bar for KPI cards."""
    if progress is not None:
        pct = max(0.0, min(100.0, float(progress) * 100.0))
        return (
            '<div style="padding-top:14px;">'
            f'<div class="si-gauge-track" aria-label="Cakupan {pct:.1f}%">'
            f'<div class="si-gauge-fill" style="width:{pct:.1f}%;"></div>'
            "</div></div>"
        )

    vals = [float(v) for v in (chart_data or []) if pd.notna(v)]
    if len(vals) < 2:
        return '<div style="height:40px;"></div>'

    accent_hex = {
        "cyan": "#818CF8" if is_dark else "#6366F1",
        "purple": "#A78BFA" if is_dark else "#7C3AED",
        "emerald": "#34D399" if is_dark else "#059669",
        "blue": "#818CF8" if is_dark else "#6366F1",
    }[accent]

    if chart_type == "bar":
        sample = vals[-13:]
        vmax = max(sample) or 1.0
        med = sorted(sample)[len(sample) // 2]
        muted_bar = "rgba(161, 161, 170, 0.30)" if is_dark else "#E4E4E7"
        bright_bar = "#818CF8" if is_dark else "#6366F1"
        mid_bar = "rgba(129, 140, 248, 0.65)" if is_dark else "rgba(99, 102, 241, 0.58)"
        bars_html = []
        for v in sample:
            h = max(18, int(round((v / vmax) * 100)))
            color = bright_bar if v >= vmax * 0.8 else (mid_bar if v >= med else muted_bar)
            bars_html.append(
                f'<div style="flex:1;height:{h}%;background:{color};'
                'border-radius:3px 3px 0 0;"></div>'
            )
        return (
            '<div style="height:42px;width:100%;display:flex;align-items:flex-end;'
            'justify-content:space-between;gap:4px;padding-top:8px;">'
            + "".join(bars_html)
            + "</div>"
        )

    # Line or Area SVG sparkline
    sample = vals[-20:]
    vmin, vmax = min(sample), max(sample)
    span = (vmax - vmin) or 1.0
    w, h = 200.0, 40.0
    pts: list[tuple[float, float]] = []
    for i, v in enumerate(sample):
        x = (i / (len(sample) - 1)) * w
        y = h - 4.0 - ((v - vmin) / span) * (h - 10.0)
        pts.append((x, y))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

    if chart_type == "area":
        grad_id = f"siGrad_{accent}_{len(sample)}"
        pts_d = " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        area_d = f"M0,{h:.1f} L{pts_d} L{w:.1f},{h:.1f} Z"
        line_d = f"M{pts_d}"
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 40" '
            'preserveAspectRatio="none" fill="none">'
            f'<defs><linearGradient id="{grad_id}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{accent_hex}" stop-opacity="0.34"/>'
            f'<stop offset="100%" stop-color="{accent_hex}" stop-opacity="0.0"/>'
            "</linearGradient></defs>"
            f'<path d="{area_d}" fill="url(#{grad_id})"/>'
            f'<path d="{line_d}" stroke="{accent_hex}" stroke-width="2.2" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
            "</svg>"
        )
        b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
        return (
            '<div style="height:42px;width:100%;padding-top:4px;">'
            f'<img src="data:image/svg+xml;base64,{b64}" '
            'style="width:100%;height:100%;display:block;" alt="" />'
            "</div>"
        )

    # Line chart with peak badge (matching reference card 3)
    peak_val = max(sample)
    badge_bg = "rgba(6, 78, 59, 0.85)" if is_dark else "#ECFDF5"
    badge_border = "rgba(16, 185, 129, 0.35)" if is_dark else "#A7F3D0"
    badge_text = "#6EE7B7" if is_dark else "#047857"
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 40" '
        'preserveAspectRatio="none" fill="none">'
        f'<polyline points="{poly}" stroke="{accent_hex}" stroke-width="2.2" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
    )
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        '<div style="height:42px;width:100%;position:relative;padding-top:4px;">'
        f'<div style="position:absolute;right:6px;top:-6px;font-size:10px;'
        f'font-family:var(--si-font-mono);color:{badge_text};background:{badge_bg};'
        f'border:1px solid {badge_border};padding:1px 6px;border-radius:4px;z-index:2;">'
        f"max {peak_val:.1f}</div>"
        f'<img src="data:image/svg+xml;base64,{b64}" '
        'style="width:100%;height:100%;display:block;" alt="" />'
        "</div>"
    )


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
    progress: float | None = None,
    accent: Literal["cyan", "purple", "emerald", "blue"] | None = None,
    unit: str = "",
) -> None:
    """Render a single standardized KPI Card."""
    label = f"{icon} {title}" if icon else title
    delta_val = delta if delta is not None else (description or None)
    if accent is not None:
        is_dark = get_active_theme_mode() == "dark"
        text_main = "#FAFAFA" if is_dark else "#18181B"
        text_muted = "#A1A1AA" if is_dark else "#71717A"
        arrow_color = {
            "cyan": "#22D3EE" if is_dark else "#0891B2",
            "purple": "#A78BFA" if is_dark else "#7C3AED",
            "emerald": "#34D399" if is_dark else "#059669",
            "blue": "#818CF8" if is_dark else "#4F46E5",
        }[accent]
        unit_html = (
            f' <span style="font-size:0.95rem;font-weight:400;color:{text_muted};'
            f'font-family:var(--si-font-sans);">{escape(unit)}</span>'
            if unit
            else ""
        )
        sub_html = (
            f'<div style="font-size:0.72rem;color:{text_muted};display:flex;align-items:center;'
            f'gap:4px;margin-top:3px;">'
            f'<span style="color:{arrow_color};font-weight:700;">↑</span>'
            f"<span>{escape(delta_val)}</span></div>"
            if delta_val
            else ""
        )
        visual_html = _build_kpi_visual_html(
            chart_data=chart_data,
            chart_type=chart_type,
            accent=accent,
            progress=progress,
            is_dark=is_dark,
        )
        tip_attr = f' title="{escape(help_text)}"' if help_text else ""
        help_badge = (
            f'<span{tip_attr} style="cursor:help;opacity:0.65;font-size:0.75rem;">ⓘ</span>'
            if help_text
            else ""
        )
        with st.container(border=True, height="stretch"):
            st.html(
                '<div style="display:flex;flex-direction:column;'
                'justify-content:space-between;height:100%;">'
                f'<div style="display:flex;align-items:center;gap:6px;font-size:0.78rem;'
                f'font-weight:500;color:{text_muted};">'
                f"<span>{escape(title)}</span>{help_badge}</div>"
                '<div style="margin:8px 0 6px 0;">'
                f'<div style="font-size:1.65rem;font-weight:700;letter-spacing:-0.02em;'
                f'color:{text_main};font-family:var(--si-font-mono);line-height:1.15;">'
                f"{escape(value)}{unit_html}</div>"
                f"{sub_html}</div>"
                f"{visual_html}"
                "</div>"
            )
        return
    if progress is not None:
        pct = max(0.0, min(100.0, float(progress) * 100.0))
        with st.container(border=True, height="stretch"):
            st.metric(
                label=label,
                value=value,
                delta=delta_val,
                delta_color=delta_color,
                help=help_text,
                border=False,
            )
            st.html(
                f'<div class="si-gauge-track" aria-label="Cakupan {pct:.1f}%">'
                f'<div class="si-gauge-fill" style="width: {pct:.1f}%;"></div>'
                "</div>"
            )
        return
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
                progress=kpi.progress,
                accent=kpi.accent,
                unit=kpi.unit,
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
    """Render a clean key-value statistical Summary / Statistics Card with global card header."""
    with st.container(border=True):
        render_card_header(title, icon=icon, accent=None)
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
    icon: str = ":material/database:",
) -> None:
    """Render a compact Information Card using the global icon+title card header."""
    is_dark = get_active_theme_mode() == "dark"
    label_color = "#8B94A0" if is_dark else "#6B7280"
    val_color = "#F1F3F5" if is_dark else "#14171A"

    badge_html = ""
    if status_badge:
        b_label, b_variant, _ = status_badge
        is_green = b_variant in ("green", "success")
        if is_green:
            b_bg = "rgba(78, 168, 142, 0.12)" if is_dark else "#EDF5F2"
            b_bdr = "rgba(78, 168, 142, 0.28)" if is_dark else "#C4DFD6"
            b_fg = "#88CEBA" if is_dark else "#1F5245"
            dot_color = "#4EA88E" if is_dark else "#2E6F5E"
        else:
            b_bg = "rgba(139, 148, 160, 0.12)" if is_dark else "#EFEFE9"
            b_bdr = "rgba(139, 148, 160, 0.28)" if is_dark else "#D6D6D0"
            b_fg = "#A0A8B3" if is_dark else "#47505A"
            dot_color = "#8B94A0"
        badge_html = (
            f'<span style="display:inline-flex;align-items:center;gap:6px;padding:2px 10px;'
            f'border-radius:9999px;font-size:11px;font-weight:600;background:{b_bg};'
            f'border:1px solid {b_bdr};color:{b_fg};">'
            f'<span style="width:6px;height:6px;border-radius:9999px;background:{dot_color};'
            f'display:inline-block;"></span>{escape(b_label)}</span>'
        )

    items_html = "".join(
        f'<div style="font-size:12px;font-family:var(--si-font-mono);color:{label_color};">'
        f'{escape(lbl)}: <span style="color:{val_color};font-weight:500;">'
        f"{escape(val)}</span></div>"
        for lbl, val in items
    )

    with st.container(border=True):
        render_card_header(title, icon=icon, accent="emerald", badge_html=badge_html)
        st.html(
            '<div style="display:flex;flex-wrap:wrap;align-items:center;'
            'gap:8px 22px;padding-top:4px;">'
            f"{items_html}"
            "</div>"
        )


def render_insight_card(
    title: str,
    bullets: Sequence[str],
    *,
    icon: str = ":material/lightbulb:",
    footnote: str = "",
    accent: Literal["cyan", "purple", "blue", "emerald"] | None = None,
) -> None:
    """Render a structured data-storytelling card using the global icon+title card header."""
    with st.container(border=True, height="stretch"):
        render_card_header(title, icon=icon, accent=accent)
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
    """Render a standardized Chart Card container using the global icon+title card header."""
    with st.container(border=True):
        if badge:
            top_l, top_r = st.columns([4, 1], vertical_alignment="center")
            with top_l:
                render_card_header(title, description=description, icon=icon, accent=None)
            with top_r:
                render_badge(badge[0], variant=badge[1], icon=badge[2])
        else:
            render_card_header(title, description=description, icon=icon, accent=None)
        yield
