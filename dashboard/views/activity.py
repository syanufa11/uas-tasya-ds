"""Physical Activity page: daily steps and active time analysis."""

import plotly.express as px
import streamlit as st
from charts import show_chart
from common import PALETTE, analysis_data, empty_state, metric_cards, section_header, setup
from ui_components import KPIItem, render_data_explorer, render_insight_panel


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
            ),
            KPIItem(
                label="Median langkah",
                value=f"{frame['step_count'].median():,.0f}",
                caption="langkah / hari",
            ),
            KPIItem(
                label="Rata-rata active time",
                value=f"{frame['active_time_minutes'].mean():.1f} mnt",
                caption="konversi empiris*",
                chart_data=frame["active_time_minutes"].dropna().tail(30).tolist() or None,
                chart_type="line",
            ),
            KPIItem(
                label="Outlier 1,5×IQR",
                value=str(step_outliers),
                caption="tidak dihapus (non-destruktif)",
            ),
        ]
    )

    metric = st.segmented_control(
        "Metrik aktivitas",
        options=["Langkah (step_count)", "Waktu aktif (active_time_minutes)"],
        default="Langkah (step_count)",
        key="activity_metric",
    ) or "Langkah (step_count)"
    column = "step_count" if metric.startswith("Langkah") else "active_time_minutes"

    plot_df = frame.copy()
    plot_df["Kelompok"] = plot_df["is_weekend"].map({True: "Akhir pekan", False: "Hari kerja"})

    chart_col, insight_col = st.columns([8, 4], gap="medium")

    with chart_col, st.container(border=True):
        section_header(
            "Tren aktivitas harian",
            f"Distribusi harian {metric.lower()} menurut jenis hari.",
            icon=":material/bar_chart:",
        )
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
        show_chart(figure, f"Tren {metric.lower()} untuk periode aktif", height=360)

    with insight_col:
        wk_vals = frame.loc[~frame["is_weekend"], column].dropna()
        we_vals = frame.loc[frame["is_weekend"], column].dropna()
        zero_days = int((frame["step_count"] == 0).sum())
        unit = "langkah" if column == "step_count" else "mnt"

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
