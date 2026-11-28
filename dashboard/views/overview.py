"""Overview page: KPI summary, sleep duration trend, and period overview."""

import pandas as pd
import plotly.express as px
import streamlit as st
from charts import show_chart
from common import (
    analysis_data,
    empty_state,
    metric_cards,
    section_header,
    setup,
)

from src.samsung_health.metrics import compute_sleep_overview_kpis


def render() -> None:
    """Render the Overview page with validated research KPIs and trends."""
    setup(
        "Overview",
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

    metric_cards(
        [
            (
                "Rata-rata Durasi Tidur",
                f"{mean_min:.2f} mnt" if not sleep_df.empty else "—",
                f"{kpis['avg_duration_h']:.2f} jam (n={len(sleep_df)})",
            ),
            (
                "Median Durasi Tidur",
                f"{median_min:.1f} mnt" if not sleep_df.empty else "—",
                f"{kpis['median_duration_h']:.2f} jam",
            ),
            (
                "Rata-rata Langkah",
                f"{mean_steps:,.2f}",
                f"langkah/hari (n={int(df['step_count'].notna().sum())})",
            ),
            (
                "Rata-rata Active Time",
                f"{mean_active:.2f} mnt",
                "konversi empiris*",
            ),
            (
                "Cakupan Observasi",
                f"{len(sleep_df)} / {len(df)}",
                f"tidur valid / hari kalender ({missing_sleep} hilang)",
            ),
        ]
    )

    section_header(
        "Tren Durasi Tidur Harian",
        "Durasi tidur harian (menit) dan rata-rata bergerak 7 hari. "
        "Hari tanpa catatan tidur ditampilkan sebagai celah (tidak diimputasi menjadi nol).",
    )
    trend_df = df[["date", "sleep_duration_minutes"]].copy()
    trend_df["rolling_7d"] = trend_df["sleep_duration_minutes"].rolling(7, min_periods=1).mean()

    with st.container(border=True):
        figure = px.line(
            trend_df,
            x="date",
            y=["sleep_duration_minutes", "rolling_7d"],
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
                }[trace.name]
            )
        )
        show_chart(figure, "Tren durasi tidur harian dan rata-rata bergerak 7 hari")

    section_header(
        "Ringkasan Periode Data",
        "Metadata periode dan komposisi observasi aktual pada filter aktif.",
    )
    weekday_days = int((~df["is_weekend"]).sum())
    weekend_days = int(df["is_weekend"].sum())
    period_table = pd.DataFrame(
        [
            {"Parameter": "Periode Mulai", "Nilai": df["date"].min().strftime("%Y-%m-%d")},
            {"Parameter": "Periode Selesai", "Nilai": df["date"].max().strftime("%Y-%m-%d")},
            {"Parameter": "Total Hari Kalender", "Nilai": f"{len(df)} hari"},
            {"Parameter": "Observasi Durasi Tidur Valid", "Nilai": f"{len(sleep_df)} malam"},
            {
                "Parameter": "Nilai Tidur Hilang (Tidak Diimputasi)",
                "Nilai": f"{missing_sleep} hari",
            },
            {
                "Parameter": "Observasi Aktivitas Valid",
                "Nilai": f"{int(df['step_count'].notna().sum())} hari",
            },
            {"Parameter": "Hari Kerja (Sen–Jum)", "Nilai": f"{weekday_days} hari"},
            {"Parameter": "Akhir Pekan (Sab–Min)", "Nilai": f"{weekend_days} hari"},
            {
                "Parameter": "Sumber Data Kanonik",
                "Nilai": "data_processed/samsung_health_merged.csv",
            },
        ]
    )
    st.dataframe(period_table, width="stretch", hide_index=True)
    st.caption(
        "*Catatan: Satuan `active_time_minutes` merupakan hasil konversi empiris dan masih "
        "memiliki keterbatasan verifikasi sumber mentah Samsung Health."
    )
