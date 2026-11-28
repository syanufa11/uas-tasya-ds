"""Model Evaluation page: accurate BLOCKED status and readiness gate."""

import streamlit as st
from common import metric_cards, setup


def render() -> None:
    """Present accurate BLOCKED modeling gate status matching final research."""
    setup(
        "Model Evaluation",
        "Status gate pemodelan prediktif & clustering sesuai audit penelitian final.",
    )
    metric_cards(
        [
            ("Status Regresi", "BLOCKED", "fail-closed readiness gate"),
            ("effective_training_samples", "0", "train = 0 · test = 0"),
            ("K-Means Clustering", "TIDAK DIJALANKAN", "tidak ada cluster / silhouette"),
        ]
    )
    st.error(
        "**Status Pemodelan: BLOCKED (`effective_training_samples = 0`).** "
        "Tidak ada model regresi yang dilatih, tidak ada prediksi durasi tidur yang tersedia, "
        "dan tidak ada evaluasi MAE, RMSE, R², maupun silhouette score yang dijalankan."
    )
    st.subheader("4 Blocker Kontrak Data (`src/modeling/readiness.py`)", anchor=False)
    st.markdown(
        "\n1. **Batas hari aktivitas UTC/Asia-Jakarta** belum terkonfirmasi pada sumber mentah.\n"
        "2. **Satuan `active_time_minutes`** masih merupakan konversi empiris "
        "(belum terverifikasi terhadap ekspor mentah).\n"
        "3. **Konversi timestamp tidur dari UTC** belum dikonfirmasi pada histori aplikasi.\n"
        "4. **Seleksi sesi tidur retrospektif** pada CSV harian memilih sesi terpanjang "
        "per tanggal bangun, belum mewakili target sesi tidur berikutnya secara prospektif.\n"
        "        "
    )
    st.subheader("Rancangan Model (Belum Dilatih)", anchor=False)
    st.table(
        {
            "Model": ["DummyRegressor (median)", "LinearRegression", "RandomForestRegressor"],
            "Status": ["BLOCKED (Belum dilatih)"] * 3,
            "MAE (menit)": ["—"] * 3,
            "RMSE (menit)": ["—"] * 3,
            "R²": ["—"] * 3,
        }
    )
    st.info(
        "Actual vs Predicted, residual, feature importance, dan clustering K-Means tidak "
        "tersedia karena pelatihan ditahan secara sadar oleh gate validasi (`require_ready`). "
        "Penelitian final berfokus pada **Descriptive Data Science** dan "
        "**Exploratory Relationship Analysis**."
    )
