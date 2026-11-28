"""Read-only temporal data coverage, missingness, zero-activity, and representativeness analysis.

Source: data_processed/samsung_health_merged.csv (never modified).
Outputs:
- docs/assets/visualizations/temporal_missingness_report.json
- 5 PNG visualizations in docs/assets/visualizations/
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data_processed" / "samsung_health_merged.csv"
OUT_DIR = ROOT / "docs" / "assets" / "visualizations"

FOCUS_VARS = [
    "sleep_duration_minutes",
    "sleep_start_local",
    "sleep_end_local",
    "step_count",
    "active_time_minutes",
]

WEEKDAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def get_runs(mask: pd.Series, dates: pd.Series) -> list[dict]:
    selected = dates[mask].sort_values().reset_index(drop=True)
    if selected.empty:
        return []
    groups = selected.diff().dt.days.ne(1).cumsum()
    result = []
    for _, grp in selected.groupby(groups):
        result.append(
            {
                "start": grp.iloc[0].date().isoformat(),
                "end": grp.iloc[-1].date().isoformat(),
                "days": int(len(grp)),
            }
        )
    return result


def desc_stats(series: pd.Series) -> dict:
    s = pd.to_numeric(series, errors="coerce").dropna()
    if s.empty:
        return {"n": 0}
    q1 = float(s.quantile(0.25))
    q3 = float(s.quantile(0.75))
    return {
        "n": int(len(s)),
        "mean": round(float(s.mean()), 2),
        "std": round(float(s.std(ddof=1)), 2) if len(s) > 1 else None,
        "min": round(float(s.min()), 2),
        "q1": round(q1, 2),
        "median": round(float(s.median()), 2),
        "q3": round(q3, 2),
        "iqr": round(q3 - q1, 2),
        "max": round(float(s.max()), 2),
    }


def make_visualizations(
    df: pd.DataFrame, monthly_df: pd.DataFrame, zero_runs: list[dict]
) -> list[str]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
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
    created = []

    # 1. Timeline kelengkapan data
    fig, ax = plt.subplots(figsize=(14, 4.8))
    labels = [
        "Record Kalender",
        "sleep_duration_minutes",
        "sleep_start_local",
        "sleep_end_local",
        "step_count",
        "active_time_minutes",
    ]
    dates_num = mdates.date2num(df["date"])
    for idx, label in enumerate(labels):
        y = len(labels) - 1 - idx
        if label == "Record Kalender":
            colors = np.full(len(df), "#2ca02c")
        elif label in ("step_count", "active_time_minutes"):
            colors = np.where(
                df["zero_both"],
                "#ff7f0e",
                np.where(df[label].notna(), "#1f77b4", "#e0e0e0"),
            )
        else:
            colors = np.where(df[label].notna(), "#1f77b4", "#e0e0e0")
        ax.bar(
            dates_num,
            height=0.62,
            width=1.1,
            bottom=y - 0.31,
            color=colors,
            edgecolor="none",
            align="center",
        )

    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(list(reversed(labels)))
    ax.xaxis_date()
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    plt.xticks(rotation=35, ha="right")
    ax.set_xlim(dates_num.min() - 5, dates_num.max() + 5)
    ax.set_title("Timeline Kelengkapan Data Samsung Health (Nov 2024 – Nov 2026)")

    from matplotlib.patches import Patch

    legend_handles = [
        Patch(facecolor="#2ca02c", label="Record kalender tersedia"),
        Patch(facecolor="#1f77b4", label="Nilai teramati (non-missing)"),
        Patch(facecolor="#ff7f0e", label="Aktivitas nol (step=0 & active_time=0)"),
        Patch(facecolor="#e0e0e0", label="Missing (kosong)"),
    ]
    ax.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        ncol=4,
        frameon=False,
    )
    plt.tight_layout()
    p1 = OUT_DIR / "temporal-timeline-kelengkapan.png"
    fig.savefig(p1, dpi=180, bbox_inches="tight")
    plt.close(fig)
    created.append(p1.relative_to(ROOT).as_posix())

    # 2. Missingness heatmap berdasarkan waktu (bulan x variabel)
    months = monthly_df.index.tolist()
    miss_matrix = np.zeros((len(FOCUS_VARS), len(months)))
    for i, var in enumerate(FOCUS_VARS):
        miss_matrix[i, :] = monthly_df[f"{var}_missing_pct"].values

    fig, ax = plt.subplots(figsize=(14, 4.2))
    im = ax.imshow(miss_matrix, aspect="auto", cmap="YlOrRd", vmin=0, vmax=100)
    ax.set_yticks(range(len(FOCUS_VARS)))
    ax.set_yticklabels(FOCUS_VARS)
    ax.set_xticks(range(len(months)))
    ax.set_xticklabels(months, rotation=45, ha="right", fontsize=8.5)
    ax.set_title("Heatmap Persentase Missingness per Bulan (%)")
    for i in range(len(FOCUS_VARS)):
        for j in range(len(months)):
            val = miss_matrix[i, j]
            if val > 0:
                txt_color = "white" if val >= 60 else "black"
                ax.text(j, i, f"{val:.0f}", ha="center", va="center", color=txt_color, fontsize=7.5)
    cbar = fig.colorbar(im, ax=ax, pad=0.02)
    cbar.set_label("Missing (%)")
    plt.tight_layout()
    p2 = OUT_DIR / "temporal-missingness-heatmap.png"
    fig.savefig(p2, dpi=180, bbox_inches="tight")
    plt.close(fig)
    created.append(p2.relative_to(ROOT).as_posix())

    # 3. Jumlah observasi per bulan
    fig, ax = plt.subplots(figsize=(14, 4.6))
    x = np.arange(len(months))
    width = 0.27
    ax.bar(
        x - width, monthly_df["records"], width=width, label="Total record tanggal", color="#6baed6"
    )
    ax.bar(
        x,
        monthly_df["sleep_start_local_obs"],
        width=width,
        label="Timestamp tidur (start)",
        color="#3182bd",
    )
    ax.bar(
        x + width,
        monthly_df["sleep_duration_minutes_obs"],
        width=width,
        label="Durasi tidur (target)",
        color="#08519c",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(months, rotation=45, ha="right", fontsize=8.5)
    ax.set_ylabel("Jumlah Observasi (Hari)")
    ax.set_title("Jumlah Observasi per Bulan: Total Record vs Pencatatan Tidur")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(frameon=False)
    plt.tight_layout()
    p3 = OUT_DIR / "temporal-observasi-per-bulan.png"
    fig.savefig(p3, dpi=180, bbox_inches="tight")
    plt.close(fig)
    created.append(p3.relative_to(ROOT).as_posix())

    # 4. Persentase kelengkapan variabel per bulan
    fig, ax = plt.subplots(figsize=(14, 4.6))
    styles = {
        "sleep_duration_minutes": ("#d62728", "-", "o"),
        "sleep_start_local": ("#1f77b4", "--", "s"),
        "sleep_end_local": ("#2ca02c", ":", "^"),
        "step_count": ("#9467bd", "-.", None),
        "active_time_minutes": ("#8c564b", (0, (3, 1, 1, 1)), None),
    }
    for var in FOCUS_VARS:
        color, ls, marker = styles[var]
        ax.plot(
            x,
            monthly_df[f"{var}_comp_pct"],
            label=var,
            color=color,
            linestyle=ls,
            marker=marker,
            markersize=4,
            linewidth=2,
        )
    ax.set_xticks(x)
    ax.set_xticklabels(months, rotation=45, ha="right", fontsize=8.5)
    ax.set_ylim(-5, 108)
    ax.set_ylabel("Kelengkapan (%)")
    ax.set_title("Perubahan Persentase Kelengkapan Variabel per Bulan")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.9)
    plt.tight_layout()
    p4 = OUT_DIR / "temporal-kelengkapan-per-bulan.png"
    fig.savefig(p4, dpi=180, bbox_inches="tight")
    plt.close(fig)
    created.append(p4.relative_to(ROOT).as_posix())

    # 5. Timeline periode nol aktivitas
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(14, 5.5), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]}
    )
    ax1.plot(
        df["date"],
        df["step_count"],
        color="#4c78a8",
        linewidth=0.9,
        alpha=0.85,
        label="step_count harian",
    )
    zero_df = df[df["zero_both"]]
    ax1.scatter(
        zero_df["date"],
        zero_df["step_count"],
        color="#e45756",
        s=28,
        zorder=5,
        label="Periode nol aktivitas (n=30)",
    )
    for run in zero_runs:
        s = pd.Timestamp(run["start"])
        e = pd.Timestamp(run["end"]) + pd.Timedelta(days=1)
        ax1.axvspan(s, e, color="#e45756", alpha=0.18)
    ax1.set_ylabel("step_count")
    ax1.set_title(
        "Timeline Periode Nol Aktivitas (step_count=0 & active_time_minutes=0) dan Konteks Tidur"
    )
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.legend(loc="upper right", frameon=False)

    ax2.bar(
        df["date"],
        df["sleep_duration_minutes"].notna().astype(int),
        width=1.0,
        color="#72b7b2",
        alpha=0.8,
        label="sleep_duration_minutes tersedia",
    )
    ax2.scatter(
        zero_df["date"],
        np.full(len(zero_df), 0.5),
        color="#e45756",
        s=24,
        zorder=5,
        label="Tanggal nol aktivitas",
    )
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(["Missing", "Ada"])
    ax2.set_ylabel("Durasi Tidur")
    ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    plt.xticks(rotation=35, ha="right")
    ax2.legend(loc="upper right", frameon=False)
    plt.tight_layout()
    p5 = OUT_DIR / "temporal-periode-nol-aktivitas.png"
    fig.savefig(p5, dpi=180, bbox_inches="tight")
    plt.close(fig)
    created.append(p5.relative_to(ROOT).as_posix())

    return created


def main() -> None:
    df = pd.read_csv(SOURCE)
    df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="raise")
    df = df.sort_values("date").reset_index(drop=True)

    for col in ("sleep_duration_minutes", "step_count", "active_time_minutes"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["year"] = df["date"].dt.year.astype(str)
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["weekday"] = df["date"].dt.day_name()
    df["zero_both"] = df["step_count"].eq(0) & df["active_time_minutes"].eq(0)
    df["all_5_complete"] = df[FOCUS_VARS].notna().all(axis=1)
    df["any_sleep_obs"] = (
        df[["sleep_duration_minutes", "sleep_start_local", "sleep_end_local"]].notna().any(axis=1)
    )

    # 1. Audit Cakupan Waktu
    full_calendar = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    actual_dates = pd.DatetimeIndex(df["date"].unique())
    no_record_dates = full_calendar.difference(actual_dates)

    coverage = {
        "first_date": df["date"].min().date().isoformat(),
        "last_date": df["date"].max().date().isoformat(),
        "calendar_days": int(len(full_calendar)),
        "total_rows": int(len(df)),
        "unique_record_dates": int(len(actual_dates)),
        "no_record_dates_count": int(len(no_record_dates)),
        "no_record_dates": [d.date().isoformat() for d in no_record_dates],
        "record_with_missing_sleep_duration": int(df["sleep_duration_minutes"].isna().sum()),
        "record_with_missing_any_focus_var": int((~df["all_5_complete"]).sum()),
        "all_5_complete_count": int(df["all_5_complete"].sum()),
        "all_5_complete_runs": get_runs(df["all_5_complete"], df["date"]),
        "incomplete_runs": get_runs(~df["all_5_complete"], df["date"]),
        "sleep_active_periods": {
            "sleep_duration_minutes": {
                "count": int(df["sleep_duration_minutes"].notna().sum()),
                "first": df.loc[df["sleep_duration_minutes"].notna(), "date"]
                .min()
                .date()
                .isoformat(),
                "last": df.loc[df["sleep_duration_minutes"].notna(), "date"]
                .max()
                .date()
                .isoformat(),
                "runs": get_runs(df["sleep_duration_minutes"].notna(), df["date"]),
            },
            "sleep_start_local": {
                "count": int(df["sleep_start_local"].notna().sum()),
                "first": df.loc[df["sleep_start_local"].notna(), "date"].min().date().isoformat(),
                "last": df.loc[df["sleep_start_local"].notna(), "date"].max().date().isoformat(),
                "runs": get_runs(df["sleep_start_local"].notna(), df["date"]),
            },
            "sleep_end_local": {
                "count": int(df["sleep_end_local"].notna().sum()),
                "first": df.loc[df["sleep_end_local"].notna(), "date"].min().date().isoformat(),
                "last": df.loc[df["sleep_end_local"].notna(), "date"].max().date().isoformat(),
                "runs": get_runs(df["sleep_end_local"].notna(), df["date"]),
            },
        },
        "activity_active_periods": {
            "non_null_step_count": get_runs(df["step_count"].notna(), df["date"]),
            "non_zero_activity": get_runs(~df["zero_both"], df["date"]),
        },
    }

    # 2. Pola Missingness
    per_var = {}
    for var in FOCUS_VARS:
        per_var[var] = {
            "observed": int(df[var].notna().sum()),
            "missing": int(df[var].isna().sum()),
            "completeness_pct": round(float(df[var].notna().mean() * 100), 2),
            "missing_pct": round(float(df[var].isna().mean() * 100), 2),
            "missing_runs": get_runs(df[var].isna(), df["date"]),
        }

    monthly_rows = []
    for month, grp in df.groupby("month", sort=True):
        row = {
            "month": month,
            "records": int(len(grp)),
            "calendar_days": int(pd.Period(month).days_in_month),
            "zero_both": int(grp["zero_both"].sum()),
            "all_5_complete": int(grp["all_5_complete"].sum()),
        }
        for var in FOCUS_VARS:
            row[f"{var}_obs"] = int(grp[var].notna().sum())
            row[f"{var}_miss"] = int(grp[var].isna().sum())
            row[f"{var}_comp_pct"] = round(float(grp[var].notna().mean() * 100), 2)
            row[f"{var}_missing_pct"] = round(float(grp[var].isna().mean() * 100), 2)
        monthly_rows.append(row)
    monthly_df = pd.DataFrame(monthly_rows).set_index("month")

    yearly = {}
    for yr, grp in df.groupby("year", sort=True):
        yearly[yr] = {
            "records": int(len(grp)),
            "zero_both": int(grp["zero_both"].sum()),
            "all_5_complete": int(grp["all_5_complete"].sum()),
            "variables": {
                var: {
                    "obs": int(grp[var].notna().sum()),
                    "miss": int(grp[var].isna().sum()),
                    "comp_pct": round(float(grp[var].notna().mean() * 100), 2),
                }
                for var in FOCUS_VARS
            },
            "sleep_duration_stats": desc_stats(grp["sleep_duration_minutes"]),
            "step_count_stats": desc_stats(grp["step_count"]),
        }

    weekday = {}
    for wd in WEEKDAY_ORDER:
        grp = df[df["weekday"] == wd]
        weekday[wd] = {
            "records": int(len(grp)),
            "variables": {
                var: {
                    "obs": int(grp[var].notna().sum()),
                    "miss": int(grp[var].isna().sum()),
                    "comp_pct": round(float(grp[var].notna().mean() * 100), 2),
                }
                for var in FOCUS_VARS
            },
        }

    # Pola kombinasi missingness antarvariabel tidur
    patterns = (
        df[["sleep_duration_minutes", "sleep_start_local", "sleep_end_local"]]
        .notna()
        .value_counts()
        .reset_index(name="count")
    )
    missing_patterns = []
    for _, r in patterns.iterrows():
        missing_patterns.append(
            {
                "duration_present": bool(r["sleep_duration_minutes"]),
                "start_present": bool(r["sleep_start_local"]),
                "end_present": bool(r["sleep_end_local"]),
                "count": int(r["count"]),
            }
        )

    co_missing = {
        a: {b: int((df[a].isna() & df[b].isna()).sum()) for b in FOCUS_VARS} for a in FOCUS_VARS
    }

    # 3. Analisis Periode Nol Aktivitas
    zero_df = df[df["zero_both"]].copy()
    zero_runs = get_runs(df["zero_both"], df["date"])
    zero_by_month = zero_df.groupby("month").size().to_dict()
    zero_by_year = zero_df.groupby("year").size().to_dict()

    zero_context = []
    for run in zero_runs:
        s = pd.Timestamp(run["start"])
        e = pd.Timestamp(run["end"])
        before = df[(df["date"] >= s - pd.Timedelta(days=7)) & (df["date"] < s)]
        during = df[(df["date"] >= s) & (df["date"] <= e)]
        after = df[(df["date"] > e) & (df["date"] <= e + pd.Timedelta(days=7))]
        zero_context.append(
            {
                "run": run,
                "during_sleep_duration_obs": int(during["sleep_duration_minutes"].notna().sum()),
                "during_sleep_start_obs": int(during["sleep_start_local"].notna().sum()),
                "during_sleep_end_obs": int(during["sleep_end_local"].notna().sum()),
                "before_7d_n": int(len(before)),
                "before_7d_step_median": round(float(before["step_count"].median()), 2)
                if len(before)
                else None,
                "before_7d_sleep_dur_obs": int(before["sleep_duration_minutes"].notna().sum()),
                "after_7d_n": int(len(after)),
                "after_7d_step_median": round(float(after["step_count"].median()), 2)
                if len(after)
                else None,
                "after_7d_sleep_dur_obs": int(after["sleep_duration_minutes"].notna().sum()),
            }
        )

    zero_analysis = {
        "total_zero_both_dates": int(len(zero_df)),
        "by_year": zero_by_year,
        "by_month": zero_by_month,
        "runs": zero_runs,
        "sleep_on_zero_dates": {
            "sleep_duration_observed": int(zero_df["sleep_duration_minutes"].notna().sum()),
            "sleep_duration_missing": int(zero_df["sleep_duration_minutes"].isna().sum()),
            "sleep_start_observed": int(zero_df["sleep_start_local"].notna().sum()),
            "sleep_end_observed": int(zero_df["sleep_end_local"].notna().sum()),
        },
        "context_before_after_7d": zero_context,
    }

    # 4. Evaluasi Representativitas Data
    dur_obs = df[df["sleep_duration_minutes"].notna()]
    dur_miss = df[df["sleep_duration_minutes"].isna()]

    # Bandingkan blok periode durasi tidur utama (>= 10 hari kontinu)
    dur_runs = get_runs(df["sleep_duration_minutes"].notna(), df["date"])
    major_dur_runs = []
    for run in dur_runs:
        if run["days"] >= 10:
            sub = df[df["date"].between(pd.Timestamp(run["start"]), pd.Timestamp(run["end"]))]
            major_dur_runs.append(
                {
                    **run,
                    "sleep_duration_stats": desc_stats(sub["sleep_duration_minutes"]),
                    "step_count_stats": desc_stats(sub["step_count"]),
                    "active_time_stats": desc_stats(sub["active_time_minutes"]),
                }
            )

    # Ringkasan per kuartal untuk melihat pergeseran distribusi
    df["quarter"] = df["date"].dt.to_period("Q").astype(str)
    quarterly_sleep = {}
    for q, grp in df.groupby("quarter", sort=True):
        quarterly_sleep[q] = {
            "records": int(len(grp)),
            "sleep_duration_obs": int(grp["sleep_duration_minutes"].notna().sum()),
            "sleep_duration_comp_pct": round(
                float(grp["sleep_duration_minutes"].notna().mean() * 100), 2
            ),
            "sleep_duration_stats": desc_stats(grp["sleep_duration_minutes"]),
            "step_count_stats": desc_stats(grp["step_count"]),
        }

    representativeness = {
        "overall_sleep_duration_stats": desc_stats(df["sleep_duration_minutes"]),
        "activity_when_sleep_observed": {
            "step_count": desc_stats(dur_obs["step_count"]),
            "active_time_minutes": desc_stats(dur_obs["active_time_minutes"]),
            "zero_both_count": int(dur_obs["zero_both"].sum()),
        },
        "activity_when_sleep_missing": {
            "step_count": desc_stats(dur_miss["step_count"]),
            "active_time_minutes": desc_stats(dur_miss["active_time_minutes"]),
            "zero_both_count": int(dur_miss["zero_both"].sum()),
        },
        "major_contiguous_sleep_runs_ge10d": major_dur_runs,
        "quarterly_summary": quarterly_sleep,
    }

    # 5. Rekomendasi Periode Analisis (evaluasi rentang konsisten, mis. 2025-10-01 s.d. 2026-11-18)
    rec_start = pd.Timestamp("2025-10-01")
    rec_end = df["date"].max()
    rec_df = df[df["date"].between(rec_start, rec_end)]
    rec_summary = {
        "candidate_period": f"{rec_start.date().isoformat()} s.d. {rec_end.date().isoformat()}",
        "total_records": int(len(rec_df)),
        "all_5_complete": int(rec_df["all_5_complete"].sum()),
        "all_5_complete_pct": round(float(rec_df["all_5_complete"].mean() * 100), 2),
        "sleep_duration_obs": int(rec_df["sleep_duration_minutes"].notna().sum()),
        "sleep_duration_comp_pct": round(
            float(rec_df["sleep_duration_minutes"].notna().mean() * 100), 2
        ),
        "zero_both_count": int(rec_df["zero_both"].sum()),
        "sleep_duration_stats": desc_stats(rec_df["sleep_duration_minutes"]),
        "step_count_stats": desc_stats(rec_df["step_count"]),
    }

    viz_files = make_visualizations(df, monthly_df, zero_runs)

    report = {
        "source": SOURCE.relative_to(ROOT).as_posix(),
        "coverage": coverage,
        "per_variable": per_var,
        "missing_patterns": missing_patterns,
        "co_missing": co_missing,
        "yearly": yearly,
        "weekday": weekday,
        "monthly": monthly_rows,
        "zero_activity_analysis": zero_analysis,
        "representativeness": representativeness,
        "recommended_period_candidate": rec_summary,
        "visualizations": viz_files,
    }

    out_json = OUT_DIR / "temporal_missingness_report.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Saved JSON: {out_json.relative_to(ROOT).as_posix()}")
    print("Visualizations:", viz_files)
    print(
        f"Coverage: {coverage['first_date']} to {coverage['last_date']} "
        f"| calendar={coverage['calendar_days']} "
        f"| records={coverage['unique_record_dates']} "
        f"| no_record={coverage['no_record_dates_count']}"
    )
    print(f"All 5 complete: {coverage['all_5_complete_count']} / {coverage['total_rows']}")
    print("Missing patterns:", missing_patterns)
    print("Zero runs:", zero_runs)
    print("Recommended candidate:", rec_summary)


if __name__ == "__main__":
    main()
