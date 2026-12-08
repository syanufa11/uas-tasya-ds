"""Physical Activity helper view: daily steps and active time analysis (embedded in Stage 3)."""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st
from charts import show_altair_chart
from common import PALETTE, analysis_data, empty_state, section_header
from sot import iqr_outlier_count
from ui_components import (
    render_filter_control,
    render_select,
)


def render(df: pd.DataFrame | None = None, *, embedded: bool = True) -> None:
    """Render physical activity visualizations embedded within Stage 3."""
    _ = embedded
    frame = analysis_data() if df is None else df
    if frame.empty:
        empty_state()
        return

    step_outliers = iqr_outlier_count(frame["step_count"])

    metric = render_filter_control(
        "Metrik aktivitas",
        options=["Langkah (step_count)", "Waktu aktif (active_time_minutes)"],
        default="Langkah (step_count)",
        key="activity_metric",
        label_visibility="collapsed",
    )

    column = "step_count" if metric.startswith("Langkah") else "active_time_minutes"
    unit = "langkah" if column == "step_count" else "mnt"
    fmt = ",.0f" if column == "step_count" else ".1f"

    plot_df = frame.copy()
    plot_df["Kelompok"] = plot_df["is_weekend"].map({True: "Akhir pekan", False: "Hari kerja"})

    chart_col, insight_col = st.columns([8, 4], gap="medium")

    with chart_col, st.container(border=True):
        hdr_l, hdr_r = st.columns([3, 1.3], vertical_alignment="center")
        with hdr_r:
            granularity = render_select(
                "Agregasi periode",
                options=["Semua periode", "Harian", "Mingguan", "Bulanan"],
                index=0,
                key="activity_granularity",
                label_visibility="collapsed",
            )
        with hdr_l:
            section_header(
                f"Tren aktivitas ({granularity.lower()})",
                f"Pola {metric.lower()} sepanjang periode filter aktif.",
                icon=":material/bar_chart:",
            )
        if granularity in ("Semua periode", "Harian"):
            trend_chart = (
                alt.Chart(plot_df)
                .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
                .encode(
                    x=alt.X("date:T", title="Tanggal"),
                    y=alt.Y(f"{column}:Q", title=metric),
                    color=alt.Color(
                        "Kelompok:N",
                        scale=alt.Scale(
                            domain=["Hari kerja", "Akhir pekan"],
                            range=[PALETTE["indigo"], PALETTE["cyan"]],
                        ),
                        legend=alt.Legend(orient="bottom", title=""),
                    ),
                    tooltip=[
                        alt.Tooltip("date:T", title="Tanggal", format="%d %b %Y"),
                        alt.Tooltip("Kelompok:N", title="Kelompok"),
                        alt.Tooltip(f"{column}:Q", title=metric, format=",.1f"),
                    ],
                )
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
            area = (
                alt.Chart(agg)
                .mark_area(
                    color=PALETTE["indigo"],
                    opacity=0.22,
                    line={"color": PALETTE["indigo"], "strokeWidth": 2.3},
                )
                .encode(
                    x=alt.X("date:T", title="Periode"),
                    y=alt.Y(f"{column}:Q", title=f"Rata-rata {metric}"),
                    tooltip=[
                        alt.Tooltip("date:T", title="Periode", format="%d %b %Y"),
                        alt.Tooltip(f"{column}:Q", title=f"Rata-rata {metric}", format=",.1f"),
                    ],
                )
            )
            pts = (
                alt.Chart(agg)
                .mark_point(color=PALETTE["indigo"], filled=True, size=42)
                .encode(x="date:T", y=f"{column}:Q")
            )
            trend_chart = area + pts

        show_altair_chart(trend_chart, f"Tren {metric.lower()} ({granularity.lower()})", height=360)

    with insight_col:
        wk_vals = frame.loc[~frame["is_weekend"], column].dropna()
        we_vals = frame.loc[frame["is_weekend"], column].dropna()
        zero_days = int((frame["step_count"] == 0).sum())

        bullets = []
        if not wk_vals.empty and not we_vals.empty:
            bullets.append(
                f"**Hari kerja (n={len(wk_vals)}):** rata-rata {wk_vals.mean():,.1f} {unit} "
                f"(median {wk_vals.median():,.1f})."
            )
            bullets.append(
                f"**Akhir pekan (n={len(we_vals)}):** rata-rata {we_vals.mean():,.1f} {unit} "
                f"(median {we_vals.median():,.1f})."
            )
        bullets.append(f"**Hari dengan 0 langkah:** {zero_days} hari (dipertahankan apa adanya).")
        bullets.append(
            f"**Nilai langkah di luar batas 1,5 rentang antar kuartil:** {step_outliers}; "
            "tetap dipertahankan dalam data."
        )

        with st.expander("Ringkasan pola aktivitas", expanded=True):
            for bullet in bullets:
                st.markdown(f"- {bullet}")
            st.caption(
                "Angka nol dipertahankan; bisa berarti tidak ada langkah tercatat atau "
                "perangkat tidak dipakai penuh. Satuan waktu aktif merupakan konversi empiris."
            )

        clean_col = frame[column].dropna()
        if not clean_col.empty:
            with st.expander("Statistik sebaran", expanded=False):
                summary_df = pd.DataFrame(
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
                    columns=["Metrik", "Nilai"],
                )
                st.dataframe(
                    summary_df,
                    hide_index=True,
                    width="stretch",
                    alt="Ringkasan statistik sebaran aktivitas",
                )

    # Secondary Complementary Charts: Histogram + Box Plot
    dist_l, dist_r = st.columns(2, gap="medium")

    with dist_l, st.container(border=True):
        section_header(
            "Distribusi frekuensi aktivitas",
            f"Histogram sebaran {metric.lower()} dengan garis rata-rata dan median.",
            icon=":material/equalizer:",
        )
        clean_plot = plot_df.dropna(subset=[column])
        hist_chart = (
            alt.Chart(clean_plot)
            .mark_bar(color=PALETTE["indigo"], cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X(f"{column}:Q", bin=alt.Bin(maxbins=20), title=metric),
                y=alt.Y("count()", title="Jumlah Hari"),
                tooltip=[
                    alt.Tooltip(f"{column}:Q", bin=alt.Bin(maxbins=20), title=metric),
                    alt.Tooltip("count()", title="Jumlah Hari"),
                ],
            )
        )
        if not frame[column].dropna().empty:
            mean_rule = (
                alt.Chart(pd.DataFrame({"x": [float(frame[column].mean())]}))
                .mark_rule(color=PALETTE["cyan"], strokeDash=[6, 4], strokeWidth=2)
                .encode(x="x:Q")
            )
            med_rule = (
                alt.Chart(pd.DataFrame({"x": [float(frame[column].median())]}))
                .mark_rule(color=PALETTE["amber"], strokeDash=[3, 3], strokeWidth=2)
                .encode(x="x:Q")
            )
            hist_chart = hist_chart + mean_rule + med_rule
        show_altair_chart(hist_chart, f"Histogram distribusi {metric.lower()}", height=300)

    with dist_r, st.container(border=True):
        section_header(
            "Variasi hari kerja vs akhir pekan",
            f"Box plot sebaran dan variasi {metric.lower()} menurut jenis hari.",
            icon=":material/compare:",
        )
        box_chart = (
            alt.Chart(clean_plot)
            .mark_boxplot(extent=1.5, size=48)
            .encode(
                x=alt.X("Kelompok:N", title="", axis=alt.Axis(labelAngle=0)),
                y=alt.Y(f"{column}:Q", title=metric),
                color=alt.Color(
                    "Kelompok:N",
                    scale=alt.Scale(
                        domain=["Hari kerja", "Akhir pekan"],
                        range=[PALETTE["indigo"], PALETTE["cyan"]],
                    ),
                    legend=None,
                ),
            )
        )
        show_altair_chart(
            box_chart,
            f"Box plot {metric.lower()} hari kerja vs akhir pekan",
            height=300,
        )

    st.caption(
        "`active_time_minutes` merupakan konversi empiris dan satuan sumber belum diverifikasi. "
        "Rentang antar kuartil menandai nilai jauh dari mayoritas; nilai tersebut tidak dihapus. "
        "Angka pada grafik mengikuti filter aktif."
    )
