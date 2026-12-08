"""Sleep Consistency helper view: schedule variability, weekly trends, and activity calendar."""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st
from charts import show_altair_chart
from common import (
    PALETTE,
    analysis_data,
    empty_state,
    metric_cards,
    section_header,
)
from ui_components import KPIItem, render_callout, render_toggle

from src.samsung_health.metrics import (
    compute_consistency_metrics,
    prepare_calendar_heatmap,
    prepare_consistency_series,
    prepare_weekly_trends,
)


def render(
    df: pd.DataFrame | None = None,
    *,
    embedded: bool = True,
    smooth_7d: bool | None = None,
) -> None:
    """Render sleep consistency section embedded within Stage 3."""
    _ = embedded
    frame = analysis_data() if df is None else df
    sleep_df = frame.dropna(subset=["sleep_duration_minutes"]).copy()
    if sleep_df.empty:
        empty_state("Tidak ada observasi durasi tidur valid pada periode yang dipilih.")
        return

    metrics = compute_consistency_metrics(sleep_df)
    metric_cards(
        [
            KPIItem(
                label="Simpangan jam tidur",
                value=f"{metrics['bedtime_sd_min']:.1f} mnt",
                caption="SD jadwal mulai tidur",
                help_text=(
                    "Simpangan baku menunjukkan seberapa menyebar waktu mulai tidur dari rata-rata. "
                    "Nilai lebih kecil berarti waktunya lebih berdekatan."
                ),
            ),
            KPIItem(
                label="Simpangan jam bangun",
                value=f"{metrics['waketime_sd_min']:.1f} mnt",
                caption="SD jadwal bangun",
                help_text="Simpangan baku menunjukkan seberapa menyebar waktu bangun dari rata-rata.",
            ),
            KPIItem(
                label="Simpangan midpoint",
                value=f"{metrics['midpoint_sd_min']:.1f} mnt",
                caption="SD titik tengah tidur",
                help_text="Variasi waktu titik tengah antara mulai tidur dan bangun; bukan diagnosis.",
            ),
            KPIItem(
                label="Social jetlag",
                value=f"{metrics['social_jetlag_min']:.1f} mnt",
                caption="selisih akhir pekan vs kerja",
                help_text=(
                    "Selisih rata-rata titik tengah tidur akhir pekan dan hari kerja; "
                    "bukan ukuran klinis."
                ),
            ),
        ]
    )

    if smooth_7d is None:
        with st.container(
            horizontal=True,
            horizontal_alignment="right",
            vertical_alignment="center",
        ):
            smooth_7d = render_toggle(
                "Haluskan garis jadwal dengan rata-rata bergerak 7 hari",
                value=False,
                key="sleep_consistency_smooth",
            )

    with st.container(border=True):
        section_header(
            "Variasi jam tidur & jam bangun harian",
            "Fluktuasi waktu mulai tidur (indigo) dan waktu bangun (cyan) sepanjang periode.",
            icon=":material/schedule:",
        )
        long = prepare_consistency_series(sleep_df)
        long["event_label"] = long["event"].map(
            {"bed_hour": "Jam Tidur", "wake_hour": "Jam Bangun"}
        )
        if smooth_7d:
            long = long.sort_values(["event_label", "date"]).copy()
            long["hour"] = long.groupby("event_label")["hour"].transform(
                lambda s: s.rolling(7, min_periods=1).mean()
            )
        show_altair_chart(
            alt.Chart(long)
            .mark_line(point=False, strokeWidth=2.0)
            .encode(
                x=alt.X("date:T", title="Tanggal"),
                y=alt.Y("hour:Q", title="Jam (0–24)"),
                color=alt.Color(
                    "event_label:N",
                    title="Peristiwa",
                    scale=alt.Scale(
                        domain=["Jam Tidur", "Jam Bangun"],
                        range=[PALETTE["indigo_soft"], PALETTE["cyan_bright"]],
                    ),
                ),
                tooltip=[
                    alt.Tooltip("date:T", title="Tanggal"),
                    alt.Tooltip("event_label:N", title="Peristiwa"),
                    alt.Tooltip("hour:Q", title="Jam", format=".2f"),
                ],
            ),
            "Fluktuasi harian jam mulai tidur dan jam bangun",
            height=290,
        )

    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        section_header(
            "Tren mingguan durasi tidur",
            "Rata-rata durasi tidur per minggu kalender dengan acuan 7 jam.",
            icon=":material/trending_up:",
        )
        weekly = prepare_weekly_trends(sleep_df)
        trend_line = (
            alt.Chart(weekly)
            .mark_area(
                line={"color": PALETTE["indigo"], "strokeWidth": 2.2},
                color=alt.Gradient(
                    gradient="linear",
                    stops=[
                        alt.GradientStop(color=PALETTE["indigo"], offset=0),
                        alt.GradientStop(color="rgba(79, 70, 229, 0.04)", offset=1),
                    ],
                    x1=1,
                    x2=1,
                    y1=1,
                    y2=0,
                ),
                point=alt.OverlayMarkDef(color=PALETTE["cyan_bright"], size=42),
            )
            .encode(
                x=alt.X("week_start:T", title="Awal Minggu"),
                y=alt.Y(
                    "avg_duration_h:Q",
                    title="Rata-rata Durasi (jam)",
                    scale=alt.Scale(zero=False),
                ),
                tooltip=[
                    alt.Tooltip("week_start:T", title="Minggu"),
                    alt.Tooltip("avg_duration_h:Q", title="Rata-rata (jam)", format=".2f"),
                    alt.Tooltip("nights:Q", title="Jumlah Malam"),
                ],
            )
        )
        ref_7h = (
            alt.Chart(pd.DataFrame({"ref_h": [7.0]}))
            .mark_rule(color=PALETTE["amber"], strokeDash=[4, 4], strokeWidth=1.6)
            .encode(y="ref_h:Q")
        )
        show_altair_chart(
            trend_line + ref_7h,
            "Tren rata-rata durasi tidur per minggu kalender",
            height=270,
        )

    with c2, st.container(border=True):
        section_header(
            "Kalender aktivitas tidur",
            "Peta panas durasi tidur berdasarkan minggu dan hari dalam seminggu.",
            icon=":material/calendar_month:",
        )
        cal = prepare_calendar_heatmap(sleep_df)
        show_altair_chart(
            alt.Chart(cal)
            .mark_rect(cornerRadius=3)
            .encode(
                x=alt.X(
                    "weekday_short:N",
                    sort=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                    title="Hari",
                ),
                y=alt.Y("week_label:O", title="Minggu"),
                color=alt.Color(
                    "duration_h:Q",
                    title="Durasi (jam)",
                    scale=alt.Scale(
                        range=[PALETTE["navy_surface"], PALETTE["indigo"], PALETTE["cyan_bright"]]
                    ),
                ),
                tooltip=[
                    alt.Tooltip("date_str:N", title="Tanggal"),
                    alt.Tooltip("weekday_short:N", title="Hari"),
                    alt.Tooltip("duration_h:Q", title="Durasi (jam)", format=".2f"),
                ],
            ),
            "Peta panas kalender durasi tidur berdasarkan minggu dan hari",
            height=270,
        )

    render_callout(
        "Istilah *social jetlag* di sini berarti selisih rata-rata waktu titik tengah tidur "
        f"akhir pekan dan hari kerja: **{metrics['social_jetlag_min']:.1f} menit**. "
        "Ini ringkasan jadwal pada data aktif, bukan penilaian kesehatan.",
        title="Perbedaan jadwal menurut jenis hari",
        kind="info",
    )
