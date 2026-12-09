"""Executive Overview & Key Research Findings (landing page aligned with SERVER360 template)."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from common import (
    analysis_data,
    empty_state,
    has_uploaded_dataset,
    metric_cards,
    require_active_dataset,
    section_header,
    setup,
)
from sot import compute_correlations, correlation_strength_label
from ui_components import KPIItem, render_data_explorer

from views import stages


def _format_number(value: float, decimals: int = 1) -> str:
    if pd.isna(value):
        return "—"
    return f"{value:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def render() -> None:
    setup("Ringkasan Penelitian", "Ringkasan pola tidur, aktivitas fisik, dan evaluasi prediksi.")

    if not require_active_dataset():
        return

    df = analysis_data()
    if df.empty:
        empty_state("Data tidak tersedia untuk filter yang dipilih.")
        return

    sleep_df = df.dropna(subset=["sleep_duration_minutes"]).copy()
    mean_min = float(sleep_df["sleep_duration_minutes"].mean()) if not sleep_df.empty else 0.0
    median_min = float(sleep_df["sleep_duration_minutes"].median()) if not sleep_df.empty else 0.0
    mean_steps = float(df["step_count"].mean()) if df["step_count"].notna().any() else float("nan")
    coverage_pct = (len(sleep_df) / len(df) * 100.0) if len(df) else 0.0
    pair_n, pearson_r, _ = compute_correlations(df, "step_count", "sleep_duration_minutes")

    weekday = df[~df["is_weekend"].astype(bool)]
    weekend = df[df["is_weekend"].astype(bool)]
    sleep_diff = (weekend["sleep_duration_minutes"].mean() - weekday["sleep_duration_minutes"].mean()) if not weekday.empty and not weekend.empty else 0.0
    step_diff = (weekend["step_count"].mean() - weekday["step_count"].mean()) if not weekday.empty and not weekend.empty else 0.0

    sleep_series = sleep_df["sleep_duration_minutes"].dropna().tail(12).tolist()
    steps_series = df["step_count"].dropna().tail(12).tolist()
    active_series = df["active_time_minutes"].dropna().tail(12).tolist()
    mean_active = (
        float(df["active_time_minutes"].mean())
        if df["active_time_minutes"].notna().any()
        else float("nan")
    )

    hero_left, hero_right = st.columns([2, 1], gap="medium")
    with hero_left:
        st.html(
            f"""
            <div class="iq-card iq-bg-danger">
              <h4>Ringkasan Penelitian Tidur &amp; Aktivitas</h4>
              <p>
                Analisis pola tidur, langkah harian, dan waktu aktif berdasarkan
                <strong>{len(df)} hari</strong> observasi. Gunakan filter di sidebar
                untuk meninjau perubahan metrik secara langsung.
              </p>
            </div>
            """
        )
    with hero_right:
        steps_pct = min(100, int((mean_steps / 10000.0) * 100)) if not pd.isna(mean_steps) else 0
        st.html(
            f"""
            <div class="iq-card">
              <ul class="iq-suggestion-list">
                <li class="iq-suggestion-item">
                  <div class="iq-suggestion-left">
                    <div class="iq-avatar-55 iq-avatar-danger">TD</div>
                    <div class="iq-suggestion-meta">
                      <h5>Cakupan Tidur</h5>
                      <p>{len(sleep_df)} dari {len(df)} hari</p>
                    </div>
                  </div>
                  <div class="iq-progress-wrap">
                    <div class="iq-progress-track">
                      <div class="iq-progress-fill-danger" style="width: {coverage_pct:.0f}%;"></div>
                    </div>
                  </div>
                </li>
                <li class="iq-suggestion-item">
                  <div class="iq-suggestion-left">
                    <div class="iq-avatar-55 iq-avatar-primary">LK</div>
                    <div class="iq-suggestion-meta">
                      <h5>Target Langkah</h5>
                      <p>{_format_number(mean_steps, 0)} / 10.000</p>
                    </div>
                  </div>
                  <div class="iq-progress-wrap">
                    <div class="iq-progress-track">
                      <div class="iq-progress-fill-primary" style="width: {steps_pct}%;"></div>
                    </div>
                  </div>
                </li>
              </ul>
            </div>
            """
        )

    metric_cards([
        KPIItem(
            label="Rata-rata durasi tidur",
            value=f"{_format_number(mean_min, 0)} mnt",
            caption=f"Median {_format_number(median_min, 0)} mnt",
            chart_data=sleep_series,
            chart_type="area",
            accent="emerald",
            help_text="Rata-rata durasi tidur per hari dalam rentang filter aktif.",
        ),
        KPIItem(
            label="Rata-rata langkah harian",
            value=f"{_format_number(mean_steps, 0)}",
            caption="langkah per hari",
            chart_data=steps_series,
            chart_type="area",
            accent="cyan",
            help_text="Rata-rata jumlah langkah harian dalam rentang filter aktif.",
        ),
        KPIItem(
            label="Waktu aktif rata-rata",
            value=f"{_format_number(mean_active, 1)} mnt",
            caption="per hari",
            chart_data=active_series,
            chart_type="area",
            accent="blue",
            help_text="Rata-rata waktu aktif harian dalam rentang filter aktif.",
        ),
        KPIItem(
            label="Cakupan observasi tidur",
            value=f"{coverage_pct:.1f}%",
            caption=f"{len(sleep_df)} / {len(df)} hari",
            progress=coverage_pct / 100.0,
            help_text="Persentase hari dengan catatan durasi tidur yang tersedia.",
        ),
    ])

    section_header("Temuan utama", "Perbandingan hari kerja dan akhir pekan serta hubungan aktivitas dengan tidur.")
    f1, f2 = st.columns(2, gap="medium")
    with f1:
        with st.container(border=True):
            st.markdown("**Hari kerja dan akhir pekan**")
            st.write(f"Rata-rata catatan tidur akhir pekan {'lebih panjang' if sleep_diff>0 else 'lebih pendek'} {_format_number(abs(sleep_diff))} menit; jumlah langkahnya {'lebih banyak' if step_diff>0 else 'lebih sedikit'} {_format_number(abs(step_diff),0)} per hari. Perbedaan ini bersifat deskriptif.")
    with f2:
        with st.container(border=True):
            st.markdown("**Langkah dan durasi tidur**")
            st.write(f"Pada {pair_n} hari lengkap, langkah dan durasi tidur berhubungan {correlation_strength_label(pearson_r)} (r = {_format_number(pearson_r,2) if pearson_r is not None else '—'}). Hubungan ini tidak menunjukkan sebab-akibat.")

    if not has_uploaded_dataset():
        benchmark = stages._load_model_results()
        model_rows = benchmark.get("metrics", [])
        if model_rows:
            best = min(model_rows, key=lambda row: row["Test MAE (menit)"])
            with st.container(border=True):
                st.markdown("#### Uji prediksi")
                st.write(f"Audit data lolos. Evaluasi berurutan memakai {benchmark.get('train_samples',0)} hari latih dan {benchmark.get('test_samples',0)} hari uji. {best['Model']} mencatat MAE terendah: **{_format_number(best['Test MAE (menit)'],2)} menit** (R² {best['Test R2']:.3f}). Daya jelasnya rendah.")

    with st.expander("Catatan harian dan unduhan", icon=":material/table_view:"):
        render_data_explorer(
            df,
            key_prefix="overview",
            title="Jelajahi catatan harian",
            description="Cari tanggal, pilih kolom, atau unduh CSV sesuai filter aktif.",
            default_columns=["date","weekday","sleep_duration_minutes","bedtime_hour","wake_hour","step_count","active_time_minutes","is_weekend"],
            filename="samsung_health_filtered.csv",
            alt="Tabel eksplorasi dataset Samsung Health sesuai filter aktif",
        )
    st.caption("Waktu aktif merupakan konversi dari file sumber; satuannya belum diverifikasi.")
