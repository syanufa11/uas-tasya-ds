"""Executive Overview & 10-Stage Data Science Roadmap (Single Source of Truth landing page)."""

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
    has_active_real_data,
    metric_cards,
    section_header,
    setup,
)
from sot import RESEARCH_TITLE, STAGE_REGISTRY
from ui_components import (
    KPIItem,
    render_alert,
    render_data_explorer,
    render_data_table,
    render_info_card,
)

from src.samsung_health.metrics import compute_sleep_overview_kpis


def render() -> None:
    """Render the deduplicated Executive Overview, 10-Stage Roadmap, and unified Data Explorer."""
    setup(
        RESEARCH_TITLE,
        "Ringkasan eksekutif, peta 10 tahapan Data Science, metadata dataset kanonik, "
        "dan satu-satunya eksplorasi data terfilter.",
    )

    source_label = active_data_source_label()
    if not has_active_real_data():
        render_alert(
            "Deployment ini berjalan pada **Synthetic Fallback** karena berkas lokal "
            "`data_processed/samsung_health_merged.csv` bersifat privat. Upload berkas CSV "
            "melalui panel **Sumber data (CSV)** di sidebar untuk menampilkan data asli secara "
            "dinamis di sesi ini.",
            title="Mode Data Aktif: Synthetic Fallback",
            kind="warning",
            icon=":material/info:",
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

    # 1. Hero KPI Row (Single Source of Truth summary — not duplicated verbatim on stage pages)
    metric_cards(
        [
            KPIItem(
                label="Rata-rata durasi tidur",
                value=f"{mean_min:.1f} mnt" if not sleep_df.empty else "—",
                caption=f"{kpis['avg_duration_h']:.2f} jam · median {median_min:.0f} mnt",
                chart_data=sleep_df["sleep_duration_minutes"].tail(30).tolist() or None,
                chart_type="area",
                help_text="Rata-rata durasi tidur utama pada hari dengan catatan tidur valid.",
            ),
            KPIItem(
                label="Rata-rata langkah",
                value=f"{mean_steps:,.0f}",
                caption=f"langkah/hari (n={int(df['step_count'].notna().sum())})",
                chart_data=df["step_count"].dropna().tail(30).tolist() or None,
                chart_type="bar",
                help_text="Rata-rata jumlah langkah harian pada periode filter aktif.",
            ),
            KPIItem(
                label="Rata-rata active time",
                value=f"{mean_active:.1f} mnt",
                caption="konversi empiris*",
                chart_data=df["active_time_minutes"].dropna().tail(30).tolist() or None,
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

    # 2. Single Source of Truth Dataset & Sync Metadata Panel
    snap = get_data_snapshot()
    last_sync = st.session_state.get("last_data_refresh_at", snap.checked_at)
    render_info_card(
        "Informasi dataset & status pembaruan (Single Source of Truth)",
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

    # 3. 10-Stage Academic Roadmap Table
    section_header(
        "Peta 10 Tahapan Data Science (Sesuai Struktur Dosen)",
        "Gunakan navigasi sidebar untuk membuka detail setiap tahap (1.1 – 10.2). "
        "Statistik deskriptif dan visualisasi lengkap berada pada Tahap 3 (Menelaah Data).",
        icon=":material/map:",
    )
    roadmap_rows = [
        {
            "Tahap": s.title,
            "Sub-tahapan": " · ".join(s.substages),
            "Status": s.status,
            "Ringkasan": s.summary,
        }
        for s in STAGE_REGISTRY
    ]
    render_data_table(
        pd.DataFrame(roadmap_rows),
        alt="Peta status 10 tahapan Data Science Sleep Insights",
    )

    # 4. Unified Data Explorer (ONLY explorer in the entire app — removes 3 duplicate explorers)
    render_data_explorer(
        df,
        key_prefix="overview",
        title="Eksplorasi dataset terfilter (Terpusat)",
        description=(
            "Satu-satunya tabel eksplorasi records harian untuk menghindari duplikasi "
            "antarhalaman. Cari tanggal/hari tertentu, pilih kolom, atau unduh CSV."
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
        "*Catatan: Satuan `active_time_minutes` merupakan hasil konversi empiris dan masih "
        "memiliki keterbatasan verifikasi sumber mentah Samsung Health."
    )
