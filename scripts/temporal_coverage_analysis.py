"""Read-only temporal coverage and missingness audit for the merged candidate."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data_processed" / "samsung_health_merged.csv"
OUT = ROOT / "docs" / "assets" / "visualizations"
VARS = [
    "sleep_duration_minutes",
    "sleep_start_local",
    "sleep_end_local",
    "step_count",
    "active_time_minutes",
]


def runs(mask: pd.Series, dates: pd.Series) -> list[dict]:
    selected = dates[mask].sort_values().reset_index(drop=True)
    if selected.empty:
        return []
    groups = selected.diff().dt.days.ne(1).cumsum()
    result = []
    for _, g in selected.groupby(groups):
        result.append(
            {
                "start": g.iloc[0].date().isoformat(),
                "end": g.iloc[-1].date().isoformat(),
                "days": len(g),
            }
        )
    return result


def stats(x: pd.Series) -> dict:
    x = pd.to_numeric(x, errors="coerce").dropna()
    return {
        "n": int(len(x)),
        "mean": float(x.mean()) if len(x) else None,
        "median": float(x.median()) if len(x) else None,
        "std_sample": float(x.std()) if len(x) > 1 else None,
        "q1": float(x.quantile(0.25)) if len(x) else None,
        "q3": float(x.quantile(0.75)) if len(x) else None,
    }


def svg_timeline(df: pd.DataFrame, path: Path) -> None:
    w, rowh, left = 1200, 34, 190
    h = 100 + rowh * (len(VARS) + 1)
    span = (df.date.max() - df.date.min()).days

    def x(date):
        return left + (date - df.date.min()).days / span * (w - left - 25)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
        "<style>text{font:13px Arial;fill:#222}"
        ".title{font-size:18px;font-weight:bold}.axis{stroke:#aaa}</style>",
        '<text x="20" y="28" class="title">'
        "Coverage timeline (green=record; blue=nonmissing target; orange=activity zero)</text>",
    ]
    rows = [("Calendar record", None)] + [(c, c) for c in VARS]
    for i, (label, col) in enumerate(rows):
        yy = 65 + i * rowh
        parts.append(f'<text x="12" y="{yy + 14}">{label}</text>')
        for _, r in df.iterrows():
            color = (
                "#35a36a"
                if col is None
                else (
                    "#e39b37"
                    if col in ("step_count", "active_time_minutes")
                    and r.step_count == 0
                    and r.active_time_minutes == 0
                    else ("#397db5" if pd.notna(r[col]) else "#e7e9ec")
                )
            )
            parts.append(
                f'<rect x="{x(r.date):.1f}" y="{yy}" width="1.5" height="18" fill="{color}"/>'
            )
    for year in range(df.date.min().year, df.date.max().year + 1):
        d = pd.Timestamp(year, 1, 1)
        xx = x(max(d, df.date.min()))
        parts.append(
            f'<line x1="{xx:.1f}" y1="48" x2="{xx:.1f}" y2="{h - 10}" class="axis"/>'
            f'<text x="{xx + 3:.1f}" y="{h - 5}">{year}</text>'
        )
    parts.append("</svg>")
    path.write_text("".join(parts), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(SOURCE)
    df["date"] = pd.to_datetime(df.date, dayfirst=True, errors="raise")
    for c in VARS:
        if c not in ("sleep_start_local", "sleep_end_local"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
    dates = pd.date_range(df.date.min(), df.date.max(), freq="D")
    actual = pd.DatetimeIndex(df.date)
    absent = dates.difference(actual)
    df["month"] = df.date.dt.to_period("M").astype(str)
    df["year"] = df.date.dt.year.astype(str)
    df["weekday"] = df.date.dt.day_name()
    df["zero_both"] = df.step_count.eq(0) & df.active_time_minutes.eq(0)
    month = {}
    for key, g in df.groupby("month", sort=True):
        month[key] = {
            "records": len(g),
            "calendar_days": int(pd.Period(key).days_in_month),
            "zero_both": int(g.zero_both.sum()),
            "variables": {
                c: {
                    "n": int(g[c].notna().sum()),
                    "missing": int(g[c].isna().sum()),
                    "completeness_pct": float(g[c].notna().mean() * 100),
                }
                for c in VARS
            },
            "sleep_duration_stats": stats(g.sleep_duration_minutes),
        }
    year = {}
    for key, g in df.groupby("year", sort=True):
        year[key] = {
            "records": len(g),
            "variables": {
                c: {
                    "n": int(g[c].notna().sum()),
                    "missing": int(g[c].isna().sum()),
                    "completeness_pct": float(g[c].notna().mean() * 100),
                }
                for c in VARS
            },
            "sleep_duration_stats": stats(g.sleep_duration_minutes),
        }
    weekday = {}
    for key, g in df.groupby("weekday"):
        weekday[key] = {
            "records": len(g),
            "variables": {
                c: {
                    "n": int(g[c].notna().sum()),
                    "missing": int(g[c].isna().sum()),
                    "completeness_pct": float(g[c].notna().mean() * 100),
                }
                for c in VARS
            },
        }
    zeros = df.loc[
        df.zero_both, ["date", "sleep_duration_minutes", "sleep_start_local", "sleep_end_local"]
    ].copy()
    zeros["sleep_any"] = (
        zeros[["sleep_duration_minutes", "sleep_start_local", "sleep_end_local"]]
        .notna()
        .any(axis=1)
    )
    zero_runs = runs(df.zero_both, df.date)
    sleep_periods = []
    for label, mask in [
        ("duration_observed", df.sleep_duration_minutes.notna()),
        ("timestamps_observed", df.sleep_start_local.notna() & df.sleep_end_local.notna()),
    ]:
        sleep_periods.append({"type": label, "dates": int(mask.sum()), "runs": runs(mask, df.date)})
    co = {a: {b: int((df[a].isna() & df[b].isna()).sum()) for b in VARS} for a in VARS}
    # Run-wise target stability summaries: useful to compare contiguous periods.
    duration_runs = runs(df.sleep_duration_minutes.notna(), df.date)
    for period in duration_runs:
        selected = df[df.date.between(pd.Timestamp(period["start"]), pd.Timestamp(period["end"]))]
        period["duration_stats"] = stats(selected.sleep_duration_minutes)
        period["step_stats"] = stats(selected.step_count)
        period["active_time_stats"] = stats(selected.active_time_minutes)
    out = {
        "source": SOURCE.relative_to(ROOT).as_posix(),
        "n_records": len(df),
        "first_date": df.date.min().date().isoformat(),
        "last_date": df.date.max().date().isoformat(),
        "calendar_days": len(dates),
        "record_dates": int(df.date.nunique()),
        "no_record_dates": [d.date().isoformat() for d in absent],
        "per_variable": {
            c: {
                "observed": int(df[c].notna().sum()),
                "missing": int(df[c].isna().sum()),
                "completeness_pct": float(df[c].notna().mean() * 100),
                "missing_runs": runs(df[c].isna(), df.date),
                "observed_runs": runs(df[c].notna(), df.date),
            }
            for c in VARS
        },
        "sleep_active_periods": sleep_periods,
        "activity_active_periods": {
            "step_count": runs(df.step_count.notna(), df.date),
            "active_time_minutes": runs(df.active_time_minutes.notna(), df.date),
        },
        "weekday_order": [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        ],
        "by_month": month,
        "by_year": year,
        "by_weekday": weekday,
        "joint_missing_counts": co,
        "zero_both": {
            "count": int(df.zero_both.sum()),
            "dates": [d.date().isoformat() for d in df.loc[df.zero_both, "date"]],
            "runs": zero_runs,
            "sleep_any_count": int(zeros.sleep_any.sum()),
            "sleep_any_dates": [d.date().isoformat() for d in zeros.loc[zeros.sleep_any, "date"]],
            "by_month": {
                str(k): int(v) for k, v in df.loc[df.zero_both].groupby("month").size().items()
            },
            "context": {
                d.date().isoformat(): {
                    "prev_step": None if i == 0 else float(df.iloc[i - 1].step_count),
                    "next_step": None if i + 1 == len(df) else float(df.iloc[i + 1].step_count),
                    "sleep_duration": None
                    if pd.isna(r.sleep_duration_minutes)
                    else float(r.sleep_duration_minutes),
                }
                for i, r in df.iterrows()
                if r.zero_both
                for d in [r.date]
            },
        },
        "per_month_sleep_duration_stats": {k: v["sleep_duration_stats"] for k, v in month.items()},
    }
    (OUT / "temporal_coverage_audit.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    svg_timeline(df, OUT / "temporal_coverage_timeline.svg")
    print(
        json.dumps(
            {
                k: out[k]
                for k in [
                    "n_records",
                    "first_date",
                    "last_date",
                    "calendar_days",
                    "record_dates",
                    "no_record_dates",
                    "per_variable",
                    "sleep_active_periods",
                    "zero_both",
                ]
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
