"""FastAPI backend serving the pixel-perfect SERVER360 Sleep Insights dashboard."""

from __future__ import annotations

import io
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from fastapi import FastAPI, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from scipy import stats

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


@app.middleware("http")
async def disable_api_cache(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response

_UPLOAD_PREVIEW: dict[str, pd.DataFrame] = {}
_ACTIVE_UPLOAD: pd.DataFrame | None = None
_ACTIVE_UPLOAD_FILE = Path(tempfile.gettempdir()) / "sleep_insights_active_upload.csv"
_EXPECTED_UPLOAD_COLUMNS = [
    "date", "sleep_duration_minutes", "sleep_interval_minutes", "sleep_start_local",
    "sleep_end_local", "bedtime_hour", "wake_hour", "step_count", "active_time_minutes",
    "secondary_sleep_session_count", "day_of_week", "is_weekend",
]


def _validate_upload(raw: str) -> tuple[pd.DataFrame, list[str]]:
    df = pd.read_csv(io.StringIO(raw), dtype={"date": "string"})
    if list(df.columns) != _EXPECTED_UPLOAD_COLUMNS:
        raise ValueError(
            "Kolom CSV harus sesuai skema Samsung Health 12 kolom, termasuk urutannya."
        )
    if df.empty:
        raise ValueError("CSV tidak memiliki baris data.")
    if df.duplicated().any() or df["date"].duplicated().any():
        raise ValueError(
            "Terdapat baris atau tanggal duplikat; perbaiki sumber sebelum mengunggah."
        )

    dates = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
    if dates.isna().any():
        raise ValueError("Kolom date harus berformat tanggal dd/mm/yyyy yang valid.")
    df["date"] = dates

    timestamp_pattern = re.compile(
        r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"
    )
    for column in ("sleep_start_local", "sleep_end_local"):
        present = df[column].notna()
        if not df.loc[present, column].astype("string").str.fullmatch(timestamp_pattern).all():
            raise ValueError(f"Timestamp {column} harus ISO-8601 dengan zona waktu.")
        parsed = df.loc[present, column].map(
            lambda value: pd.to_datetime(value, errors="coerce", utc=True)
        )
        if parsed.isna().any():
            raise ValueError(f"Timestamp {column} mengandung nilai tidak valid.")

    numeric = [
        column
        for column in _EXPECTED_UPLOAD_COLUMNS
        if column not in {"date", "sleep_start_local", "sleep_end_local"}
    ]
    source_numeric = df[numeric].copy()
    for column in numeric:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    if (df[numeric].isna() & source_numeric.notna()).any().any():
        raise ValueError("Kolom numerik berisi teks atau nilai yang tidak dapat dibaca.")
    if np.isinf(df[numeric].to_numpy(dtype=float, na_value=np.nan)).any():
        raise ValueError("Kolom numerik tidak boleh berisi nilai tak hingga.")

    domains = {
        "sleep_duration_minutes": lambda s: s.le(0) | s.gt(1440),
        "sleep_interval_minutes": lambda s: s.le(0) | s.gt(1440),
        "step_count": lambda s: s.lt(0) | s.mod(1).ne(0),
        "active_time_minutes": lambda s: s.lt(0) | s.gt(1440),
    }
    for column, invalid in domains.items():
        if invalid(df[column].dropna()).any():
            raise ValueError(f"Nilai {column} di luar rentang yang masuk akal.")

    main = _main_period(df)
    main_start = main["date"].min().strftime("%d-%m-%Y")
    main_end = main["date"].max().strftime("%d-%m-%Y")
    notes = [
        f"{len(df)} baris dan {len(df.columns)} kolom lolos validasi format dan nilai.",
        (
            f"{int(df['sleep_duration_minutes'].notna().sum())} hari memiliki label tidur; "
            f"{int(df['sleep_duration_minutes'].isna().sum())} hari tanpa tidur tetap "
            "dipertahankan."
        ),
        (
            "Pembersihan mengurai tanggal/numerik dan memeriksa nilai; tidak mengimputasi, "
            "menghapus outlier statistik, atau membuang hari kosong."
        ),
        (
            f"{len(df)} baris kalender dapat tetap valid. Periode utama notebook "
            f"({main_start}–{main_end}) adalah filter analisis terpisah, bukan aturan cleaning."
        ),
    ]
    return df.sort_values("date").reset_index(drop=True), notes


def _format_local_timestamp(value: Any) -> str | None:
    """Format ISO timestamps in the website's dd-mm-yyyy hh:mm display format."""
    if pd.isna(value):
        return None
    timestamp = pd.to_datetime(value, errors="coerce", utc=True)
    if pd.isna(timestamp):
        return str(value)
    return timestamp.tz_convert("Asia/Jakarta").strftime("%d-%m-%Y %H:%M")


DENSE_MONTH_COVERAGE = 0.9  # ambang kepadatan label tidur per bulan


def _dataset_source() -> tuple[str, str]:
    """Return (kind, label). The dataset comes only from the user's uploaded CSV."""
    active = _load_dataset()
    if not active.empty:
        return "upload", f"CSV diunggah: {len(active)} baris"
    return "none", "Belum ada dataset"


def _main_period(df: pd.DataFrame) -> pd.DataFrame:
    """Periode Utama = pemantauan padat: mulai dari bulan pertama yang, bersama semua
    bulan sesudahnya, memiliki label tidur >= 90%. Jika tidak ada, seluruh data."""
    if df.empty:
        return df.copy()
    monthly = df.set_index("date")["sleep_duration_minutes"].notna().resample("MS").mean()
    dense = monthly.ge(DENSE_MONTH_COVERAGE)
    start = None
    for month in reversed(monthly.index):
        if not dense[month]:
            break
        start = month
    return df[df["date"] >= start].copy() if start is not None else df.copy()

def _load_dataset() -> pd.DataFrame:
    """Return the uploaded CSV (memory or container tmp), or an empty frame."""
    global _ACTIVE_UPLOAD
    if _ACTIVE_UPLOAD is not None:
        return _ACTIVE_UPLOAD.copy()
    if _ACTIVE_UPLOAD_FILE.is_file():
        try:
            _ACTIVE_UPLOAD, _ = _validate_upload(
                _ACTIVE_UPLOAD_FILE.read_text(encoding="utf-8-sig")
            )
            return _ACTIVE_UPLOAD.copy()
        except Exception:
            _ACTIVE_UPLOAD_FILE.unlink(missing_ok=True)
    return pd.DataFrame()


def _load_benchmark() -> dict[str, Any]:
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
    raw = (await request.body()).decode("utf-8-sig", errors="replace")
    if not raw.strip():
        return JSONResponse({"error": "File CSV kosong."}, status_code=400)
    try:
        df, notes = _validate_upload(raw)
        token = str(id(df))
        _UPLOAD_PREVIEW[token] = df
        preview = df.copy()
        preview["date"] = preview["date"].dt.strftime("%d-%m-%Y")
        for column in ("sleep_start_local", "sleep_end_local"):
            preview[column] = preview[column].map(_format_local_timestamp)
        return JSONResponse({
            "ok": True,
            "token": token,
            "rows": len(df),
            "columns": list(df.columns),
            "preview": (
                preview.astype(object).where(preview.notna(), None).to_dict(orient="records")
            ),
            "notes": notes,
        })
    except Exception as exc:
        return JSONResponse({"error": f"Gagal membaca CSV: {exc}"}, status_code=400)


@app.post("/api/confirm-csv")
async def confirm_csv(request: Request) -> JSONResponse:
    global _ACTIVE_UPLOAD
    payload = await request.json()
    df = _UPLOAD_PREVIEW.pop(str(payload.get("token", "")), None)
    if df is None:
        return JSONResponse(
            {"error": "Preview tidak ditemukan atau kedaluwarsa. Unggah ulang CSV."},
            status_code=400,
        )
    _ACTIVE_UPLOAD = df
    try:
        out = df.copy()
        out["date"] = out["date"].dt.strftime("%d/%m/%Y")
        _ACTIVE_UPLOAD_FILE.write_text(out.to_csv(index=False), encoding="utf-8")
    except OSError:
        pass
    return JSONResponse({"ok": True, "rows": len(df)})


@app.post("/api/discard-csv-preview")
async def discard_csv_preview(request: Request) -> JSONResponse:
    payload = await request.json()
    _UPLOAD_PREVIEW.pop(str(payload.get("token", "")), None)
    return JSONResponse({"ok": True})


@app.post("/api/reset-csv")
def reset_csv() -> JSONResponse:
    global _ACTIVE_UPLOAD
    _ACTIVE_UPLOAD = None
    _UPLOAD_PREVIEW.clear()
    _ACTIVE_UPLOAD_FILE.unlink(missing_ok=True)
    return JSONResponse({"ok": True})


def _build_dynamic_stages(
    full_df: pd.DataFrame,
    main_df: pd.DataFrame,
    audit_counts: dict[str, Any],
    benchmark: dict[str, Any],
) -> list[dict[str, Any]]:
    """Build 10-stage summaries dynamically from the uploaded dataset and benchmark."""
    full_n = len(full_df)
    main_n = len(main_df)
    full_missing = int(full_df["sleep_duration_minutes"].isna().sum())
    main_missing = int(main_df["sleep_duration_minutes"].isna().sum())
    labeled_n = int(full_df["sleep_duration_minutes"].notna().sum())
    dups = int(full_df["date"].duplicated().sum())
    outliers = int(audit_counts.get("step_outliers", 0))
    train_n = benchmark.get("train_samples", 0)
    test_n = benchmark.get("test_samples", 0)
    metrics = benchmark.get("metrics", [])
    by_model = {m.get("Model"): m for m in metrics}
    lr = by_model.get("LinearRegression")
    rf = by_model.get("RandomForestRegressor")
    eval_summary = (
        f"Evaluasi kronologis selesai: LinearRegression "
        f"(MAE {lr['Test MAE (menit)']} mnt; R² {lr['Test R2']}) & "
        f"RandomForestRegressor (MAE {rf['Test MAE (menit)']} mnt; R² {rf['Test R2']})."
        if lr and rf
        else f"Status benchmark: {benchmark.get('status', 'BLOCKED')}."
    )
    overrides = {
        2: (
            f"Dataset gabungan {full_n} hari ({full_df.shape[1]} kolom) tersedia dan "
            "terintegrasi pada zona waktu lokal Asia/Jakarta (WIB)."
        ),
        4: (
            f"Audit missing values ({full_missing}/{full_n} penuh; "
            f"{main_missing}/{main_n} utama), duplikasi ({dups}), "
            "rentang nilai, dan rekomendasi non-destruktif selesai."
        ),
        5: (
            f"Kriteria inklusi/eksklusi dan kamus {full_df.shape[1]} atribut kanonik "
            f"ditetapkan ({full_n} penuh; {main_n} periode utama)."
        ),
        6: (
            "Pembersihan non-destruktif diterapkan: 0 imputasi target; "
            f"{outliers} outlier langkah pada periode utama dipertahankan."
        ),
        7: (
            f"Dataset ({full_n}×{full_df.shape[1]}) & fitur historis bebas leakage "
            "(lag H-1, rolling 7 hari, atribut kalender) terbentuk; preprocessing "
            "(SimpleImputer & StandardScaler) terpasang di dalam Pipeline modeling."
        ),
        8: (
            f"Target numerik sleep_duration_minutes ({labeled_n} observasi valid, "
            "tanpa imputasi target) ditetapkan untuk regresi kronologis."
        ),
        9: (
            "2 model regresi (LinearRegression & RandomForestRegressor) + baseline "
            f"DummyRegressor dilatih pada split kronologis 80/20 "
            f"({train_n} train / {test_n} test)."
        ),
        10: eval_summary,
    }
    return [
        {
            "stage": s.number,
            "title": s.title,
            "summary": overrides.get(s.number, s.summary),
        }
        for s in STAGE_REGISTRY
    ]


@app.get("/api/dashboard-data")
def get_dashboard_data(
    day_type: str = Query("all", description="all | weekday | weekend"),
) -> JSONResponse:
    df = _load_dataset()
    if df.empty:
        return JSONResponse({"error": "Dataset tidak ditemukan."}, status_code=404)
    df = _main_period(df)  # notebook: ringkasan dashboard memakai Periode Utama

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
    dates = (
        recent["date"].dt.strftime("%d %b").fillna("").tolist()
        if "date" in recent.columns
        else []
    )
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
    quartile_df = (
        compute_quartile_summary(paired_df, "step_count")
        if len(paired_df) >= 4
        else pd.DataFrame()
    )

    # Recent records table (last 20)
    table_cols = [
        c
        for c in [
            "date",
            "weekday",
            "sleep_start_local",
            "sleep_end_local",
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
        records_df["date"] = records_df["date"].dt.strftime("%d-%m-%Y")
    for column in ("sleep_start_local", "sleep_end_local"):
        if column in records_df.columns:
            records_df[column] = records_df[column].map(_format_local_timestamp)
    records = records_df.fillna("—").to_dict(orient="records")

    benchmark = _load_benchmark()

    return JSONResponse(
        {
            "source_label": _dataset_source()[1],
            "source_kind": _dataset_source()[0],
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
            "quartile_table": (
                quartile_df.fillna("—").to_dict(orient="records")
                if not quartile_df.empty
                else []
            ),
            "stages": _build_dynamic_stages(_load_dataset(), df, audit_counts, benchmark),
            "dictionary": CANONICAL_DATA_DICTIONARY,
            "benchmark": benchmark,
            "records": records,
        }
    )


@app.post("/api/predict-sleep")
async def predict_sleep(request: Request) -> JSONResponse:
    payload = await request.json()
    try:
        steps = float(payload.get("steps", 7000))
        active = float(payload.get("active", 45))
    except (TypeError, ValueError):
        return JSONResponse(
            {"error": "Langkah dan waktu aktif harus berupa angka."}, status_code=400
        )
    if not np.isfinite([steps, active]).all() or steps < 0 or active < 0:
        return JSONResponse(
            {"error": "Langkah dan waktu aktif harus bernilai positif."}, status_code=400
        )
    df = _load_dataset()
    try:
        from src.modeling.models import BENCHMARK_FEATURES, build_benchmark_features, model_specs

        featured = build_benchmark_features(df)
        labeled = featured.dropna(subset=["sleep_duration_minutes"]).reset_index(drop=True)
        split_at = int(np.floor(len(labeled) * 0.8))
        if split_at < 10:
            raise ValueError("Data berlabel belum cukup untuk model prediksi.")
        model = model_specs()["LinearRegression"]
        model.fit(
            labeled.iloc[:split_at][BENCHMARK_FEATURES],
            labeled.iloc[:split_at]["sleep_duration_minutes"],
        )
        latest = featured.iloc[-1]
        sample = latest[BENCHMARK_FEATURES].to_frame().T.copy()
        sample.loc[:, "prev_step_count"] = steps
        sample.loc[:, "prev_active_time_minutes"] = active
        pred = float(model.predict(sample)[0])
    except (ImportError, ValueError, KeyError) as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    return JSONResponse(
        {
            "predicted_minutes": round(pred, 1),
            "predicted_hours": round(pred / 60.0, 2),
            "model": "LinearRegression",
            "context_date": latest["date"].strftime("%d-%m-%Y"),
        }
    )



@app.get("/api/notebook-output")
def get_notebook_output() -> JSONResponse:
    df = _load_dataset()
    if df.empty:
        return JSONResponse({"error": "Dataset tidak ditemukan."}, status_code=404)
    main = _main_period(df)
    summary_cols = [
        c
        for c in [
            "sleep_duration_minutes",
            "step_count",
            "active_time_minutes",
            "bedtime_hour",
            "wake_hour",
        ]
        if c in df
    ]

    def describe(frame: pd.DataFrame) -> list[dict]:
        return (
            frame[summary_cols]
            .describe()
            .round(2)
            .rename_axis("Statistik")
            .reset_index()
            .to_dict("records")
        )

    def circular(column: str) -> dict:
        values = main[column].dropna().to_numpy(dtype=float)
        if not len(values):
            return {"mean_hour": None, "clock": "—", "resultant_length": None}
        angles = values * 2 * np.pi / 24
        sin_m, cos_m = np.sin(angles).mean(), np.cos(angles).mean()
        mean_hour = float((np.arctan2(sin_m, cos_m) % (2 * np.pi)) * 24 / (2 * np.pi))
        hour, minute = int(mean_hour) % 24, int(round((mean_hour % 1) * 60)) % 60
        return {
            "mean_hour": round(mean_hour, 2),
            "clock": f"{hour:02d}:{minute:02d}",
            "resultant_length": round(float(np.hypot(sin_m, cos_m)), 4),
        }

    paired_cols = [
        c
        for c in ["sleep_duration_minutes", "step_count", "active_time_minutes"]
        if c in main
    ]
    paired = main[paired_cols].dropna()
    corr_rows = []
    for col in [c for c in ["step_count", "active_time_minutes"] if c in paired]:
        pearson = stats.pearsonr(paired[col], paired.sleep_duration_minutes)
        spearman = stats.spearmanr(paired[col], paired.sleep_duration_minutes)
        corr_rows.append(
            {
                "Pasangan": f"{col} vs sleep_duration_minutes",
                "n": len(paired),
                "Pearson r": round(float(pearson.statistic), 4),
                "Pearson p": round(float(pearson.pvalue), 4),
                "Spearman rho": round(float(spearman.statistic), 4),
                "Spearman p": round(float(spearman.pvalue), 4),
            }
        )

    main["day_type"] = np.where(main.is_weekend.astype(bool), "Akhir Pekan", "Hari Kerja")
    weekly = (
        main.groupby("day_type")
        .agg(
            total_days=("date", "count"),
            sleep_n=("sleep_duration_minutes", "count"),
            sleep_mean=("sleep_duration_minutes", "mean"),
            sleep_median=("sleep_duration_minutes", "median"),
            step_mean=("step_count", "mean"),
            step_median=("step_count", "median"),
            active_mean=("active_time_minutes", "mean"),
        )
        .round(2)
        .reset_index()
        .to_dict("records")
    )
    quality = pd.DataFrame(
        {
            "Kolom": df.columns,
            "Tipe": df.dtypes.astype(str).values,
            "Terisi": df.notna().sum().values,
            "Hilang": df.isna().sum().values,
            "Hilang (%)": (df.isna().mean() * 100).round(2).values,
            "Hilang periode utama": main.reindex(columns=df.columns).isna().sum().values,
        }
    )
    q1, q3 = main.step_count.quantile([0.25, 0.75])
    upper = q3 + 1.5 * (q3 - q1)
    miss_dates = (
        main.loc[main.sleep_duration_minutes.isna(), "date"].dt.strftime("%d-%m-%Y").tolist()
    )
    validation = [
        {
            "Pemeriksaan": "Duplikasi tanggal (penuh)",
            "Temuan": int(df.date.duplicated().sum()),
            "Status": "Lulus",
        },
        {
            "Pemeriksaan": "Missing target tidur (penuh)",
            "Temuan": int(df.sleep_duration_minutes.isna().sum()),
            "Status": "Dicatat tanpa imputasi",
        },
        {
            "Pemeriksaan": "Missing target tidur (periode utama)",
            "Temuan": f"{len(miss_dates)} ({', '.join(miss_dates)})",
            "Status": "Dicatat tanpa imputasi",
        },
        {
            "Pemeriksaan": "Outlier IQR langkah (periode utama)",
            "Temuan": int(main.step_count.gt(upper).sum()),
            "Status": "Dipertahankan",
        },
        {
            "Pemeriksaan": "Hari dengan 0 langkah (penuh / utama)",
            "Temuan": f"{int(df.step_count.eq(0).sum())} / {int(main.step_count.eq(0).sum())}",
            "Status": "Dicatat",
        },
    ]

    def histogram(
        series: pd.Series, bins: int, mean: float, median: float, value_range=None
    ) -> dict:
        counts, edges = np.histogram(series.dropna(), bins=bins, range=value_range)
        return {
            "labels": [f"{edges[i]:.0f}–{edges[i + 1]:.0f}" for i in range(len(counts))],
            "values": counts.astype(int).tolist(),
            "edges": edges.tolist(),
            "centers": ((edges[:-1] + edges[1:]) / 2).tolist(),
            "mean": mean,
            "median": median,
        }

    monthly = main.set_index("date").resample("ME").sleep_duration_minutes.mean().dropna()
    weekday_sleep = main.loc[~main.is_weekend.astype(bool), "sleep_duration_minutes"].dropna()
    weekend_sleep = main.loc[main.is_weekend.astype(bool), "sleep_duration_minutes"].dropna()

    def box_stats(values: pd.Series) -> list[float]:
        if not len(values):
            return []
        return [
            float(values.min()),
            float(values.quantile(0.25)),
            float(values.median()),
            float(values.quantile(0.75)),
            float(values.max()),
        ]

    benchmark = _load_benchmark()
    from src.modeling.models import BENCHMARK_FEATURES, build_benchmark_features

    featured = build_benchmark_features(df)
    labeled = featured.dropna(subset=["sleep_duration_minutes"])
    raw_preview = df.copy()
    candidate_preview = featured.dropna(
        subset=[*BENCHMARK_FEATURES, "sleep_duration_minutes"]
    ).copy()
    raw_preview["date"] = raw_preview["date"].dt.strftime("%d-%m-%Y")
    candidate_preview["date"] = candidate_preview["date"].dt.strftime("%d-%m-%Y")
    for preview in (raw_preview, candidate_preview):
        for column in ("sleep_start_local", "sleep_end_local"):
            if column in preview.columns:
                preview[column] = preview[column].map(_format_local_timestamp)
    feature_rows = [
        {
            "Fitur": c,
            "RF Feature Importance": benchmark.get("rf_feature_importance", {}).get(c),
            "LR Standardized Coef": benchmark.get("lr_standardized_coef", {}).get(c),
        }
        for c in BENCHMARK_FEATURES
    ]
    n_labeled = len(labeled)
    n_train = int(n_labeled * 0.8)
    return JSONResponse(
        {
            "source_kind": _dataset_source()[0],
            "source_label": _dataset_source()[1],
            "full_rows": len(df),
            "main_rows": len(main),
            "main_start": main.date.min().strftime("%d-%m-%Y"),
            "main_end": main.date.max().strftime("%d-%m-%Y"),
            "summary_full": describe(df),
            "summary_main": describe(main),
            "circular": {"bedtime": circular("bedtime_hour"), "wake": circular("wake_hour")},
            "weekday_weekend": weekly,
            "correlations": corr_rows,
            "quality": quality.to_dict("records"),
            "validation": validation,
            "readiness": {
                "status": "READY" if n_labeled >= 10 else "NOT_READY",
                "effective_training_samples": n_labeled,
                "train_samples": n_train,
                "test_samples": n_labeled - n_train,
                "features": BENCHMARK_FEATURES,
            },
            "benchmark": benchmark,
            "feature_summary": feature_rows,
            "raw_preview": (
                raw_preview.astype(object)
                .where(raw_preview.notna(), None)
                .to_dict(orient="records")
            ),
            "candidate_preview": (
                candidate_preview.astype(object)
                .where(candidate_preview.notna(), None)
                .to_dict(orient="records")
            ),
            "charts": {
                "sleep_hist": histogram(
                    main.sleep_duration_minutes,
                    22,
                    float(main.sleep_duration_minutes.mean()),
                    float(main.sleep_duration_minutes.median()),
                    (
                        float(main.sleep_duration_minutes.min()),
                        float(main.sleep_duration_minutes.max()),
                    ),
                ),
                "steps_hist": histogram(
                    main.step_count,
                    25,
                    float(main.step_count.mean()),
                    float(main.step_count.median()),
                    (0, float(main.step_count.max())),
                ),
                "monthly": {
                    "labels": monthly.index.strftime("%b %Y").tolist(),
                    "values": monthly.round(2).tolist(),
                },
                "weekday_sleep": [box_stats(weekday_sleep), box_stats(weekend_sleep)],
                "corr_heatmap": {
                    "labels": ["Durasi Tidur", "Langkah", "Waktu Aktif"],
                    "pearson": (
                        main[["sleep_duration_minutes", "step_count", "active_time_minutes"]]
                        .dropna()
                        .corr(method="pearson")
                        .round(4)
                        .values.tolist()
                    ),
                    "spearman": (
                        main[["sleep_duration_minutes", "step_count", "active_time_minutes"]]
                        .dropna()
                        .corr(method="spearman")
                        .round(4)
                        .values.tolist()
                    ),
                },
            },
            "conclusion": {
                "sleep_n": int(main.sleep_duration_minutes.notna().sum()),
                "sleep_mean": round(float(main.sleep_duration_minutes.mean()), 2),
                "sleep_median": round(float(main.sleep_duration_minutes.median()), 2),
                "missing_dates": miss_dates,
                "notes": [
                    "Studi kasus tunggal (N=1); hasil tidak digeneralisasi ke populasi.",
                    "Batas hari aktivitas UTC/Asia-Jakarta dapat menggeser atribusi langkah.",
                    "Satuan active_time_minutes bergantung pada ekspor Samsung Health.",
                    (
                        "Timestamp tidur dikonversi dari UTC ke +07:00; "
                        "sesi terpanjang dipilih per tanggal bangun."
                    ),
                    "Target tanpa label tidak diimputasi dan tidak masuk ke pemodelan.",
                    "Analisis eksploratif; bukan inferensi kausal atau rekomendasi medis.",
                    (
                        "Jumlah dan keterwakilan data terbatas "
                        "(335 latih / 84 uji dari satu pengguna)."
                    ),
                    (
                        "Faktor seperti stres, kafein, jadwal kerja, dan kondisi kesehatan "
                        "tidak tercakup; R² uji hanya sekitar 0,09."
                    ),
                    (
                        "Hasil model dan korelasi tidak membuktikan sebab-akibat; "
                        "rekomendasi bersifat informatif."
                    ),
                ],
            },
        }
    )

