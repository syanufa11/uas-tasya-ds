"""Computed quality checks on the active research dataset."""

import pandas as pd
from common import analysis_data, empty_state, metric_cards, section_header, setup
from components import render_alert, render_data_table
from sot import CANONICAL_DATA_DICTIONARY, compute_quality_audit


def render() -> None:
    setup(
        "Data Quality",
        "Audit kualitas data aktual pada dataset kanonik `samsung_health_merged.csv`.",
    )
    frame = analysis_data()
    if frame.empty:
        empty_state()
        return

    counts, checks = compute_quality_audit(frame)

    metric_cards(
        [
            ("Hari kalender", str(counts["total_days"]), "sesuai filter aktif"),
            ("Observasi tidur", str(counts["valid_sleep"]), f"{counts['missing_sleep']} hilang"),
            ("Duplikasi tanggal", str(counts["dup_dates"]), "terverifikasi"),
            ("Outlier langkah", str(counts["step_outliers"]), "aturan 1,5×IQR"),
        ]
    )
    section_header(
        "Hasil audit kualitas data",
        "Pemeriksaan otomatis pada observasi sesuai filter aktif.",
        icon=":material/fact_check:",
    )
    render_data_table(
        checks,
        alt="Hasil pemeriksaan kualitas data penelitian aktif",
    )
    section_header("Kamus data kanonik", icon=":material/dictionary:")
    render_data_table(
        pd.DataFrame(CANONICAL_DATA_DICTIONARY),
        alt="Definisi kolom inti dataset penelitian",
    )
    render_alert(
        "Berkas ekspor mentah Samsung Health tidak dipublikasikan demi menjaga "
        "privasi data personal; analisis menggunakan dataset terproses kanonik. Satuan "
        "`active_time_minutes` merupakan hasil konversi empiris, dan hari tanpa catatan tidur "
        "dipertahankan sebagai nilai kosong (tidak disajikan sebagai nol).",
        title="Catatan privasi & integritas data",
        kind="info",
    )
