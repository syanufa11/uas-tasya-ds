"""Model Evaluation page: academic rationale for deferring predictive modeling."""

import streamlit as st
from common import metric_cards, section_header, setup
from components import render_alert, render_content_panel, render_data_table


def render() -> None:
    """Present methodological status of predictive modeling and clustering."""
    setup(
        "Model Evaluation",
        "Evaluasi kelayakan pemodelan prediktif dan klasterisasi sesuai "
        "ruang lingkup penelitian final.",
    )
    metric_cards(
        [
            ("Pemodelan regresi", "Ditangguhkan", "menunggu validasi kontrak data"),
            ("Sampel pelatihan", "0", "belum memenuhi syarat inferensi"),
            ("Klasterisasi K-Means", "Tidak dijalankan", "fokus analisis deskriptif"),
        ]
    )
    render_alert(
        "Pelatihan model regresi prediktif maupun klasterisasi K-Means tidak dijalankan pada "
        "tahap ini, sehingga metrik evaluasi (MAE, RMSE, R², dan silhouette score) serta grafik "
        "*Actual vs Predicted*, residual, dan *feature importance* belum disajikan. Keputusan ini "
        "diambil secara metodologis agar hasil penelitian tetap sahih secara ilmiah dan berfokus "
        "pada **Descriptive Data Science** serta **Exploratory Relationship Analysis**.",
        title="Ruang lingkup penelitian final",
        kind="info",
        icon=":material/science:",
    )
    with render_content_panel(
        "Pertimbangan metodologis penangguhan pemodelan",
        icon=":material/rule:",
    ):
        st.markdown(
            "1. **Penyelarasan batas hari aktivitas (UTC vs Asia/Jakarta):** batas pergantian "
            "hari pada catatan aktivitas harian memerlukan konfirmasi lebih lanjut agar tidak "
            "menimbulkan kebocoran waktu (*temporal leakage*) terhadap sesi tidur.\n"
            "2. **Verifikasi satuan waktu aktif (`active_time_minutes`):** nilai yang digunakan "
            "masih merupakan konversi empiris sehingga belum layak dijadikan fitur utama model "
            "prediktif.\n"
            "3. **Konfirmasi zona waktu tidur:** konversi cap waktu tidur dari UTC ke waktu lokal "
            "perlu dipastikan konsistensinya di seluruh rentang historis.\n"
            "4. **Definisi target sesi tidur prospektif:** agregasi harian saat ini memilih sesi "
            "tidur terpanjang per tanggal bangun secara retrospektif, belum merepresentasikan "
            "target sesi tidur berikutnya secara prospektif."
        )
    section_header(
        "Rancangan model kandidat (untuk pengembangan lanjutan)",
        icon=":material/model_training:",
    )
    render_data_table(
        {
            "Model": ["DummyRegressor (median)", "LinearRegression", "RandomForestRegressor"],
            "Status": ["Ditangguhkan"] * 3,
            "MAE (menit)": ["—"] * 3,
            "RMSE (menit)": ["—"] * 3,
            "R²": ["—"] * 3,
        },
        alt="Rancangan model kandidat untuk pengembangan lanjutan",
    )
