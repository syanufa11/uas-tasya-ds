"""Create a separate cleaned copy from the locally validated daily candidate."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data_processed" / "samsung_health_merged.csv"
OUTPUT = ROOT / "data_cleaned" / "samsung_health_cleaned.csv"
EVIDENCE = ROOT / "data_cleaned" / "cleaning_validation.json"
EXPECTED = [
    "date",
    "sleep_duration_minutes",
    "sleep_interval_minutes",
    "sleep_start_local",
    "sleep_end_local",
    "bedtime_hour",
    "wake_hour",
    "step_count",
    "active_time_minutes",
    "secondary_sleep_session_count",
    "day_of_week",
    "is_weekend",
]


def main() -> None:
    raw = pd.read_csv(SOURCE, dtype={"date": "string"})
    if list(raw.columns) != EXPECTED:
        raise ValueError("Unexpected candidate schema")
    before = len(raw)
    duplicate_rows = int(raw.duplicated().sum())
    duplicate_dates = int(raw.date.duplicated().sum())
    if duplicate_rows or duplicate_dates:
        raise ValueError("Duplicate rows/dates need source-level resolution")

    out = raw.copy()
    dates = pd.to_datetime(out.date, format="%d/%m/%Y", errors="coerce")
    invalid_dates = int(dates.isna().sum())
    if invalid_dates:
        raise ValueError("Invalid calendar date")
    out["date"] = dates.dt.strftime("%d/%m/%Y")

    # Explicit ISO-8601 offset validation; preserve source text and timezone.
    iso = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")
    timestamp_errors = 0
    for col in ("sleep_start_local", "sleep_end_local"):
        present = out[col].notna()
        bad_format = present & ~out[col].astype("string").str.fullmatch(iso)
        candidates = out.loc[present & ~bad_format, col]
        parsed = candidates.map(lambda value: pd.to_datetime(value, errors="coerce", utc=True))
        timestamp_errors += int(bad_format.sum()) + int(parsed.isna().sum())
    if timestamp_errors:
        raise ValueError("Invalid local timestamp format/value")

    numeric_cols = [
        c for c in EXPECTED if c not in {"date", "sleep_start_local", "sleep_end_local"}
    ]
    for col in numeric_cols:
        out[col] = pd.to_numeric(out[col], errors="coerce")

    # Preserve all valid observed magnitudes. Only demonstrably impossible domain
    # values are blockers; do not filter statistical IQR outliers.
    sleep = out.sleep_duration_minutes.dropna()
    interval = out.sleep_interval_minutes.dropna()
    steps = out.step_count.dropna()
    active = out.active_time_minutes.dropna()
    invalid_sleep = int((sleep.le(0) | sleep.gt(1440)).sum())
    invalid_interval = int((interval.le(0) | interval.gt(1440)).sum())
    invalid_steps = int((steps.lt(0) | steps.mod(1).ne(0)).sum())
    invalid_active = int((active.lt(0) | active.gt(1440)).sum())
    if invalid_sleep or invalid_interval or invalid_steps or invalid_active:
        raise ValueError("Impossible sleep/activity domain value")

    start = out.sleep_start_local.map(
        lambda value: pd.to_datetime(value, errors="coerce", utc=True)
    )
    end = out.sleep_end_local.map(lambda value: pd.to_datetime(value, errors="coerce", utc=True))
    has_pair = start.notna() & end.notna()
    bad_order = int((end[has_pair] <= start[has_pair]).sum())
    mismatch = (
        out.loc[has_pair, "sleep_interval_minutes"]
        - (end[has_pair] - start[has_pair]).dt.total_seconds() / 60
    ).abs()
    bad_aggregation = int((mismatch >= 1).sum())
    missing_pattern_errors = int(
        (out.sleep_interval_minutes.isna() != out.sleep_start_local.isna()).sum()
    )
    if bad_order or bad_aggregation or missing_pattern_errors:
        raise ValueError("Sleep interval aggregation inconsistency")

    OUTPUT.parent.mkdir(exist_ok=True)
    out.to_csv(OUTPUT, index=False, encoding="utf-8", na_rep="", lineterminator="\n")
    evidence = {
        "source": (
            "data_processed/samsung_health_merged.csv "
            "(validated candidate; raw export unavailable in workspace)"
        ),
        "output": "data_cleaned/samsung_health_cleaned.csv",
        "rows_source": before,
        "rows_output": len(out),
        "columns": len(out.columns),
        "duplicate_full_rows": duplicate_rows,
        "duplicate_dates": duplicate_dates,
        "invalid_dates": invalid_dates,
        "invalid_timestamps": timestamp_errors,
        "invalid_sleep_duration_values": invalid_sleep,
        "invalid_sleep_interval_values": invalid_interval,
        "invalid_activity_steps": invalid_steps,
        "invalid_activity_minutes": invalid_active,
        "invalid_sleep_time_order": bad_order,
        "sleep_aggregation_mismatch_ge_1_minute": bad_aggregation,
        "sleep_missing_pattern_errors": missing_pattern_errors,
        "missing_by_column": {c: int(out[c].isna().sum()) for c in out.columns},
        "target_nonmissing": int(out.sleep_duration_minutes.notna().sum()),
        "target_missing": int(out.sleep_duration_minutes.isna().sum()),
        "retained_extremes": {
            "step_count_max": float(steps.max()),
            "active_time_minutes_max": float(active.max()),
            "sleep_duration_min": float(sleep.min()),
            "sleep_duration_max": float(sleep.max()),
        },
        "changes": (
            "Explicit date/timestamp/numeric parsing and validation; no row removal, "
            "imputation, statistical-outlier removal, unit rescaling, or target filling."
        ),
    }
    EVIDENCE.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
