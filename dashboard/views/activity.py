"""Physical Activity page: daily steps and active time analysis."""

from __future__ import annotations

import plotly.express as px
import streamlit as st
from charts import show_chart
from common import PALETTE, analysis_data, empty_state, metric_cards, section_header, setup
from ui_components import (
    KPIItem,
    render_data_explorer,
    render_insight_panel,
    render_summary_card,
)


def _iqr_outlier_count(series) -> int:
    s = series.dropna()
    if len(s) < 4:
        return 0
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    return int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())


def render() -> None:
    setup(
        "Activity Overview",
        "Distribusi dan tren harian langkah (`step_count`) "
        "serta waktu aktif (`active_time_minutes`).",
    )
    frame = analysis_data()
    if frame.empty:
        empty_state()
        return

    step_outliers = _iqr_outlier_count(frame["step_count"])
    metric_cards(
        [
            KPIItem(
                label="Rata-rata langkah",
                value=f"{frame['step_count'].mean():,.0f}",
                caption="langkah / hari",
                chart_data=frame["step_count"].dropna().tail(30).tolist() or None,
                chart_type="bar",
                help_text="Rata-rata jumlah langkah harian pada periode aktif.",
            ),
            KPIItem(
                label="Median langkah",
                value=f"{frame['step_count'].median():,.0f}",
                caption="langkah / hari",
                help_text="Nilai tengah langkah harian (lebih tahan terhadap hari ekstrem).",
            ),
            KPIItem(
                label="Rata-rata active time",
                value=f"{frame['active_time_minutes'].mean():.1f} mnt",
                caption="konversi empiris*",
                chart_data=frame["active_time_minutes"].dropna().tail(30).tolist() or None,
                chart_type="line",
                help_text="Rata-rata waktu aktif harian (konversi empiris).",
            ),
            KPIItem(
                label="Outlier 1,5×IQR",
                value=str(step_outliers),
                caption="tidak dihapus (non-destruktif)",
                help_text=(
                    "Jumlah observasi langkah di luar batas 1,5×IQR yang tetap dipertahankan."
                ),
            ),
        ]
    )

    ctrl1, ctrl2 = st.columns([3, 2], vertical_alignment="bottom")
    with ctrl1:
        metric = (
            st.segmented_control(
                "Metrik aktivitas",
                options=["Langkah (step_count)", "Waktu aktif (active_time_minutes)"],
                default="Langkah (step_count)",
                key="activity_metric",
                width="stretch",
            )
            or "Langkah (step_count)"
        )
    with ctrl2:
        granularity = (
            st.segmented_control(
                "Agregasi periode",
                options=["Harian", "Mingguan", "Bulanan"],
                default="Harian",
                key="activity_granularity",
                width="stretch",
            )
            or "Harian"
        )

    column = "step_count" if metric.startswith("Langkah") else "active_time_minutes"
    unit = "langkah" if column == "step_count" else "mnt"
    fmt = ",.0f" if column == "step_count" else ".1f"

    plot_df = frame.copy()
    plot_df["Kelompok"] = plot_df["is_weekend"].map({True: "Akhir pekan", False: "Hari kerja"})

    chart_col, insight_col = st.columns([8, 4], gap="medium")

    with chart_col, st.container(border=True):
        section_header(
            f"Tren aktivitas ({granularity.lower()})",
            f"Pola {metric.lower()} sepanjang periode filter aktif.",
            icon=":material/bar_chart:",
        )
        if granularity == "Harian":
            figure = px.bar(
                plot_df,
                x="date",
                y=column,
                color="Kelompok",
                color_discrete_map={
                    "Hari kerja": PALETTE["indigo"],
                    "Akhir pekan": PALETTE["cyan"],
                },
                labels={"date": "Tanggal", column: metric},
            )
        else:
            freq = "W-MON" if granularity == "Mingguan" else "MS"
            agg = (
                plot_df.set_index("date")[column]
                .resample(freq)
                .mean()
                .dropna()
                .reset_index()
            )
            figure = px.area(
                agg,
                x="date",
                y=column,
                color_discrete_sequence=[PALETTE["indigo"]],
                labels={"date": "Periode", column: f"Rata-rata {metric}"},
            )
            figure.update_traces(mode="lines+markers", line=dict(width=2.3), marker=dict(size=6))

        show_chart(figure, f"Tren {metric.lower()} ({granularity.lower()})", height=360)

    with insight_col:
        wk_vals = frame.loc[~frame["is_weekend"], column].dropna()
        we_vals = frame.loc[frame["is_weekend"], column].dropna()
        zero_days = int((frame["step_count"] == 0).sum())

        bullets = []
        if not wk_vals.empty and not we_vals.empty:
            bullets.append(
                f"**Hari kerja:** rata-rata {wk_vals.mean():,.1f} {unit} "
                f"(median {wk_vals.median():,.1f})."
            )
            bullets.append(
                f"**Akhir pekan:** rata-rata {we_vals.mean():,.1f} {unit} "
                f"(median {we_vals.median():,.1f})."
            )
        bullets.append(f"**Hari dengan 0 langkah:** {zero_days} hari (dipertahankan apa adanya).")
        bullets.append(
            f"**Outlier 1,5×IQR:** {step_outliers} observasi langkah dipertahankan "
            "sesuai preprocessing non-destruktif."
        )

        render_insight_panel(
            "Ringkasan pola aktivitas",
            bullets,
            icon=":material/directions_walk:",
            footnote=(
                "Nilai 0 tidak otomatis membuktikan perangkat dipakai; "
                "satuan waktu aktif merupakan konversi empiris*."
            ),
        )

        clean_col = frame[column].dropna()
        if not clean_col.empty:
            render_summary_card(
                "Statistik sebaran",
                [
                    ("Mean", f"{clean_col.mean():{fmt}} {unit}"),
                    ("Median", f"{clean_col.median():{fmt}} {unit}"),
                    ("SD", f"{clean_col.std():{fmt}} {unit}"),
                    (
                        "Q1 – Q3",
                        f"{clean_col.quantile(0.25):{fmt}} – "
                        f"{clean_col.quantile(0.75):{fmt}} {unit}",
                    ),
                ],
                icon=":material/summarize:",
            )

    # Secondary Complementary Charts: Histogram + Box Plot
    dist_l, dist_r = st.columns(2, gap="medium")

    with dist_l, st.container(border=True):
        section_header(
            "Distribusi frekuensi aktivitas",
            f"Histogram sebaran {metric.lower()} dengan garis rata-rata dan median.",
            icon=":material/equalizer:",
        )
        hist_fig = px.histogram(
            plot_df.dropna(subset=[column]),
            x=column,
            nbins=20,
            color_discrete_sequence=[PALETTE["indigo_soft"]],
            labels={column: metric, "count": "Jumlah Hari"},
        )
        if not frame[column].dropna().empty:
            hist_fig.add_vline(
                x=float(frame[column].mean()),
                line_dash="dash",
                line_color=PALETTE["cyan"],
                annotation_text="Mean",
            )
            hist_fig.add_vline(
                x=float(frame[column].median()),
                line_dash="dot",
                line_color=PALETTE["amber"],
                annotation_text="Median",
            )
        hist_fig.update_layout(hovermode="closest")
        show_chart(hist_fig, f"Histogram distribusi {metric.lower()}", height=300)

    with dist_r, st.container(border=True):
        section_header(
            "Variasi hari kerja vs akhir pekan",
            f"Box plot sebaran dan variasi {metric.lower()} menurut jenis hari.",
            icon=":material/compare:",
        )
        box_fig = px.box(
            plot_df.dropna(subset=[column]),
            x="Kelompok",
            y=column,
            color="Kelompok",
            color_discrete_map={
                "Hari kerja": PALETTE["indigo"],
                "Akhir pekan": PALETTE["cyan"],
            },
            labels={"Kelompok": "", column: metric},
        )
        box_fig.update_layout(showlegend=False, hovermode="closest")
        show_chart(box_fig, f"Box plot {metric.lower()} hari kerja vs akhir pekan", height=300)

    st.caption(
        "*Catatan: Satuan `active_time_minutes` masih memiliki keterbatasan verifikasi sumber "
        "(konversi empiris). Hari dengan nilai 0 tidak otomatis membuktikan perangkat dipakai. "
        "Outlier 1,5×IQR dipertahankan sesuai pendekatan preprocessing non-destruktif."
    )

    render_data_explorer(
        frame,
        key_prefix="activity",
        title="Tabel data aktivitas harian",
        description="Eksplorasi catatan langkah dan waktu aktif harian.",
        default_columns=["date", "weekday", "step_count", "active_time_minutes", "is_weekend"],
        filename="samsung_health_activity_filtered.csv",
        alt="Aktivitas harian Samsung Health",
    )
