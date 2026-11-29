"""Reusable Layout components: Page Header, Page Container, Section Header, Panels, Grids."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from html import escape
from typing import Literal

import streamlit as st
from theme.tokens import get_active_theme_mode

from components.ui.badge import BadgeVariant, render_badge_group

PAGE_MATERIAL_ICONS: dict[str, str] = {
    "Dashboard": ":material/dashboard:",
    "Overview": ":material/dashboard:",
    "Sleep Overview & Patterns": ":material/bedtime:",
    "Sleep Analytics": ":material/bedtime:",
    "Activity Overview": ":material/directions_walk:",
    "Physical Activity": ":material/directions_walk:",
    "Sleep vs Activity": ":material/monitoring:",
    "Sleep & Activity Relationship": ":material/monitoring:",
    "Data Quality": ":material/verified_user:",
    "Model Evaluation": ":material/science:",
    "Methodology": ":material/menu_book:",
    "UI Component Playground": ":material/widgets:",
}


PAGE_BREADCRUMB_SECTIONS: dict[str, str] = {
    "Dashboard": "Overview",
    "Overview": "Overview",
    "Sleep Overview & Patterns": "Sleep Analytics",
    "Sleep Analytics": "Sleep Analytics",
    "Activity Overview": "Physical Activity",
    "Physical Activity": "Physical Activity",
    "Sleep vs Activity": "Data Insights",
    "Sleep & Activity Relationship": "Data Insights",
    "Data Quality": "System & Research",
    "Model Evaluation": "System & Research",
    "Methodology": "System & Research",
    "UI Component Playground": "System & Research",
}


def render_page_header(
    title: str,
    subtitle: str = "",
    *,
    research_label: str = "",
    badges: Sequence[tuple[str, BadgeVariant, str | None]] = (),
    icon: str | None = None,
) -> None:
    """Render an AdminCN-style page header with breadcrumb trail, title, and provenance popover."""
    section_name = PAGE_BREADCRUMB_SECTIONS.get(title, "Analytics")
    st.caption(f"Sleep Insights  /  {section_name}  /  **{title}**")

    h_left, h_right = st.columns([3.5, 1], vertical_alignment="bottom")
    with h_left:
        st.title(title, anchor=False)
        if subtitle:
            st.caption(subtitle)
    with h_right:
        if research_label:
            with st.popover("Konteks penelitian", icon=":material/info:", width="stretch"):
                st.markdown(f"**Ruang lingkup final**\n\n{research_label}")

    if badges:
        render_badge_group(badges)


@contextmanager
def render_page_container(*, border: bool = False) -> Iterator[None]:
    """Top-level page content wrapper."""
    with st.container(border=border):
        yield


def render_section_header(
    title: str,
    description: str = "",
    *,
    icon: str | None = None,
) -> None:
    """Render a consistent section header using the global icon+title+description style."""
    render_card_header(title, description=description, icon=icon, accent=None)


CardAccent = Literal["blue", "purple", "cyan", "emerald", "amber", "neutral"]

_CARD_GLYPH_MAP: dict[str, str] = {
    ":material/help_outline:": "?",
    ":material/flag:": "▸",
    ":material/bedtime:": "◐",
    ":material/query_stats:": "↗",
    ":material/show_chart:": "∿",
    ":material/area_chart:": "∿",
    ":material/trending_up:": "↗",
    ":material/insert_chart:": "▥",
    ":material/bar_chart:": "▥",
    ":material/equalizer:": "▥",
    ":material/scatter_plot:": "∷",
    ":material/timeline:": "∿",
    ":material/info:": "i",
    ":material/lightbulb:": "◆",
    ":material/auto_awesome:": "◆",
    ":material/insights:": "◆",
    ":material/recommend:": "◆",
    ":material/science:": "△",
    ":material/model_training:": "△",
    ":material/psychology:": "◈",
    ":material/database:": "▤",
    ":material/table_chart:": "▤",
    ":material/table_rows:": "▤",
    ":material/grid_on:": "▦",
    ":material/dictionary:": "▤",
    ":material/description:": "▤",
    ":material/article:": "▤",
    ":material/summarize:": "▤",
    ":material/schema:": "⑂",
    ":material/account_tree:": "⑂",
    ":material/merge_type:": "⑂",
    ":material/compare:": "⇄",
    ":material/compare_arrows:": "⇄",
    ":material/splitscreen:": "⇄",
    ":material/fact_check:": "√",
    ":material/verified_user:": "√",
    ":material/check_circle:": "√",
    ":material/verified:": "√",
    ":material/task_alt:": "√",
    ":material/checklist:": "√",
    ":material/rule:": "√",
    ":material/directions_walk:": "→",
    ":material/calendar_today:": "▦",
    ":material/calendar_month:": "▦",
    ":material/calendar_view_week:": "▦",
    ":material/schedule:": "◷",
    ":material/track_changes:": "◎",
    ":material/tune:": "◎",
    ":material/filter_list:": "⧩",
    ":material/warning:": "!",
    ":material/warning_amber:": "!",
    ":material/analytics:": "↗",
    ":material/map:": "◈",
    ":material/dashboard:": "⊞",
    ":material/code:": "</>",
    ":material/terminal:": ">_",
}


def _resolve_card_glyph(icon: str | None, title: str) -> str:
    """Resolve a card glyph from explicit Material icon or infer one from the title."""
    if icon and icon in _CARD_GLYPH_MAP:
        return _CARD_GLYPH_MAP[icon]
    t = title.casefold()
    if any(k in t for k in ("tidur", "sleep", "bedtime", "bangun", "circadian")):
        return "◐"
    if any(k in t for k in ("langkah", "aktivitas", "step", "active", "fisik")):
        return "→"
    if any(k in t for k in ("korelasi", "hubungan", "scatter", "sensitivitas")):
        return "∷"
    if any(k in t for k in ("model", "regresi", "benchmark", "prediksi", "mae", "rmse")):
        return "△"
    if any(k in t for k in ("kualitas", "audit", "validasi", "verifikasi", "cek")):
        return "√"
    if any(k in t for k in ("keterbatasan", "peringatan", "risiko", "catatan")):
        return "!"
    if any(k in t for k in ("jadwal", "jam", "waktu", "konsistensi", "regular")):
        return "◷"
    if any(k in t for k in ("hari", "minggu", "bulan", "kuartal", "kalender", "periode")):
        return "▦"
    if any(k in t for k in ("perbandingan", "weekday", "weekend", "kerja", "akhir pekan")):
        return "⇄"
    if any(k in t for k in ("alur", "tahap", "pipeline", "proses", "integrasi")):
        return "⑂"
    if any(k in t for k in ("kesimpulan", "rekomendasi", "temuan", "insight", "ringkasan")):
        return "◆"
    if any(k in t for k in ("tabel", "kamus", "variabel", "dataset", "eksplorasi", "statistik")):
        return "▤"
    if any(k in t for k in ("tren", "pola", "distribusi", "grafik", "sebaran")):
        return "∿"
    return "◈"


def _resolve_card_accent(
    accent: CardAccent | None, icon: str | None, title: str
) -> CardAccent:
    """Resolve semantic accent color from explicit override or title/icon context."""
    if accent is not None:
        return accent
    t = f"{title} {icon or ''}".casefold()
    if any(k in t for k in ("keterbatasan", "peringatan", "risiko", "warning", "catatan")):
        return "amber"
    if any(
        k in t
        for k in (
            "aktivitas",
            "langkah",
            "step",
            "active",
            "fisik",
            "directions_walk",
            "kualitas",
            "audit",
            "validasi",
            "verifikasi",
            "verified",
            "fact_check",
            "check",
        )
    ):
        return "emerald"
    if any(
        k in t
        for k in (
            "model",
            "regresi",
            "benchmark",
            "prediksi",
            "korelasi",
            "hubungan",
            "scatter",
            "tujuan",
            "flag",
            "science",
            "kesimpulan",
            "rekomendasi",
            "temuan",
            "insight",
        )
    ):
        return "purple"
    if any(k in t for k in ("perbandingan", "weekday", "weekend", "kuartal", "compare")):
        return "amber"
    if any(k in t for k in ("kamus", "variabel", "dictionary", "deskripsi", "statistik")):
        return "neutral"
    return "blue"


def render_card_header(
    title: str,
    *,
    description: str = "",
    icon: str | None = None,
    accent: CardAccent | None = None,
    badge_html: str = "",
) -> None:
    """Global standard card header: framed icon box + title + bottom hairline divider."""
    is_dark = get_active_theme_mode() == "dark"
    resolved_accent = _resolve_card_accent(accent, icon, title)
    palette: dict[str, tuple[str, str, str]] = {
        "blue": ("#818CF8", "rgba(129,140,248,0.12)", "rgba(129,140,248,0.28)")
        if is_dark
        else ("#4F46E5", "#EEF2FF", "#C7D2FE"),
        "cyan": ("#818CF8", "rgba(129,140,248,0.12)", "rgba(129,140,248,0.28)")
        if is_dark
        else ("#4F46E5", "#EEF2FF", "#C7D2FE"),
        "purple": ("#A78BBE", "rgba(167,139,190,0.12)", "rgba(167,139,190,0.28)")
        if is_dark
        else ("#6D4C7D", "#F5F1F8", "#DFD3E7"),
        "emerald": ("#4EA88E", "rgba(78,168,142,0.12)", "rgba(78,168,142,0.28)")
        if is_dark
        else ("#2E6F5E", "#EDF5F2", "#C4DFD6"),
        "amber": ("#E09145", "rgba(224,145,69,0.12)", "rgba(224,145,69,0.28)")
        if is_dark
        else ("#B45309", "#FEF7EC", "#F3D9B1"),
        "neutral": ("#A0A8B3", "rgba(255,255,255,0.05)", "#262B34")
        if is_dark
        else ("#47505A", "#F0F0EC", "#E4E4E0"),
    }
    fg, bg, bdr = palette.get(resolved_accent, palette["blue"])
    title_color = "#FAFAFA" if is_dark else "#18181B"
    sub_color = "#A1A1AA" if is_dark else "#71717A"
    div_color = "#27272A" if is_dark else "#E4E4E7"
    glyph = _resolve_card_glyph(icon, title)
    desc_html = (
        f'<div style="font-size:0.8rem;color:{sub_color};margin-top:6px;line-height:1.45;">'
        f"{escape(description)}</div>"
        if description
        else ""
    )
    st.html(
        f'<div style="padding-bottom:10px;border-bottom:1px solid {div_color};margin-bottom:4px;">'
        '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;">'
        f'<div style="width:28px;height:28px;border-radius:6px;background:{bg};'
        f'border:1px solid {bdr};color:{fg};display:flex;align-items:center;'
        f'justify-content:center;font-weight:600;font-size:13px;flex-shrink:0;">'
        f"{glyph}</div>"
        f'<div style="font-size:0.95rem;font-weight:600;color:{title_color};'
        f'letter-spacing:-0.01em;">{escape(title)}</div>'
        f"{badge_html}"
        "</div>"
        f"{desc_html}"
        "</div>"
    )


@contextmanager
def render_content_panel(
    title: str | None = None,
    *,
    description: str = "",
    icon: str | None = None,
    border: bool = True,
    accent: CardAccent | None = None,
    height: Literal["content", "stretch"] = "content",
) -> Iterator[None]:
    """Render a bordered content panel with the global icon+title card header."""
    with st.container(border=border, height=height):
        if title:
            render_card_header(
                title,
                description=description,
                icon=icon,
                accent=accent,
            )
        yield


def render_grid(
    columns: int,
    *,
    min_column_width: int = 220,
    gap: Literal["small", "medium", "large"] = "medium",
):
    """Return a responsive native st.grid context manager."""
    return st.grid(columns, min_column_width=min_column_width, gap=gap)


def render_two_column(
    ratios: tuple[int | float, int | float] = (1, 1),
    *,
    gap: Literal["small", "medium", "large"] = "medium",
    vertical_alignment: Literal["top", "center", "bottom"] = "top",
):
    """Return a standardized two-column layout tuple."""
    return st.columns(list(ratios), gap=gap, vertical_alignment=vertical_alignment)


@contextmanager
def render_expandable_panel(
    title: str,
    *,
    icon: str | None = None,
    expanded: bool = False,
) -> Iterator[None]:
    """Render a standardized collapsible/expandable panel."""
    with st.expander(title, icon=icon, expanded=expanded):
        yield
