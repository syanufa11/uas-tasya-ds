"""Read-only missingness, zero, outlier and consistency audit for merged CSV."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data_processed" / "samsung_health_merged.csv"
OUT = ROOT / "docs" / "assets" / "visualizations"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(SOURCE)
    df["date_parsed"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
    n = len(df)
    missing = {}
    original_columns = list(df.columns)
    for col in original_columns:
        mask = df[col].isna() | df[col].astype("string").str.strip().eq("").fillna(False)
        dates = df.loc[mask, "date_parsed"].dropna().sort_values()
        missing[col] = {
            "n": int(mask.sum()),
            "pct": float(mask.mean() * 100),
            "dates": [x.strftime("%Y-%m-%d") for x in dates],
            "first": dates.min().strftime("%Y-%m-%d") if len(dates) else None,
            "last": dates.max().strftime("%Y-%m-%d") if len(dates) else None,
        }
    numeric = [
        "step_count",
        "active_time_minutes",
        "sleep_duration_minutes",
        "sleep_interval_minutes",
    ]
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Missing durations by calendar time, with contiguous runs.
    target = df["sleep_duration_minutes"].isna()
    target_dates = df.loc[target, "date_parsed"].sort_values()
    runs, run = [], []
    for d in target_dates:
        if run and (d - run[-1]).days != 1:
            runs.append(run)
            run = []
        run.append(d)
    if run:
        runs.append(run)
    sleep_rows = df.loc[target].copy()
    other_sleep = [
        c for c in df.columns if c not in {"date", "date_parsed", "sleep_duration_minutes"}
    ]
    co_missing = {c: int(sleep_rows[c].isna().sum()) for c in other_sleep}
    byyear = {
        str(int(y)): int(g["sleep_duration_minutes"].isna().sum())
        for y, g in df.groupby(df.date_parsed.dt.year, dropna=True)
    }

    # Missingness relationship for timestamp/interval/activity indicators.
    relation = {}
    for col in [
        "sleep_start_local",
        "sleep_end_local",
        "sleep_interval_minutes",
        "step_count",
        "active_time_minutes",
    ]:
        miss = df[col].isna() | df[col].astype("string").str.strip().eq("").fillna(False)
        relation[col] = {
            "missing_when_duration_missing": int(miss[target].sum()),
            "observed_when_duration_missing": int((~miss[target]).sum()),
            "missing_when_duration_present": int(miss[~target].sum()),
            "observed_when_duration_present": int((~miss[~target]).sum()),
        }

    zeros = {}
    for col in ["step_count", "active_time_minutes", "sleep_duration_minutes"]:
        z = df[col].eq(0).fillna(False)
        zeros[col] = {
            "n": int(z.sum()),
            "dates": [d.strftime("%Y-%m-%d") for d in df.loc[z, "date_parsed"]],
            "companions": {
                c: int(df.loc[z, c].notna().sum())
                for c in [
                    "sleep_duration_minutes",
                    "sleep_start_local",
                    "sleep_end_local",
                    "sleep_interval_minutes",
                    "step_count",
                    "active_time_minutes",
                ]
                if c != col
            },
        }

    outliers, outlier_dates = {}, {}
    for col in ["step_count", "active_time_minutes"]:
        x = df[col].dropna()
        q1, q3 = x.quantile(0.25), x.quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        ids = df.index[(df[col] < lo) | (df[col] > hi)].tolist()
        outliers[col] = {
            "n": len(ids),
            "q1": float(q1),
            "q3": float(q3),
            "iqr": float(iqr),
            "lower": float(lo),
            "upper": float(hi),
            "distribution": {
                "min": float(x.min()),
                "median": float(x.median()),
                "mean": float(x.mean()),
                "max": float(x.max()),
                "p95": float(x.quantile(0.95)),
                "p99": float(x.quantile(0.99)),
            },
            "records": [
                {
                    "index": int(i),
                    "date": df.loc[i, "date_parsed"].strftime("%Y-%m-%d"),
                    "value": float(df.loc[i, col]),
                }
                for i in ids
            ],
        }
        outlier_dates[col] = set(df.loc[ids, "date_parsed"])
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.boxplot(
        [df[c].dropna() for c in ["step_count", "active_time_minutes"]],
        labels=["step_count", "active_time_minutes"],
        showfliers=True,
    )
    ax.set_title("Boxplot metrik aktivitas (flag IQR bukan kesalahan data)")
    ax.set_ylabel("Nilai tersimpan; satuan active time belum terverifikasi")
    fig.tight_layout()
    fig.savefig(OUT / "audit-boxplot-aktivitas.png", dpi=150)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for c, color in [("step_count", "#476fa6"), ("active_time_minutes", "#c9843b")]:
        ax.hist(df[c].dropna(), bins=30, alpha=0.55, label=c, color=color)
    ax.set_title("Distribusi metrik aktivitas")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT / "audit-distribusi-aktivitas.png", dpi=150)
    plt.close(fig)

    # Temporal checks. Localized timestamps already appear as +07:00 in merged CSV.
    start = pd.to_datetime(df["sleep_start_local"], utc=True, errors="coerce")
    end = pd.to_datetime(df["sleep_end_local"], utc=True, errors="coerce")
    delta = (end - start).dt.total_seconds() / 60
    both = start.notna() & end.notna()
    consistency = {
        "timestamp_pairs": int(both.sum()),
        "missing_start": int(start.isna().sum()),
        "missing_end": int(end.isna().sum()),
        "nonpositive_intervals": [],
        "duration_interval_mismatch_over_1min": [],
        "duration_interval_match_overall": None,
        "date_not_equal_end_local_date": [],
        "step_active_correlation": None,
        "step_active_pairs": int(df[["step_count", "active_time_minutes"]].dropna().shape[0]),
        "start_present_end_missing": [],
        "end_present_start_missing": [],
        "sleep_timestamp_and_interval_missing": int(
            (start.isna() & end.isna() & df.sleep_interval_minutes.isna()).sum()
        ),
    }
    for i in df.index[start.notna() & end.isna()]:
        consistency["start_present_end_missing"].append(
            {
                "index": int(i),
                "date": df.loc[i, "date_parsed"].strftime("%Y-%m-%d"),
                "start": str(df.loc[i, "sleep_start_local"]),
                "duration": None
                if pd.isna(df.loc[i, "sleep_duration_minutes"])
                else float(df.loc[i, "sleep_duration_minutes"]),
            }
        )
    for i in df.index[start.isna() & end.notna()]:
        consistency["end_present_start_missing"].append(
            {
                "index": int(i),
                "date": df.loc[i, "date_parsed"].strftime("%Y-%m-%d"),
                "end": str(df.loc[i, "sleep_end_local"]),
                "duration": None
                if pd.isna(df.loc[i, "sleep_duration_minutes"])
                else float(df.loc[i, "sleep_duration_minutes"]),
            }
        )
    for i in df.index[both & (delta <= 0)]:
        consistency["nonpositive_intervals"].append(
            {
                "index": int(i),
                "date": df.loc[i, "date_parsed"].strftime("%Y-%m-%d"),
                "minutes": float(delta[i]),
            }
        )
    for i in df.index[
        both & df.sleep_duration_minutes.notna() & ((delta - df.sleep_duration_minutes).abs() > 1)
    ]:
        consistency["duration_interval_mismatch_over_1min"].append(
            {
                "index": int(i),
                "date": df.loc[i, "date_parsed"].strftime("%Y-%m-%d"),
                "stored_minutes": float(df.loc[i, "sleep_duration_minutes"]),
                "timestamp_interval_minutes": float(delta[i]),
                "interval_column_minutes": None
                if pd.isna(df.loc[i, "sleep_interval_minutes"])
                else float(df.loc[i, "sleep_interval_minutes"]),
            }
        )
    valid = both & df.sleep_duration_minutes.notna()
    consistency["duration_interval_match_overall"] = {
        "n": int(valid.sum()),
        "within_1min": int(((delta - df.sleep_duration_minutes).abs()[valid] <= 1).sum()),
        "max_abs_difference_minutes": float((delta - df.sleep_duration_minutes).abs()[valid].max()),
    }
    endlocal = end.dt.tz_convert("Asia/Jakarta").dt.date.astype("string")
    for i in df.index[both & (endlocal != df.date_parsed.dt.date.astype("string"))]:
        consistency["date_not_equal_end_local_date"].append(
            {
                "index": int(i),
                "label_date": df.loc[i, "date_parsed"].strftime("%Y-%m-%d"),
                "end_local_date": str(endlocal[i]),
            }
        )
    consistency["missing_duration_with_interval_and_timestamps"] = int(
        (target & df.sleep_interval_minutes.notna() & start.notna() & end.notna()).sum()
    )
    consistency["step_active_correlation"] = float(
        df[["step_count", "active_time_minutes"]].corr().iloc[0, 1]
    )

    # Cross-variable date-level availability and correlations, using complete pairs only.
    analysis = {}
    for a, b in [
        ("step_count", "sleep_duration_minutes"),
        ("active_time_minutes", "sleep_duration_minutes"),
        ("step_count", "active_time_minutes"),
    ]:
        p = df[[a, b]].dropna()
        analysis[f"{a}__{b}"] = {
            "n": len(p),
            "pearson": float(p.corr(method="pearson").iloc[0, 1]) if len(p) > 1 else None,
            "spearman": float(p.corr(method="spearman").iloc[0, 1]) if len(p) > 1 else None,
        }
    result = {
        "n_rows": n,
        "missing": {k: v for k, v in missing.items() if k in original_columns},
        "sleep_missing": {
            "n": int(target.sum()),
            "pct": float(target.mean() * 100),
            "by_year": byyear,
            "runs": [
                {"start": r[0].strftime("%Y-%m-%d"), "end": r[-1].strftime("%Y-%m-%d"), "n": len(r)}
                for r in runs
            ],
            "other_columns_co_missing": co_missing,
            "cross_availability": relation,
        },
        "zeros": zeros,
        "outliers": outliers,
        "consistency": consistency,
        "complete_pair_analysis": analysis,
        "visualizations": ["audit-boxplot-aktivitas.png", "audit-distribusi-aktivitas.png"],
    }
    (OUT / "data_quality_audit.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "n_rows": n,
                "missing": {c: v["n"] for c, v in missing.items()},
                "sleep_missing": result["sleep_missing"],
                "zeros": zeros,
                "outliers": {
                    c: {
                        "n": v["n"],
                        "lower": v["lower"],
                        "upper": v["upper"],
                        "records": v["records"],
                    }
                    for c, v in outliers.items()
                },
                "consistency": consistency,
                "complete_pair_analysis": analysis,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
