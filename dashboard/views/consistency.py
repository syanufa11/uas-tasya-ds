"""Sleep Consistency page: schedule variability, weekly trends, and activity calendar."""

import altair as alt
import streamlit as st
from charts import show_altair_chart
from common import (
    PALETTE,
    analysis_data,
    empty_state,
    metric_cards,
    section_header,
    setup,
)

from src.samsung_health.metrics import (
    compute_consistency_metrics,
    prepare_calendar_heatmap,
    prepare_consistency_series,
    prepare_weekly_trends,
)


def render() -> None:
    """Render sleep consistency page using validated research dataset."""
    setup(
        "Sleep Analytics",
        "Variasi jadwal tidur, tren mingguan, dan kalender durasi tidur.",
    )
    df = analysis_data()
    sleep_df = df.dropna(subset=["sleep_duration_minutes"]).copy()
    if sleep_df.empty:
        empty_state("Tidak ada observasi durasi tidur valid pada periode yang dipilih.")
        return

    metrics = compute_consistency_metrics(sleep_df)
    metric_cards(
        [
            ("Simpangan jam tidur", f"{metrics['bedtime_sd_min']:.1f} mnt", "SD jadwal tidur"),
            ("Simpangan jam bangun", f"{metrics['waketime_sd_min']:.1f} mnt", "SD jadwal bangun"),
            (
                "Simpangan midpoint",
                f"{metrics['midpoint_sd_min']:.1f} mnt",
                "SD titik tengah tidur",
            ),
            (
                "Social jetlag",
                f"{metrics['social_jetlag_min']:.1f} mnt",
                "selisih akhir pekan vs kerja",
            ),
        ]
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
        show_altair_chart(
            alt.Chart(long)
            .mark_line(point=False, strokeWidth=1.8)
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
            height=280,
        )

    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        section_header(
            "Tren mingguan durasi tidur",
            "Rata-rata durasi tidur per minggu kalender.",
        )
        weekly = prepare_weekly_trends(sleep_df)
        show_altair_chart(
            alt.Chart(weekly)
            .mark_line(
                point=alt.OverlayMarkDef(color=PALETTE["cyan_bright"], size=45),
                color=PALETTE["indigo"],
                strokeWidth=2.2,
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
            ),
            "Tren rata-rata durasi tidur per minggu kalender",
            height=260,
        )

    with c2, st.container(border=True):
        section_header(
            "Kalender aktivitas tidur",
            "Peta panas durasi tidur berdasarkan minggu dan hari dalam seminggu.",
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
            height=260,
        )
