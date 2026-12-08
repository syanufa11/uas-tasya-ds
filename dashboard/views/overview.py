"""Executive Overview & Key Research Findings (landing page aligned with final presentation)."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from common import (
    active_data_source_label,
    analysis_data,
    empty_state,
    format_date_id,
    has_uploaded_dataset,
    require_active_dataset,
    section_header,
    setup,
)
from sot import compute_correlations, correlation_strength_label
from ui_components import render_data_explorer
from views import stages

def _format_number(value: float, decimals: int = 1) -> str:
    """Format a finite number using Indonesian decimal and thousands separators."""
    if pd.isna(value):
        return "—"
    return f"{value:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def render() -> None:
    """Render the research overview: problem, objectives, KPIs, key findings, and data explorer."""
    setup(
        "Ringkasan Penelitian",
        "Pola tidur dan aktivitas dari catatan Samsung Health.",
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
    mean_min = float(sleep_df["sleep_duration_minutes"].mean()) if not sleep_df.empty else 0.0
    median_min = float(sleep_df["sleep_duration_minutes"].median()) if not sleep_df.empty else 0.0
    mean_steps = float(df["step_count"].mean()) if df["step_count"].notna().any() else float("nan")
    coverage_pct = (len(sleep_df) / len(df) * 100.0) if len(df) else 0.0
    pair_n, pearson_r, _spearman_rho = compute_correlations(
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
        f"Pada {pair_n} hari lengkap, langkah dan durasi tidur berhubungan "
        f"{correlation_strength_label(pearson_r)} (r = {_format_number(pearson_r, 2)}). "
        "Hubungan ini tidak menunjukkan sebab-akibat."
        if pearson_r is not None
        else f"Hubungan belum dapat dihitung ({pair_n} hari dengan data lengkap)."
    )

    period_label = (
        f"{format_date_id(df['date'].min())} – {format_date_id(df['date'].max())}"
    )
    st.markdown("### Analisis pola tidur dan aktivitas fisik")
    st.markdown(
        "Studi eksploratif atas catatan harian Samsung Health milik satu pengguna. "
        "Analisis menggambarkan pola tidur dan aktivitas, serta menguji nilai prediksi "
        "catatan hari sebelumnya."
    )
    st.caption(
        f"Periode {period_label} | {len(df)} hari | {len(sleep_df)} catatan tidur | "
        f"{missing_sleep} tanggal tanpa catatan tidur"
    )

    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        st.metric("Rata-rata tidur", f"{_format_number(mean_min, 0)} menit",
                  f"Median {_format_number(median_min, 0)} menit", delta_color="off", border=True)
    with k2:
        st.metric("Rata-rata langkah", f"{_format_number(mean_steps, 0)} langkah/hari", border=True)
    with k3:
        st.metric("Catatan tidur terisi", f"{coverage_pct:.1f}%",
                  f"{len(sleep_df)} dari {len(df)} hari", delta_color="off", border=True)

    # 3. Ringkasan temuan dihitung dari file aktif dan filter yang sama.
    section_header(
        "Temuan pada periode terpilih",
        f"Berdasarkan {source_label} pada periode terpilih.",
    )
    f1, f2 = st.columns(2, gap="medium")
    with f1:
        st.markdown("**Hari kerja dan akhir pekan**")
        st.write(schedule_summary)
    with f2:
        st.markdown("**Langkah dan durasi tidur**")
        st.write(correlation_summary)

    if not has_uploaded_dataset():
        benchmark = stages._load_model_results()
        model_rows = benchmark.get("metrics", [])
        if model_rows:
            best = min(model_rows, key=lambda row: row["Test MAE (menit)"])
            st.markdown("#### Uji prediksi")
            st.write(
                f"Audit data lolos. Evaluasi berurutan memakai {benchmark.get('train_samples', 0)} "
                f"hari latih dan {benchmark.get('test_samples', 0)} hari uji. "
                f"{best['Model']} mencatat MAE terendah: "
                f"**{_format_number(best['Test MAE (menit)'], 2)} menit** "
                f"(R2 {best['Test R2']:.3f}). Daya jelasnya rendah; rincian ada di "
                "halaman Data & Kesimpulan."
            )

    # 4. Unified Data Explorer (ONLY explorer in the entire app)
    with st.expander("Catatan harian dan unduhan", icon=":material/table_view:"):
        render_data_explorer(
            df,
            key_prefix="overview",
            title="Jelajahi catatan harian",
            description="Cari tanggal, pilih kolom, atau unduh CSV sesuai filter aktif.",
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
    st.caption("Waktu aktif merupakan konversi dari file sumber; satuannya belum diverifikasi.")
