"""Reusable Data Display components: Table, Explorer, Summaries, Panels, and Indicators."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import pandas as pd
import streamlit as st

from components.cards.cards import (
    KPIItem,
    render_info_card,
    render_insight_card,
    render_kpi_grid,
    render_statistics_card,
)
from components.inputs.controls import render_multi_select, render_search
from components.layout.containers import render_card_header
from components.layout.toolbar import render_toolbar, render_toolbar_columns
from components.navigation.nav import render_pagination_bar
from components.ui.badge import (
    BadgeVariant,
    render_badge,
    resolve_status_badge_color,
)
from components.ui.button import render_download_button
from components.ui.feedback import render_empty_state


def _default_samsung_column_config(cols_to_show: Sequence[str]) -> dict[str, Any]:
    """Build standard column formatting for canonical Samsung Health and summary tables."""
    cfg: dict[str, Any] = {}
    if "date" in cols_to_show:
        cfg["date"] = st.column_config.DateColumn("Tanggal", format="DD/MM/YYYY", width="small")
    if "weekday" in cols_to_show:
        cfg["weekday"] = st.column_config.TextColumn("Hari", width="small")
    if "sleep_duration_minutes" in cols_to_show:
        cfg["sleep_duration_minutes"] = st.column_config.NumberColumn(
            "Durasi tidur (mnt)", format="%.1f"
        )
    if "sleep_interval_minutes" in cols_to_show:
        cfg["sleep_interval_minutes"] = st.column_config.NumberColumn(
            "Interval tidur (mnt)", format="%.1f"
        )
    if "duration_h" in cols_to_show:
        cfg["duration_h"] = st.column_config.NumberColumn("Durasi tidur (jam)", format="%.2f")
    if "bedtime_hour" in cols_to_show:
        cfg["bedtime_hour"] = st.column_config.NumberColumn("Jam tidur", format="%.2f")
    if "wake_hour" in cols_to_show:
        cfg["wake_hour"] = st.column_config.NumberColumn("Jam bangun", format="%.2f")
    if "step_count" in cols_to_show:
        cfg["step_count"] = st.column_config.NumberColumn("Langkah", format="%,.0f")
    if "active_time_minutes" in cols_to_show:
        cfg["active_time_minutes"] = st.column_config.NumberColumn(
            "Waktu aktif (mnt)", format="%.1f"
        )
    if "secondary_sleep_session_count" in cols_to_show:
        cfg["secondary_sleep_session_count"] = st.column_config.NumberColumn(
            "Sesi sekunder", format="%d"
        )
    if "is_weekend" in cols_to_show:
        cfg["is_weekend"] = st.column_config.CheckboxColumn("Akhir pekan", width="small")
    if "n" in cols_to_show:
        cfg["n"] = st.column_config.NumberColumn("n", format="%,d", width="small")
    if "Pearson r" in cols_to_show:
        cfg["Pearson r"] = st.column_config.NumberColumn("Pearson r", format="%.4f")
    if "Spearman ρ" in cols_to_show:
        cfg["Spearman ρ"] = st.column_config.NumberColumn("Spearman ρ", format="%.4f")
    return cfg


def render_data_table(
    df: pd.DataFrame | Mapping[str, Sequence[Any]],
    *,
    alt: str,
    hide_index: bool = True,
    column_config: Mapping[str, Any] | None = None,
    empty_message: str = "Tidak ada data untuk ditampilkan.",
    page_size: int = 10,
    pagination_key: str = "data_table",
) -> None:
    """Render a standardized data table with empty-state handling and accessible alt text."""
    frame = df if isinstance(df, pd.DataFrame) else pd.DataFrame(df)
    if frame.empty:
        render_empty_state(empty_message)
        return
    resolved_cfg = (
        dict(column_config)
        if column_config is not None
        else _default_samsung_column_config(list(frame.columns))
    )
    status_cols = [
        col
        for col in frame.columns
        if str(col).strip().casefold() == "status" and col not in resolved_cfg
    ]
    if status_cols:
        frame = frame.copy()
        for col in status_cols:
            unique_vals: list[str] = []
            seen: set[str] = set()
            converted: list[list[str]] = []
            for raw_val in frame[col]:
                if isinstance(raw_val, list):
                    items = [str(x).strip() for x in raw_val if str(x).strip()]
                elif pd.isna(raw_val) or not str(raw_val).strip():
                    items = []
                else:
                    items = [str(raw_val).strip()]
                converted.append(items)
                for item in items:
                    if item not in seen:
                        seen.add(item)
                        unique_vals.append(item)
            frame[col] = converted
            resolved_cfg[col] = st.column_config.MultiselectColumn(
                str(col),
                options=unique_vals,
                color=[resolve_status_badge_color(v) for v in unique_vals],
                width="medium",
            )
    should_paginate = len(frame) > page_size
    if should_paginate:
        total_pages = max(1, (len(frame) + page_size - 1) // page_size)
        page_state_key = f"{pagination_key}_page"
        current_page = max(1, min(int(st.session_state.get(page_state_key, 1)), total_pages))
        st.session_state[page_state_key] = current_page
        start_idx = (current_page - 1) * page_size
        end_idx = min(len(frame), start_idx + page_size)
        visible_frame = frame.iloc[start_idx:end_idx]
    else:
        visible_frame = frame
    st.dataframe(
        visible_frame,
        hide_index=hide_index,
        width="stretch",
        column_config=resolved_cfg,
        alt=alt,
    )
    if should_paginate:
        render_pagination_bar(len(frame), page_size=page_size, key=pagination_key)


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
    """Interactive data exploration table with Global Toolbar, search, columns, and CSV export."""
    with st.container(border=True):
        render_card_header(
            title,
            description=description,
            icon=":material/calendar_today:",
            accent="blue",
        )
        if df.empty:
            render_empty_state("Tidak ada baris data untuk dieksplorasi.")
            return

        all_cols = list(df.columns)
        selected_default = (
            [c for c in default_columns if c in all_cols] if default_columns else all_cols
        )

        with render_toolbar(key=f"table_{key_prefix}"):
            c1, c2, c3 = render_toolbar_columns([2.2, 2.2, 1.1])
            with c1:
                query = render_search(
                    label="Cari tanggal atau hari",
                    placeholder="Contoh: 01/10/2025 atau Sunday",
                    key=f"{key_prefix}_search",
                )
            with c2:
                chosen_cols = render_multi_select(
                    "Kolom ditampilkan",
                    options=all_cols,
                    default=selected_default,
                    key=f"{key_prefix}_cols",
                )
            with c3:
                csv_bytes = df[chosen_cols or selected_default].to_csv(index=False).encode("utf-8")
                render_download_button(
                    "Unduh CSV",
                    data=csv_bytes,
                    file_name=filename,
                    mime="text/csv",
                    key=f"{key_prefix}_download",
                )

        view_df = df.copy()
        if query:
            q = query.casefold()
            mask = pd.Series(False, index=view_df.index)
            if "date" in view_df.columns:
                date_dmy = pd.to_datetime(view_df["date"], errors="coerce").dt.strftime("%d/%m/%Y")
                mask |= date_dmy.fillna("").str.casefold().str.contains(q, regex=False)
                mask |= view_df["date"].astype(str).str.casefold().str.contains(q, regex=False)
            if "weekday" in view_df.columns:
                mask |= view_df["weekday"].astype(str).str.casefold().str.contains(q, regex=False)
            view_df = view_df.loc[mask]

        cols_to_show = chosen_cols or selected_default
        st.caption(
            f":material/table_rows: Menampilkan **{len(view_df):,}** dari **{len(df):,}** baris "
            f"· **{len(cols_to_show)}** kolom aktif"
        )
        render_data_table(
            view_df[cols_to_show],
            alt=alt,
            pagination_key=f"{key_prefix}_data_table",
        )


def render_metric_summary(
    items: Sequence[KPIItem | tuple[str, str] | tuple[str, str, str]],
    *,
    max_columns: int = 4,
) -> None:
    """Render a responsive Metric Summary grid."""
    render_kpi_grid(items, max_columns=max_columns)


def render_statistical_summary(
    title: str,
    rows: Sequence[tuple[str, str]],
    *,
    icon: str = ":material/summarize:",
    footnote: str = "",
) -> None:
    """Render a key-value Statistical Summary card."""
    render_statistics_card(title, rows, icon=icon, footnote=footnote)


def render_data_info_panel(
    title: str,
    items: Sequence[tuple[str, str]],
    *,
    status_badge: tuple[str, BadgeVariant, str | None] | None = None,
    icon: str = ":material/info:",
) -> None:
    """Render a Data Information Panel for dataset metadata and sync status."""
    render_info_card(title, items, status_badge=status_badge, icon=icon)


def render_insight_panel(
    title: str,
    bullets: Sequence[str],
    *,
    icon: str = ":material/lightbulb:",
    footnote: str = "",
    accent: str | None = None,
) -> None:
    """Render an Insight Panel with structured bullet points."""
    render_insight_card(title, bullets, icon=icon, footnote=footnote, accent=accent)


def render_data_period_indicator(
    start_label: str,
    end_label: str,
    *,
    total_days: int,
    sleep_n: int,
    activity_n: int,
) -> None:
    """Render a consistent Data Period Indicator strip."""
    st.caption(
        f":material/calendar_month: Periode aktif: **{start_label} – {end_label}** · "
        f"**{total_days}** hari kalender · **{sleep_n}** observasi tidur · "
        f"**{activity_n}** observasi aktivitas"
    )


def render_last_updated_indicator(
    timestamp: str,
    *,
    source_label: str = "CSV Kanonik",
    version_token: str = "",
    status: str = "Aktif",
    variant: BadgeVariant = "success",
) -> None:
    """Render a compact Last Updated & Sync Status indicator."""
    with st.container(horizontal=True, gap="small", vertical_alignment="center"):
        render_badge(status, variant=variant, icon=":material/sync:")
        ver = f" · v`{version_token[:8]}`" if version_token else ""
        st.caption(f"{source_label}{ver} · Terakhir sinkron: **{timestamp}**")
