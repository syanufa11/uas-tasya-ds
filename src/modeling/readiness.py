"""Audit the candidate dataset and enforce hard integrity checks before modeling."""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

TARGET = "sleep_duration_minutes"
NUMERIC = [TARGET, "step_count", "active_time_minutes", "day_of_week", "is_weekend"]
REQUIRED = ["date", "sleep_start_local", "sleep_end_local", *NUMERIC]
DATA_LIMITATIONS = (
    "Batas hari aktivitas UTC/Asia-Jakarta belum terkonfirmasi secara independen.",
    "Satuan active_time_minutes merupakan konversi empiris dari ekspor sumber.",
    "Konversi timestamp tidur dari UTC ke +07:00 mengacu pada metadata integrasi.",
    "CSV memilih sesi terpanjang per tanggal bangun secara retrospektif; "
    "interpretasi model dibatasi sebagai benchmark eksploratif (N = 1).",
)
DOCUMENTED_ASSUMPTIONS = DATA_LIMITATIONS


def load_candidate(path: Path) -> pd.DataFrame:
    """Read the documented date format; reject malformed schemas and values."""
    frame = pd.read_csv(path)
    absent = set(REQUIRED) - set(frame)
    if absent:
        raise ValueError(f"Missing required columns: {sorted(absent)}")
    frame["date"] = pd.to_datetime(frame["date"], format="%d/%m/%Y", errors="raise")
    for column in NUMERIC:
        frame[column] = pd.to_numeric(frame[column], errors="raise")
        if np.isinf(frame[column].dropna()).any():
            raise ValueError(f"Infinite values: {column}")
    # Require explicit +07:00 rather than silently localizing naive timestamps.
    for column in ("sleep_start_local", "sleep_end_local"):
        values = frame[column].dropna()
        if not values.astype("string").str.endswith("+07:00").all():
            raise ValueError(f"Timestamp must explicitly use +07:00: {column}")
        frame[column] = pd.to_datetime(frame[column], format="ISO8601", utc=True, errors="raise")
    return frame.sort_values("date", kind="stable").reset_index(drop=True)


def retrospective_pairs(frame: pd.DataFrame) -> pd.DataFrame:
    """Diagnostics only: UTC day before sleep start, never wake date minus one.

    The candidate activity day D closes at D+1 00:00 UTC. Even when this
    precedes sleep start, source availability and target selection are unverified.
    Do not expose these pairs as training samples.
    """
    sleeps = frame.loc[frame.sleep_start_local.notna()].copy()
    starts = sleeps.sleep_start_local
    sleeps["activity_date"] = starts.dt.tz_localize(None).dt.normalize() - pd.Timedelta(days=1)
    sleeps["activity_end_candidate"] = sleeps.activity_date.dt.tz_localize("UTC") + pd.Timedelta(
        days=1
    )
    activities = frame[["date", "step_count", "active_time_minutes"]].rename(
        columns={"date": "activity_date"}
    )
    sleeps = sleeps.drop(columns=["step_count", "active_time_minutes"])
    return sleeps.merge(activities, on="activity_date", how="left", validate="many_to_one")


def audit_candidate(frame: pd.DataFrame) -> dict:
    """Return aggregate diagnostics and chronological 80/20 split readiness."""
    integrity_errors: list[str] = []
    warnings: list[str] = []
    absent = sorted(set(REQUIRED) - set(frame))
    if absent:
        integrity_errors.append(f"Kolom wajib hilang: {absent}")

    date_values = frame["date"] if "date" in frame else pd.Series(dtype="datetime64[ns]")
    if "date" in frame and (date_values.isna().any() or date_values.duplicated().any()):
        integrity_errors.append("Tanggal hilang atau duplikat; join aktivitas tidak unik.")

    numeric_columns = [column for column in NUMERIC if column in frame]
    numeric = frame[numeric_columns]
    for column in numeric_columns:
        values = numeric[column].dropna()
        if not pd.api.types.is_numeric_dtype(values):
            integrity_errors.append(f"Kolom numerik tidak valid: {column}")
            continue
        if np.isinf(values).any():
            integrity_errors.append(f"Nilai tak hingga (inf) terdeteksi: {column}")
        if values.lt(0).any():
            integrity_errors.append(f"Nilai negatif terdeteksi: {column}")
    numeric = numeric.replace([np.inf, -np.inf], np.nan)

    effective_samples = int(frame[TARGET].notna().sum()) if TARGET in frame else 0
    if effective_samples == 0:
        integrity_errors.append(
            "Jumlah sampel efektif berlabel sleep_duration_minutes == 0."
        )

    if {"sleep_start_local", "sleep_end_local"}.issubset(frame.columns):
        starts, ends = frame["sleep_start_local"], frame["sleep_end_local"]
        incomplete = starts.isna().ne(ends.isna())
        if TARGET in frame:
            incomplete |= frame[TARGET].notna() & starts.isna()
        if incomplete.any() or (ends <= starts).fillna(False).any():
            warnings.append("Interval tidur tidak lengkap atau tidak positif.")
        if "date" in frame and hasattr(ends.dt, "tz_convert"):
            wake_dates = ends.dt.tz_convert("Asia/Jakarta").dt.tz_localize(None).dt.normalize()
            if (ends.notna() & wake_dates.ne(date_values)).any():
                warnings.append("Tanggal bangun tidak konsisten dengan label date.")

    if "date" in frame:
        if "day_of_week" in frame and not frame.day_of_week.eq(date_values.dt.dayofweek).all():
            warnings.append("day_of_week tidak konsisten.")
        if "is_weekend" in frame and not frame.is_weekend.eq(
            date_values.dt.dayofweek.ge(5).astype(int)
        ).all():
            warnings.append("is_weekend tidak konsisten.")

    pair_columns = {
        "date",
        "sleep_start_local",
        "sleep_end_local",
        TARGET,
        "step_count",
        "active_time_minutes",
    }
    if not pair_columns.issubset(frame.columns) or (
        "date" in frame and frame.date.duplicated().any()
    ):
        pairs = pd.DataFrame()
    else:
        pairs = retrospective_pairs(frame)
    q1, q3 = numeric.quantile(0.25), numeric.quantile(0.75)
    outliers = numeric.lt(q1 - 1.5 * (q3 - q1)) | numeric.gt(q3 + 1.5 * (q3 - q1))
    source_fields = ["sleep_start_local", "sleep_end_local", *NUMERIC[:3]]

    labeled = (
        frame.loc[frame[TARGET].notna()].copy()
        if TARGET in frame
        else frame.iloc[0:0].copy()
    )
    if "date" in frame:
        labeled = labeled.sort_values("date", kind="stable")
    train_samples = int(np.floor(effective_samples * 0.8)) if effective_samples > 0 else 0
    test_samples = effective_samples - train_samples
    labeled_dates = labeled["date"] if "date" in frame else pd.Series(dtype="datetime64[ns]")
    train_date_range = (
        [str(labeled_dates.iloc[0].date()), str(labeled_dates.iloc[train_samples - 1].date())]
        if train_samples > 0 and not labeled_dates.empty
        else []
    )
    test_date_range = (
        [str(labeled_dates.iloc[train_samples].date()), str(labeled_dates.iloc[-1].date())]
        if test_samples > 0 and not labeled_dates.empty
        else []
    )

    status = "READY" if not integrity_errors else "INVALID"
    date_range = (
        [str(date_values.min().date()), str(date_values.max().date())]
        if "date" in frame and not date_values.isna().all()
        else []
    )
    complete_source_fields = [column for column in source_fields if column in frame]

    return {
        "status": status,
        "integrity_errors": integrity_errors,
        "warnings": warnings,
        "data_limitations": list(DATA_LIMITATIONS),
        "documented_assumptions": list(DOCUMENTED_ASSUMPTIONS),
        "rows": len(frame),
        "columns": len(frame.columns),
        "date_range": date_range,
        "informative_columns": [
            column for column in frame if column != "date" and frame[column].nunique() > 1
        ],
        "five_source_fields_complete": int(
            frame[complete_source_fields].notna().all(axis=1).sum()
        )
        if len(complete_source_fields) == len(source_fields)
        else 0,
        "duplicate_rows": int(frame.duplicated().sum()),
        "duplicate_dates": int(date_values.duplicated().sum()) if "date" in frame else 0,
        "dtypes": {c: str(t) for c, t in frame.dtypes.items()},
        "missing": frame.isna().sum().astype(int).to_dict(),
        "numeric_summary": numeric.describe().to_dict() if len(numeric.columns) else {},
        "iqr_outlier_counts": outliers.sum().astype(int).to_dict(),
        "zero_step_days": int(frame.step_count.eq(0).sum()) if "step_count" in frame else 0,
        "retrospective_complete_pairs": int(
            pairs[[TARGET, "step_count", "active_time_minutes"]].notna().all(axis=1).sum()
        )
        if not pairs.empty
        else 0,
        "candidate_boundary_violations": int(
            (pairs.activity_end_candidate > pairs.sleep_start_local).sum()
        )
        if not pairs.empty
        else 0,
        "effective_training_samples": effective_samples,
        "train_samples": train_samples,
        "test_samples": test_samples,
        "train_date_range": train_date_range,
        "test_date_range": test_date_range,
    }


def require_ready(audit: dict) -> None:
    """Raise only for hard integrity violations or no labeled training observations."""
    errors = list(audit.get("integrity_errors", []))
    if audit.get("effective_training_samples", 0) <= 0 and not any(
        "sampel efektif" in err.lower() for err in errors
    ):
        errors.append("Jumlah sampel efektif == 0.")
    if errors:
        raise ValueError("Data integrity check failed: " + "; ".join(errors))


def source_hash(path: Path) -> str:
    """Fingerprint a private input without publishing its contents."""
    return hashlib.sha256(path.read_bytes()).hexdigest()
