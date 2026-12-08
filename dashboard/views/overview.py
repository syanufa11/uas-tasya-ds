"""Executive Overview & Key Research Findings (landing page aligned with final presentation)."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from common import (
    active_data_source_label,
    analysis_data,
    empty_state,
    format_date_id,
    metric_cards,
    require_active_dataset,
    section_header,
    setup,
)
from sot import (
    RESEARCH_TITLE,
    compute_correlations,
    correlation_strength_label,
)
from ui_components import (
    KPIItem,
    render_callout,
    render_data_explorer,
    render_insight_panel,
)

from src.samsung_health.metrics import compute_sleep_overview_kpis


def _format_number(value: float, decimals: int = 1) -> str:
    """Format a finite number using Indonesian decimal and thousands separators."""
    if pd.isna(value):
        return "—"
    return f"{value:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def render() -> None:
    """Render the research overview: problem, objectives, KPIs, key findings, and data explorer."""
    setup(
        RESEARCH_TITLE,
        "Cakupan data, pola yang tampak, dan batas yang perlu diingat saat membaca hasil.",
    )

    source_label = active_data_source_label()
    if not require_active_dataset():
        return

    df = analysis_data()
    if df.empty:
        empty_state("Data tidak tersedia untuk filter yang dipilih.")
        return

    sleep_df = df.dropna(subset=["sleep_duration_minutes"]).copy()
    missing_sleep = int(df["sleep_duration_minutes"].isna().sum())
    kpis = compute_sleep_overview_kpis(sleep_df) if not sleep_df.empty else {"avg_duration_h": 0}

    mean_min = float(sleep_df["sleep_duration_minutes"].mean()) if not sleep_df.empty else 0.0
    median_min = float(sleep_df["sleep_duration_minutes"].median()) if not sleep_df.empty else 0.0
    mean_steps = float(df["step_count"].mean()) if df["step_count"].notna().any() else float("nan")
    coverage_pct = (len(sleep_df) / len(df) * 100.0) if len(df) else 0.0
    pair_n, pearson_r, spearman_rho = compute_correlations(
        df, "step_count", "sleep_duration_minutes"
    )
    grouped = df.groupby("is_weekend").agg(
        sleep_mean=("sleep_duration_minutes", "mean"),
        step_mean=("step_count", "mean"),
    )
    weekday_group = grouped.loc[False] if False in grouped.index else None
    weekend_group = grouped.loc[True] if True in grouped.index else None

    if weekday_group is not None and weekend_group is not None:
        sleep_difference = weekend_group["sleep_mean"] - weekday_group["sleep_mean"]
        step_difference = weekend_group["step_mean"] - weekday_group["step_mean"]
        sleep_direction = (
            "lebih panjang"
            if sleep_difference > 0
            else "lebih pendek" if sleep_difference < 0 else "sama panjang"
        )
        step_direction = (
            "lebih banyak"
            if step_difference > 0
            else "lebih sedikit" if step_difference < 0 else "sama banyak"
        )
        schedule_summary = (
            f"Rata-rata catatan tidur akhir pekan {sleep_direction} "
            f"{_format_number(abs(sleep_difference))} menit; jumlah langkahnya "
            f"{step_direction} {_format_number(abs(step_difference), 0)} per hari. "
            "Perbedaan ini bersifat deskriptif."
        )
    else:
        schedule_summary = "Perbandingan hari kerja dan akhir pekan belum tersedia."
    correlation_summary = (
        f"Pada {pair_n} pasangan lengkap, Pearson r = {_format_number(pearson_r, 4)} "
        f"({correlation_strength_label(pearson_r)}) dan Spearman ρ = "
        f"{_format_number(spearman_rho, 4)}."
        if pearson_r is not None and spearman_rho is not None
        else f"Asosiasi belum dapat dihitung ({pair_n} pasangan lengkap)."
    )

    # 1. Hero KPI Row (Single Source of Truth summary)
    metric_cards(
        [
            KPIItem(
                label="Rata-rata durasi tidur",
                value=_format_number(mean_min) if not sleep_df.empty else "—",
                unit="mnt" if not sleep_df.empty else "",
                caption=(
                    f"{_format_number(float(kpis['avg_duration_h']), 2)} jam · "
                    f"median {_format_number(median_min, 0)} mnt"
                    if not sleep_df.empty
                    else "belum ada data tidur valid"
                ),
            ),
            KPIItem(
                label="Rata-rata langkah harian",
                value=_format_number(mean_steps, 0),
                caption=f"langkah/hari (n={int(df['step_count'].notna().sum())})",
            ),
            KPIItem(
                label="Cakupan observasi tidur",
                value=f"{coverage_pct:.1f}%",
                caption=f"{len(sleep_df)} / {len(df)} hari ({missing_sleep} hilang)",
            ),
        ]
    )

    st.markdown(
        "Catatan ini memuat langkah harian dan sesi tidur yang tercatat pada satu akun "
        "Samsung Health. Analisis merangkum variasi durasi, jadwal, dan aktivitas, lalu "
        "memeriksa apakah keduanya berubah bersama pada tanggal yang sama. Hubungan tersebut "
        "tidak menunjukkan bahwa aktivitas menyebabkan perubahan tidur."
    )

    # 3. Ringkasan temuan dihitung dari file aktif dan filter yang sama.
    period_label = (
        f"{format_date_id(df['date'].min())} – {format_date_id(df['date'].max())}"
    )
    section_header(
        f"Temuan Utama · {period_label}",
        f"Ringkasan dihitung dari {source_label} ({len(df)} baris setelah filter).",
    )
    f1, f2 = st.columns(2, gap="medium")
    with f1:
        render_insight_panel(
            "Perbedaan menurut jenis hari",
            [schedule_summary],
            accent="cyan",
        )
    with f2:
        render_insight_panel(
            "Aktivitas dan durasi tidur",
            [
                f"Korelasi langkah–tidur pada hari yang sama: {correlation_summary}",
                "Perbandingan performa model tersedia di halaman **Benchmark Model & Kesimpulan**.",
            ],
            accent="purple",
        )

    render_callout(
        f"{len(sleep_df)} dari {len(df)} tanggal memiliki catatan durasi tidur; "
        f"{missing_sleep} tanggal kosong dan tidak diisi dengan nilai perkiraan.",
        title="Kelengkapan catatan",
        kind="info",
    )

    # 4. Unified Data Explorer (ONLY explorer in the entire app)
    render_data_explorer(
        df,
        key_prefix="overview",
        title="Eksplorasi dataset terfilter",
        description=(
            "Cari tanggal atau hari tertentu, pilih kolom yang ingin dilihat, atau unduh "
            "subset data dalam format CSV sesuai filter periode aktif."
        ),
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
        filename="samsung_health_filtered.csv",
        alt="Tabel eksplorasi dataset Samsung Health sesuai filter aktif",
    )

    st.caption("`active_time_minutes` merupakan konversi empiris dari ekspor; satuan sumber belum terverifikasi.")
