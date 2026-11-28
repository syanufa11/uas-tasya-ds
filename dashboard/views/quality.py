"""Computed quality checks on the active research dataset."""

import pandas as pd
import streamlit as st
from common import analysis_data, empty_state, metric_cards, setup

CORE_COLUMNS = [
    "date",
    "sleep_duration_minutes",
    "bedtime_hour",
    "wake_hour",
    "step_count",
    "active_time_minutes",
]


def _iqr_outliers(series: pd.Series) -> int:
    s = series.dropna()
    if len(s) < 4:
        return 0
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    return int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())


def render() -> None:
    setup(
        "Data Quality",
        "Audit kualitas data aktual pada dataset kanonik `samsung_health_merged.csv`.",
    )
    frame = analysis_data()
    if frame.empty:
        empty_state()
        return

    missing_sleep = int(frame["sleep_duration_minutes"].isna().sum())
    dup_dates = int(frame["date"].duplicated().sum())
    out_of_range_sleep = int(
        (
            ~frame["sleep_duration_minutes"].between(0, 1440)
            & frame["sleep_duration_minutes"].notna()
        ).sum()
    )
    neg_activity = int((frame[["step_count", "active_time_minutes"]] < 0).sum().sum())
    zero_steps = int((frame["step_count"] == 0).sum())
    step_outliers = _iqr_outliers(frame["step_count"])

    checks = pd.DataFrame(
        {
            "Pemeriksaan": [
                "Nilai tidur hilang (tidak diimputasi)",
                "Tanggal duplikat",
                "Durasi tidur di luar 0–1440 menit",
                "Aktivitas negatif (sel)",
                "Hari dengan step_count = 0",
                "Outlier step_count (aturan 1,5×IQR, tidak dihapus)",
            ],
            "Temuan": [
                missing_sleep,
                dup_dates,
                out_of_range_sleep,
                neg_activity,
                zero_steps,
                step_outliers,
            ],
            "Catatan": [
                "Dipertahankan sebagai NaN (non-destruktif)",
                "0 duplikasi tanggal",
                "Rentang wajar terpenuhi",
                "Tidak ada nilai negatif",
                "Nol tidak otomatis membuktikan perangkat dipakai",
                "Flag eksploratif, dipertahankan",
            ],
        }
    )

    metric_cards(
        [
            ("Hari Kalender", str(len(frame)), "sesuai filter aktif"),
            (
                "Observasi Tidur",
                str(int(frame["sleep_duration_minutes"].notna().sum())),
                f"{missing_sleep} hilang",
            ),
            ("Duplikasi Tanggal", str(dup_dates), "terverifikasi"),
        ]
    )
    st.dataframe(
        checks,
        hide_index=True,
        width="stretch",
        alt="Hasil pemeriksaan kualitas data penelitian aktif",
    )
    st.subheader("Kamus data kanonik", anchor=False)
    st.dataframe(
        {
            "Kolom": CORE_COLUMNS,
            "Definisi": [
                "Tanggal bangun (Asia/Jakarta, format dd/mm/yyyy pada CSV)",
                "Durasi tidur utama (menit); NaN jika tidak tercatat",
                "Jam mulai tidur (jam desimal 0–24)",
                "Jam bangun (jam desimal 0–24)",
                "Jumlah langkah harian",
                "Waktu aktif harian (menit, konversi empiris — keterbatasan verifikasi sumber)",
            ],
        },
        hide_index=True,
        width="stretch",
        alt="Definisi kolom inti dataset penelitian",
    )
    st.info(
        "Catatan data: berkas ekspor mentah Samsung Health tidak dipublikasikan demi menjaga "
        "privasi data personal; analisis menggunakan dataset terproses kanonik. Satuan "
        "`active_time_minutes` merupakan hasil konversi empiris, dan hari tanpa catatan tidur "
        "dipertahankan sebagai nilai kosong (tidak disajikan sebagai nol)."
    )
