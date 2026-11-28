"""Overview page: KPI summary with sparklines, asymmetric trend + insight layout, and explorer."""

import plotly.express as px
import streamlit as st
from charts import show_chart
from common import (
    PALETTE,
    analysis_data,
    empty_state,
    metric_cards,
    section_header,
    setup,
)
from ui_components import KPIItem, render_data_explorer, render_insight_panel

from src.samsung_health.metrics import compute_sleep_overview_kpis


def render() -> None:
    """Render the Overview page with validated research KPIs, trends, and grounded insights."""
    setup(
        "Dashboard",
        "Ringkasan KPI tidur & aktivitas, tren durasi harian, dan cakupan periode data penelitian.",
    )
    df = analysis_data()
    if df.empty:
        empty_state("Data tidak tersedia untuk filter yang dipilih.")
        return

    sleep_df = df.dropna(subset=["sleep_duration_minutes"]).copy()
    missing_sleep = int(df["sleep_duration_minutes"].isna().sum())
    kpis = compute_sleep_overview_kpis(sleep_df)

    mean_min = float(sleep_df["sleep_duration_minutes"].mean()) if not sleep_df.empty else 0.0
    median_min = float(sleep_df["sleep_duration_minutes"].median()) if not sleep_df.empty else 0.0
    mean_steps = float(df["step_count"].mean())
    mean_active = float(df["active_time_minutes"].mean())
    coverage_pct = (len(sleep_df) / len(df) * 100.0) if len(df) else 0.0

    sleep_spark = (
        sleep_df["sleep_duration_minutes"].tail(30).tolist() if not sleep_df.empty else None
    )
    steps_spark = df["step_count"].dropna().tail(30).tolist()
    active_spark = df["active_time_minutes"].dropna().tail(30).tolist()

    metric_cards(
        [
            KPIItem(
                label="Rata-rata durasi tidur",
                value=f"{mean_min:.1f} mnt" if not sleep_df.empty else "—",
                caption=f"{kpis['avg_duration_h']:.2f} jam · median {median_min:.0f} mnt",
                chart_data=sleep_spark,
                chart_type="area",
                help_text="Rata-rata durasi tidur utama pada hari dengan catatan tidur valid.",
            ),
            KPIItem(
                label="Rata-rata langkah",
                value=f"{mean_steps:,.0f}",
                caption=f"langkah/hari (n={int(df['step_count'].notna().sum())})",
                chart_data=steps_spark or None,
                chart_type="bar",
                help_text="Rata-rata jumlah langkah harian pada periode filter aktif.",
            ),
            KPIItem(
                label="Rata-rata active time",
                value=f"{mean_active:.1f} mnt",
                caption="konversi empiris*",
                chart_data=active_spark or None,
                chart_type="line",
                help_text="Rata-rata waktu aktif harian (hasil konversi empiris).",
            ),
            KPIItem(
                label="Cakupan observasi tidur",
                value=f"{coverage_pct:.1f}%",
                caption=f"{len(sleep_df)} / {len(df)} hari ({missing_sleep} hilang)",
                help_text="Proporsi hari kalender dengan catatan tidur valid (tanpa imputasi).",
            ),
        ]
    )

    main_col, side_col = st.columns([8, 4], gap="medium")

    with main_col, st.container(border=True):
        section_header(
            "Tren durasi tidur harian",
            "Durasi tidur harian (menit) dan rata-rata bergerak 7 hari. "
            "Hari tanpa catatan tidur ditampilkan sebagai celah (tidak diimputasi).",
            icon=":material/show_chart:",
        )
        trend_df = df[["date", "sleep_duration_minutes"]].copy()
        trend_df["rolling_7d"] = trend_df["sleep_duration_minutes"].rolling(7, min_periods=1).mean()

        figure = px.line(
            trend_df,
            x="date",
            y=["sleep_duration_minutes", "rolling_7d"],
            color_discrete_sequence=[PALETTE["indigo_soft"], PALETTE["cyan"]],
            labels={
                "date": "Tanggal",
                "value": "Durasi Tidur (menit)",
                "variable": "Seri",
            },
        )
        figure.for_each_trace(
            lambda trace: trace.update(
                name={
                    "sleep_duration_minutes": "Durasi harian (menit)",
                    "rolling_7d": "Rata-rata bergerak 7 hari",
                }[trace.name],
                line=dict(width=2.5 if trace.name == "rolling_7d" else 1.4),
            )
        )
        show_chart(figure, "Tren durasi tidur harian dan rata-rata bergerak 7 hari", height=360)

    with side_col:
        weekday_days = int((~df["is_weekend"]).sum())
        weekend_days = int(df["is_weekend"].sum())
        wk_sleep = sleep_df.loc[~sleep_df["is_weekend"], "sleep_duration_minutes"]
        we_sleep = sleep_df.loc[sleep_df["is_weekend"], "sleep_duration_minutes"]

        insights = [
            f"**Cakupan periode:** {df['date'].min():%d %b %Y} – {df['date'].max():%d %b %Y} "
            f"({len(df)} hari: {weekday_days} kerja, {weekend_days} akhir pekan).",
            f"**Kelengkapan tidur:** {len(sleep_df)} malam valid ({coverage_pct:.1f}%); "
            f"{missing_sleep} hari hilang dipertahankan apa adanya.",
        ]
        if not wk_sleep.empty and not we_sleep.empty:
            diff_we = float(we_sleep.mean() - wk_sleep.mean())
            insights.append(
                f"**Pola akhir pekan vs kerja:** rata-rata tidur akhir pekan "
                f"{we_sleep.mean():.1f} mnt vs hari kerja {wk_sleep.mean():.1f} mnt "
                f"({diff_we:+.1f} mnt)."
            )
        insights.append(
            f"**Aktivitas harian:** rata-rata {mean_steps:,.0f} langkah dan "
            f"{mean_active:.1f} mnt waktu aktif*."
        )

        render_insight_panel(
            "Ringkasan & pola teramati",
            insights,
            icon=":material/insights:",
            footnote=(
                "Temuan bersifat deskriptif pada data personal N = 1 dan tidak "
                "mengimplikasikan hubungan sebab-akibat."
            ),
        )

    render_data_explorer(
        df,
        key_prefix="overview",
        title="Eksplorasi dataset terfilter",
        description="Cari tanggal atau hari tertentu, pilih kolom, dan unduh data terfilter.",
        default_columns=[
            "date",
            "weekday",
            "sleep_duration_minutes",
            "bedtime_hour",
            "wake_hour",
            "step_count",
            "active_time_minutes",
            "is_weekend",
        ],
        filename="samsung_health_overview_filtered.csv",
        alt="Tabel eksplorasi dataset Samsung Health sesuai filter aktif",
    )

    st.caption(
        "*Catatan: Satuan `active_time_minutes` merupakan hasil konversi empiris dan masih "
        "memiliki keterbatasan verifikasi sumber mentah Samsung Health."
    )
