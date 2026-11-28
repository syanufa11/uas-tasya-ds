"""Physical Activity page: daily steps and active time analysis."""

import plotly.express as px
import streamlit as st
from charts import show_chart
from common import analysis_data, empty_state, metric_cards, setup


def _iqr_outlier_count(series) -> int:
    s = series.dropna()
    if len(s) < 4:
        return 0
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    return int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())


def render() -> None:
    setup(
        "Physical Activity",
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
            ("Rata-rata Langkah", f"{frame['step_count'].mean():,.2f}", "langkah / hari"),
            ("Median Langkah", f"{frame['step_count'].median():,.1f}", "langkah / hari"),
            (
                "Rata-rata Active Time",
                f"{frame['active_time_minutes'].mean():.2f} mnt",
                "konversi empiris*",
            ),
            ("Outlier 1,5×IQR", str(step_outliers), "tidak dihapus (non-destruktif)"),
        ]
    )
    metric = st.selectbox(
        "Metrik aktivitas",
        ["Langkah (step_count)", "Waktu aktif (active_time_minutes)"],
        key="activity_metric",
    )
    column = "step_count" if metric.startswith("Langkah") else "active_time_minutes"
    with st.container(border=True):
        st.subheader("Tren aktivitas harian", anchor=False)
        show_chart(
            px.bar(frame, x="date", y=column, labels={"date": "Tanggal", column: metric}),
            f"Tren {metric.lower()} untuk periode aktif",
        )
    st.caption(
        "*Catatan: Satuan `active_time_minutes` masih memiliki keterbatasan verifikasi sumber "
        "(konversi empiris). Hari dengan nilai 0 tidak otomatis membuktikan perangkat dipakai. "
        "Outlier 1,5×IQR dipertahankan sesuai pendekatan preprocessing non-destruktif."
    )
    st.subheader("Tabel data aktivitas harian", anchor=False)
    st.dataframe(
        frame[["date", "step_count", "active_time_minutes"]],
        hide_index=True,
        width="stretch",
        alt="Aktivitas harian Samsung Health",
    )
