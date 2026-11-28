"""Exploratory same-day associations between physical activity and sleep, never causal."""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from charts import show_altair_chart, show_chart
from common import (
    PALETTE,
    analysis_data,
    empty_state,
    load_focused_summary,
    metric_cards,
    section_header,
    setup,
)
from ui_components import KPIItem, render_callout, render_data_explorer, render_insight_panel


def _correlations(
    frame: pd.DataFrame, x_col: str, y_col: str
) -> tuple[int, float | None, float | None]:
    paired = frame[[x_col, y_col]].replace([np.inf, -np.inf], np.nan).dropna()
    if len(paired) < 3 or (paired.nunique() < 2).any():
        return len(paired), None, None
    pearson_r = float(paired[x_col].corr(paired[y_col], method="pearson"))
    spearman_rho = float(paired[x_col].rank().corr(paired[y_col].rank(), method="pearson"))
    return len(paired), pearson_r, spearman_rho


def _strength_label(val: float | None) -> str:
    if val is None or pd.isna(val):
        return "data tidak cukup"
    abs_v = abs(val)
    direction = "positif" if val > 0 else ("negatif" if val < 0 else "netral")
    if abs_v < 0.10:
        return f"sangat lemah ({direction})"
    if abs_v < 0.30:
        return f"lemah ({direction})"
    if abs_v < 0.50:
        return f"sedang ({direction})"
    return f"kuat ({direction})"


def _quartile_summary(paired: pd.DataFrame, x_col: str) -> pd.DataFrame:
    """Group paired observations into activity quartiles for non-linear comparison."""
    if len(paired) < 8 or paired[x_col].nunique() < 4:
        return pd.DataFrame()
    work = paired[[x_col, "sleep_duration_minutes"]].copy()
    try:
        work["Kuartil"] = pd.qcut(
            work[x_col],
            q=4,
            labels=["Q1 (Rendah)", "Q2 (Menengah-Bawah)", "Q3 (Menengah-Atas)", "Q4 (Tinggi)"],
            duplicates="drop",
        )
    except ValueError:
        return pd.DataFrame()
    return (
        work.groupby("Kuartil", observed=True)["sleep_duration_minutes"]
        .agg(n="count", mean_min="mean", median_min="median")
        .reset_index()
    )


def render() -> None:
    """Render redesigned exploratory Sleep & Activity Relationship view."""
    setup(
        "Sleep vs Activity",
        "Exploratory Relationship Analysis antara aktivitas fisik dan durasi tidur "
        "pada tanggal bangun yang sama (bukan sebab-akibat).",
    )
    frame = analysis_data()
    if frame.empty:
        empty_state()
        return

    ctrl1, ctrl2 = st.columns([3, 2], vertical_alignment="bottom")
    with ctrl1:
        label = (
            st.segmented_control(
                "Variabel aktivitas",
                options=["Langkah (step_count)", "Waktu aktif (active_time_minutes)*"],
                default="Langkah (step_count)",
                key="relationship_metric",
                width="stretch",
            )
            or "Langkah (step_count)"
        )
    with ctrl2:
        show_trend = st.toggle(
            "Tampilkan garis tren linear (eksploratif)",
            value=True,
            key="relationship_trendline",
            help="Menambahkan garis regresi linear OLS sederhana hanya sebagai panduan visual.",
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
        if show_trend and pearson_r is not None and len(paired_plot) >= 3:
            x_vals = paired_plot[column].to_numpy(dtype=float)
            y_vals = paired_plot["sleep_duration_minutes"].to_numpy(dtype=float)
            slope, intercept = np.polyfit(x_vals, y_vals, 1)
            x_line = np.linspace(float(x_vals.min()), float(x_vals.max()), 50)
            y_line = slope * x_line + intercept
            figure.add_trace(
                go.Scatter(
                    x=x_line,
                    y=y_line,
                    mode="lines",
                    name="Tren linear (eksploratif)",
                    line=dict(color=PALETTE["amber"], width=2, dash="dash"),
                )
            )
        figure.update_layout(hovermode="closest")
        show_chart(
            figure,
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
        st.dataframe(
            pd.DataFrame(subgroup_rows),
            hide_index=True,
            width="stretch",
            column_config={
                "Pearson r": st.column_config.NumberColumn("Pearson r", format="%.4f"),
                "Spearman ρ": st.column_config.NumberColumn("Spearman ρ", format="%.4f"),
            },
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
        st.dataframe(
            pd.DataFrame(rows),
            hide_index=True,
            width="stretch",
            column_config={
                "Pearson r": st.column_config.NumberColumn("Pearson r", format="%.4f"),
                "Spearman ρ": st.column_config.NumberColumn("Spearman ρ", format="%.4f"),
            },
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
