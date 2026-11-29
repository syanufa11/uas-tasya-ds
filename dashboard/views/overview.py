"""Executive Overview & Key Research Findings (landing page aligned with final presentation)."""

from __future__ import annotations

import streamlit as st
from common import (
    active_data_source_label,
    analysis_data,
    empty_state,
    format_date_id,
    format_datetime_id,
    get_data_snapshot,
    load_focused_summary,
    metric_cards,
    require_active_dataset,
    section_header,
    setup,
)
from sot import CANONICAL_AUDIT_FACTS, RESEARCH_TITLE
from ui_components import (
    KPIItem,
    render_callout,
    render_content_panel,
    render_data_explorer,
    render_info_card,
    render_insight_panel,
)

from src.samsung_health.metrics import compute_sleep_overview_kpis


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
    kpis = compute_sleep_overview_kpis(sleep_df)

    mean_min = float(sleep_df["sleep_duration_minutes"].mean()) if not sleep_df.empty else 0.0
    median_min = float(sleep_df["sleep_duration_minutes"].median()) if not sleep_df.empty else 0.0
    mean_steps = float(df["step_count"].mean())
    mean_active = float(df["active_time_minutes"].mean())
    coverage_pct = (len(sleep_df) / len(df) * 100.0) if len(df) else 0.0

    # 1. Hero KPI Row (Single Source of Truth summary)
    metric_cards(
        [
            KPIItem(
                label="Rata-rata durasi tidur",
                value=f"{mean_min:.1f}" if not sleep_df.empty else "—",
                unit="mnt" if not sleep_df.empty else "",
                caption=f"{kpis['avg_duration_h']:.2f} jam · median {median_min:.0f} mnt",
                chart_data=sleep_df["sleep_duration_minutes"].tail(30).tolist() or None,
                chart_type="area",
                accent="cyan",
                help_text="Rata-rata durasi tidur utama pada hari dengan catatan tidur valid.",
            ),
            KPIItem(
                label="Rata-rata langkah harian",
                value=f"{mean_steps:,.0f}",
                caption=f"langkah/hari (n={int(df['step_count'].notna().sum())})",
                chart_data=df["step_count"].dropna().tail(30).tolist() or None,
                chart_type="bar",
                accent="purple",
                help_text="Rata-rata jumlah langkah harian pada periode filter aktif.",
            ),
            KPIItem(
                label="Rata-rata waktu aktif",
                value=f"{mean_active:.1f}",
                unit="mnt",
                caption="konversi empiris*",
                chart_data=df["active_time_minutes"].dropna().tail(30).tolist() or None,
                chart_type="line",
                accent="emerald",
                help_text=(
                    "Rata-rata waktu aktif harian (hasil konversi empiris active_time / 60000)."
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
                "aktivitas fisik dan tidur, tetapi belum langsung memudahkan pengguna melihat "
                "pola aktivitas dan kebiasaan tidur dari waktu ke waktu dalam satu tampilan.\n\n"
                "**Pendekatan Penelitian:** Proyek ini menyusun dataset terstruktur dari ekspor "
                "Samsung Health (satu pengguna, N = 1), melakukan analisis pola secara "
                "**deskriptif dan eksploratif** (bukan kausal), serta menguji benchmark "
                "regresi terawasi untuk memprediksi durasi tidur secara kronologis."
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
                f"dan aktivitas menjadi tabel harian ({CANONICAL_AUDIT_FACTS['full_rows']} hari × "
                f"{CANONICAL_AUDIT_FACTS['full_cols']} kolom).\n"
                "2. **Analisis Pola Tidur & Aktivitas:** Mengidentifikasi distribusi, ritme "
                "jadwal tidur/bangun, perbedaan hari kerja vs akhir pekan, serta tren waktu.\n"
                "3. **Evaluasi Hubungan & Benchmark Model:** Menguji asosiasi aktivitas–tidur "
                "serta membandingkan `Dummy`, `Linear Regression`, dan `Random Forest`.\n"
                "4. **Dashboard Interaktif:** Menyajikan temuan secara komunikatif dan mudah "
                "dieksplorasi tanpa harus membaca kode notebook."
            )

    # 3. Ringkasan Temuan Utama (Verified from focused_analysis_summary.json & model_results.json)
    summary = load_focused_summary()
    corr_main = summary.get("correlations_main_period", {}).get(
        "step_count__sleep_duration_minutes", {}
    )
    r_val = corr_main.get("pearson_r", -0.1353)
    rho_val = corr_main.get("spearman_rho", -0.1806)

    section_header(
        "Temuan Utama Penelitian (Periode Utama: 1 Okt 2025 – 18 Nov 2026)",
        "Ringkasan hasil aktual yang diverifikasi dari dataset kanonik. Gunakan menu di "
        "sidebar untuk melihat grafik detail pada setiap topik.",
        icon=":material/auto_awesome:",
    )
    f1, f2 = st.columns(2, gap="medium")
    with f1:
        render_insight_panel(
            "Pola Tidur & Aktivitas Fisik",
            [
                "**Durasi Tidur:** Rata-rata :blue[**407,1 menit**] (~6,79 jam; "
                "median 420 menit / 7 jam) pada 413 malam valid. Tidur akhir pekan "
                "lebih panjang (:blue[**427,8 mnt**]) dibanding hari kerja "
                "(**398,9 mnt**), dengan jam bangun bergeser dari ~05:56 ke ~07:07.",
                "**Aktivitas Fisik:** Rata-rata :blue[**1.874 langkah/hari**] "
                "(median 1.694; waktu aktif 20,0 menit*) dengan sebaran condong kanan "
                "(*right-skewed*). Aktivitas hari kerja (:blue[**2.058 langkah**]) "
                "lebih tinggi dibanding akhir pekan (**1.415 langkah**).",
            ],
            icon=":material/bedtime:",
            accent="cyan",
        )
    with f2:
        render_insight_panel(
            "Hubungan & Benchmark Prediksi Tidur",
            [
                "**Asosiasi Non-Kausal:** Korelasi langkah dengan durasi tidur pada hari yang "
                f"sama bersifat :violet[**lemah negatif**] (Pearson r = **{r_val:.4f}**, "
                f"Spearman ρ = **{rho_val:.4f}**). Pola ini tidak membuktikan hubungan "
                "sebab-akibat dan berpotensi dipengaruhi perbedaan jadwal hari kerja vs akhir "
                "pekan.",
                "**Benchmark Regresi Kronologis:** Pada 419 observasi valid (335 latih / 84 uji), "
                "`LinearRegression` meraih hasil terbaik (**Test MAE 72,28 mnt, R² = 0,0859**) "
                "dibanding `RandomForestRegressor` (R² = 0,0108) dan `DummyRegressor` "
                "(R² = -0,0355). Daya prediksi yang rendah menegaskan bahwa fokus utama proyek "
                "tetap pada **analisis pola**.",
            ],
            icon=":material/query_stats:",
            accent="purple",
        )

    render_callout(
        "Penelitian ini menggunakan data personal satu pengguna (**N = 1**) dan seluruh "
        "temuan asosiasi bersifat **deskriptif/eksploratif, bukan kausal**. Tahapan teknis "
        "pengerjaan lengkap terdokumentasi pada notebook "
        "(`notebooks/samsung_health_modeling.ipynb`).",
        title="Ruang Lingkup & Prinsip Interpretasi",
        kind="info",
    )

    # 4. Single Source of Truth Dataset & Sync Metadata Panel
    snap = get_data_snapshot()
    last_sync = st.session_state.get("last_data_refresh_at", snap.checked_at)
    render_info_card(
        "Informasi dataset aktif & status sinkronisasi",
        items=[
            (
                "Periode aktif",
                f"{format_date_id(df['date'].min())} – {format_date_id(df['date'].max())}",
            ),
            ("Hari tercatat", f"{len(df)} hari ({len(sleep_df)} tidur valid)"),
            ("Sumber aktif", source_label),
            ("Sinkron terakhir", format_datetime_id(last_sync)),
        ],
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
        "*Catatan: Satuan `active_time_minutes` merupakan hasil konversi empiris "
        "(`active_time / 60000`) dan masih memiliki keterbatasan verifikasi sumber mentah "
        "Samsung Health."
    )
