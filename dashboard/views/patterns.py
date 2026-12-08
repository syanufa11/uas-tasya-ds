"""Sleep Patterns helper view: duration distribution, sleep/wake timing, weekday vs weekend."""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st
from charts import show_altair_chart
from common import (
    PALETTE,
    analysis_data,
    empty_state,
    section_header,
)
from ui_components import (
    render_callout,
    render_data_table,
    render_toggle,
)

from src.samsung_health.metrics import (
    WEEKDAY_ORDER,
    summarize_weekday_duration,
    summarize_weekday_vs_weekend,
)

RECOMMENDED_SLEEP_MIN = 420.0
RECOMMENDED_SLEEP_H = 7.0


def render(
    df: pd.DataFrame | None = None,
    *,
    embedded: bool = True,
    show_ref: bool | None = None,
) -> None:
    """Render sleep patterns section embedded within Stage 3."""
    _ = embedded
    frame = analysis_data() if df is None else df
    if frame.empty or "sleep_duration_minutes" not in frame.columns:
        empty_state("Tidak ada observasi durasi tidur valid pada periode yang dipilih.")
        return
    sleep_df = frame.dropna(subset=["sleep_duration_minutes"]).copy()
    if sleep_df.empty:
        empty_state("Tidak ada observasi durasi tidur valid pada periode yang dipilih.")
        return

    if show_ref is None:
        with st.container(
            horizontal=True,
            horizontal_alignment="right",
            vertical_alignment="center",
        ):
            show_ref = render_toggle(
                "Tampilkan garis referensi 7 jam (420 menit)",
                value=True,
                key="sleep_patterns_ref_line",
                help_text=(
                    "Garis 7 jam hanya menjadi pembanding visual, bukan target pribadi "
                    "atau penilaian kesehatan."
                ),
            )

    weekday_means = sleep_df.groupby("is_weekend")["sleep_duration_minutes"].agg(
        ["mean", "count"]
    )
    if False in weekday_means.index and True in weekday_means.index:
        weekday_mean = float(weekday_means.loc[False, "mean"])
        weekend_mean = float(weekday_means.loc[True, "mean"])
        difference = weekend_mean - weekday_mean
        direction = "lebih panjang" if difference > 0 else "lebih pendek"
        st.info(
            f"Dari {len(sleep_df)} catatan tidur, rata-rata durasi akhir pekan "
            f"{direction} {abs(difference):.1f} menit dibanding hari kerja "
            f"({weekend_mean:.1f} vs {weekday_mean:.1f} menit). Ini perbandingan "
            "deskriptif pada satu akun; bukan uji sebab-akibat.",
            title="Temuan utama pada filter aktif",
        )

    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        section_header(
            "Distribusi durasi tidur",
            "Sumbu mendatar menunjukkan durasi tersimpan; tinggi batang adalah jumlah malam.",
            icon=":material/bar_chart:",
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
                tooltip=[
                    alt.Tooltip(
                        "sleep_duration_minutes:Q",
                        bin=alt.Bin(maxbins=16),
                        title="Rentang (menit)",
                    ),
                    alt.Tooltip("count()", title="Jumlah Malam"),
                ],
            )
        )
        mean_df = pd.DataFrame(
            {"mean_m": [mean_val], "label": [f"Rata-rata ({mean_val:.0f} mnt)"]}
        )
        mean_rule = (
            alt.Chart(mean_df)
            .mark_rule(color=PALETTE["cyan_bright"], strokeDash=[5, 4], strokeWidth=2)
            .encode(x="mean_m:Q", tooltip=[alt.Tooltip("label:N", title="Acuan")])
        )
        layers = hist + mean_rule
        if show_ref:
            ref_df = pd.DataFrame(
                {"ref_m": [RECOMMENDED_SLEEP_MIN], "label": ["Referensi 7 jam (420 mnt)"]}
            )
            ref_rule = (
                alt.Chart(ref_df)
                .mark_rule(color=PALETTE["amber"], strokeDash=[3, 3], strokeWidth=1.8)
                .encode(x="ref_m:Q", tooltip=[alt.Tooltip("label:N", title="Acuan")])
            )
            layers = layers + ref_rule
        show_altair_chart(
            layers,
            "Histogram distribusi durasi tidur dengan garis rata-rata dan referensi 7 jam",
            height=280,
        )

    with c2, st.container(border=True):
        section_header(
            "Rata-rata durasi per hari",
            "Rata-rata per hari dalam minggu; jumlah malam dapat berbeda antarhari.",
            icon=":material/calendar_view_week:",
        )
        weekday_summary = summarize_weekday_duration(sleep_df).copy()
        weekday_summary["kelompok"] = weekday_summary["weekday"].isin(["Saturday", "Sunday"]).map(
            {True: "Akhir Pekan", False: "Hari Kerja"}
        )
        bars = (
            alt.Chart(weekday_summary)
            .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
            .encode(
                x=alt.X("weekday:N", sort=WEEKDAY_ORDER, title="Hari"),
                y=alt.Y("duration_h:Q", title="Rata-rata (jam)"),
                color=alt.Color(
                    "kelompok:N",
                    title="Kelompok",
                    scale=alt.Scale(
                        domain=["Hari Kerja", "Akhir Pekan"],
                        range=[PALETTE["indigo"], PALETTE["cyan"]],
                    ),
                ),
                tooltip=[
                    alt.Tooltip("weekday:N", title="Hari"),
                    alt.Tooltip("kelompok:N", title="Kelompok"),
                    alt.Tooltip("duration_h:Q", title="Rata-rata (jam)", format=".2f"),
                ],
            )
        )
        weekday_layers = bars
        if show_ref:
            ref_h = (
                alt.Chart(pd.DataFrame({"ref_h": [RECOMMENDED_SLEEP_H]}))
                .mark_rule(color=PALETTE["amber"], strokeDash=[3, 3], strokeWidth=1.8)
                .encode(y="ref_h:Q")
            )
            weekday_layers = weekday_layers + ref_h
        show_altair_chart(
            weekday_layers,
            "Rata-rata durasi tidur per hari dalam seminggu dengan sorotan akhir pekan",
            height=280,
        )

    c3, c4 = st.columns(2)
    with c3, st.container(border=True):
        section_header(
            "Pola jam tidur dan jam bangun",
            "Sebaran jam mulai tidur vs jam bangun (hari kerja vs akhir pekan).",
            icon=":material/bedtime:",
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
            height=280,
        )

    with c4, st.container(border=True):
        section_header(
            "Perbandingan hari kerja vs akhir pekan",
            "Distribusi durasi tidur pada hari kerja dibandingkan akhir pekan.",
            icon=":material/compare:",
        )
        box_df = sleep_df.copy()
        box_df["kelompok"] = box_df["is_weekend"].map({True: "Akhir Pekan", False: "Hari Kerja"})
        show_altair_chart(
            alt.Chart(box_df)
            .mark_boxplot(extent="min-max", size=46)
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
            height=280,
        )

    with st.expander(
        "Ringkasan statistik hari kerja vs akhir pekan",
        icon=":material/analytics:",
        expanded=True,
    ):
        render_data_table(
            summarize_weekday_vs_weekend(sleep_df),
            alt="Tabel ringkasan statistik tidur hari kerja dibandingkan akhir pekan",
        )

    render_callout(
        "Observasi dengan nilai tidur hilang **tidak diimputasi menjadi nol**. "
        "Tahapan tidur (REM/Deep), Sleep Score, dan Sleep Efficiency tidak tersedia "
        "pada ekspor dataset Samsung Health ini. Untuk eksplorasi records harian, "
        "lihat **Eksplorasi Dataset Terfilter** pada halaman *Ringkasan & Temuan Utama*.",
        title="Batasan data tidur",
        kind="info",
    )
