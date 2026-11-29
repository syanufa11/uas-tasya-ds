"""Exploratory same-day associations between physical activity and sleep, never causal."""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from charts import show_altair_chart
from common import (
    PALETTE,
    analysis_data,
    empty_state,
    load_focused_summary,
    metric_cards,
    section_header,
    setup,
)
from sot import (
    compute_correlations as _correlations,
)
from sot import (
    compute_quartile_summary as _quartile_summary,
)
from sot import (
    correlation_strength_label as _strength_label,
)
from ui_components import (
    KPIItem,
    render_callout,
    render_data_table,
    render_filter_control,
    render_insight_panel,
    render_toggle,
    render_toolbar,
    render_toolbar_columns,
)


def render(df: pd.DataFrame | None = None, *, embedded: bool = False) -> None:
    """Render redesigned exploratory Sleep & Activity Relationship view."""
    if not embedded:
        setup(
            "Sleep vs Activity",
            "Exploratory Relationship Analysis antara aktivitas fisik dan durasi tidur "
            "pada tanggal bangun yang sama (bukan sebab-akibat).",
        )
    frame = analysis_data() if df is None else df
    if frame.empty:
        empty_state()
        return

    with render_toolbar(key="chart_relationship"):
        ctrl1, ctrl2 = render_toolbar_columns([3, 2])
        with ctrl1:
            label = render_filter_control(
                "Variabel aktivitas",
                options=["Langkah (step_count)", "Waktu aktif (active_time_minutes)*"],
                default="Langkah (step_count)",
                key="relationship_metric",
            )
        with ctrl2:
            show_trend = render_toggle(
                "Tampilkan garis tren linear (eksploratif)",
                value=True,
                key="relationship_trendline",
                help_text=(
                    "Menambahkan garis regresi linear OLS sederhana hanya sebagai panduan visual."
                ),
            )

    column = "step_count" if label.startswith("Langkah") else "active_time_minutes"
    n, pearson_r, spearman_rho = _correlations(frame, column, "sleep_duration_minutes")
    paired_plot = frame.dropna(subset=[column, "sleep_duration_minutes"]).copy()
    paired_plot["Kelompok"] = paired_plot["is_weekend"].map(
        {True: "Akhir pekan", False: "Hari kerja"}
    )

    quartiles = _quartile_summary(paired_plot, column)
    q_diff_str = "—"
    q_diff_caption = "perlu ≥ 8 pasangan lengkap"
    if len(quartiles) >= 2:
        q_low = float(quartiles.iloc[0]["mean_min"])
        q_high = float(quartiles.iloc[-1]["mean_min"])
        diff = q_high - q_low
        q_diff_str = f"{diff:+.1f} mnt"
        q_diff_caption = f"{quartiles.iloc[-1]['Kuartil']} vs {quartiles.iloc[0]['Kuartil']}"

    coverage_pct = (n / len(frame) * 100.0) if len(frame) else 0.0
    metric_cards(
        [
            KPIItem(
                label="Pasangan lengkap",
                value=str(n),
                caption=f"{coverage_pct:.1f}% dari {len(frame)} hari aktif",
                help_text="Jumlah hari yang memiliki data tidur dan aktivitas secara bersamaan.",
            ),
            KPIItem(
                label="Pearson r",
                value="Tidak tersedia" if pearson_r is None else f"{pearson_r:.4f}",
                caption=_strength_label(pearson_r),
                help_text="Mengukur kekuatan asosiasi linear eksploratif (bukan kausalitas).",
            ),
            KPIItem(
                label="Spearman ρ",
                value="Tidak tersedia" if spearman_rho is None else f"{spearman_rho:.4f}",
                caption=_strength_label(spearman_rho),
                help_text=(
                    "Mengukur kekuatan asosiasi monotonik berbasis peringkat (tahan outlier)."
                ),
            ),
            KPIItem(
                label="Selisih tidur Q4 vs Q1",
                value=q_diff_str,
                caption=q_diff_caption,
                help_text=(
                    "Perbedaan rata-rata durasi tidur antara kuartil aktivitas tertinggi "
                    "dan terendah."
                ),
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

    scatter_col, rel_insight_col = st.columns([8, 4], gap="medium")

    with scatter_col, st.container(border=True):
        section_header(
            "Sebaran aktivitas dan durasi tidur",
            (
                "Warna membedakan observasi hari kerja dan akhir pekan; "
                "garis putus-putus bersifat eksploratif."
            ),
            icon=":material/scatter_plot:",
        )
        scatter_chart = (
            alt.Chart(paired_plot)
            .mark_circle(size=56, opacity=0.82)
            .encode(
                x=alt.X(f"{column}:Q", title=label),
                y=alt.Y("sleep_duration_minutes:Q", title="Durasi tidur (menit)"),
                color=alt.Color(
                    "Kelompok:N",
                    scale=alt.Scale(
                        domain=["Hari kerja", "Akhir pekan"],
                        range=[PALETTE["indigo_soft"], PALETTE["cyan_bright"]],
                    ),
                    legend=alt.Legend(orient="bottom", title=""),
                ),
                tooltip=[
                    alt.Tooltip("date:T", title="Tanggal", format="%d %b %Y"),
                    alt.Tooltip("Kelompok:N", title="Kelompok"),
                    alt.Tooltip(f"{column}:Q", title=label, format=",.1f"),
                    alt.Tooltip(
                        "sleep_duration_minutes:Q", title="Durasi tidur (mnt)", format=".1f"
                    ),
                ],
            )
        )
        if show_trend and pearson_r is not None and len(paired_plot) >= 3:
            x_vals = paired_plot[column].to_numpy(dtype=float)
            y_vals = paired_plot["sleep_duration_minutes"].to_numpy(dtype=float)
            slope, intercept = np.polyfit(x_vals, y_vals, 1)
            x_line = np.linspace(float(x_vals.min()), float(x_vals.max()), 50)
            y_line = slope * x_line + intercept
            trend_df = pd.DataFrame({column: x_line, "sleep_duration_minutes": y_line})
            trend_line = (
                alt.Chart(trend_df)
                .mark_line(color=PALETTE["amber"], strokeWidth=2, strokeDash=[6, 4])
                .encode(x=f"{column}:Q", y="sleep_duration_minutes:Q")
            )
            scatter_chart = scatter_chart + trend_line
        show_altair_chart(
            scatter_chart,
            "Sebaran aktivitas fisik dan durasi tidur; tanpa interpretasi kausal",
            height=370,
        )

    with rel_insight_col:
        rel_bullets = [
            f"**Pasangan valid:** {n} hari memiliki catatan {label.lower()} dan durasi tidur.",
            "**Korelasi linear (Pearson r):** "
            + (
                f"{pearson_r:.4f} ({_strength_label(pearson_r)})."
                if pearson_r is not None
                else "data tidak cukup."
            ),
            "**Korelasi peringkat (Spearman ρ):** "
            + (
                f"{spearman_rho:.4f} ({_strength_label(spearman_rho)})."
                if spearman_rho is not None
                else "data tidak cukup."
            ),
        ]
        if len(quartiles) >= 2:
            rel_bullets.append(
                f"**Perbandingan kuartil:** selisih rata-rata tidur Q4 vs Q1 sebesar "
                f"{q_diff_str}."
            )
        render_insight_panel(
            "Interpretasi asosiasi eksploratif",
            rel_bullets,
            icon=":material/insights:",
            footnote=(
                "Asosiasi dihitung pada tanggal bangun yang sama dan tidak membuktikan "
                "pengaruh sebab-akibat."
            ),
        )

    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        section_header(
            "Durasi tidur menurut kuartil aktivitas",
            "Rata-rata durasi tidur (menit) pada empat kelompok intensitas aktivitas.",
            icon=":material/equalizer:",
        )
        if quartiles.empty:
            empty_state("Data belum cukup untuk membagi kuartil aktivitas.")
        else:
            q_chart = (
                alt.Chart(quartiles)
                .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, color=PALETTE["indigo"])
                .encode(
                    x=alt.X(
                        "Kuartil:N",
                        sort=list(quartiles["Kuartil"]),
                        title="Kuartil Aktivitas",
                    ),
                    y=alt.Y(
                        "mean_min:Q",
                        title="Rata-rata Durasi Tidur (menit)",
                        scale=alt.Scale(zero=False),
                    ),
                    tooltip=[
                        alt.Tooltip("Kuartil:N", title="Kuartil"),
                        alt.Tooltip("n:Q", title="Jumlah Hari"),
                        alt.Tooltip("mean_min:Q", title="Rata-rata (mnt)", format=".1f"),
                        alt.Tooltip("median_min:Q", title="Median (mnt)", format=".1f"),
                    ],
                )
            )
            show_altair_chart(
                q_chart,
                "Perbandingan rata-rata durasi tidur berdasarkan kuartil aktivitas fisik",
                height=260,
            )

    with c2, st.container(border=True):
        section_header(
            "Korelasi menurut jenis hari",
            "Memeriksa apakah asosiasi berubah saat hari kerja dan akhir pekan dipisahkan.",
            icon=":material/splitscreen:",
        )
        subgroup_rows = []
        for group_name, is_wknd in (("Hari kerja", False), ("Akhir pekan", True)):
            sub = paired_plot.loc[paired_plot["is_weekend"] == is_wknd]
            sub_n, sub_r, sub_rho = _correlations(sub, column, "sleep_duration_minutes")
            subgroup_rows.append(
                {
                    "Kelompok": group_name,
                    "n": sub_n,
                    "Pearson r": sub_r,
                    "Spearman ρ": sub_rho,
                    "Interpretasi": _strength_label(sub_r),
                }
            )
        render_data_table(
            pd.DataFrame(subgroup_rows),
            alt="Ringkasan korelasi aktivitas dan durasi tidur dipisahkan menurut jenis hari",
        )
        st.caption(
            "Pemisahan ini membantu mengidentifikasi potensi *confounding* oleh jadwal "
            "hari kerja vs akhir pekan."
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
        render_data_table(
            pd.DataFrame(rows),
            alt="Referensi korelasi tervalidasi antara periode utama dan seluruh dataset",
        )

    st.caption(
        "*Catatan: Satuan `active_time_minutes` merupakan konversi empiris. "
        "Pada dataset kanonik periode utama, `step_count` dan `active_time_minutes` "
        "sangat berkorelasi (r = 0,9968). Untuk eksplorasi records pasangan harian, "
        "lihat halaman *Ringkasan & Peta 10 Tahap*."
    )
