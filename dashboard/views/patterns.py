"""Sleep Patterns page: duration distribution, sleep/wake timing, weekday vs weekend."""

import altair as alt
import pandas as pd
import streamlit as st
from charts import show_altair_chart
from common import (
    PALETTE,
    analysis_data,
    empty_state,
    section_header,
    setup,
)

from src.samsung_health.metrics import (
    WEEKDAY_ORDER,
    summarize_weekday_duration,
    summarize_weekday_vs_weekend,
)


def render() -> None:
    """Render sleep patterns page using validated research dataset."""
    setup(
        "Sleep Analytics",
        (
            "Distribusi durasi tidur, pola jam tidur–bangun, "
            "serta perbandingan hari kerja dan akhir pekan."
        ),
    )
    df = analysis_data()
    if df.empty or "sleep_duration_minutes" not in df.columns:
        empty_state("Tidak ada observasi durasi tidur valid pada periode yang dipilih.")
        return
    sleep_df = df.dropna(subset=["sleep_duration_minutes"]).copy()
    if sleep_df.empty:
        empty_state("Tidak ada observasi durasi tidur valid pada periode yang dipilih.")
        return

    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        section_header(
            "Distribusi durasi tidur",
            "Histogram durasi tidur (menit) dengan garis rata-rata.",
        )
        mean_val = float(sleep_df["sleep_duration_minutes"].mean())
        hist = (
            alt.Chart(sleep_df)
            .mark_bar(color=PALETTE["indigo"], cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X(
                    "sleep_duration_minutes:Q",
                    bin=alt.Bin(maxbins=16),
                    title="Durasi Tidur (menit)",
                ),
                y=alt.Y("count()", title="Jumlah Malam"),
                tooltip=[alt.Tooltip("count()", title="Jumlah Malam")],
            )
        )
        mean_rule = (
            alt.Chart(pd.DataFrame({"mean_m": [mean_val]}))
            .mark_rule(color=PALETTE["cyan_bright"], strokeDash=[5, 4], strokeWidth=2)
            .encode(x="mean_m:Q")
        )
        show_altair_chart(
            hist + mean_rule,
            "Histogram distribusi durasi tidur dengan garis rata-rata",
            height=270,
        )

    with c2, st.container(border=True):
        section_header(
            "Rata-rata durasi per hari",
            "Perbandingan rata-rata durasi tidur (jam) Senin hingga Minggu.",
        )
        weekday_summary = summarize_weekday_duration(sleep_df)
        show_altair_chart(
            alt.Chart(weekday_summary)
            .mark_bar(color=PALETTE["cyan"], cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
            .encode(
                x=alt.X("weekday:N", sort=WEEKDAY_ORDER, title="Hari"),
                y=alt.Y("duration_h:Q", title="Rata-rata (jam)"),
                tooltip=[
                    alt.Tooltip("weekday:N", title="Hari"),
                    alt.Tooltip("duration_h:Q", title="Rata-rata (jam)", format=".2f"),
                ],
            ),
            "Rata-rata durasi tidur per hari dalam seminggu",
            height=270,
        )

    c3, c4 = st.columns(2)
    with c3, st.container(border=True):
        section_header(
            "Pola jam tidur dan jam bangun",
            "Sebaran jam mulai tidur vs jam bangun (hari kerja vs akhir pekan).",
        )
        scatter_df = sleep_df.copy()
        scatter_df["kelompok"] = scatter_df["is_weekend"].map(
            {True: "Akhir Pekan", False: "Hari Kerja"}
        )
        show_altair_chart(
            alt.Chart(scatter_df)
            .mark_circle(size=55, opacity=0.75)
            .encode(
                x=alt.X(
                    "bed_hour:Q",
                    title="Jam Tidur (jam desimal)",
                    scale=alt.Scale(zero=False),
                ),
                y=alt.Y(
                    "wake_hour:Q",
                    title="Jam Bangun (jam desimal)",
                    scale=alt.Scale(zero=False),
                ),
                color=alt.Color(
                    "kelompok:N",
                    title="Kelompok",
                    scale=alt.Scale(
                        domain=["Hari Kerja", "Akhir Pekan"],
                        range=[PALETTE["indigo_soft"], PALETTE["cyan_bright"]],
                    ),
                ),
                tooltip=[
                    alt.Tooltip("date:T", title="Tanggal"),
                    alt.Tooltip("kelompok:N", title="Kelompok"),
                    alt.Tooltip("bed_hour:Q", title="Jam Tidur", format=".2f"),
                    alt.Tooltip("wake_hour:Q", title="Jam Bangun", format=".2f"),
                    alt.Tooltip("sleep_duration_minutes:Q", title="Durasi (menit)", format=".0f"),
                ],
            ),
            "Sebaran jam mulai tidur terhadap jam bangun menurut jenis hari",
            height=270,
        )

    with c4, st.container(border=True):
        section_header(
            "Perbandingan hari kerja vs akhir pekan",
            "Distribusi durasi tidur pada hari kerja dibandingkan akhir pekan.",
        )
        box_df = sleep_df.copy()
        box_df["kelompok"] = box_df["is_weekend"].map({True: "Akhir Pekan", False: "Hari Kerja"})
        show_altair_chart(
            alt.Chart(box_df)
            .mark_boxplot(extent="min-max", size=42)
            .encode(
                x=alt.X("kelompok:N", title=None),
                y=alt.Y(
                    "sleep_duration_minutes:Q",
                    title="Durasi Tidur (menit)",
                    scale=alt.Scale(zero=False),
                ),
                color=alt.Color(
                    "kelompok:N",
                    legend=None,
                    scale=alt.Scale(
                        domain=["Hari Kerja", "Akhir Pekan"],
                        range=[PALETTE["indigo"], PALETTE["cyan"]],
                    ),
                ),
            ),
            "Boxplot perbandingan durasi tidur hari kerja dan akhir pekan",
            height=270,
        )

    section_header("Ringkasan statistik hari kerja vs akhir pekan", icon=":material/analytics:")
    st.dataframe(
        summarize_weekday_vs_weekend(sleep_df),
        width="stretch",
        hide_index=True,
        alt="Tabel ringkasan statistik tidur hari kerja dibandingkan akhir pekan",
    )
    st.caption(
        "Catatan: Observasi dengan nilai tidur hilang tidak diimputasi menjadi nol. "
        "Tahapan tidur (REM/Deep), Sleep Score, dan Sleep Efficiency tidak tersedia pada dataset."
    )
