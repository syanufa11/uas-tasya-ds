"""Methodology page: CRISP-DM workflow, preprocessing, analysis methods, and limitations."""

import streamlit as st
from common import section_header, setup


def render() -> None:
    """Render Methodology page aligned with the final research."""
    setup(
        "Methodology",
        (
            "Kerangka CRISP-DM penelitian final: Descriptive Data Science & "
            "Exploratory Relationship Analysis pada data Samsung Health (N = 1)."
        ),
    )

    sections = [
        (
            "1. Pendekatan penelitian final",
            "Penelitian ini menggunakan pendekatan **Descriptive Data Science** dan "
            "**Exploratory Relationship Analysis** pada data pelacakan personal satu individu "
            "(N = 1) dari Samsung Health. Periode analisis utama adalah **1 Oktober 2025 – "
            "18 November 2026** (414 hari kalender; 413 observasi durasi tidur; 414 observasi "
            "aktivitas), dipisahkan secara eksplisit dari cakupan dataset penuh 740 hari "
            "(9 November 2024 – 18 November 2026).",
        ),
        (
            "2. Sumber data & integritas",
            "Sumber data kanonik adalah `data_processed/samsung_health_merged.csv` "
            "(740 baris × 12 kolom, 0 duplikasi tanggal) serta ringkasan tervalidasi pada "
            "`reports/focused_analysis/focused_analysis_summary.json`.",
        ),
        (
            "3. Preprocessing non-destruktif",
            "Nilai tidur hilang (1 hari pada periode utama: 2026-10-28; 321 hari pada dataset "
            "penuh) **tidak diimputasi** dan tidak disajikan sebagai nol. Sebanyak 16 outlier "
            "ekor atas aktivitas (aturan 1,5×IQR pada periode utama) ditandai secara eksploratif "
            "dan **tidak dihapus**.",
        ),
        (
            "4. Metode analisis & gate pemodelan",
            "Analisis meliputi statistik deskriptif (mean, SD, median, Q1, Q3, IQR), statistik "
            "sirkular jam tidur/bangun, perbandingan hari kerja vs akhir pekan, tren bulanan/"
            "kuartalan, serta korelasi Pearson & Spearman. Pemodelan regresi prediktif "
            "**ditangguhkan** berdasarkan pertimbangan validitas data dan klasterisasi K-Means "
            "**tidak dijalankan**.",
        ),
        (
            "5. Batasan penelitian",
            "Data berasal dari satu individu (N = 1) sehingga tidak dapat digeneralisasikan ke "
            "populasi maupun digunakan sebagai diagnosis klinis. Korelasi eksploratif tidak "
            "menyatakan sebab-akibat. Satuan `active_time_minutes` merupakan hasil konversi "
            "empiris, dan berkas ekspor mentah Samsung Health tidak dipublikasikan demi menjaga "
            "privasi data personal.",
        ),
    ]

    with st.grid(2, min_column_width=320, gap="medium"):
        for title, body in sections:
            with st.container(border=True):
                st.subheader(title, anchor=False)
                st.markdown(body)

    section_header("Arsitektur dashboard", icon=":material/architecture:")
    st.caption(
        "Dashboard dibangun dengan Streamlit + Plotly + Altair dan membaca langsung dataset "
        "kanonik `data_processed/samsung_health_merged.csv` serta ringkasan tervalidasi "
        "`reports/focused_analysis/focused_analysis_summary.json`."
    )
