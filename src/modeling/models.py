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
    """Create lag and 7-day rolling features strictly from prior observations."""
    ordered = frame.sort_values("date", kind="stable").reset_index(drop=True).copy()
    ordered["prev_step_count"] = ordered["step_count"].shift(1)
    ordered["prev_active_time_minutes"] = ordered["active_time_minutes"].shift(1)
    ordered["prev_sleep_duration_minutes"] = ordered["sleep_duration_minutes"].shift(1)
    ordered["rolling_7d_steps"] = ordered["step_count"].shift(1).rolling(7, min_periods=1).mean()
    ordered["rolling_7d_sleep"] = (
        ordered["sleep_duration_minutes"].shift(1).rolling(7, min_periods=1).mean()
    )
    ordered["day_of_week_num"] = ordered["day_of_week"].astype(float)
    ordered["is_weekend_int"] = ordered["is_weekend"].astype(int)
    return ordered


def run_chronological_benchmark(
    frame: pd.DataFrame, target: str = "sleep_duration_minutes"
) -> dict:
    """Run the official 80/20 chronological regression benchmark on labeled rows."""
    featured = build_benchmark_features(frame)
    labeled = featured.dropna(subset=[target]).reset_index(drop=True)
    split_at = int(np.floor(len(labeled) * 0.8))
    train = labeled.iloc[:split_at]
    test = labeled.iloc[split_at:]

    X_train, y_train = train[BENCHMARK_FEATURES], train[target]
    X_test, y_test = test[BENCHMARK_FEATURES], test[target]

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
