"""Executive Overview & Key Research Findings (landing page aligned with final presentation)."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from common import (
    active_data_source_label,
    analysis_data,
    empty_state,
    format_date_id,
    format_datetime_id,
    get_data_snapshot,
    has_uploaded_dataset,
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
    render_content_panel,
    render_data_explorer,
    render_info_card,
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
        "Dashboard hasil penelitian UAS Data Science — menyajikan pola tidur, aktivitas fisik, "
        "hubungan keduanya, kualitas data, serta benchmark regresi kronologis secara ringkas.",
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
    mean_active = (
        float(df["active_time_minutes"].mean())
        if df["active_time_minutes"].notna().any()
        else float("nan")
    )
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

    sleep_summary = (
        f"Rata-rata durasi tidur **{_format_number(mean_min)} menit** "
        f"(median {_format_number(median_min, 0)} menit; n={len(sleep_df)} hari valid)."
        if not sleep_df.empty
        else "Durasi tidur belum memiliki observasi valid pada rentang ini."
    )
    step_summary = (
        f"Rata-rata **{_format_number(mean_steps, 0)} langkah/hari** "
        f"(n={int(df['step_count'].notna().sum())})."
        if pd.notna(mean_steps)
        else "Jumlah langkah tidak tersedia pada rentang ini."
    )
    if weekday_group is not None and weekend_group is not None:
        sleep_difference = weekend_group["sleep_mean"] - weekday_group["sleep_mean"]
        step_difference = weekend_group["step_mean"] - weekday_group["step_mean"]
        schedule_summary = (
            f"Rata-rata tidur akhir pekan vs hari kerja berbeda "
            f"{_format_number(abs(sleep_difference))} menit; selisih langkah "
            f"{_format_number(abs(step_difference), 0)} langkah/hari."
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
                chart_data=sleep_df["sleep_duration_minutes"].tail(30).tolist() or None,
                chart_type="area",
                accent="cyan",
                help_text=(
                    "Rata-rata nilai sleep_duration_minutes pada baris dengan data valid."
                ),
            ),
            KPIItem(
                label="Rata-rata langkah harian",
                value=_format_number(mean_steps, 0),
                caption=f"langkah/hari (n={int(df['step_count'].notna().sum())})",
                chart_data=df["step_count"].dropna().tail(30).tolist() or None,
                chart_type="bar",
                accent="purple",
                help_text="Rata-rata jumlah langkah harian pada periode filter aktif.",
            ),
            KPIItem(
                label="Rata-rata waktu aktif",
                value=_format_number(mean_active),
                caption="satuan mengikuti file sumber",
                chart_data=df["active_time_minutes"].dropna().tail(30).tolist() or None,
                chart_type="line",
                accent="emerald",
                help_text=(
                    "Rata-rata nilai active_time_minutes; definisi dan satuan mengikuti sumber."
                ),
            ),
            KPIItem(
                label="Cakupan observasi tidur",
                value=f"{coverage_pct:.1f}%",
                caption=f"{len(sleep_df)} / {len(df)} hari ({missing_sleep} hilang)",
                help_text="Proporsi hari kalender dengan catatan tidur valid (tanpa imputasi).",
                progress=coverage_pct / 100.0,
                accent="cyan",
            ),
        ]
    )

    # 2. Latar Belakang, Permasalahan & Tujuan Penelitian (Aligned with PPT Slides 3–4)
    col_bg, col_obj = st.columns(2, gap="medium")
    with col_bg:
        with render_content_panel(
            "Latar Belakang & Permasalahan",
            icon=":material/help_outline:",
            accent="blue",
            height="stretch",
        ):
            st.markdown(
                "**Masalah Utama:** Catatan harian Samsung Health menyimpan banyak detail "
                "aktivitas fisik dan tidur. Dashboard menghitung ringkasan dari file aktif "
                "agar pola pada rentang data yang dipilih mudah ditelaah.\n\n"
                "**Pendekatan:** Statistik bersifat deskriptif/eksploratif. Definisi dan satuan "
                "variabel mengikuti file sumber; asosiasi yang ditampilkan bukan bukti kausal."
            )
    with col_obj:
        with render_content_panel(
            "Tujuan Penelitian",
            icon=":material/flag:",
            accent="purple",
            height="stretch",
        ):
            st.markdown(
                "1. **Dataset Terstruktur:** Membersihkan dan mengintegrasikan catatan tidur "
                f"dan aktivitas menjadi tabel harian ({len(df)} baris × {len(df.columns)} kolom "
                "pada filter aktif).\n"
                "2. **Analisis Pola Tidur & Aktivitas:** Mengidentifikasi distribusi, ritme "
                "jadwal tidur/bangun, perbedaan hari kerja vs akhir pekan, serta tren waktu.\n"
                "3. **Evaluasi Hubungan & Benchmark Model:** Menguji asosiasi aktivitas–tidur "
                "serta membandingkan `Dummy`, `Linear Regression`, dan `Random Forest`.\n"
                "4. **Dashboard Interaktif:** Menyajikan temuan secara komunikatif dan mudah "
                "dieksplorasi tanpa harus membaca kode notebook."
            )

    # 3. Ringkasan temuan dihitung dari file aktif dan filter yang sama.
    period_label = (
        f"{format_date_id(df['date'].min())} – {format_date_id(df['date'].max())}"
    )
    section_header(
        f"Temuan Utama · {period_label}",
        f"Ringkasan dihitung dari {source_label} ({len(df)} baris setelah filter).",
        icon=":material/auto_awesome:",
    )
    f1, f2 = st.columns(2, gap="medium")
    with f1:
        render_insight_panel(
            "Pola Tidur & Aktivitas Fisik",
            [
                sleep_summary,
                step_summary,
                schedule_summary,
                (
                    f"Rata-rata `active_time_minutes` **{_format_number(mean_active)}** "
                    "pada baris dengan nilai valid."
                    if pd.notna(mean_active)
                    else "Waktu aktif tidak tersedia pada rentang ini."
                ),
            ],
            icon=":material/bedtime:",
            accent="cyan",
        )
    with f2:
        render_insight_panel(
            "Hubungan & Benchmark Prediksi Tidur",
            [
                "**Asosiasi Non-Kausal:** Korelasi langkah dengan durasi tidur pada hari yang "
                f"sama: {correlation_summary} Hasil ini tidak membuktikan hubungan sebab-akibat.",
                "Benchmark model, jika kontrak fitur dan jumlah label pada file aktif memadai, "
                "ditampilkan pada halaman **Benchmark Model & Kesimpulan**.",
            ],
            icon=":material/query_stats:",
            accent="purple",
        )

    render_callout(
        "Semua angka di halaman ini mengikuti file dan filter aktif. Nilai hilang tidak "
        "diimputasi untuk ringkasan deskriptif. Satuan, cakupan waktu, dan jumlah subjek "
        "mengikuti metadata file yang diunggah; dashboard tidak mengasumsikannya.",
        title="Sumber Data & Batas Interpretasi",
        kind="info",
    )

    # 4. Single Source of Truth Dataset & Sync Metadata Panel
    info_items = [
        (
            "Periode aktif",
            f"{format_date_id(df['date'].min())} – {format_date_id(df['date'].max())}",
        ),
        ("Hari tercatat", f"{len(df)} hari ({len(sleep_df)} tidur valid)"),
        ("Sumber aktif", source_label),
    ]
    if has_uploaded_dataset():
        render_info_card(
            "Dataset yang digunakan",
            items=info_items,
            status_badge=("CSV upload aktif", "green", ":material/upload_file:"),
            icon=":material/database:",
        )
    else:
        snap = get_data_snapshot()
        last_sync = st.session_state.get("last_data_refresh_at", snap.checked_at)
        render_info_card(
            "Informasi dataset aktif & status sinkronisasi",
            items=info_items + [("Sinkron terakhir", format_datetime_id(last_sync))],
            status_badge=("Real-time aktif", "green", ":material/sync:")
            if st.session_state.get("auto_refresh_enabled", True)
            else ("Manual", "gray", ":material/pause_circle:"),
            icon=":material/database:",
        )

    # 5. Unified Data Explorer (ONLY explorer in the entire app)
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

    st.caption(
        "Satuan dan definisi `active_time_minutes` mengikuti file sumber dan belum "
        "diverifikasi oleh dashboard."
    )
