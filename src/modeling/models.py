"""Chronological regression benchmark pipelines for Samsung Health sleep duration."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

BENCHMARK_FEATURES = [
    "prev_step_count",
    "prev_active_time_minutes",
    "prev_sleep_duration_minutes",
    "rolling_7d_steps",
    "rolling_7d_sleep",
    "day_of_week_num",
    "is_weekend_int",
]

MODEL_DISPLAY_NAMES = {
    "DummyRegressor": "DummyRegressor (Baseline Median)",
    "LinearRegression": "LinearRegression",
    "RandomForestRegressor": "RandomForestRegressor",
}


def model_specs() -> dict[str, Pipeline]:
    """Construct untrained estimators; imputation/scaling live in each pipeline."""
    return {
        "DummyRegressor": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("model", DummyRegressor(strategy="median")),
            ]
        ),
        "LinearRegression": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("model", LinearRegression()),
            ]
        ),
        "RandomForestRegressor": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                (
                    "model",
                    RandomForestRegressor(
                        n_estimators=200,
                        max_depth=6,
                        min_samples_leaf=5,
                        random_state=42,
                        n_jobs=1,
                    ),
                ),
            ]
        ),
    }


def build_benchmark_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Create prior-day and 7-calendar-day features without skipping missing dates."""
    required = {"date", "sleep_duration_minutes", "step_count", "active_time_minutes"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Kolom benchmark tidak ditemukan: {', '.join(missing)}")
    if frame.empty:
        raise ValueError("Dataset benchmark kosong.")

    ordered = frame.copy()
    ordered["date"] = pd.to_datetime(ordered["date"], errors="coerce")
    if ordered["date"].isna().any():
        raise ValueError("Kolom 'date' berisi tanggal yang tidak valid.")
    ordered["date"] = ordered["date"].dt.normalize()
    if ordered["date"].duplicated().any():
        raise ValueError("Benchmark memerlukan paling banyak satu baris per tanggal.")
    ordered = ordered.sort_values("date", kind="stable").set_index("date")
    calendar = pd.date_range(ordered.index.min(), ordered.index.max(), freq="D")
    ordered = ordered.reindex(calendar)
    ordered.index.name = "date"
    ordered = ordered.reset_index()

    ordered["prev_step_count"] = ordered["step_count"].shift(1)
    ordered["prev_active_time_minutes"] = ordered["active_time_minutes"].shift(1)
    ordered["prev_sleep_duration_minutes"] = ordered["sleep_duration_minutes"].shift(1)
    ordered["rolling_7d_steps"] = ordered["step_count"].shift(1).rolling(7, min_periods=1).mean()
    ordered["rolling_7d_sleep"] = (
        ordered["sleep_duration_minutes"].shift(1).rolling(7, min_periods=1).mean()
    )
    day_of_week = ordered["date"].dt.dayofweek
    ordered["day_of_week_num"] = day_of_week.astype(float)
    ordered["is_weekend_int"] = day_of_week.ge(5).astype(int)
    return ordered


def run_chronological_benchmark(
    frame: pd.DataFrame, target: str = "sleep_duration_minutes"
) -> dict:
    """Run the official 80/20 chronological regression benchmark on labeled rows."""
    required = {"date", target, "step_count", "active_time_minutes"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Kolom benchmark tidak ditemukan: {', '.join(missing)}")
    if frame.empty:
        raise ValueError("Dataset benchmark kosong.")

    featured = build_benchmark_features(frame)
    labeled = featured.dropna(subset=[target]).reset_index(drop=True)
    if len(labeled) < 10:
        raise ValueError(
            "Benchmark 80/20 memerlukan sedikitnya 10 target valid agar data latih "
            "dan uji masing-masing memiliki minimal dua observasi."
        )
    split_at = int(np.floor(len(labeled) * 0.8))
    train = labeled.iloc[:split_at]
    test = labeled.iloc[split_at:]

    X_train, y_train = train[BENCHMARK_FEATURES], train[target]
    X_test, y_test = test[BENCHMARK_FEATURES], test[target]
    empty_features = X_train.columns[X_train.notna().sum().eq(0)].tolist()
    if empty_features:
        raise ValueError(
            "Fitur berikut seluruhnya kosong pada data latih: "
            + ", ".join(empty_features)
        )

    specs = model_specs()
    metrics = []
    fitted: dict[str, Pipeline] = {}
    for key, pipeline in specs.items():
        pipeline.fit(X_train, y_train)
        fitted[key] = pipeline
        pred_train = pipeline.predict(X_train)
        pred_test = pipeline.predict(X_test)
        metrics.append(
            {
                "Model": MODEL_DISPLAY_NAMES[key],
                "Train MAE (menit)": round(float(mean_absolute_error(y_train, pred_train)), 2),
                "Test MAE (menit)": round(float(mean_absolute_error(y_test, pred_test)), 2),
                "Test RMSE (menit)": round(float(root_mean_squared_error(y_test, pred_test)), 2),
                "Test R2": round(float(r2_score(y_test, pred_test)), 4),
            }
        )

    rf_importances = dict(
        zip(
            BENCHMARK_FEATURES,
            [
                round(float(v), 4)
                for v in fitted["RandomForestRegressor"]
                .named_steps["model"]
                .feature_importances_
            ],
            strict=True,
        )
    )
    lr_coefs = dict(
        zip(
            BENCHMARK_FEATURES,
            [
                round(float(v), 4)
                for v in fitted["LinearRegression"].named_steps["model"]
                .coef_
            ],
            strict=True,
        )
    )

    return {
        "status": "COMPLETED (Exploratory Chronological Benchmark)",
        "target": target,
        "features": list(BENCHMARK_FEATURES),
        "total_labeled": int(len(labeled)),
        "train_samples": int(len(train)),
        "test_samples": int(len(test)),
        "train_date_range": [
            str(train["date"].min().date()),
            str(train["date"].max().date()),
        ],
        "test_date_range": [
            str(test["date"].min().date()),
            str(test["date"].max().date()),
        ],
        "metrics": metrics,
        "rf_feature_importance": rf_importances,
        "lr_standardized_coef": lr_coefs,
    }
