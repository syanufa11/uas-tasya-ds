"""Reusable UI components and design-system primitives for Sleep Insights."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

import pandas as pd
import streamlit as st

BadgeColor = Literal["blue", "green", "orange", "red", "violet", "gray", "primary"]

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
}

MOTION_CSS = """
<style>
:root {
  --si-motion-fast: 160ms;
  --si-motion-ease: cubic-bezier(0.22, 1, 0.36, 1);
}

html {
  scroll-behavior: smooth;
}

/* Prevent accidental horizontal overflow across responsive viewports */
.stApp {
  overflow-x: clip;
}

/* Tabular numerals & refined micro-interactions for KPI cards */
[data-testid="stMetric"] {
  transition:
    transform var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease),
    border-color var(--si-motion-fast) var(--si-motion-ease);
}

[data-testid="stMetric"]:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px -14px rgba(15, 23, 42, 0.25);
}

[data-testid="stMetricValue"] {
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.02em;
}

/* Smooth feedback on interactive controls and sidebar links */
.stButton > button,
.stDownloadButton > button,
[data-testid="stSidebarNavLink"] {
  transition:
    transform var(--si-motion-fast) var(--si-motion-ease),
    background-color var(--si-motion-fast) var(--si-motion-ease),
    border-color var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease);
}

.stButton > button:active,
.stDownloadButton > button:active {
  transform: scale(0.985);
}

/* Subtle active indicator polish for sidebar navigation */
[data-testid="stSidebarNavLink"][aria-current="page"] {
  font-weight: 600;
}

/* Accessible reduced-motion override */
@media (prefers-reduced-motion: reduce) {
  html {
    scroll-behavior: auto;
  }

  [data-testid="stMetric"],
  .stButton > button,
  .stDownloadButton > button,
  [data-testid="stSidebarNavLink"] {
    animation: none !important;
    transition: none !important;
    transform: none !important;
  }
}
</style>
"""


def inject_motion_styles() -> None:
    """Inject lightweight, reduced-motion-safe CSS micro-interactions once per run."""
    st.html(MOTION_CSS)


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


def render_page_header(
    title: str,
    subtitle: str = "",
    *,
    research_label: str = "",
    badges: Sequence[tuple[str, BadgeColor, str | None]] = (),
) -> None:
    """Render a compact, high-signal page header with inline provenance popover."""
    icon = PAGE_MATERIAL_ICONS.get(title, ":material/analytics:")
    h_left, h_right = st.columns([3, 1], vertical_alignment="bottom")
    with h_left:
        st.title(f"{icon} {title}", anchor=False)
        if subtitle:
            st.caption(subtitle)
    with h_right:
        if research_label:
            with st.popover("Konteks penelitian", icon=":material/science:", width="stretch"):
                st.markdown(f"**Ruang lingkup final**\n\n{research_label}")

    if badges:
        with st.container(horizontal=True, gap="small"):
            for text, color, badge_icon in badges:
                st.badge(text, icon=badge_icon, color=color)


def render_kpi_grid(
    items: Sequence[KPIItem | tuple[str, str] | tuple[str, str, str]],
    *,
    min_column_width: int = 215,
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
    with st.grid(cols, min_column_width=min_column_width, gap="medium"):
        for kpi in normalized:
            delta_val = kpi.delta if kpi.delta is not None else (kpi.caption or None)
            st.metric(
                label=kpi.label,
                value=kpi.value,
                delta=delta_val,
                delta_color=kpi.delta_color,
                help=kpi.help_text,
                border=True,
                chart_data=list(kpi.chart_data) if kpi.chart_data is not None else None,
                chart_type=kpi.chart_type,
            )


def render_section_header(title: str, description: str = "", *, icon: str | None = None) -> None:
    """Render a consistent section header with optional muted description."""
    heading = f"{icon} {title}" if icon else title
    st.subheader(heading, anchor=False)
    if description:
        st.caption(description)


def render_insight_panel(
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


def render_empty_state(
    message: str = "Data tidak tersedia untuk filter yang dipilih.",
    *,
    title: str = "Tidak ada data",
) -> None:
    """Render a consistent empty-state notice."""
    st.info(message, title=title, icon=":material/info:")


def render_callout(
    body: str,
    *,
    title: str,
    kind: Literal["info", "warning", "success", "error"] = "info",
    icon: str | None = None,
) -> None:
    """Render a semantic alert callout with an explicit accessible title."""
    default_icons = {
        "info": ":material/info:",
        "warning": ":material/warning:",
        "success": ":material/check_circle:",
        "error": ":material/error:",
    }
    chosen_icon = icon or default_icons[kind]
    getattr(st, kind)(body, title=title, icon=chosen_icon)


def render_data_explorer(
    df: pd.DataFrame,
    *,
    key_prefix: str,
    title: str = "Eksplorasi data",
    description: str = "Cari, urutkan, dan unduh data sesuai filter aktif.",
    default_columns: Sequence[str] | None = None,
    filename: str = "samsung_health_filtered.csv",
    alt: str = "Tabel data terfilter Samsung Health",
) -> None:
    """Interactive data exploration table with search, column selection, and CSV export."""
    render_section_header(title, description, icon=":material/table_view:")
    if df.empty:
        render_empty_state("Tidak ada baris data untuk dieksplorasi.")
        return

    all_cols = list(df.columns)
    selected_default = (
        [c for c in default_columns if c in all_cols] if default_columns else all_cols
    )

    c1, c2, c3 = st.columns([2, 2, 1], vertical_alignment="bottom")
    with c1:
        query = st.text_input(
            "Cari tanggal atau hari",
            placeholder="Contoh: 2026-01 atau Sunday",
            key=f"{key_prefix}_search",
        )
    with c2:
        chosen_cols = st.multiselect(
            "Kolom ditampilkan",
            options=all_cols,
            default=selected_default,
            key=f"{key_prefix}_cols",
        )
    with c3:
        csv_bytes = df[chosen_cols or selected_default].to_csv(index=False).encode("utf-8")
        st.download_button(
            "Unduh CSV",
            data=csv_bytes,
            file_name=filename,
            mime="text/csv",
            icon=":material/download:",
            width="stretch",
            key=f"{key_prefix}_download",
        )

    view_df = df.copy()
    if query.strip():
        q = query.strip().casefold()
        mask = pd.Series(False, index=view_df.index)
        if "date" in view_df.columns:
            mask |= view_df["date"].astype(str).str.casefold().str.contains(q, regex=False)
        if "weekday" in view_df.columns:
            mask |= view_df["weekday"].astype(str).str.casefold().str.contains(q, regex=False)
        view_df = view_df.loc[mask]

    cols_to_show = chosen_cols or selected_default
    column_config: dict[str, object] = {}
    if "date" in cols_to_show:
        column_config["date"] = st.column_config.DateColumn("Tanggal", format="YYYY-MM-DD")
    if "sleep_duration_minutes" in cols_to_show:
        column_config["sleep_duration_minutes"] = st.column_config.NumberColumn(
            "Durasi tidur (mnt)", format="%.1f"
        )
    if "duration_h" in cols_to_show:
        column_config["duration_h"] = st.column_config.NumberColumn(
            "Durasi tidur (jam)", format="%.2f"
        )
    if "bedtime_hour" in cols_to_show:
        column_config["bedtime_hour"] = st.column_config.NumberColumn("Jam tidur", format="%.2f")
    if "wake_hour" in cols_to_show:
        column_config["wake_hour"] = st.column_config.NumberColumn("Jam bangun", format="%.2f")
    if "step_count" in cols_to_show:
        column_config["step_count"] = st.column_config.NumberColumn("Langkah", format="%,.0f")
    if "active_time_minutes" in cols_to_show:
        column_config["active_time_minutes"] = st.column_config.NumberColumn(
            "Waktu aktif (mnt)", format="%.1f"
        )
    if "is_weekend" in cols_to_show:
        column_config["is_weekend"] = st.column_config.CheckboxColumn("Akhir pekan")

    st.caption(f"Menampilkan **{len(view_df)}** dari {len(df)} baris.")
    st.dataframe(
        view_df[cols_to_show],
        hide_index=True,
        width="stretch",
        column_config=column_config,
        alt=alt,
    )
