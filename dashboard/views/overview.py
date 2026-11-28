"""Overview page: KPI cards, info & trend cards, interactive charts, and data explorer."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from charts import show_chart
from common import (
    PALETTE,
    analysis_data,
    empty_state,
    get_data_snapshot,
    metric_cards,
    section_header,
    setup,
)
from ui_components import (
    KPIItem,
    TrendItem,
    render_data_explorer,
    render_info_card,
    render_insight_panel,
    render_summary_card,
    render_trend_cards,
)

from src.samsung_health.metrics import WEEKDAY_ORDER, compute_sleep_overview_kpis


def _compute_window_trend(
    series: pd.Series,
    *,
    label: str,
    unit: str,
    fmt: str,
    icon: str,
) -> TrendItem:
    """Compare recent window vs prior window on actual filtered observations."""
    clean = series.dropna()
    n = len(clean)
    if n < 6:
        val = f"{clean.mean():{fmt}} {unit}".strip() if n > 0 else "—"
        return TrendItem(
            label=label,
            current_value=val,
            delta_text="Data belum cukup",
            direction="flat",
            context=f"Minimal 6 observasi (tersedia {n})",
            icon=icon,
        )
    window = min(30, n // 2)
    recent = float(clean.iloc[-window:].mean())
    prior = float(clean.iloc[-2 * window : -window].mean())
    diff = recent - prior
    pct = (diff / prior * 100.0) if prior != 0 else 0.0
    direction = "up" if diff > 0.05 else ("down" if diff < -0.05 else "flat")
    return TrendItem(
        label=label,
        current_value=f"{recent:{fmt}} {unit}".strip(),
        delta_text=f"{diff:+{fmt}} {unit} ({pct:+.1f}%)".strip(),
        direction=direction,
        context=f"{window} obs terakhir vs {window} obs sebelumnya",
        icon=icon,
    )


def _sleep_duration_categories(sleep_df: pd.DataFrame) -> pd.DataFrame:
    """Categorize valid sleep nights into duration bands for donut composition."""
    bins = [0, 360, 420, 480, 1440]
    labels = ["< 6 jam", "6–7 jam", "7–8 jam", "> 8 jam"]
    cats = pd.cut(
        sleep_df["sleep_duration_minutes"],
        bins=bins,
        labels=labels,
        right=False,
    )
    counts = cats.value_counts().reindex(labels, fill_value=0).reset_index()
    counts.columns = ["Kategori", "Jumlah Malam"]
    return counts[counts["Jumlah Malam"] > 0]


def render() -> None:
    """Render the Overview page with validated research KPIs, trends, and grounded insights."""
    setup(
        "Dashboard",
        "Ringkasan KPI tidur & aktivitas, tren berkala, komposisi durasi, dan eksplorasi data.",
    )
    df = analysis_data()
    if df.empty:
        empty_state("Data tidak tersedia untuk filter yang dipilih.")
        return

    sleep_df = df.dropna(subset=["sleep_duration_minutes"]).copy()
    missing_sleep = int(df["sleep_duration_minutes"].isna().sum())
    kpis = compute_sleep_overview_kpis(sleep_df)

    mean_min = float(sleep_df["sleep_duration_minutes"].mean()) if not sleep_df.empty else 0.0
    median_min = float(sleep_df["sleep_duration_minutes"].median()) if not sleep_df.empty else 0.0
    mean_steps = float(df["step_count"].mean())
    mean_active = float(df["active_time_minutes"].mean())
    coverage_pct = (len(sleep_df) / len(df) * 100.0) if len(df) else 0.0

    sleep_spark = (
        sleep_df["sleep_duration_minutes"].tail(30).tolist() if not sleep_df.empty else None
    )
    steps_spark = df["step_count"].dropna().tail(30).tolist()
    active_spark = df["active_time_minutes"].dropna().tail(30).tolist()

    # 1. KPI Cards Row
    metric_cards(
        [
            KPIItem(
                label="Rata-rata durasi tidur",
                value=f"{mean_min:.1f} mnt" if not sleep_df.empty else "—",
                caption=f"{kpis['avg_duration_h']:.2f} jam · median {median_min:.0f} mnt",
                chart_data=sleep_spark,
                chart_type="area",
                help_text="Rata-rata durasi tidur utama pada hari dengan catatan tidur valid.",
            ),
            KPIItem(
                label="Rata-rata langkah",
                value=f"{mean_steps:,.0f}",
                caption=f"langkah/hari (n={int(df['step_count'].notna().sum())})",
                chart_data=steps_spark or None,
                chart_type="bar",
                help_text="Rata-rata jumlah langkah harian pada periode filter aktif.",
            ),
            KPIItem(
                label="Rata-rata active time",
                value=f"{mean_active:.1f} mnt",
                caption="konversi empiris*",
                chart_data=active_spark or None,
                chart_type="line",
                help_text="Rata-rata waktu aktif harian (hasil konversi empiris).",
            ),
            KPIItem(
                label="Cakupan observasi tidur",
                value=f"{coverage_pct:.1f}%",
                caption=f"{len(sleep_df)} / {len(df)} hari ({missing_sleep} hilang)",
                help_text="Proporsi hari kalender dengan catatan tidur valid (tanpa imputasi).",
            ),
        ]
    )

    # 2. Information Card (Dataset & Sync Status)
    snap = get_data_snapshot()
    source_label = "CSV Kanonik" if snap.primary_exists else "Synthetic Fallback"
    last_sync = st.session_state.get("last_data_refresh_at", snap.checked_at)
    render_info_card(
        "Informasi dataset & status pembaruan",
        items=[
            ("Periode", f"{df['date'].min():%d %b %Y} – {df['date'].max():%d %b %Y}"),
            ("Hari tercatat", f"{len(df)} hari ({len(sleep_df)} tidur valid)"),
            ("Sumber", source_label),
            ("Sinkron terakhir", str(last_sync)),
        ],
        status_badge=("Real-time aktif", "green", ":material/sync:")
        if st.session_state.get("auto_refresh_enabled", True)
        else ("Manual", "gray", ":material/pause_circle:"),
        icon=":material/database:",
    )

    # 3. Trend Cards Row (Recent vs Prior Window)
    render_trend_cards(
        [
            _compute_window_trend(
                sleep_df["sleep_duration_minutes"],
                label="Tren durasi tidur",
                unit="mnt",
                fmt=".1f",
                icon=":material/bedtime:",
            ),
            _compute_window_trend(
                df["step_count"],
                label="Tren langkah harian",
                unit="langkah",
                fmt=",.0f",
                icon=":material/directions_walk:",
            ),
            _compute_window_trend(
                df["active_time_minutes"],
                label="Tren active time*",
                unit="mnt",
                fmt=".1f",
                icon=":material/timer:",
            ),
        ]
    )

    # 4. Main Interactive Trend Chart (8:4 Asymmetric Composition)
    ctrl_l, ctrl_r = st.columns([3, 2], vertical_alignment="bottom")
    with ctrl_l:
        selected_metric = (
            st.segmented_control(
                "Metrik tren utama",
                options=["Durasi Tidur", "Langkah Harian", "Active Time*"],
                default="Durasi Tidur",
                key="overview_trend_metric",
                width="stretch",
            )
            or "Durasi Tidur"
        )
    with ctrl_r:
        granularity = (
            st.segmented_control(
                "Agregasi periode",
                options=["Harian", "Mingguan", "Bulanan"],
                default="Harian",
                key="overview_granularity",
                width="stretch",
            )
            or "Harian"
        )

    metric_meta = {
        "Durasi Tidur": (
            "sleep_duration_minutes",
            "Durasi Tidur (menit)",
            "mnt",
            PALETTE["indigo_soft"],
        ),
        "Langkah Harian": ("step_count", "Langkah Harian", "langkah", PALETTE["indigo"]),
        "Active Time*": ("active_time_minutes", "Active Time (menit)*", "mnt", PALETTE["cyan"]),
    }
    col_name, y_label, unit, primary_color = metric_meta[selected_metric]

    main_col, side_col = st.columns([8, 4], gap="medium")

    with main_col, st.container(border=True):
        section_header(
            f"Tren {selected_metric.lower()} ({granularity.lower()})",
            "Gunakan kontrol di atas untuk mengganti metrik atau agregasi periode. "
            "Hari tanpa catatan tidur ditampilkan sebagai celah (tidak diimputasi).",
            icon=":material/show_chart:",
        )
        trend_df = df[["date", col_name]].copy()
        if granularity == "Harian":
            trend_df["rolling_7d"] = trend_df[col_name].rolling(7, min_periods=1).mean()
            figure = px.line(
                trend_df,
                x="date",
                y=[col_name, "rolling_7d"],
                color_discrete_sequence=[primary_color, PALETTE["cyan"]],
                labels={"date": "Tanggal", "value": y_label, "variable": "Seri"},
            )
            figure.for_each_trace(
                lambda trace: trace.update(
                    name={
                        col_name: f"{selected_metric} harian",
                        "rolling_7d": "Rata-rata bergerak 7 hari",
                    }[trace.name],
                    line=dict(width=2.5 if trace.name == "rolling_7d" else 1.4),
                )
            )
        else:
            freq = "W-MON" if granularity == "Mingguan" else "MS"
            agg = (
                trend_df.set_index("date")[col_name]
                .resample(freq)
                .mean()
                .dropna()
                .reset_index()
            )
            figure = px.area(
                agg,
                x="date",
                y=col_name,
                color_discrete_sequence=[primary_color],
                labels={"date": "Periode", col_name: f"Rata-rata {y_label}"},
            )
            figure.update_traces(mode="lines+markers", line=dict(width=2.4), marker=dict(size=6))

        show_chart(figure, f"Tren {selected_metric.lower()} ({granularity.lower()})", height=370)

    with side_col:
        weekday_days = int((~df["is_weekend"]).sum())
        weekend_days = int(df["is_weekend"].sum())
        wk_sleep = sleep_df.loc[~sleep_df["is_weekend"], "sleep_duration_minutes"]
        we_sleep = sleep_df.loc[sleep_df["is_weekend"], "sleep_duration_minutes"]

        insights = [
            f"**Cakupan periode:** {len(df)} hari "
            f"({weekday_days} kerja, {weekend_days} akhir pekan).",
            f"**Kelengkapan tidur:** {len(sleep_df)} malam valid ({coverage_pct:.1f}%); "
            f"{missing_sleep} hari hilang dipertahankan apa adanya.",
        ]
        if not wk_sleep.empty and not we_sleep.empty:
            diff_we = float(we_sleep.mean() - wk_sleep.mean())
            insights.append(
                f"**Akhir pekan vs kerja:** tidur akhir pekan {we_sleep.mean():.1f} mnt "
                f"vs kerja {wk_sleep.mean():.1f} mnt ({diff_we:+.1f} mnt)."
            )
        insights.append(
            f"**Aktivitas harian:** rata-rata {mean_steps:,.0f} langkah dan "
            f"{mean_active:.1f} mnt waktu aktif*."
        )

        render_insight_panel(
            "Temuan & pola teramati",
            insights,
            icon=":material/insights:",
            footnote=(
                "Temuan bersifat deskriptif pada data personal N = 1 dan tidak "
                "mengimplikasikan hubungan sebab-akibat."
            ),
        )

        active_series = df[col_name].dropna()
        if not active_series.empty:
            fmt_stat = ",.0f" if col_name == "step_count" else ".1f"
            render_summary_card(
                f"Statistik {selected_metric.lower()}",
                [
                    ("Rata-rata", f"{active_series.mean():{fmt_stat}} {unit}"),
                    ("Median", f"{active_series.median():{fmt_stat}} {unit}"),
                    ("Simpangan baku (SD)", f"{active_series.std():{fmt_stat}} {unit}"),
                    (
                        "Rentang Q1–Q3",
                        f"{active_series.quantile(0.25):{fmt_stat}} – "
                        f"{active_series.quantile(0.75):{fmt_stat}} {unit}",
                    ),
                    (
                        "Min – Maks",
                        f"{active_series.min():{fmt_stat}} – "
                        f"{active_series.max():{fmt_stat}} {unit}",
                    ),
                ],
                icon=":material/summarize:",
            )

    # 5. Complementary Two-Column Charts (Donut Composition + Weekday Activity Bar)
    comp_l, comp_r = st.columns([5, 7], gap="medium")

    with comp_l, st.container(border=True):
        section_header(
            "Komposisi kategori durasi tidur",
            "Proporsi malam valid berdasarkan rentang durasi tidur.",
            icon=":material/donut_large:",
        )
        if sleep_df.empty:
            empty_state("Belum ada observasi tidur valid untuk kategori durasi.")
        else:
            cat_df = _sleep_duration_categories(sleep_df)
            donut = go.Figure(
                data=[
                    go.Pie(
                        labels=cat_df["Kategori"],
                        values=cat_df["Jumlah Malam"],
                        hole=0.58,
                        marker=dict(
                            colors=[
                                PALETTE["rose"],
                                PALETTE["amber"],
                                PALETTE["indigo"],
                                PALETTE["cyan"],
                            ]
                        ),
                        textinfo="percent",
                        hovertemplate="%{label}<br>%{value} malam (%{percent})<extra></extra>",
                    )
                ]
            )
            donut.update_layout(
                annotations=[
                    dict(
                        text=f"<b>{len(sleep_df)}</b><br>malam",
                        x=0.5,
                        y=0.5,
                        font_size=14,
                        showarrow=False,
                    )
                ],
                hovermode="closest",
            )
            show_chart(donut, "Donut chart komposisi kategori durasi tidur", height=300)

    with comp_r, st.container(border=True):
        section_header(
            "Rata-rata langkah menurut hari",
            "Perbandingan intensitas langkah Senin–Minggu (akhir pekan disorot cyan).",
            icon=":material/bar_chart:",
        )
        wk_steps = (
            df.groupby("weekday", as_index=False)["step_count"]
            .mean()
            .assign(
                weekday=lambda d: pd.Categorical(
                    d["weekday"], categories=WEEKDAY_ORDER, ordered=True
                )
            )
            .sort_values("weekday")
        )
        wk_steps["Kelompok"] = wk_steps["weekday"].isin(["Saturday", "Sunday"]).map(
            {True: "Akhir pekan", False: "Hari kerja"}
        )
        bar_fig = px.bar(
            wk_steps,
            x="weekday",
            y="step_count",
            color="Kelompok",
            color_discrete_map={
                "Hari kerja": PALETTE["indigo"],
                "Akhir pekan": PALETTE["cyan"],
            },
            labels={"weekday": "Hari", "step_count": "Rata-rata Langkah"},
        )
        bar_fig.update_layout(hovermode="closest")
        show_chart(bar_fig, "Rata-rata langkah harian berdasarkan hari dalam seminggu", height=300)

    # 6. Expandable Full Statistical Summary
    with st.expander("Ringkasan statistik deskriptif lengkap", icon=":material/analytics:"):
        stat_cols = [
            ("Durasi tidur (mnt)", "sleep_duration_minutes"),
            ("Jam tidur (desimal)", "bedtime_hour"),
            ("Jam bangun (desimal)", "wake_hour"),
            ("Langkah harian", "step_count"),
            ("Active time (mnt)*", "active_time_minutes"),
        ]
        desc_rows = []
        for label_txt, col in stat_cols:
            if col in df.columns:
                s = df[col].dropna()
                if not s.empty:
                    desc_rows.append(
                        {
                            "Variabel": label_txt,
                            "n": int(len(s)),
                            "Mean": round(float(s.mean()), 2),
                            "SD": round(float(s.std()), 2),
                            "Min": round(float(s.min()), 2),
                            "Q1": round(float(s.quantile(0.25)), 2),
                            "Median": round(float(s.median()), 2),
                            "Q3": round(float(s.quantile(0.75)), 2),
                            "Max": round(float(s.max()), 2),
                        }
                    )
        if desc_rows:
            st.dataframe(
                pd.DataFrame(desc_rows),
                hide_index=True,
                width="stretch",
                alt="Tabel statistik deskriptif lengkap variabel tidur dan aktivitas",
            )

    # 7. Data Explorer
    render_data_explorer(
        df,
        key_prefix="overview",
        title="Eksplorasi dataset terfilter",
        description="Cari tanggal atau hari tertentu, pilih kolom, dan unduh data terfilter.",
        default_columns=[
            "date",
            "weekday",
            "sleep_duration_minutes",
            "bedtime_hour",
            "wake_hour",
            "step_count",
            "active_time_minutes",
            "is_weekend",
        ],
        filename="samsung_health_overview_filtered.csv",
        alt="Tabel eksplorasi dataset Samsung Health sesuai filter aktif",
    )

    st.caption(
        "*Catatan: Satuan `active_time_minutes` merupakan hasil konversi empiris dan masih "
        "memiliki keterbatasan verifikasi sumber mentah Samsung Health."
    )
