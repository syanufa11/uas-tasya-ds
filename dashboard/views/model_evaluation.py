"""Model Evaluation page: chronological regression benchmark metrics and interactive charts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from common import (
    DATASET_PATH,
    format_date_dmy,
    load_research_dataset,
    metric_cards,
    section_header,
    setup,
)
from components import (
    ChartConfig,
    KPIItem,
    render_alert,
    render_content_panel,
    render_data_table,
    render_plotly_chart,
)
from theme.tokens import get_color_tokens

_REPO_ROOT = Path(__file__).resolve().parents[2]
MODEL_RESULTS_PATH = _REPO_ROOT / "reports" / "focused_analysis" / "model_results.json"

_FEATURE_LABELS: dict[str, str] = {
    "prev_step_count": "Langkah H-1",
    "prev_active_time_minutes": "Waktu Aktif H-1 (mnt)",
    "prev_sleep_duration_minutes": "Durasi Tidur H-1 (mnt)",
    "rolling_7d_steps": "Rata-rata Langkah 7 Hari",
    "rolling_7d_sleep": "Rata-rata Tidur 7 Hari",
    "day_of_week_num": "Hari dalam Minggu",
    "is_weekend_int": "Akhir Pekan (0/1)",
}


@st.cache_data(show_spinner=False)
def _load_model_results(path_str: str, mtime_ns: int) -> dict[str, Any]:
    """Load validated chronological regression results from JSON."""
    _ = mtime_ns
    return json.loads(Path(path_str).read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def _compute_actual_vs_predicted(dataset_path_str: str, mtime_ns: int) -> pd.DataFrame | None:
    """Compute chronological 80/20 test-set Actual vs Predicted series for interactive plotting."""
    _ = mtime_ns
    path = Path(dataset_path_str)
    if not path.is_file():
        return None

    try:
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.impute import SimpleImputer
        from sklearn.linear_model import LinearRegression
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import StandardScaler
    except ImportError:
        return None

    df = pd.read_csv(path)
    if "date" not in df.columns or "sleep_duration_minutes" not in df.columns:
        return None

    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
    df = df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)

    df["prev_step_count"] = df["step_count"].shift(1)
    df["prev_active_time_minutes"] = df["active_time_minutes"].shift(1)
    df["prev_sleep_duration_minutes"] = df["sleep_duration_minutes"].shift(1)
    df["rolling_7d_steps"] = df["step_count"].shift(1).rolling(7, min_periods=1).mean()
    df["rolling_7d_sleep"] = (
        df["sleep_duration_minutes"].shift(1).rolling(7, min_periods=1).mean()
    )
    df["day_of_week_num"] = df["date"].dt.dayofweek
    df["is_weekend_int"] = df["is_weekend"].astype(int)

    features = list(_FEATURE_LABELS.keys())
    labeled = df.dropna(subset=["sleep_duration_minutes"]).reset_index(drop=True)
    if len(labeled) < 20:
        return None

    split_idx = int(len(labeled) * 0.8)
    train_df = labeled.iloc[:split_idx]
    test_df = labeled.iloc[split_idx:]

    x_train, y_train = train_df[features], train_df["sleep_duration_minutes"]
    x_test, y_test = test_df[features], test_df["sleep_duration_minutes"]

    lr_pipe = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("model", LinearRegression()),
        ]
    )
    rf_pipe = Pipeline(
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
    )

    lr_pipe.fit(x_train, y_train)
    rf_pipe.fit(x_train, y_train)

    return pd.DataFrame(
        {
            "date": test_df["date"].values,
            "Aktual": y_test.values,
            "LinearRegression": lr_pipe.predict(x_test),
            "RandomForestRegressor": rf_pipe.predict(x_test),
        }
    )


def _render_metrics_comparison_chart(metrics: list[dict[str, Any]]) -> None:
    """Render grouped bar chart comparing Test MAE and Test RMSE across models."""
    tokens = get_color_tokens()
    models = [m["Model"] for m in metrics]
    mae_vals = [m["Test MAE (menit)"] for m in metrics]
    rmse_vals = [m["Test RMSE (menit)"] for m in metrics]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Test MAE (menit)",
            x=models,
            y=mae_vals,
            marker_color=tokens.chart_series[0],
            text=[f"{v:.2f}" for v in mae_vals],
            textposition="outside",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Test RMSE (menit)",
            x=models,
            y=rmse_vals,
            marker_color=tokens.chart_series[1],
            text=[f"{v:.2f}" for v in rmse_vals],
            textposition="outside",
        )
    )
    fig.update_layout(
        barmode="group",
        yaxis_title="Error (menit) — lebih rendah lebih baik",
        xaxis_title="",
    )
    render_plotly_chart(
        fig,
        alt_text="Perbandingan Test MAE dan Test RMSE antar model regresi",
        height=340,
        config=ChartConfig(height=340, hovermode="x unified"),
    )


def _render_actual_vs_predicted_chart(pred_df: pd.DataFrame) -> None:
    """Render interactive Actual vs Predicted line chart on the chronological test set."""
    tokens = get_color_tokens()
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=pred_df["date"],
            y=pred_df["Aktual"],
            mode="lines+markers",
            name="Aktual",
            line=dict(color=tokens.text_primary, width=2.0),
            marker=dict(size=4),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=pred_df["date"],
            y=pred_df["LinearRegression"],
            mode="lines",
            name="LinearRegression",
            line=dict(color=tokens.chart_series[0], width=2.0, dash="dash"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=pred_df["date"],
            y=pred_df["RandomForestRegressor"],
            mode="lines",
            name="RandomForestRegressor",
            line=dict(color=tokens.chart_series[1], width=2.0, dash="dot"),
        )
    )
    fig.update_layout(
        xaxis_title="Tanggal (Test Set Kronologis 20%)",
        yaxis_title="Durasi Tidur (menit)",
    )
    render_plotly_chart(
        fig,
        alt_text="Grafik Actual vs Predicted durasi tidur pada test set kronologis",
        height=360,
        config=ChartConfig(height=360, hovermode="x unified"),
    )


def _render_feature_importance_chart(rf_imp: dict[str, float]) -> None:
    """Render horizontal bar chart for RandomForestRegressor feature importance."""
    tokens = get_color_tokens()
    items = sorted(rf_imp.items(), key=lambda kv: kv[1])
    labels = [_FEATURE_LABELS.get(k, k) for k, _ in items]
    values = [v for _, v in items]

    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker_color=tokens.chart_series[0],
            text=[f"{v:.3f}" for v in values],
            textposition="outside",
        )
    )
    fig.update_layout(
        xaxis_title="Importance Score",
        yaxis_title="",
    )
    render_plotly_chart(
        fig,
        alt_text="Feature importance RandomForestRegressor",
        height=340,
        config=ChartConfig(height=340, show_legend=False, hovermode="y unified"),
    )


def _render_lr_coef_chart(lr_coef: dict[str, float]) -> None:
    """Render horizontal bar chart for LinearRegression standardized coefficients."""
    tokens = get_color_tokens()
    items = sorted(lr_coef.items(), key=lambda kv: kv[1])
    labels = [_FEATURE_LABELS.get(k, k) for k, _ in items]
    values = [v for _, v in items]
    colors = [tokens.chart_series[1] if v >= 0 else tokens.chart_series[2] for v in values]

    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker_color=colors,
            text=[f"{v:+.1f}" for v in values],
            textposition="outside",
        )
    )
    fig.update_layout(
        xaxis_title="Koefisien Terstandarisasi (menit / 1 SD)",
        yaxis_title="",
    )
    fig.add_vline(x=0, line_width=1, line_color=tokens.grid)
    render_plotly_chart(
        fig,
        alt_text="Koefisien terstandarisasi LinearRegression",
        height=340,
        config=ChartConfig(height=340, show_legend=False, hovermode="y unified"),
    )


@st.cache_data(show_spinner=False)
def _compute_fallback_model_results() -> tuple[dict[str, Any], pd.DataFrame | None]:
    """Compute chronological 80/20 benchmark on fallback dataset when private JSON is absent."""
    from sklearn.dummy import DummyRegressor
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    df = load_research_dataset().copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)

    df["prev_step_count"] = df["step_count"].shift(1)
    df["prev_active_time_minutes"] = df["active_time_minutes"].shift(1)
    df["prev_sleep_duration_minutes"] = df["sleep_duration_minutes"].shift(1)
    df["rolling_7d_steps"] = df["step_count"].shift(1).rolling(7, min_periods=1).mean()
    df["rolling_7d_sleep"] = (
        df["sleep_duration_minutes"].shift(1).rolling(7, min_periods=1).mean()
    )
    df["day_of_week_num"] = df["date"].dt.dayofweek
    df["is_weekend_int"] = df["is_weekend"].astype(int)

    features = list(_FEATURE_LABELS.keys())
    labeled = df.dropna(subset=["sleep_duration_minutes"]).reset_index(drop=True)
    split_idx = int(len(labeled) * 0.8)
    train_df = labeled.iloc[:split_idx]
    test_df = labeled.iloc[split_idx:]

    x_train, y_train = train_df[features], train_df["sleep_duration_minutes"]
    x_test, y_test = test_df[features], test_df["sleep_duration_minutes"]

    models = {
        "DummyRegressor (Baseline Median)": Pipeline(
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

    metrics: list[dict[str, Any]] = []
    preds: dict[str, Any] = {}
    for name, pipe in models.items():
        pipe.fit(x_train, y_train)
        train_pred = pipe.predict(x_train)
        test_pred = pipe.predict(x_test)
        preds[name] = test_pred
        metrics.append(
            {
                "Model": name,
                "Train MAE (menit)": round(float(mean_absolute_error(y_train, train_pred)), 2),
                "Test MAE (menit)": round(float(mean_absolute_error(y_test, test_pred)), 2),
                "Test RMSE (menit)": round(float(root_mean_squared_error(y_test, test_pred)), 2),
                "Test R2": round(float(r2_score(y_test, test_pred)), 4),
            }
        )

    rf_model = models["RandomForestRegressor"].named_steps["model"]
    lr_model = models["LinearRegression"].named_steps["model"]
    results = {
        "status": "DYNAMIC BENCHMARK (Uploaded CSV)",
        "target": "sleep_duration_minutes",
        "features": features,
        "total_labeled": int(len(labeled)),
        "train_samples": int(len(train_df)),
        "test_samples": int(len(test_df)),
        "train_date_range": [
            train_df["date"].min().strftime("%Y-%m-%d"),
            train_df["date"].max().strftime("%Y-%m-%d"),
        ],
        "test_date_range": [
            test_df["date"].min().strftime("%Y-%m-%d"),
            test_df["date"].max().strftime("%Y-%m-%d"),
        ],
        "metrics": metrics,
        "rf_feature_importance": {
            feat: round(float(val), 4)
            for feat, val in zip(features, rf_model.feature_importances_, strict=True)
        },
        "lr_standardized_coef": {
            feat: round(float(val), 4)
            for feat, val in zip(features, lr_model.coef_, strict=True)
        },
    }
    pred_df = pd.DataFrame(
        {
            "date": test_df["date"].values,
            "Aktual": y_test.values,
            "LinearRegression": preds["LinearRegression"],
            "RandomForestRegressor": preds["RandomForestRegressor"],
        }
    )
    return results, pred_df


def render() -> None:
    """Render Model Evaluation page with chronological benchmark results and interactive charts."""
    setup(
        "Model Evaluation",
        "Benchmark regresi kronologis (80/20) tanpa kebocoran fitur sesi target "
        "untuk memprediksi durasi tidur harian.",
    )

    fallback_pred_df: pd.DataFrame | None = None
    if MODEL_RESULTS_PATH.is_file():
        results = _load_model_results(
            str(MODEL_RESULTS_PATH), MODEL_RESULTS_PATH.stat().st_mtime_ns
        )
    else:
        from common import has_active_real_data

        if not has_active_real_data():
            render_alert(
                "Belum ada hasil evaluasi maupun dataset aktif. Upload berkas CSV melalui panel "
                "**Sumber data (CSV)** di sidebar atau sediakan berkas lokal "
                "`data_processed/samsung_health_merged.csv` untuk menampilkan evaluasi model.",
                title="Belum Ada Dataset Aktif",
                kind="info",
                icon=":material/upload_file:",
            )
            return
        render_alert(
            "File `reports/focused_analysis/model_results.json` tidak ditemukan. "
            "Menghitung benchmark regresi kronologis secara dinamis dari CSV aktif.",
            title="Evaluasi Dinamis dari CSV Aktif",
            kind="info",
            icon=":material/model_training:",
        )
        results, fallback_pred_df = _compute_fallback_model_results()
    metrics: list[dict[str, Any]] = results.get("metrics", [])
    best_model = min(metrics, key=lambda m: m["Test MAE (menit)"]) if metrics else None

    train_n = results.get("train_samples", 0)
    test_n = results.get("test_samples", 0)
    total_n = results.get("total_labeled", train_n + test_n)
    train_range = results.get("train_date_range", ["—", "—"])
    test_range = results.get("test_date_range", ["—", "—"])

    metric_cards(
        [
            KPIItem(
                label="Model terbaik (Test MAE)",
                value=best_model["Model"] if best_model else "—",
                caption=(
                    f"MAE {best_model['Test MAE (menit)']:.2f} mnt · "
                    f"R² {best_model['Test R2']:.4f}"
                    if best_model
                    else "—"
                ),
                help_text="Model dengan Test MAE terendah pada evaluasi split kronologis 80/20.",
            ),
            KPIItem(
                label="Total observasi berlabel",
                value=f"{total_n:,}",
                caption=f"Train {train_n} (80%) · Test {test_n} (20%)",
                help_text=(
                    "Hanya baris dengan target sleep_duration_minutes valid "
                    "(tanpa imputasi target)."
                ),
            ),
            KPIItem(
                label="Periode Train / Test",
                value=f"{format_date_dmy(test_range[0])} → {format_date_dmy(test_range[1])}",
                caption=(
                    f"Train: {format_date_dmy(train_range[0])} s.d. "
                    f"{format_date_dmy(train_range[1])}"
                ),
                help_text=(
                    "Split kronologis tanpa pengacakan (no shuffle) "
                    "untuk mencegah kebocoran waktu."
                ),
            ),
        ]
    )

    render_alert(
        "Seluruh fitur prediktor dibatasi pada **informasi historis hari sebelumnya (*lag* & "
        "*rolling 7 hari*) serta konteks kalender** — kolom yang membocorkan sesi tidur target "
        "(`sleep_interval_minutes`, `bedtime_hour`, `wake_hour`) tidak digunakan. Nilai R² yang "
        "kecil wajar pada data tidur personal **N = 1** karena durasi tidur sangat dipengaruhi "
        "faktor eksternal di luar smartwatch (stres, kafein, jadwal harian).",
        title="Benchmark Eksploratif Bebas Kebocoran (Non-Leakage)",
        kind="info",
        icon=":material/science:",
    )

    # 1. Actual vs Predicted (Interactive Plotly)
    pred_df: pd.DataFrame | None = fallback_pred_df
    if pred_df is None and DATASET_PATH.is_file():
        pred_df = _compute_actual_vs_predicted(
            str(DATASET_PATH), DATASET_PATH.stat().st_mtime_ns
        )
    if pred_df is not None and not pred_df.empty:
        section_header(
            "Actual vs Predicted Durasi Tidur (Test Set Kronologis)",
            "Perbandingan durasi tidur aktual terhadap prediksi LinearRegression dan "
            "RandomForestRegressor pada 20% periode terakhir.",
            icon=":material/show_chart:",
        )
        _render_actual_vs_predicted_chart(pred_df)

    # 2. Metrics Comparison Chart + Table
    section_header(
        "Perbandingan Performa Model (MAE, RMSE, R²)",
        "Evaluasi kronologis terhadap baseline DummyRegressor (median).",
        icon=":material/bar_chart:",
    )
    if metrics:
        _render_metrics_comparison_chart(metrics)
        render_data_table(
            pd.DataFrame(metrics),
            alt="Tabel metrik evaluasi DummyRegressor, LinearRegression, dan RandomForestRegressor",
        )

    # 3. Feature Importance & Linear Regression Coefficients side-by-side
    rf_imp = results.get("rf_feature_importance", {})
    lr_coef = results.get("lr_standardized_coef", {})
    if rf_imp or lr_coef:
        section_header(
            "Interpretasi Fitur Prediktor",
            "Kontribusi relatif fitur historis pada RandomForestRegressor dan arah pengaruh "
            "koefisien terstandarisasi pada LinearRegression.",
            icon=":material/tune:",
        )
        col_left, col_right = st.columns(2)
        with col_left:
            st.markdown("**Feature Importance — RandomForestRegressor**")
            if rf_imp:
                _render_feature_importance_chart(rf_imp)
        with col_right:
            st.markdown("**Koefisien Terstandarisasi — LinearRegression**")
            if lr_coef:
                _render_lr_coef_chart(lr_coef)

    with render_content_panel(
        "Catatan metodologis & batasan pemodelan",
        icon=":material/rule:",
    ):
        st.markdown(
            "1. **Tanpa kebocoran fitur (*non-leakage*):** semua `SimpleImputer` dan "
            "`StandardScaler` di-fit hanya di dalam `Pipeline` pada data latih.\n"
            "2. **Split kronologis 80/20:** tidak menggunakan pengacakan (*no shuffle*) agar "
            "evaluasi mencerminkan prediksi ke masa depan.\n"
            "3. **Keterbatasan N = 1:** hasil bersifat **benchmark eksploratif**, bukan alat "
            "prediksi klinis."
        )
