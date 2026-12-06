"""Focused Descriptive & Exploratory Analysis for Samsung Health Dataset.

Research Title:
    "Analisis Deskriptif dan Eksploratif Pola Durasi Tidur serta Aktivitas Harian
    Berbasis Data Rekaman Samsung Health (Periode Oktober 2025–November 2026)"

Canonical Source (read-only):
    data_processed/samsung_health_merged.csv

Main Analysis Period:
    2025-10-01 to 2026-11-18 (inclusive)

Sensitivity Comparison Period:
    2024-11-09 to 2026-11-18 (full dataset)

Constraints:
    - No supervised regression, no K-Means, no imputation, no outlier removal.
    - No causal or predictive claims.
    - Circular statistics used for bedtime_hour and wake_hour.
    - Complete pairs used for correlation analysis.
"""

from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
from scipy.stats import pearsonr, spearmanr

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data_processed" / "samsung_health_merged.csv"
VIS_DIR = ROOT / "docs" / "assets" / "visualizations"
OUT_DIR = ROOT / "reports" / "focused_analysis"

MAIN_START = pd.Timestamp("2025-10-01")
MAIN_END = pd.Timestamp("2026-11-18")
FULL_START = pd.Timestamp("2024-11-09")
FULL_END = pd.Timestamp("2026-11-18")

DAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]
DAY_LABELS_ID = {
    "Monday": "Senin",
    "Tuesday": "Selasa",
    "Wednesday": "Rabu",
    "Thursday": "Kamis",
    "Friday": "Jumat",
    "Saturday": "Sabtu",
    "Sunday": "Minggu",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def descriptive_stats(series: pd.Series, include_zeros: bool = False) -> dict:
    s = pd.to_numeric(series, errors="coerce").dropna()
    n = int(len(s))
    if n == 0:
        return {"n": 0}
    q1 = float(s.quantile(0.25))
    q3 = float(s.quantile(0.75))
    iqr = q3 - q1
    lo = q1 - 1.5 * iqr
    hi = q3 + 1.5 * iqr
    outliers_low = int((s < lo).sum())
    outliers_high = int((s > hi).sum())
    res = {
        "n": n,
        "mean": round(float(s.mean()), 2),
        "std": round(float(s.std(ddof=1)), 2) if n > 1 else None,
        "min": round(float(s.min()), 2),
        "q1": round(q1, 2),
        "median": round(float(s.median()), 2),
        "q3": round(q3, 2),
        "iqr": round(iqr, 2),
        "max": round(float(s.max()), 2),
        "iqr_lower_fence": round(lo, 2),
        "iqr_upper_fence": round(hi, 2),
        "iqr_outlier_low_n": outliers_low,
        "iqr_outlier_high_n": outliers_high,
        "iqr_outlier_total_n": outliers_low + outliers_high,
    }
    if include_zeros:
        res["zero_n"] = int((s == 0).sum())
        res["zero_pct"] = round(float((s == 0).mean() * 100), 2)
    return res


def hours_to_hhmm(h: float) -> str:
    h_mod = h % 24.0
    total_min = int(round(h_mod * 60)) % (24 * 60)
    hh, mm = divmod(total_min, 60)
    return f"{hh:02d}:{mm:02d}"


def circular_hour_stats(series: pd.Series, shift_midnight: bool = False) -> dict:
    """Compute circular mean, resultant length R, and circular SD for 24-hour clock data.

    Also computes shifted-clock median/IQR when shift_midnight=True (hours < 12 shifted by +24)
    so bedtimes crossing midnight (e.g., 23:00 to 02:00) have a valid continuous order.
    """
    s = pd.to_numeric(series, errors="coerce").dropna()
    n = int(len(s))
    if n == 0:
        return {"n": 0}
    theta = 2.0 * np.pi * (s.values % 24.0) / 24.0
    sin_mean = float(np.mean(np.sin(theta)))
    cos_mean = float(np.mean(np.cos(theta)))
    R = float(np.hypot(sin_mean, cos_mean))
    mean_angle = float(np.arctan2(sin_mean, cos_mean)) % (2.0 * np.pi)
    circ_mean_hour = mean_angle * 24.0 / (2.0 * np.pi)
    circ_sd_rad = float(np.sqrt(max(0.0, -2.0 * np.log(max(R, 1e-12)))))
    circ_sd_hours = circ_sd_rad * 24.0 / (2.0 * np.pi)

    if shift_midnight:
        shifted = np.where(s.values < 12.0, s.values + 24.0, s.values)
        q1_s = float(np.percentile(shifted, 25))
        med_s = float(np.percentile(shifted, 50))
        q3_s = float(np.percentile(shifted, 75))
        iqr_h = q3_s - q1_s
        q1_h, med_h, q3_h = q1_s % 24.0, med_s % 24.0, q3_s % 24.0
    else:
        q1_h = float(s.quantile(0.25))
        med_h = float(s.median())
        q3_h = float(s.quantile(0.75))
        iqr_h = q3_h - q1_h

    return {
        "n": n,
        "circular_mean_hour": round(circ_mean_hour, 2),
        "circular_mean_hhmm": hours_to_hhmm(circ_mean_hour),
        "resultant_length_R": round(R, 4),
        "circular_sd_hours": round(circ_sd_hours, 2),
        "median_hour": round(med_h, 2),
        "median_hhmm": hours_to_hhmm(med_h),
        "q1_hour": round(q1_h, 2),
        "q1_hhmm": hours_to_hhmm(q1_h),
        "q3_hour": round(q3_h, 2),
        "q3_hhmm": hours_to_hhmm(q3_h),
        "iqr_hours": round(iqr_h, 2),
        "clock_representation": "shifted_midnight (hours<12 + 24)"
        if shift_midnight
        else "standard (0-24)",
    }


def correlation_pair(df: pd.DataFrame, x_col: str, y_col: str) -> dict:
    pair = df[[x_col, y_col]].dropna()
    n = int(len(pair))
    if n < 3 or pair[x_col].nunique() < 2 or pair[y_col].nunique() < 2:
        return {
            "x": x_col,
            "y": y_col,
            "n": n,
            "pearson_r": None,
            "pearson_p": None,
            "spearman_rho": None,
            "spearman_p": None,
        }
    pr, pp = pearsonr(pair[x_col], pair[y_col])
    sr, sp = spearmanr(pair[x_col], pair[y_col])
    return {
        "x": x_col,
        "y": y_col,
        "n": n,
        "pearson_r": round(float(pr), 4),
        "pearson_p": round(float(pp), 4),
        "spearman_rho": round(float(sr), 4),
        "spearman_p": round(float(sp), 4),
    }


def setup_plot_style() -> None:
    plt.style.use("seaborn-v0_8-whitegrid")
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
        }
    )


def save_fig(
    fig: plt.Figure, filename: str, *, tight_layout: bool = True
) -> str:
    VIS_DIR.mkdir(parents=True, exist_ok=True)
    path = VIS_DIR / filename
    if tight_layout:
        fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path.relative_to(ROOT).as_posix()


def spearman_correlation_figure(
    df_main: pd.DataFrame, df_full: pd.DataFrame
) -> plt.Figure:
    """Create comparable Spearman heatmaps with a separate shared colorbar."""
    cols = ["sleep_duration_minutes", "step_count", "active_time_minutes"]
    short_labels = [
        "Durasi Tidur\n(menit)",
        "Step Count\n(langkah)",
        "Active Time\n(menit kand.)",
    ]
    periods = [
        (df_main, "Korelasi Spearman — Periode Utama\n(2025-10-01 s.d. 2026-11-18)"),
        (df_full, "Korelasi Spearman — Seluruh Periode\n(2024-11-09 s.d. 2026-11-18)"),
    ]
    fig = plt.figure(figsize=(11.2, 6.0))
    grid = fig.add_gridspec(1, 3, width_ratios=(1, 1, 0.04), wspace=0.18)
    axes = [fig.add_subplot(grid[0, index]) for index in range(2)]
    colorbar_axis = fig.add_subplot(grid[0, 2])
    images = []
    for ax, (sub_df, title) in zip(axes, periods, strict=True):
        corr_mat = sub_df[cols].corr(method="spearman")
        image = ax.imshow(corr_mat, vmin=-1, vmax=1, cmap="coolwarm")
        images.append(image)
        ax.set_xticks(range(3))
        ax.set_xticklabels(short_labels, fontsize=9)
        ax.set_yticks(range(3))
        ax.set_yticklabels(short_labels, fontsize=9)
        if ax is axes[1]:
            ax.tick_params(axis="y", labelleft=False)
        ax.set_title(title)
        for i in range(3):
            for j in range(3):
                pair_n = int(sub_df[[cols[i], cols[j]]].dropna().shape[0])
                value = corr_mat.iloc[i, j]
                text_color = "white" if abs(value) > 0.6 else "black"
                ax.text(
                    j,
                    i,
                    f"{value:.3f}\n(n={pair_n})",
                    ha="center",
                    va="center",
                    color=text_color,
                    fontsize=9,
                )

    fig.subplots_adjust(left=0.15, right=0.94, bottom=0.19, top=0.83)
    colorbar = fig.colorbar(
        images[-1],
        cax=colorbar_axis,
        ticks=np.linspace(-1.0, 1.0, 5),
    )
    colorbar.set_label("Koefisien Korelasi Spearman (ρ)")
    return fig


def generate_visualizations(
    df_main: pd.DataFrame,
    df_full: pd.DataFrame,
    sleep_circ_bed: dict,
    sleep_circ_wake: dict,
    monthly_df: pd.DataFrame,
    quarterly_df: pd.DataFrame,
    corr_main: dict,
    corr_full: dict,
) -> list[str]:
    setup_plot_style()
    created = []
    period_label = "Periode Utama: 2025-10-01 s.d. 2026-11-18"

    # 1. Histogram durasi tidur
    s_dur = df_main["sleep_duration_minutes"].dropna()
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.hist(s_dur, bins=24, color="#4C78A8", edgecolor="white", alpha=0.88)
    ax.axvline(
        s_dur.mean(),
        color="#E45756",
        linestyle="--",
        linewidth=1.8,
        label=f"Mean = {s_dur.mean():.1f} menit",
    )
    ax.axvline(
        s_dur.median(),
        color="#2CA02C",
        linestyle="-",
        linewidth=1.8,
        label=f"Median = {s_dur.median():.1f} menit",
    )
    ax.set_title(f"Distribusi Durasi Tidur Tercatat (n = {len(s_dur)})\n{period_label}")
    ax.set_xlabel("Durasi Tidur Tercatat (menit)")
    ax.set_ylabel("Frekuensi (Jumlah Hari)")
    ax.legend(frameon=True, facecolor="white")
    created.append(save_fig(fig, "fokus-histogram-durasi-tidur.png"))

    # 2. Boxplot durasi tidur
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    ax.boxplot(
        s_dur,
        vert=False,
        patch_artist=True,
        widths=0.45,
        boxprops={"facecolor": "#94B4D2", "edgecolor": "#2F4B7C", "linewidth": 1.4},
        medianprops={"color": "#D62728", "linewidth": 2.0},
        whiskerprops={"color": "#2F4B7C", "linewidth": 1.2},
        capprops={"color": "#2F4B7C", "linewidth": 1.2},
        flierprops={"marker": "o", "markerfacecolor": "#E45756", "markersize": 5, "alpha": 0.75},
    )
    q1, med, q3 = s_dur.quantile(0.25), s_dur.median(), s_dur.quantile(0.75)
    ax.annotate(f"Q1={q1:.1f}", xy=(q1, 1.26), ha="center", fontsize=9, color="#2F4B7C")
    ax.annotate(
        f"Median={med:.1f}",
        xy=(med, 0.72),
        ha="center",
        fontsize=9,
        color="#D62728",
        fontweight="bold",
    )
    ax.annotate(f"Q3={q3:.1f}", xy=(q3, 1.26), ha="center", fontsize=9, color="#2F4B7C")
    ax.set_yticks([])
    ax.set_title(
        f"Boxplot Sebaran Durasi Tidur Tercatat (n = {len(s_dur)}, "
        f"IQR = {q3 - q1:.1f} menit)\n{period_label}"
    )
    ax.set_xlabel("Durasi Tidur Tercatat (menit)")
    created.append(save_fig(fig, "fokus-boxplot-durasi-tidur.png"))

    # 3. Distribusi waktu mulai tidur (shifted around midnight) & waktu bangun
    bed = df_main["bedtime_hour"].dropna()
    wake = df_main["wake_hour"].dropna()
    bed_shifted = np.where(bed < 12.0, bed + 24.0, bed)
    circ_bed_shifted = sleep_circ_bed["circular_mean_hour"] + (
        24.0 if sleep_circ_bed["circular_mean_hour"] < 12.0 else 0.0
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.6))
    bins_bed = np.arange(18, 36.5, 1.0)
    ax1.hist(bed_shifted, bins=bins_bed, color="#54A24B", edgecolor="white", alpha=0.88)
    ax1.axvline(
        circ_bed_shifted,
        color="#E45756",
        linestyle="--",
        linewidth=1.8,
        label=f"Circular Mean = {sleep_circ_bed['circular_mean_hhmm']}",
    )
    xticks_bed = np.arange(18, 37, 2)
    ax1.set_xticks(xticks_bed)
    ax1.set_xticklabels([f"{int(x % 24):02d}:00" for x in xticks_bed], rotation=30, ha="right")
    ax1.set_title(f"Waktu Mulai Tidur (n = {len(bed)})\nSkala Kontinu Melintasi Tengah Malam")
    ax1.set_xlabel("Jam Mulai Tidur (WIB / Lokal Kandidat)")
    ax1.set_ylabel("Frekuensi (Jumlah Hari)")
    ax1.legend(frameon=True, facecolor="white")

    bins_wake = np.arange(0, 24.5, 1.0)
    ax2.hist(wake, bins=bins_wake, color="#72B7B2", edgecolor="white", alpha=0.88)
    ax2.axvline(
        sleep_circ_wake["circular_mean_hour"],
        color="#E45756",
        linestyle="--",
        linewidth=1.8,
        label=f"Circular Mean = {sleep_circ_wake['circular_mean_hhmm']}",
    )
    xticks_wake = np.arange(0, 25, 2)
    ax2.set_xticks(xticks_wake)
    ax2.set_xticklabels([f"{int(x % 24):02d}:00" for x in xticks_wake], rotation=30, ha="right")
    ax2.set_title(f"Waktu Bangun Tidur (n = {len(wake)})\nSkala 24 Jam")
    ax2.set_xlabel("Jam Bangun Tidur (WIB / Lokal Kandidat)")
    ax2.set_ylabel("Frekuensi (Jumlah Hari)")
    ax2.legend(frameon=True, facecolor="white")

    fig.suptitle(
        f"Distribusi Waktu Mulai dan Bangun Tidur — {period_label}",
        fontsize=13,
        fontweight="bold",
        y=1.02,
    )
    created.append(save_fig(fig, "fokus-distribusi-waktu-tidur-bangun.png"))

    # 4. Pola durasi tidur berdasarkan hari dalam minggu
    fig, ax = plt.subplots(figsize=(10, 4.8))
    day_data = [
        df_main.loc[df_main["weekday"] == d, "sleep_duration_minutes"].dropna().values
        for d in DAY_ORDER
    ]
    day_labels = [
        f"{DAY_LABELS_ID[d]}\n(n={len(vals)})" for d, vals in zip(DAY_ORDER, day_data, strict=True)
    ]
    ax.boxplot(
        day_data,
        tick_labels=day_labels,
        patch_artist=True,
        boxprops={"facecolor": "#B279A2", "alpha": 0.72, "edgecolor": "#5E3C58"},
        medianprops={"color": "#1F1F1F", "linewidth": 1.8},
        flierprops={"marker": "o", "markersize": 4, "alpha": 0.6},
    )
    means = [float(np.mean(v)) for v in day_data]
    ax.plot(
        range(1, 8),
        means,
        color="#E45756",
        marker="D",
        markersize=6,
        linewidth=1.5,
        label="Mean per Hari",
    )
    ax.set_title(
        f"Pola Durasi Tidur Berdasarkan Hari dalam Minggu (Tanggal Bangun)\n{period_label}"
    )
    ax.set_ylabel("Durasi Tidur Tercatat (menit)")
    ax.legend(frameon=True, facecolor="white")
    created.append(save_fig(fig, "fokus-tidur-hari-minggu.png"))

    # 5. Perbandingan Hari Kerja vs Akhir Pekan (Tidur & Aktivitas)
    wkday = df_main[df_main["is_weekend"] == 0]
    wkend = df_main[df_main["is_weekend"] == 1]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6))

    sleep_wd = wkday["sleep_duration_minutes"].dropna()
    sleep_we = wkend["sleep_duration_minutes"].dropna()
    ax1.boxplot(
        [sleep_wd, sleep_we],
        tick_labels=[f"Hari Kerja\n(n={len(sleep_wd)})", f"Akhir Pekan\n(n={len(sleep_we)})"],
        patch_artist=True,
        boxprops={"facecolor": "#4C78A8", "alpha": 0.75},
        medianprops={"color": "#E45756", "linewidth": 2.0},
    )
    ax1.set_title("Durasi Tidur: Hari Kerja vs Akhir Pekan")
    ax1.set_ylabel("Durasi Tidur Tercatat (menit)")

    step_wd = wkday["step_count"].dropna()
    step_we = wkend["step_count"].dropna()
    ax2.boxplot(
        [step_wd, step_we],
        tick_labels=[f"Hari Kerja\n(n={len(step_wd)})", f"Akhir Pekan\n(n={len(step_we)})"],
        patch_artist=True,
        boxprops={"facecolor": "#F58518", "alpha": 0.75},
        medianprops={"color": "#1F1F1F", "linewidth": 2.0},
    )
    ax2.set_title("Jumlah Langkah (step_count): Hari Kerja vs Akhir Pekan")
    ax2.set_ylabel("Jumlah Langkah (langkah/hari)")

    fig.suptitle(
        f"Perbandingan Hari Kerja vs Akhir Pekan — {period_label}",
        fontsize=13,
        fontweight="bold",
        y=1.02,
    )
    created.append(save_fig(fig, "fokus-perbandingan-weekday-weekend.png"))

    # 6. Tren durasi tidur bulanan & kuartalan
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.5, 7.2))
    x_m = np.arange(len(monthly_df))
    ax1.fill_between(
        x_m,
        monthly_df["sleep_q1"],
        monthly_df["sleep_q3"],
        color="#4C78A8",
        alpha=0.22,
        label="Rentang IQR (Q1–Q3)",
    )
    ax1.plot(
        x_m,
        monthly_df["sleep_mean"],
        color="#4C78A8",
        marker="o",
        linewidth=2.0,
        label="Mean Bulanan",
    )
    ax1.plot(
        x_m,
        monthly_df["sleep_median"],
        color="#E45756",
        marker="s",
        linestyle="--",
        linewidth=1.6,
        label="Median Bulanan",
    )
    ax1.set_xticks(x_m)
    ax1.set_xticklabels(monthly_df.index, rotation=35, ha="right")
    ax1.set_ylabel("Durasi Tidur (menit)")
    ax1.set_title(f"Tren Bulanan Durasi Tidur Tercatat — {period_label}")
    ax1.legend(frameon=True, facecolor="white")

    x_q = np.arange(len(quarterly_df))
    bars = ax2.bar(
        x_q,
        quarterly_df["sleep_mean"],
        color="#72B7B2",
        alpha=0.85,
        edgecolor="#2F4B7C",
        width=0.55,
    )
    ax2.errorbar(
        x_q,
        quarterly_df["sleep_mean"],
        yerr=quarterly_df["sleep_std"],
        fmt="none",
        ecolor="#2F4B7C",
        capsize=5,
        linewidth=1.4,
        label="± 1 SD",
    )
    for bar, (_, row) in zip(bars, quarterly_df.iterrows(), strict=True):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 8,
            f"{row['sleep_mean']:.1f}\n(n={int(row['sleep_n'])})",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )
    ax2.set_xticks(x_q)
    ax2.set_xticklabels(quarterly_df.index)
    ax2.set_ylabel("Durasi Tidur (menit)")
    ax2.set_title("Perbandingan Kuartalan Durasi Tidur Tercatat (Mean ± SD)")
    ax2.set_ylim(0, max(quarterly_df["sleep_mean"] + quarterly_df["sleep_std"]) * 1.18)
    ax2.legend(frameon=True, facecolor="white")
    created.append(save_fig(fig, "fokus-tren-tidur-bulanan-kuartalan.png"))

    # 7. Distribusi step_count
    steps = df_main["step_count"].dropna()
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(8.8, 5.4), gridspec_kw={"height_ratios": [3.2, 1]}, sharex=True
    )
    ax1.hist(steps, bins=28, color="#F58518", edgecolor="white", alpha=0.88)
    ax1.axvline(
        steps.mean(),
        color="#4C78A8",
        linestyle="--",
        linewidth=1.8,
        label=f"Mean = {steps.mean():.1f}",
    )
    ax1.axvline(
        steps.median(),
        color="#2CA02C",
        linestyle="-",
        linewidth=1.8,
        label=f"Median = {steps.median():.1f}",
    )
    ax1.set_title(
        f"Distribusi Jumlah Langkah Harian (step_count, n = {len(steps)}, "
        f"nol = {int((steps == 0).sum())})\n{period_label}"
    )
    ax1.set_ylabel("Frekuensi (Jumlah Hari)")
    ax1.legend(frameon=True, facecolor="white")
    ax2.boxplot(
        steps,
        vert=False,
        patch_artist=True,
        widths=0.5,
        boxprops={"facecolor": "#F58518", "alpha": 0.65},
        medianprops={"color": "#1F1F1F", "linewidth": 1.8},
    )
    ax2.set_yticks([])
    ax2.set_xlabel("Jumlah Langkah (langkah; batas agregasi harian belum terverifikasi)")
    created.append(save_fig(fig, "fokus-distribusi-step-count.png"))

    # 8. Distribusi active_time_minutes
    act = df_main["active_time_minutes"].dropna()
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(8.8, 5.4), gridspec_kw={"height_ratios": [3.2, 1]}, sharex=True
    )
    ax1.hist(act, bins=28, color="#E45756", edgecolor="white", alpha=0.85)
    ax1.axvline(
        act.mean(), color="#4C78A8", linestyle="--", linewidth=1.8, label=f"Mean = {act.mean():.1f}"
    )
    ax1.axvline(
        act.median(),
        color="#2CA02C",
        linestyle="-",
        linewidth=1.8,
        label=f"Median = {act.median():.1f}",
    )
    ax1.set_title(
        f"Distribusi Active Time Harian (n = {len(act)}, "
        f"nol = {int((act == 0).sum())})\n{period_label}"
    )
    ax1.set_ylabel("Frekuensi (Jumlah Hari)")
    ax1.legend(frameon=True, facecolor="white")
    ax2.boxplot(
        act,
        vert=False,
        patch_artist=True,
        widths=0.5,
        boxprops={"facecolor": "#E45756", "alpha": 0.65},
        medianprops={"color": "#1F1F1F", "linewidth": 1.8},
    )
    ax2.set_yticks([])
    ax2.set_xlabel("Active Time (menit kandidat; satuan & batas agregasi belum terverifikasi)")
    created.append(save_fig(fig, "fokus-distribusi-active-time.png"))

    # 9. Tren aktivitas bulanan & kuartalan
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.5, 6.8), sharex=True)
    ax1.plot(
        x_m,
        monthly_df["step_mean"],
        color="#F58518",
        marker="o",
        linewidth=2.0,
        label="Mean Bulanan",
    )
    ax1.plot(
        x_m,
        monthly_df["step_median"],
        color="#4C78A8",
        marker="s",
        linestyle="--",
        linewidth=1.6,
        label="Median Bulanan",
    )
    ax1.set_ylabel("Jumlah Langkah (langkah)")
    ax1.set_title(
        f"Tren Bulanan Aktivitas Harian (step_count & active_time_minutes) — {period_label}"
    )
    ax1.legend(frameon=True, facecolor="white")

    ax2.plot(
        x_m,
        monthly_df["active_mean"],
        color="#E45756",
        marker="o",
        linewidth=2.0,
        label="Mean Bulanan",
    )
    ax2.plot(
        x_m,
        monthly_df["active_median"],
        color="#2CA02C",
        marker="s",
        linestyle="--",
        linewidth=1.6,
        label="Median Bulanan",
    )
    ax2.set_xticks(x_m)
    ax2.set_xticklabels(monthly_df.index, rotation=35, ha="right")
    ax2.set_ylabel("Active Time (menit kandidat)")
    ax2.set_xlabel("Bulan Pengamatan")
    ax2.legend(frameon=True, facecolor="white")
    created.append(save_fig(fig, "fokus-tren-aktivitas-bulanan.png"))

    # 10. Scatter plot hubungan aktivitas dan durasi tidur (tanpa garis regresi/prediksi)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.9))
    p1 = df_main[["step_count", "sleep_duration_minutes"]].dropna()
    c1 = corr_main["step_count__sleep_duration_minutes"]
    ax1.scatter(
        p1["step_count"],
        p1["sleep_duration_minutes"],
        alpha=0.58,
        color="#4C78A8",
        edgecolors="white",
        linewidth=0.4,
        s=36,
    )
    ax1.set_title(
        f"step_count vs sleep_duration_minutes (n = {c1['n']})\n"
        f"Pearson r = {c1['pearson_r']:.3f} (p={c1['pearson_p']:.3f}) | "
        f"Spearman ρ = {c1['spearman_rho']:.3f} (p={c1['spearman_p']:.3f})"
    )
    ax1.set_xlabel("Jumlah Langkah (langkah; tanggal kalender sama)")
    ax1.set_ylabel("Durasi Tidur Tercatat (menit)")

    p2 = df_main[["active_time_minutes", "sleep_duration_minutes"]].dropna()
    c2 = corr_main["active_time_minutes__sleep_duration_minutes"]
    ax2.scatter(
        p2["active_time_minutes"],
        p2["sleep_duration_minutes"],
        alpha=0.58,
        color="#E45756",
        edgecolors="white",
        linewidth=0.4,
        s=36,
    )
    ax2.set_title(
        f"active_time_minutes vs sleep_duration_minutes (n = {c2['n']})\n"
        f"Pearson r = {c2['pearson_r']:.3f} (p={c2['pearson_p']:.3f}) | "
        f"Spearman ρ = {c2['spearman_rho']:.3f} (p={c2['spearman_p']:.3f})"
    )
    ax2.set_xlabel("Active Time (menit kandidat; satuan belum terverifikasi)")
    ax2.set_ylabel("Durasi Tidur Tercatat (menit)")

    fig.suptitle(
        f"Asosiasi Eksploratif Non-Kausal pada Tanggal Kalender Sama — {period_label}",
        fontsize=12.5,
        fontweight="bold",
        y=1.02,
    )
    created.append(save_fig(fig, "fokus-scatter-aktivitas-tidur.png"))

    # 11. Heatmap korelasi (Spearman: Periode Utama vs Seluruh Periode)
    fig = spearman_correlation_figure(df_main, df_full)
    created.append(
        save_fig(fig, "fokus-heatmap-korelasi.png", tight_layout=False)
    )

    return created


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    VIS_DIR.mkdir(parents=True, exist_ok=True)

    source_sha256_before = sha256_file(SOURCE)
    df = pd.read_csv(SOURCE)
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="raise")
    df = df.sort_values("date").reset_index(drop=True)

    numeric_cols = [
        "sleep_duration_minutes",
        "sleep_interval_minutes",
        "bedtime_hour",
        "wake_hour",
        "step_count",
        "active_time_minutes",
        "secondary_sleep_session_count",
        "day_of_week",
        "is_weekend",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["weekday"] = df["date"].dt.day_name()
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["quarter"] = df["date"].dt.to_period("Q").astype(str)

    # Explicit calendar date filters
    df_full = df[df["date"].between(FULL_START, FULL_END)].copy()
    df_main = df[df["date"].between(MAIN_START, MAIN_END)].copy()

    # 1. Descriptive Statistics (Main Period)
    sleep_desc = {
        "sleep_duration_minutes": descriptive_stats(df_main["sleep_duration_minutes"]),
        "sleep_interval_minutes": descriptive_stats(df_main["sleep_interval_minutes"]),
        "bedtime_hour_circular": circular_hour_stats(df_main["bedtime_hour"], shift_midnight=True),
        "wake_hour_circular": circular_hour_stats(df_main["wake_hour"], shift_midnight=False),
    }
    activity_desc = {
        "step_count": descriptive_stats(df_main["step_count"], include_zeros=True),
        "active_time_minutes": descriptive_stats(
            df_main["active_time_minutes"], include_zeros=True
        ),
        "zero_both_n": int(
            (df_main["step_count"].eq(0) & df_main["active_time_minutes"].eq(0)).sum()
        ),
    }

    # Table 1: Sleep descriptive CSV
    t1_rows = [
        {
            "variable": "sleep_duration_minutes",
            "unit": "menit (kandidat)",
            **sleep_desc["sleep_duration_minutes"],
        },
        {
            "variable": "sleep_interval_minutes",
            "unit": "menit (interval start-end)",
            **sleep_desc["sleep_interval_minutes"],
        },
    ]
    pd.DataFrame(t1_rows).to_csv(OUT_DIR / "table_1_sleep_descriptive.csv", index=False)

    # Table 2: Activity descriptive CSV
    t2_rows = [
        {
            "variable": "step_count",
            "unit": "langkah (batas agregasi belum terverifikasi)",
            **activity_desc["step_count"],
        },
        {
            "variable": "active_time_minutes",
            "unit": "menit kandidat (satuan & agregasi belum terverifikasi)",
            **activity_desc["active_time_minutes"],
        },
    ]
    pd.DataFrame(t2_rows).to_csv(OUT_DIR / "table_2_activity_descriptive.csv", index=False)

    # 2. Weekday vs Weekend (Main Period)
    wk_rows = []
    for flag, label in [(0, "Hari Kerja (Senin-Jumat)"), (1, "Akhir Pekan (Sabtu-Minggu)")]:
        sub = df_main[df_main["is_weekend"] == flag]
        sd = descriptive_stats(sub["sleep_duration_minutes"])
        st = descriptive_stats(sub["step_count"], include_zeros=True)
        ac = descriptive_stats(sub["active_time_minutes"], include_zeros=True)
        bt = circular_hour_stats(sub["bedtime_hour"], shift_midnight=True)
        wk = circular_hour_stats(sub["wake_hour"], shift_midnight=False)
        wk_rows.append(
            {
                "group": label,
                "total_days": int(len(sub)),
                "sleep_n": sd["n"],
                "sleep_mean": sd["mean"],
                "sleep_std": sd["std"],
                "sleep_median": sd["median"],
                "sleep_iqr": sd["iqr"],
                "bedtime_circ_mean": bt["circular_mean_hhmm"],
                "wake_circ_mean": wk["circular_mean_hhmm"],
                "step_n": st["n"],
                "step_mean": st["mean"],
                "step_median": st["median"],
                "step_iqr": st["iqr"],
                "active_n": ac["n"],
                "active_mean": ac["mean"],
                "active_median": ac["median"],
                "active_iqr": ac["iqr"],
            }
        )
    wk_df = pd.DataFrame(wk_rows)
    wk_df.to_csv(OUT_DIR / "table_3_weekday_vs_weekend.csv", index=False)

    # 3. By Day of Week (Main Period)
    dow_rows = []
    for d in DAY_ORDER:
        sub = df_main[df_main["weekday"] == d]
        sd = descriptive_stats(sub["sleep_duration_minutes"])
        st = descriptive_stats(sub["step_count"])
        ac = descriptive_stats(sub["active_time_minutes"])
        bt = circular_hour_stats(sub["bedtime_hour"], shift_midnight=True)
        wk = circular_hour_stats(sub["wake_hour"], shift_midnight=False)
        dow_rows.append(
            {
                "day_en": d,
                "day_id": DAY_LABELS_ID[d],
                "total_days": int(len(sub)),
                "sleep_n": sd["n"],
                "sleep_mean": sd["mean"],
                "sleep_std": sd["std"],
                "sleep_median": sd["median"],
                "sleep_iqr": sd["iqr"],
                "bedtime_circ_mean": bt["circular_mean_hhmm"],
                "wake_circ_mean": wk["circular_mean_hhmm"],
                "step_n": st["n"],
                "step_mean": st["mean"],
                "step_median": st["median"],
                "active_n": ac["n"],
                "active_mean": ac["mean"],
                "active_median": ac["median"],
            }
        )
    dow_df = pd.DataFrame(dow_rows)
    dow_df.to_csv(OUT_DIR / "table_4_by_day_of_week.csv", index=False)

    # 4. Quarterly Comparison (Main Period)
    q_rows = []
    for q, grp in df_main.groupby("quarter", sort=True):
        sd = descriptive_stats(grp["sleep_duration_minutes"])
        st = descriptive_stats(grp["step_count"], include_zeros=True)
        ac = descriptive_stats(grp["active_time_minutes"], include_zeros=True)
        q_rows.append(
            {
                "quarter": q,
                "total_days": int(len(grp)),
                "sleep_n": sd["n"],
                "sleep_mean": sd["mean"],
                "sleep_std": sd["std"],
                "sleep_median": sd["median"],
                "sleep_iqr": sd["iqr"],
                "step_n": st["n"],
                "step_mean": st["mean"],
                "step_median": st["median"],
                "step_iqr": st["iqr"],
                "active_n": ac["n"],
                "active_mean": ac["mean"],
                "active_median": ac["median"],
                "active_iqr": ac["iqr"],
                "zero_steps_n": st.get("zero_n", 0),
            }
        )
    quarterly_df = pd.DataFrame(q_rows).set_index("quarter")
    quarterly_df.to_csv(OUT_DIR / "table_5_quarterly_comparison.csv")

    # 5. Monthly Trends (Main Period)
    m_rows = []
    for m, grp in df_main.groupby("month", sort=True):
        sd = descriptive_stats(grp["sleep_duration_minutes"])
        st = descriptive_stats(grp["step_count"], include_zeros=True)
        ac = descriptive_stats(grp["active_time_minutes"], include_zeros=True)
        m_rows.append(
            {
                "month": m,
                "total_days": int(len(grp)),
                "sleep_n": sd["n"],
                "sleep_mean": sd["mean"],
                "sleep_std": sd["std"],
                "sleep_q1": sd["q1"],
                "sleep_median": sd["median"],
                "sleep_q3": sd["q3"],
                "sleep_iqr": sd["iqr"],
                "step_n": st["n"],
                "step_mean": st["mean"],
                "step_median": st["median"],
                "active_n": ac["n"],
                "active_mean": ac["mean"],
                "active_median": ac["median"],
            }
        )
    monthly_df = pd.DataFrame(m_rows).set_index("month")
    monthly_df.to_csv(OUT_DIR / "table_6_monthly_trends.csv")

    # 6. Exploratory Relationship Analysis (Main vs Full Period)
    pairs = [
        ("step_count", "sleep_duration_minutes"),
        ("active_time_minutes", "sleep_duration_minutes"),
        ("step_count", "active_time_minutes"),
    ]
    corr_main = {f"{x}__{y}": correlation_pair(df_main, x, y) for x, y in pairs}
    corr_full = {f"{x}__{y}": correlation_pair(df_full, x, y) for x, y in pairs}

    corr_rows = []
    for x, y in pairs:
        key = f"{x}__{y}"
        corr_rows.append({"period": "Periode Utama (2025-10-01 s.d. 2026-11-18)", **corr_main[key]})
        corr_rows.append(
            {"period": "Seluruh Periode (2024-11-09 s.d. 2026-11-18)", **corr_full[key]}
        )
    pd.DataFrame(corr_rows).to_csv(OUT_DIR / "table_7_correlation_sensitivity.csv", index=False)

    # 7. Visualizations
    vis_files = generate_visualizations(
        df_main=df_main,
        df_full=df_full,
        sleep_circ_bed=sleep_desc["bedtime_hour_circular"],
        sleep_circ_wake=sleep_desc["wake_hour_circular"],
        monthly_df=monthly_df,
        quarterly_df=quarterly_df,
        corr_main=corr_main,
        corr_full=corr_full,
    )

    source_sha256_after = sha256_file(SOURCE)
    assert source_sha256_before == source_sha256_after, "Source dataset hash changed!"

    summary = {
        "metadata": {
            "source_file": SOURCE.relative_to(ROOT).as_posix(),
            "source_sha256": source_sha256_after,
            "source_unchanged": source_sha256_before == source_sha256_after,
            "main_period": {
                "start": MAIN_START.date().isoformat(),
                "end": MAIN_END.date().isoformat(),
                "total_rows": int(len(df_main)),
            },
            "full_period": {
                "start": FULL_START.date().isoformat(),
                "end": FULL_END.date().isoformat(),
                "total_rows": int(len(df_full)),
            },
            "library_versions": {
                "python": platform.python_version(),
                "pandas": pd.__version__,
                "numpy": np.__version__,
                "scipy": scipy.__version__,
                "matplotlib": matplotlib.__version__,
            },
        },
        "main_period_sleep_descriptive": sleep_desc,
        "main_period_activity_descriptive": activity_desc,
        "weekday_vs_weekend": wk_rows,
        "by_day_of_week": dow_rows,
        "quarterly_comparison": q_rows,
        "monthly_trends": m_rows,
        "correlations_main_period": corr_main,
        "correlations_full_period": corr_full,
        "visualizations": vis_files,
        "tables": sorted(p.relative_to(ROOT).as_posix() for p in OUT_DIR.glob("table_*.csv")),
    }

    out_json = OUT_DIR / "focused_analysis_summary.json"
    out_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
