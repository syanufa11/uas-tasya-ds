"""Exploratory same-day associations, never causal conclusions."""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from charts import show_chart
from common import (
    PALETTE,
    analysis_data,
    empty_state,
    load_focused_summary,
    metric_cards,
    section_header,
    setup,
)
from ui_components import render_callout, render_data_explorer


def _correlations(
    frame: pd.DataFrame, x_col: str, y_col: str
) -> tuple[int, float | None, float | None]:
    paired = frame[[x_col, y_col]].replace([np.inf, -np.inf], np.nan).dropna()
    if len(paired) < 3 or (paired.nunique() < 2).any():
        return len(paired), None, None
    pearson_r = float(paired[x_col].corr(paired[y_col], method="pearson"))
    spearman_rho = float(paired[x_col].rank().corr(paired[y_col].rank(), method="pearson"))
    return len(paired), pearson_r, spearman_rho


def render() -> None:
    setup(
        "Sleep & Activity Relationship",
        "Exploratory Relationship Analysis antara aktivitas fisik dan durasi tidur "
        "(bukan sebab-akibat).",
    )
    frame = analysis_data()
    if frame.empty:
        empty_state()
        return

    label = st.segmented_control(
        "Variabel aktivitas",
        options=["Langkah (step_count)", "Waktu aktif (active_time_minutes)*"],
        default="Langkah (step_count)",
        key="relationship_metric",
    ) or "Langkah (step_count)"
    column = "step_count" if label.startswith("Langkah") else "active_time_minutes"
    n, pearson_r, spearman_rho = _correlations(frame, column, "sleep_duration_minutes")
    metric_cards(
        [
            ("Pasangan lengkap", str(n), "observasi tidur & aktivitas"),
            (
                "Pearson r",
                "Tidak tersedia" if pearson_r is None else f"{pearson_r:.4f}",
                "asosiasi linear eksploratif",
            ),
            (
                "Spearman ρ",
                "Tidak tersedia" if spearman_rho is None else f"{spearman_rho:.4f}",
                "asosiasi monotonik eksploratif",
            ),
        ]
    )
    render_callout(
        "Korelasi bersifat deskriptif/eksploratif pada tanggal bangun yang sama dan "
        "**tidak menunjukkan hubungan sebab-akibat**. Perbedaan hari kerja vs akhir pekan "
        "serta faktor eksternal yang tidak tercatat dapat memengaruhi asosiasi.",
        title="Batasan interpretasi korelasi",
        kind="info",
    )
    if pearson_r is None:
        empty_state("Minimal 3 pasangan lengkap dengan variasi kedua variabel diperlukan.")

    paired_plot = frame.dropna(subset=[column, "sleep_duration_minutes"]).copy()
    paired_plot["Kelompok"] = paired_plot["is_weekend"].map(
        {True: "Akhir pekan", False: "Hari kerja"}
    )
    with st.container(border=True):
        section_header(
            "Sebaran aktivitas dan durasi tidur",
            "Warna membedakan observasi hari kerja dan akhir pekan.",
            icon=":material/scatter_plot:",
        )
        figure = px.scatter(
            paired_plot,
            x=column,
            y="sleep_duration_minutes",
            color="Kelompok",
            color_discrete_map={
                "Hari kerja": PALETTE["indigo_soft"],
                "Akhir pekan": PALETTE["cyan_bright"],
            },
            hover_data=["date"],
            labels={column: label, "sleep_duration_minutes": "Durasi tidur (menit)"},
        )
        figure.update_layout(hovermode="closest")
        show_chart(
            figure,
            "Sebaran aktivitas fisik dan durasi tidur; tanpa interpretasi kausal",
        )

    summary = load_focused_summary()
    if summary and "correlations_main_period" in summary:
        section_header(
            "Referensi korelasi tervalidasi (periode utama vs penuh)",
            icon=":material/compare_arrows:",
        )
        rows = []
        for period_label, key in (
            ("Periode Utama (414 hari)", "correlations_main_period"),
            ("Seluruh Dataset (740 hari)", "correlations_full_period"),
        ):
            for pair_data in summary.get(key, {}).values():
                rows.append(
                    {
                        "Periode": period_label,
                        "Pasangan Variabel": f"{pair_data['x']} vs {pair_data['y']}",
                        "n": pair_data["n"],
                        "Pearson r": pair_data["pearson_r"],
                        "Spearman ρ": pair_data["spearman_rho"],
                    }
                )
        st.dataframe(
            pd.DataFrame(rows),
            hide_index=True,
            width="stretch",
            alt="Referensi korelasi tervalidasi antara periode utama dan seluruh dataset",
        )

    st.caption(
        "*Catatan: Satuan `active_time_minutes` masih memiliki keterbatasan verifikasi sumber. "
        "`step_count` dan `active_time_minutes` sangat berkorelasi (r = 0,9968 pada periode utama)."
    )
    render_data_explorer(
        paired_plot,
        key_prefix="relationship",
        title="Pasangan observasi tidur & aktivitas",
        description="Baris dengan nilai lengkap untuk kedua variabel.",
        default_columns=["date", "weekday", column, "sleep_duration_minutes", "is_weekend"],
        filename="samsung_health_relationship_paired.csv",
        alt="Pasangan observasi aktivitas dan durasi tidur",
    )
