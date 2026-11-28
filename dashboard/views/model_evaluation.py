"""Model Evaluation page: academic rationale for deferring predictive modeling."""

import streamlit as st
from common import metric_cards, setup


def render() -> None:
    """Present methodological status of predictive modeling and clustering."""
    setup(
        "Model Evaluation",
        "Evaluasi kelayakan pemodelan prediktif dan klasterisasi sesuai "
        "ruang lingkup penelitian final.",
    )
    metric_cards(
        [
            ("Pemodelan Regresi", "Ditangguhkan", "menunggu validasi kontrak data"),
            ("Sampel Pelatihan", "0", "belum memenuhi syarat inferensi"),
            ("Klasterisasi K-Means", "Tidak Dijalankan", "fokus analisis deskriptif"),
        ]
    )
    st.info(
        "**Ruang Lingkup Penelitian Final:** Pelatihan model regresi prediktif maupun "
        "klasterisasi K-Means tidak dijalankan pada tahap ini, sehingga metrik evaluasi "
        "(MAE, RMSE, R², dan silhouette score) serta grafik *Actual vs Predicted*, residual, "
        "dan *feature importance* belum disajikan. Keputusan ini diambil secara metodologis "
        "agar hasil penelitian tetap sahih secara ilmiah dan berfokus pada **Descriptive Data "
        "Science** serta **Exploratory Relationship Analysis**."
    )
    st.subheader("Pertimbangan Metodologis Penangguhan Pemodelan", anchor=False)
    st.markdown(
        "\n1. **Penyelarasan batas hari aktivitas (UTC vs Asia/Jakarta):** batas pergantian "
        "hari pada catatan aktivitas harian memerlukan konfirmasi lebih lanjut agar tidak "
        "menimbulkan kebocoran waktu (*temporal leakage*) terhadap sesi tidur.\n"
        "2. **Verifikasi satuan waktu aktif (`active_time_minutes`):** nilai yang digunakan "
        "masih merupakan konversi empiris sehingga belum layak dijadikan fitur utama model "
        "prediktif.\n"
        "3. **Konfirmasi zona waktu tidur:** konversi cap waktu tidur dari UTC ke waktu lokal "
        "perlu dipastikan konsistensinya di seluruh rentang historis.\n"
        "4. **Definisi target sesi tidur prospektif:** agregasi harian saat ini memilih sesi "
        "tidur terpanjang per tanggal bangun secara retrospektif, belum merepresentasikan "
        "target sesi tidur berikutnya secara prospektif.\n"
    )
    st.subheader("Rancangan Model Kandidat (Untuk Pengembangan Lanjutan)", anchor=False)
    st.table(
        {
            "Model": ["DummyRegressor (median)", "LinearRegression", "RandomForestRegressor"],
            "Status": ["Ditangguhkan"] * 3,
            "MAE (menit)": ["—"] * 3,
            "RMSE (menit)": ["—"] * 3,
            "R²": ["—"] * 3,
        }
    )
