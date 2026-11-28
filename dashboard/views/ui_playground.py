"""Developer UI Playground & Global Component Showcase for Sleep Insights."""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd
import streamlit as st
from components import (
    KPIItem,
    TrendItem,
    render_active_nav_indicator,
    render_alert,
    render_area_chart,
    render_avatar,
    render_badge,
    render_bar_chart,
    render_box_plot,
    render_breadcrumb,
    render_button,
    render_card,
    render_chart_card,
    render_chart_empty_state,
    render_checkbox,
    render_clear_filter_button,
    render_data_info_panel,
    render_data_period_indicator,
    render_data_table,
    render_date_picker,
    render_date_range,
    render_divider,
    render_empty_state,
    render_error_state,
    render_expandable_panel,
    render_filter_control,
    render_heatmap,
    render_histogram,
    render_icon_button,
    render_insight_panel,
    render_kpi_grid,
    render_last_updated_indicator,
    render_line_chart,
    render_loading,
    render_multi_select,
    render_page_header,
    render_pagination,
    render_radio,
    render_scatter_plot,
    render_search,
    render_section_header,
    render_select,
    render_skeleton,
    render_slider,
    render_statistical_summary,
    render_tabs,
    render_text_input,
    render_toggle,
    render_tooltip,
    render_trend_cards,
    render_two_column,
)
from theme import DARK_COLORS, LIGHT_COLORS, RADIUS, SPACING, TYPOGRAPHY


def _demo_dataframe() -> pd.DataFrame:
    """Create deterministic sample data purely for component visual testing."""
    rng = np.random.default_rng(7)
    dates = pd.date_range("2026-01-01", periods=28, freq="D")
    return pd.DataFrame(
        {
            "date": dates,
            "sleep_duration_minutes": rng.normal(415, 42, size=len(dates)).round(1),
            "step_count": rng.integers(2500, 11500, size=len(dates)),
            "group": ["Akhir pekan" if d.dayofweek >= 5 else "Hari kerja" for d in dates],
        }
    )


def render() -> None:
    """Render the interactive Global UI Component Catalog."""
    render_breadcrumb(["System & Research", "Developer", "UI Component Playground"])
    render_page_header(
        "UI Component Playground",
        "Katalog komponen UI global reusable untuk verifikasi visual, state, dan konsistensi tema.",
        badges=[
            ("Developer Mode", "violet", ":material/code:"),
            ("AdminCN / shadcn Tokens", "info", ":material/palette:"),
            ("Streamlit Native-First", "success", ":material/verified:"),
        ],
    )

    tab = render_tabs(
        [
            "Basic & Feedback",
            "Inputs & Filters",
            "Cards & Layout",
            "Charts & Data",
            "Design Tokens",
        ],
        key="playground_main_tabs",
        default="Basic & Feedback",
    )

    if tab == "Basic & Feedback":
        render_section_header("Badges & Status Indicators", icon=":material/label:")
        with st.container(horizontal=True, gap="small"):
            for variant in ("default", "primary", "success", "warning", "danger", "info", "violet"):
                render_badge(variant.capitalize(), variant=variant)

        render_divider("Buttons & Icon Buttons")
        c1, c2, c3, c4, c5, c6 = st.columns(6)
        with c1:
            render_button("Primary", key="pg_btn_primary", variant="primary", full_width=True)
        with c2:
            render_button("Secondary", key="pg_btn_secondary", variant="secondary", full_width=True)
        with c3:
            render_button("Outline", key="pg_btn_outline", variant="outline", full_width=True)
        with c4:
            render_button("Ghost", key="pg_btn_ghost", variant="ghost", full_width=True)
        with c5:
            render_button(
                "Danger",
                key="pg_btn_danger",
                variant="danger",
                icon=":material/delete:",
                full_width=True,
            )
        with c6:
            render_icon_button(":material/refresh:", key="pg_btn_icon", tooltip="Refresh action")

        render_divider("Avatar, Tooltip & Active Indicator")
        col_a, col_b, col_c = st.columns(3, vertical_alignment="center")
        with col_a:
            render_avatar("Subject N=1", subtitle="Samsung Health Personal Dataset", size="md")
        with col_b:
            render_tooltip(
                "Info metodologi",
                "Komponen tooltip menggunakan native `st.popover` agar tetap aksesibel.",
            )
        with col_c:
            render_active_nav_indicator("Active View Indicator")

        render_divider("Alerts, Empty State, Error State & Skeleton")
        left, right = render_two_column((1, 1))
        with left:
            render_alert(
                "Dataset terverifikasi tanpa duplikasi tanggal.", title="Info", kind="info"
            )
            render_alert("Sinkronisasi otomatis aktif.", title="Success", kind="success")
            render_alert("Nilai tidur hilang tidak diimputasi.", title="Warning", kind="warning")
            render_error_state("Contoh tampilan error state untuk kegagalan muat data.")
        with right:
            render_empty_state("Contoh tampilan empty state ketika filter menghasilkan 0 baris.")
            st.caption("Skeleton Loader (Card & Text)")
            render_skeleton(variant="card")
            render_skeleton(variant="text", lines=3)
            with render_loading("Simulasi loading state..."):
                pass

    elif tab == "Inputs & Filters":
        render_section_header("Input & Filter Controls", icon=":material/tune:")
        left, right = render_two_column((1, 1))
        with left:
            render_search(
                key="pg_search",
                label="Search Input",
                placeholder="Cari tanggal atau catatan...",
            )
            render_text_input("Text Input", key="pg_text", placeholder="Masukkan catatan...")
            render_select(
                "Select / Dropdown",
                ["Periode Utama", "Seluruh Dataset", "30 Hari Terakhir"],
                key="pg_select",
            )
            render_multi_select(
                "Multi Select",
                ["Durasi tidur", "Langkah", "Waktu aktif"],
                default=["Durasi tidur"],
                key="pg_multi",
            )
            render_date_picker("Date Picker", key="pg_date", value=dt.date(2026, 1, 15))
            render_date_range(
                "Date Range Picker",
                key="pg_date_range",
                start_date=dt.date(2026, 1, 1),
                end_date=dt.date(2026, 1, 28),
            )
        with right:
            render_filter_control(
                "Filter Control",
                ["Semua", "Hari kerja", "Akhir pekan"],
                key="pg_filter",
            )
            render_radio(
                "Radio Button",
                ["Opsi A", "Opsi B", "Opsi C"],
                key="pg_radio",
                horizontal=True,
            )
            render_checkbox("Checkbox: tampilkan anotasi", key="pg_check", value=True)
            render_toggle("Toggle / Switch: auto-refresh", key="pg_toggle", value=True)
            render_slider(
                "Slider: rentang durasi (jam)",
                key="pg_slider",
                min_value=4.0,
                max_value=10.0,
                value=(6.0, 8.0),
                step=0.5,
            )
            render_clear_filter_button(key="pg_clear_btn")

    elif tab == "Cards & Layout":
        render_section_header(
            "KPI Cards, Trend Cards & Content Panels", icon=":material/dashboard:"
        )
        render_kpi_grid(
            [
                KPIItem(
                    label="Average Sleep",
                    value="6.9 jam",
                    caption="415 mnt · demo",
                    chart_data=[400, 420, 410, 430, 415],
                ),
                KPIItem(
                    label="Daily Steps",
                    value="6,420",
                    caption="langkah / hari",
                    chart_data=[5100, 6200, 7400, 5800, 6420],
                    chart_type="bar",
                ),
                KPIItem(label="Coverage", value="92.4%", caption="kelengkapan tidur"),
            ],
            max_columns=3,
        )
        render_trend_cards(
            [
                TrendItem(
                    "Durasi tidur",
                    "418 mnt",
                    "+12 mnt (+3.0%)",
                    direction="up",
                    context="14 hari terakhir vs sebelumnya",
                ),
                TrendItem(
                    "Langkah harian",
                    "6,120",
                    "-340 (-5.3%)",
                    direction="down",
                    context="14 hari terakhir vs sebelumnya",
                ),
                TrendItem(
                    "Konsistensi",
                    "48 mnt",
                    "Stabil",
                    direction="flat",
                    context="SD jam tidur",
                ),
            ]
        )
        left, right = render_two_column((1, 1))
        with left:
            render_statistical_summary(
                "Statistical Summary Card",
                [("Mean", "415.2 mnt"), ("Median", "418.0 mnt"), ("IQR", "54.0 mnt")],
            )
            render_data_info_panel(
                "Data Information Panel",
                [("Periode", "Jan 2026"), ("Observasi", "28 hari")],
                status_badge=("Healthy Data", "success", ":material/check_circle:"),
            )
        with right:
            render_insight_panel(
                "Insight Panel",
                [
                    "Seluruh card memakai border, radius, dan spacing dari design tokens global.",
                    "Perubahan warna/tipografi cukup dilakukan di `dashboard/theme/tokens.py`.",
                ],
            )
            with render_card(
                "Base Card", subtitle="Generic card container", icon=":material/crop_square:"
            ):
                st.caption("Konten kustom dapat ditempatkan di dalam `render_card`.")
            with render_expandable_panel("Expandable Panel", icon=":material/expand_more:"):
                st.caption("Konten tersembunyi untuk detail tambahan.")

    elif tab == "Charts & Data":
        demo_df = _demo_dataframe()
        render_data_period_indicator(
            "01 Jan 2026", "28 Jan 2026", total_days=28, sleep_n=28, activity_n=28
        )
        render_last_updated_indicator("2026-01-28 08:00:00", version_token="a1b2c3d4")

        c1, c2 = render_two_column((1, 1))
        with c1:
            with render_chart_card(
                "Line Chart", "Tren durasi tidur (demo)", icon=":material/show_chart:"
            ):
                render_line_chart(
                    demo_df,
                    x="date",
                    y="sleep_duration_minutes",
                    alt_text="Demo line chart",
                    height=240,
                )
            with render_chart_card(
                "Area Chart", "Akumulasi langkah (demo)", icon=":material/area_chart:"
            ):
                render_area_chart(
                    demo_df, x="date", y="step_count", alt_text="Demo area chart", height=240
                )
            with render_chart_card(
                "Scatter Plot", "Langkah vs durasi tidur (demo)", icon=":material/scatter_plot:"
            ):
                render_scatter_plot(
                    demo_df,
                    x="step_count",
                    y="sleep_duration_minutes",
                    color="group",
                    alt_text="Demo scatter plot",
                    height=240,
                )
        with c2:
            with render_chart_card(
                "Bar Chart", "Langkah harian per kelompok", icon=":material/bar_chart:"
            ):
                render_bar_chart(
                    demo_df,
                    x="date",
                    y="step_count",
                    color="group",
                    alt_text="Demo bar chart",
                    height=240,
                )
            with render_chart_card(
                "Histogram & Box Plot", "Sebaran durasi tidur", icon=":material/equalizer:"
            ):
                render_histogram(
                    demo_df,
                    x="sleep_duration_minutes",
                    alt_text="Demo histogram",
                    height=160,
                )
                render_box_plot(
                    demo_df,
                    x="group",
                    y="sleep_duration_minutes",
                    alt_text="Demo box plot",
                    height=160,
                )
            with render_chart_card(
                "Heatmap & Empty Chart State",
                "Matriks korelasi demo",
                icon=":material/grid_on:",
            ):
                corr = demo_df[["sleep_duration_minutes", "step_count"]].corr()
                render_heatmap(corr, alt_text="Demo heatmap", height=180)
                render_chart_empty_state("Contoh empty state khusus chart.")

        render_divider("Reusable Data Table & Pagination")
        _, start_idx, end_idx = render_pagination(len(demo_df), page_size=7, key="pg_table_page")
        render_data_table(demo_df.iloc[start_idx:end_idx], alt="Demo paginated data table")

    else:
        render_section_header(
            "Global Design Tokens",
            "Single source of truth dari `dashboard/theme/tokens.py`.",
            icon=":material/palette:",
        )
        left, right = render_two_column((1, 1))
        with left:
            render_statistical_summary(
                "Light vs Dark Color Tokens",
                [
                    ("Primary (Light / Dark)", f"{LIGHT_COLORS.primary} / {DARK_COLORS.primary}"),
                    (
                        "Background (Light / Dark)",
                        f"{LIGHT_COLORS.background} / {DARK_COLORS.background}",
                    ),
                    ("Surface (Light / Dark)", f"{LIGHT_COLORS.surface} / {DARK_COLORS.surface}"),
                    ("Success (Light / Dark)", f"{LIGHT_COLORS.success} / {DARK_COLORS.success}"),
                    ("Warning (Light / Dark)", f"{LIGHT_COLORS.warning} / {DARK_COLORS.warning}"),
                    ("Danger (Light / Dark)", f"{LIGHT_COLORS.danger} / {DARK_COLORS.danger}"),
                ],
            )
        with right:
            render_statistical_summary(
                "Typography, Spacing & Radius",
                [
                    ("Font Sans", TYPOGRAPHY.font_sans),
                    ("Font Mono", TYPOGRAPHY.font_mono),
                    (
                        "Spacing (sm / md / lg / xl)",
                        f"{SPACING.sm} / {SPACING.md} / {SPACING.lg} / {SPACING.xl}",
                    ),
                    ("Radius (sm / md / lg)", f"{RADIUS.sm} / {RADIUS.md} / {RADIUS.lg}"),
                ],
            )
