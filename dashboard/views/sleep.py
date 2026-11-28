"""Sleep Analytics hub: unified header, hero sleep KPIs, and tabbed sub-views."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from common import analysis_data, empty_state, metric_cards, setup
from ui_components import KPIItem

from src.samsung_health.metrics import (
    compute_consistency_metrics,
    compute_sleep_overview_kpis,
)
from views import consistency, patterns


def _format_decimal_hour(hour: float) -> str:
    """Format a decimal hour (e.g., 23.75 or 24.5) into HH:MM clock notation."""
    if pd.isna(hour):
        return "—"
    wrapped = hour % 24.0
    hrs = int(wrapped)
    mins = int(round((wrapped - hrs) * 60))
    if mins == 60:
        hrs = (hrs + 1) % 24
        mins = 0
    return f"{hrs:02d}:{mins:02d}"


def render() -> None:
    """Render unified Sleep Analytics page with hero KPIs and section switcher."""
    setup(
        "Sleep Overview & Patterns",
        "Analisis komprehensif pola durasi tidur, jadwal tidur–bangun, "
        "dan konsistensi ritme tidur harian.",
    )
    df = analysis_data()
    if df.empty or "sleep_duration_minutes" not in df.columns:
        empty_state("Tidak ada observasi durasi tidur valid pada periode yang dipilih.")
        return

    sleep_df = df.dropna(subset=["sleep_duration_minutes"]).copy()
    if sleep_df.empty:
        empty_state("Tidak ada observasi durasi tidur valid pada periode yang dipilih.")
        return

    kpis = compute_sleep_overview_kpis(sleep_df)
    cons = compute_consistency_metrics(sleep_df)

    mean_min = float(sleep_df["sleep_duration_minutes"].mean())
    q25 = float(sleep_df["sleep_duration_minutes"].quantile(0.25))
    q75 = float(sleep_df["sleep_duration_minutes"].quantile(0.75))
    iqr_min = q75 - q25
    avg_bed = (
        float(sleep_df["bed_hour"].dropna().mean()) if "bed_hour" in sleep_df else float("nan")
    )
    avg_wake = (
        float(sleep_df["wake_hour"].dropna().mean()) if "wake_hour" in sleep_df else float("nan")
    )
    spark = sleep_df["sleep_duration_minutes"].tail(30).tolist()

    metric_cards(
        [
            KPIItem(
                label="Rata-rata durasi tidur",
                value=f"{mean_min:.1f} mnt",
                caption=f"{kpis['avg_duration_h']:.2f} jam (n={len(sleep_df)})",
                chart_data=spark,
                chart_type="area",
                help_text="Rata-rata durasi tidur utama pada hari dengan catatan tidur valid.",
            ),
            KPIItem(
                label="Median & IQR durasi",
                value=f"{kpis['median_duration_h'] * 60:.0f} mnt",
                caption=f"IQR {iqr_min:.0f} mnt ({q25:.0f}–{q75:.0f})",
                help_text="Median dan rentang antarkuartil (Q1–Q3) untuk melihat sebaran utama.",
            ),
            KPIItem(
                label="Rata-rata jadwal tidur",
                value=f"{_format_decimal_hour(avg_bed)} → {_format_decimal_hour(avg_wake)}",
                caption="jam mulai → jam bangun",
                help_text="Rata-rata waktu mulai tidur dan waktu bangun pada periode terpilih.",
            ),
            KPIItem(
                label="Social jetlag",
                value=f"{cons['social_jetlag_min']:.1f} mnt",
                caption="selisih midpoint akhir pekan vs kerja",
                help_text="Perbedaan titik tengah tidur antara akhir pekan dan hari kerja.",
            ),
        ]
    )

    section = (
        st.segmented_control(
            "Analisis tidur",
            ["Pola tidur", "Konsistensi"],
            default="Pola tidur",
            key="sleep_section",
            width="stretch",
        )
        or "Pola tidur"
    )
    if section == "Konsistensi":
        consistency.render(df=df, embedded=True)
    else:
        patterns.render(df=df, embedded=True)
