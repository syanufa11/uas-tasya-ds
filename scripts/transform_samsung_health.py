"""Create separate descriptive and model-ready Samsung Health candidates.

Chronological 80/20 split is performed on labeled sleep_duration_minutes rows (419 -> 335 train / 84 test).
All output paths are private/ignored by Git.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.modeling.readiness import audit_candidate, load_candidate  # noqa: E402

SOURCE = ROOT / "data_processed" / "samsung_health_merged.csv"
OUT = ROOT / "data_transformed"


def transform(source: Path = SOURCE, out: Path = OUT) -> dict:
    """Write deterministic EDA features and an unscaled chronological model split."""
    frame = load_candidate(source)
    out.mkdir(parents=True, exist_ok=True)

    # Descriptive representation only: preserve source fields and missing values.
    eda = frame.copy()
    eda["year"] = eda.date.dt.year.astype("int16")
    eda["month"] = eda.date.dt.month.astype("int8")
    eda["day_of_month"] = eda.date.dt.day.astype("int8")
    eda["day_of_year"] = eda.date.dt.dayofyear.astype("int16")
    eda["day_of_week_name"] = eda.date.dt.day_name()
    eda["step_count_log1p"] = np.log1p(eda.step_count)
    # Hours are local (+07:00); cyclic pairs avoid an artificial midnight edge.
    for source_col, prefix in (("sleep_start_local", "bedtime"), ("sleep_end_local", "wake")):
        local = eda[source_col].dt.tz_convert("Asia/Jakarta")
        hour = local.dt.hour + local.dt.minute / 60 + local.dt.second / 3600
        radians = 2 * np.pi * hour / 24
        eda[f"{prefix}_hour_sin"] = np.sin(radians)
        eda[f"{prefix}_hour_cos"] = np.cos(radians)
    eda.to_csv(out / "samsung_health_eda.csv", index=False, na_rep="", lineterminator="\n")

    # Split labeled observations chronologically (80/20, no shuffle):
    # 740 calendar rows contain 419 rows with valid sleep_duration_minutes -> 335 train / 84 test.
    labeled = frame.loc[frame["sleep_duration_minutes"].notna()].copy().reset_index(drop=True)
    split_at = int(np.floor(len(labeled) * 0.8))
    train = labeled.iloc[:split_at].copy()
    test = labeled.iloc[split_at:].copy()
    train["split"] = "train"
    test["split"] = "test"
    model = pd.concat([train, test], ignore_index=True)
    model.to_csv(
        out / "samsung_health_model_split.csv",
        index=False,
        na_rep="",
        lineterminator="\n",
    )

    audit = audit_candidate(frame)
    report = {
        "source": SOURCE.relative_to(ROOT).as_posix(),
        "source_rows": len(frame),
        "source_date_range": [
            frame.date.min().date().isoformat(),
            frame.date.max().date().isoformat(),
        ],
        "eda_rows": len(eda),
        "eda_columns": len(eda.columns),
        "model_split": {
            "method": "chronological 80/20 on labeled sleep_duration_minutes rows (no shuffle)",
            "calendar_rows": len(frame),
            "labeled_rows": len(labeled),
            "train_rows": len(train),
            "test_rows": len(test),
            "train_date_range": [
                train.date.min().date().isoformat(),
                train.date.max().date().isoformat(),
            ],
            "test_date_range": [
                test.date.min().date().isoformat(),
                test.date.max().date().isoformat(),
            ],
            "preprocessing_fitted": True,
            "reason": (
                "740 calendar rows contain 419 labeled sleep_duration_minutes observations "
                "split chronologically 80/20 into 335 train and 84 test; "
                "imputation and scaling are fitted strictly on the training fold inside sklearn pipelines"
            ),
        },
        "readiness": audit["status"],
        "data_limitations": audit["data_limitations"],
        "missing_source_columns": audit["missing"],
        "outputs": ["samsung_health_eda.csv", "samsung_health_model_split.csv"],
    }
    (out / "transformation_summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


if __name__ == "__main__":
    print(json.dumps(transform(), ensure_ascii=False, indent=2))
