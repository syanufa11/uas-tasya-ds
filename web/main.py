"""FastAPI backend serving the pixel-perfect SERVER360 Sleep Insights dashboard."""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from fastapi import FastAPI, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

ROOT_DIR = Path(__file__).resolve().parent.parent
DASHBOARD_DIR = ROOT_DIR / "dashboard"
WEB_DIR = Path(__file__).resolve().parent
STATIC_DIR = WEB_DIR / "static"
TEMPLATES_DIR = WEB_DIR / "templates"

sys.path.insert(0, str(DASHBOARD_DIR))
from sot import (  # noqa: E402
    CANONICAL_DATA_DICTIONARY,
    STAGE_REGISTRY,
    compute_correlations,
    compute_descriptive_table,
    compute_quality_audit,
    compute_quartile_summary,
    correlation_strength_label,
)

app = FastAPI(title="Sleep Insights — SERVER360")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

_UPLOADED_PATH = WEB_DIR / "uploaded_dataset.csv"
_CANONICAL_DATASET_PATH = ROOT_DIR / "data_processed" / "samsung_health_merged.csv"


def _load_dataset() -> pd.DataFrame:
    """Load the same canonical dataset used by the Streamlit dashboard.

    A CSV uploaded through the SERVER360 UI takes precedence, matching the
    Streamlit dashboard's active-upload behavior. Otherwise both interfaces
    read ``data_processed/samsung_health_merged.csv``.
    """
    if _UPLOADED_PATH.is_file():
        df = pd.read_csv(_UPLOADED_PATH)
    elif _CANONICAL_DATASET_PATH.is_file():
        df = pd.read_csv(_CANONICAL_DATASET_PATH)
    else:
        return pd.DataFrame()

    if "date" in df.columns:
        dates = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
        if dates.isna().any():
            dates = dates.fillna(
                pd.to_datetime(df["date"], dayfirst=True, format="mixed", errors="coerce")
            )
        df["date"] = dates
        df = df.dropna(subset=["date"]).sort_values("date")
        if "weekday" not in df.columns:
            df["weekday"] = df["date"].dt.day_name()
        if "is_weekend" not in df.columns:
            df["is_weekend"] = df["date"].dt.day_of_week.ge(5)
    return df.reset_index(drop=True)


def _load_benchmark() -> dict[str, Any]:
    # Uploaded data is benchmarked using the same chronological pipeline as
    # Streamlit. For the canonical dataset, prefer the archived Streamlit
    # result when present and compute it from the active data otherwise.
    if not _UPLOADED_PATH.is_file():
        path = ROOT_DIR / "reports" / "focused_analysis" / "model_results.json"
    else:
        path = None
    if path is not None and path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass

    try:
        from src.modeling.models import run_chronological_benchmark

        return run_chronological_benchmark(_load_dataset())
    except (ImportError, ValueError) as exc:
        return {"status": "BLOCKED", "reason": str(exc), "metrics": []}


@app.get("/")
def serve_overview() -> FileResponse:
    return FileResponse(TEMPLATES_DIR / "index.html")


@app.get("/sleep-patterns")
def serve_sleep_patterns() -> FileResponse:
    return FileResponse(TEMPLATES_DIR / "sleep-patterns.html")


@app.get("/data-quality")
def serve_data_quality() -> FileResponse:
    return FileResponse(TEMPLATES_DIR / "data-quality.html")


@app.post("/api/upload-csv")
async def upload_csv(request: Request) -> JSONResponse:
    raw = (await request.body()).decode("utf-8", errors="replace")
    if not raw.strip():
        return JSONResponse({"error": "File CSV kosong."}, status_code=400)
    try:
        df = pd.read_csv(io.StringIO(raw))
        _UPLOADED_PATH.write_text(raw, encoding="utf-8")
        return JSONResponse({"ok": True, "rows": int(len(df))})
    except Exception as exc:
        return JSONResponse({"error": f"Gagal membaca CSV: {exc}"}, status_code=400)


@app.post("/api/reset-csv")
def reset_csv() -> JSONResponse:
    if _UPLOADED_PATH.is_file():
        _UPLOADED_PATH.unlink()
    return JSONResponse({"ok": True})


@app.get("/api/dashboard-data")
def get_dashboard_data(
    day_type: str = Query("all", description="all | weekday | weekend"),
) -> JSONResponse:
    df = _load_dataset()
    if df.empty:
        return JSONResponse({"error": "Dataset tidak ditemukan."}, status_code=404)

    if day_type == "weekday" and "is_weekend" in df.columns:
        df = df[~df["is_weekend"].astype(bool)]
    elif day_type == "weekend" and "is_weekend" in df.columns:
        df = df[df["is_weekend"].astype(bool)]

    sleep_df = df.dropna(subset=["sleep_duration_minutes"]).copy()
    mean_sleep = float(sleep_df["sleep_duration_minutes"].mean()) if not sleep_df.empty else 0.0
    median_sleep = float(sleep_df["sleep_duration_minutes"].median()) if not sleep_df.empty else 0.0
    mean_steps = float(df["step_count"].mean()) if df["step_count"].notna().any() else 0.0
    mean_active = (
        float(df["active_time_minutes"].mean())
        if "active_time_minutes" in df.columns and df["active_time_minutes"].notna().any()
        else 0.0
    )
    coverage_pct = (len(sleep_df) / len(df) * 100.0) if len(df) else 0.0

    pair_n, pearson_r, spearman_r = compute_correlations(df, "step_count", "sleep_duration_minutes")

    weekday = df[~df["is_weekend"].astype(bool)] if "is_weekend" in df.columns else df
    weekend = df[df["is_weekend"].astype(bool)] if "is_weekend" in df.columns else pd.DataFrame()
    sleep_diff = (
        float(weekend["sleep_duration_minutes"].mean() - weekday["sleep_duration_minutes"].mean())
        if not weekday.empty and not weekend.empty
        else 0.0
    )
    step_diff = (
        float(weekend["step_count"].mean() - weekday["step_count"].mean())
        if not weekday.empty and not weekend.empty
        else 0.0
    )

    # Time series for charts (last 30 days)
    recent = df.tail(30).copy()
    dates = recent["date"].dt.strftime("%d %b").fillna("").tolist() if "date" in recent.columns else []
    sleep_series = [
        round(float(v), 1) if pd.notna(v) else None
        for v in recent.get("sleep_duration_minutes", pd.Series(dtype=float))
    ]
    steps_series = [
        int(v) if pd.notna(v) else None
        for v in recent.get("step_count", pd.Series(dtype=float))
    ]
    active_series = [
        round(float(v), 1) if pd.notna(v) else None
        for v in recent.get("active_time_minutes", pd.Series(dtype=float))
    ]

    # Quality audit, descriptive stats & quartile summary
    audit_counts, audit_df = compute_quality_audit(df)
    desc_df = compute_descriptive_table(df)
    paired_df = df.dropna(subset=["step_count", "sleep_duration_minutes"]).copy()
    quartile_df = compute_quartile_summary(paired_df, "step_count") if len(paired_df) >= 4 else pd.DataFrame()

    # Recent records table (last 20)
    table_cols = [
        c
        for c in [
            "date",
            "weekday",
            "sleep_duration_minutes",
            "bedtime_hour",
            "wake_hour",
            "step_count",
            "active_time_minutes",
            "is_weekend",
        ]
        if c in df.columns
    ]
    records_df = df[table_cols].tail(20).copy()
    if "date" in records_df.columns:
        records_df["date"] = records_df["date"].dt.strftime("%Y-%m-%d")
    records = records_df.fillna("—").to_dict(orient="records")

    benchmark = _load_benchmark()

    return JSONResponse(
        {
            "source_label": (
                f"CSV: {len(df)} baris" if _UPLOADED_PATH.is_file() else "Data Siap"
            ),
            "kpis": {
                "total_days": int(len(df)),
                "sleep_days": int(len(sleep_df)),
                "coverage_pct": round(coverage_pct, 1),
                "mean_sleep_min": round(mean_sleep, 1),
                "median_sleep_min": round(median_sleep, 1),
                "mean_steps": int(round(mean_steps)),
                "mean_active_min": round(mean_active, 1),
                "pearson_r": round(pearson_r, 3) if pearson_r is not None else None,
                "spearman_r": round(spearman_r, 3) if spearman_r is not None else None,
                "corr_label": correlation_strength_label(pearson_r),
                "pair_n": int(pair_n),
                "sleep_diff_min": round(sleep_diff, 1),
                "step_diff": int(round(step_diff)),
            },
            "series": {
                "dates": dates,
                "sleep": sleep_series,
                "steps": steps_series,
                "active": active_series,
            },
            "audit_counts": audit_counts,
            "audit_table": audit_df.fillna("—").to_dict(orient="records"),
            "descriptive_table": desc_df.fillna("—").to_dict(orient="records"),
            "quartile_table": quartile_df.fillna("—").to_dict(orient="records") if not quartile_df.empty else [],
            "stages": [
                {"stage": s.number, "title": s.title, "summary": s.summary}
                for s in STAGE_REGISTRY
            ],
            "dictionary": CANONICAL_DATA_DICTIONARY,
            "benchmark": benchmark,
            "records": records,
        }
    )


@app.post("/api/predict-sleep")
async def predict_sleep(request: Request) -> JSONResponse:
    payload = await request.json()
    steps = float(payload.get("steps", 7000))
    active = float(payload.get("active", 45))
    df = _load_dataset()
    cols = [c for c in ["step_count", "active_time_minutes", "sleep_duration_minutes"] if c in df.columns]
    if len(cols) < 3:
        return JSONResponse({"error": "Kolom fitur tidak lengkap."}, status_code=400)
    clean = df[cols].dropna()
    if len(clean) < 10:
        return JSONResponse({"error": "Data tidak cukup untuk prediksi."}, status_code=400)
    X = np.column_stack([np.ones(len(clean)), clean["step_count"].values, clean["active_time_minutes"].values])
    y = clean["sleep_duration_minutes"].values
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = float(beta[0] + beta[1] * steps + beta[2] * active)
    return JSONResponse({"predicted_minutes": round(pred, 1), "predicted_hours": round(pred / 60.0, 2)})
