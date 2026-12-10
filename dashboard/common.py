"""Shared UI tokens, layout components, and research dataset loaders for Streamlit."""

from __future__ import annotations

import hashlib
import html
import io
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import streamlit as st
from components import (
    KPIItem,
    render_alert,
    render_button,
    render_clear_filter_button,
    render_data_period_indicator,
    render_empty_state,
    render_error_state,
    render_expandable_panel,
    render_filter_control,
    render_kpi_grid,
    render_page_header,
    render_section_header,
    render_select,
    render_toggle,
)
from theme import BRAND_PALETTE

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from src.samsung_health.realtime_pipeline import (  # noqa: E402
    DataRefreshManager,
    PipelineSnapshot,
)

DATASET_PATH = _REPO_ROOT / "data_processed" / "samsung_health_merged.csv"
SHARED_UPLOAD_PATH = _REPO_ROOT / "web" / "uploaded_dataset.csv"
SUMMARY_JSON_PATH = _REPO_ROOT / "reports" / "focused_analysis" / "focused_analysis_summary.json"

MAIN_PERIOD_START = pd.Timestamp("2025-10-01").date()
MAIN_PERIOD_END = pd.Timestamp("2026-11-18").date()
FULL_PERIOD_START = pd.Timestamp("2024-11-09").date()
FULL_PERIOD_END = pd.Timestamp("2026-11-18").date()

APP_NAME = "Analisis Pola Tidur dan Aktivitas Fisik Menggunakan Data Samsung Health"
RESEARCH_LABEL = (
    "PENELITIAN FINAL — Descriptive, Exploratory & Chronological Regression Benchmark "
    "(N = 1 · Benchmark COMPLETED · Split 335/84 · 3 Model)"
)

PALETTE = BRAND_PALETTE

_MONTHS_ID: dict[int, str] = {
    1: "Jan",
    2: "Feb",
    3: "Mar",
    4: "Apr",
    5: "Mei",
    6: "Jun",
    7: "Jul",
    8: "Agu",
    9: "Sep",
    10: "Okt",
    11: "Nov",
    12: "Des",
}


def format_date_id(value: Any) -> str:
    """Format a date/timestamp as ``dd mmm yyyy`` with Indonesian month names."""
    ts = pd.Timestamp(value)
    if pd.isna(ts):
        return "-"
    return f"{ts.day:02d} {_MONTHS_ID[ts.month]} {ts.year}"


def format_date_dmy(value: Any) -> str:
    """Format a date/timestamp as ``dd/mm/yyyy``."""
    ts = pd.Timestamp(value)
    if pd.isna(ts):
        return "-"
    return f"{ts.day:02d}/{ts.month:02d}/{ts.year}"


def format_datetime_id(value: Any) -> str:
    """Format a datetime/timestamp as ``dd mmm yyyy HH:MM`` with Indonesian month names."""
    ts = pd.Timestamp(value)
    if pd.isna(ts):
        return "-"
    return f"{ts.day:02d} {_MONTHS_ID[ts.month]} {ts.year} {ts.hour:02d}:{ts.minute:02d}"


def setup(title: str, subtitle: str = "") -> None:
    """Render page heading and explicit research provenance."""
    if not has_active_real_data():
        render_page_header(title, subtitle)
        return
    if has_uploaded_dataset():
        file_name = Path(str(st.session_state.get("uploaded_csv_name") or "dataset.csv")).name
        render_page_header(title, subtitle)
        st.caption(f"Sumber: {file_name} · Hasil mengikuti file aktif")
        return
    render_page_header(title, subtitle)
    st.caption("Dataset observasional · satu pengguna")


def _dataset_date_bounds() -> tuple:
    """Return dynamic (min_date, max_date) from active dataset with safe fallbacks."""
    try:
        frame = load_research_dataset()
        if not frame.empty and "date" in frame.columns:
            if has_uploaded_dataset():
                return frame["date"].min().date(), frame["date"].max().date()
            min_d = min(FULL_PERIOD_START, frame["date"].min().date())
            max_d = max(FULL_PERIOD_END, frame["date"].max().date())
            return min_d, max_d
    except (OSError, TypeError, ValueError, KeyError):
        pass
    return FULL_PERIOD_START, FULL_PERIOD_END


def _sync_period_preset() -> None:
    preset = st.session_state.get("period_preset") or "Periode Utama"
    min_d, max_d = _dataset_date_bounds()
    if has_uploaded_dataset() or preset == "Seluruh Dataset":
        st.session_state["analysis_period"] = (min_d, max_d)
    else:
        st.session_state["analysis_period"] = (MAIN_PERIOD_START, max(MAIN_PERIOD_END, max_d))


def _reset_filters() -> None:
    min_d, max_d = _dataset_date_bounds()
    if has_uploaded_dataset():
        st.session_state["period_preset"] = "Seluruh File"
        st.session_state["analysis_period"] = (min_d, max_d)
    else:
        st.session_state["period_preset"] = "Periode Utama"
        st.session_state["analysis_period"] = (MAIN_PERIOD_START, max(MAIN_PERIOD_END, max_d))
    st.session_state["day_type"] = "Semua"
    st.session_state["sleep_availability"] = "Semua"
    st.session_state["activity_metric"] = "Langkah harian"
    st.session_state["_activity_metric_filter"] = "Langkah harian"
    st.session_state["relationship_trendline"] = True
    st.session_state["_relationship_trend_filter"] = True
    st.session_state["sleep_patterns_ref_line"] = True
    st.session_state["_sleep_reference_filter"] = True


def _save_activity_metric_filter() -> None:
    """Keep the activity metric when its context-specific widget is hidden."""
    st.session_state["activity_metric"] = st.session_state.get(
        "_activity_metric_filter", "Langkah harian"
    )


def _save_relationship_trend_filter() -> None:
    """Keep the trend-line preference while its relationship-only widget is hidden."""
    st.session_state["relationship_trendline"] = st.session_state.get(
        "_relationship_trend_filter", True
    )


def _save_sleep_reference_filter() -> None:
    """Keep the sleep reference-line preference while its widget is hidden."""
    st.session_state["sleep_patterns_ref_line"] = st.session_state.get(
        "_sleep_reference_filter", True
    )


def get_refresh_manager() -> DataRefreshManager:
    """Return the centralized DataRefreshManager for all monitored dashboard sources."""
    return DataRefreshManager(
        sources={
            "dataset": DATASET_PATH,
            "summary": SUMMARY_JSON_PATH,
        },
        primary_source="dataset",
    )


def get_data_snapshot() -> PipelineSnapshot:
    """Capture the latest combined fingerprint of monitored data sources."""
    return get_refresh_manager().snapshot()


def has_uploaded_dataset() -> bool:
    """Return True if the user has uploaded a valid CSV in the current session."""
    return bool(st.session_state.get("uploaded_csv_bytes"))


def has_active_real_data() -> bool:
    """Return True if either an uploaded CSV or the local canonical CSV is active."""
    if st.session_state.get("uploaded_csv_error"):
        return False
    return has_uploaded_dataset() or get_data_snapshot().primary_exists


def require_active_dataset() -> bool:
    """Display a uniform notice and return False when no CSV dataset is loaded."""
    upload_error = st.session_state.get("uploaded_csv_error")
    if upload_error:
        render_error_state(f"CSV yang dipilih tidak dapat dianalisis: {upload_error}")
        return False
    if not has_active_real_data():
        render_alert(
            "Unggah CSV Samsung Health dari bagian Sumber data di sidebar untuk mulai melihat analisis.",
            title="Belum ada data",
            kind="info",
            icon=":material/upload_file:",
        )
        return False
    return True


def active_data_source_label() -> str:
    """Human-readable label for the currently active dataset source."""
    if has_uploaded_dataset():
        name = st.session_state.get("uploaded_csv_name") or "dataset.csv"
        return f"CSV Upload ({name})"
    if get_data_snapshot().primary_exists:
        return "CSV Kanonik"
    return "Belum ada dataset"


def invalidate_data_caches() -> None:
    """Explicitly clear all Streamlit data caches to guarantee consistency."""
    _load_research_dataset_cached.clear()
    _load_focused_summary_cached.clear()


def sync_realtime_data_state(force: bool = False) -> tuple[bool, PipelineSnapshot]:
    """Check for dataset changes, invalidate caches on drift, and update session state."""
    manager = get_refresh_manager()
    previous_token = st.session_state.get("active_data_fingerprint")
    changed, snap = manager.detect_change(previous_token)

    if previous_token is None:
        st.session_state["active_data_fingerprint"] = snap.version_token
        st.session_state["last_data_refresh_at"] = snap.checked_at
        st.session_state["last_data_checked_at"] = snap.checked_at
        st.session_state["data_refresh_count"] = 0
        return False, snap

    if changed or force:
        invalidate_data_caches()
        st.session_state["active_data_fingerprint"] = snap.version_token
        st.session_state["last_data_refresh_at"] = snap.checked_at
        st.session_state["last_data_checked_at"] = snap.checked_at
        st.session_state["data_refresh_count"] = (
            int(st.session_state.get("data_refresh_count", 0)) + 1
        )
        st.session_state["data_just_refreshed"] = True
        return True, snap

    st.session_state["last_data_checked_at"] = snap.checked_at
    return False, snap


def render_realtime_watcher() -> None:
    """Poll monitored data sources on an interval and trigger full app rerun on change."""
    enabled = bool(st.session_state.get("auto_refresh_enabled", True))
    interval = int(st.session_state.get("auto_refresh_interval_s", 5))
    run_every = interval if enabled else None

    @st.fragment(run_every=run_every)
    def _poll_sources() -> None:
        changed, snap = sync_realtime_data_state(force=False)
        if changed:
            st.rerun(scope="app")
        source_label = active_data_source_label()
        refresh_count = int(st.session_state.get("data_refresh_count", 0))
        last_refresh = st.session_state.get("last_data_refresh_at", snap.checked_at)
        from theme.tokens import get_color_tokens

        colors = get_color_tokens()
        status_mode = f"Aktif ({interval}d)" if enabled else "Nonaktif"
        status_color = colors.success if enabled else colors.text_muted
        st.html(
            f"""
            <div class="si-sync-meta">
              <div>
                Status: <span style="color:{status_color};font-weight:500;">{status_mode}</span>
                • Sumber: <span style="color:{colors.text_primary};">{source_label}</span>
              </div>
              <div class="si-sync-meta-row">
                <span>Versi:</span>
                <span class="si-sync-ver">{snap.version_token[:8]}</span>
                <span>• Pembaruan: {refresh_count}×</span>
              </div>
              <div>Terakhir sinkron: {format_datetime_id(last_refresh)}</div>
            </div>
            """
        )

    _poll_sources()


def _active_filter_count() -> int:
    """Count how many non-default analysis filters are currently active."""
    count = 0
    default_period = "Seluruh File" if has_uploaded_dataset() else "Periode Utama"
    if (st.session_state.get("period_preset") or default_period) != default_period:
        count += 1
    if (st.session_state.get("day_type") or "Semua") != "Semua":
        count += 1
    if (st.session_state.get("sleep_availability") or "Semua") != "Semua":
        count += 1
    if (
        st.session_state.get("analysis_topic") in ("Aktivitas", "Hubungan")
        and (st.session_state.get("activity_metric") or "Langkah harian") != "Langkah harian"
    ):
        count += 1
    if (
        st.session_state.get("analysis_topic") == "Hubungan"
        and not st.session_state.get("relationship_trendline", True)
    ):
        count += 1
    if (
        st.session_state.get("analysis_topic") == "Tidur"
        and st.session_state.get("sleep_page_tab", "Pola & distribusi")
        == "Pola & distribusi"
        and not st.session_state.get("sleep_patterns_ref_line", True)
    ):
        count += 1
    return count


def render_analysis_filter_popover() -> None:
    """Render the analysis filter controls inside a compact page-toolbar popover."""
    min_date, max_date = _dataset_date_bounds()
    if "analysis_period" not in st.session_state:
        st.session_state["analysis_period"] = (
            (min_date, max_date)
            if has_uploaded_dataset()
            else (MAIN_PERIOD_START, max(MAIN_PERIOD_END, max_date))
        )

    active_count = _active_filter_count()
    label = f"Filter data ({active_count})" if active_count > 0 else "Filter data"
    with st.popover(label, icon=":material/tune:", width="stretch"):
        st.caption("Filter ini berlaku untuk semua halaman analisis.")
        if has_uploaded_dataset():
            st.caption("Rentang awal mengikuti seluruh tanggal pada file yang diunggah.")
        else:
            render_filter_control(
                "Cakupan periode",
                options=["Periode Utama", "Seluruh Dataset"],
                default="Periode Utama",
                key="period_preset",
                on_change=_sync_period_preset,
                help_text="Periode Utama: 1 Okt 2025 – 18 Nov 2026 (414 hari). "
                "Seluruh Dataset: 9 Nov 2024 – 18 Nov 2026 (740 hari).",
            )
        render_filter_control(
            "Catatan tidur",
            options=["Semua", "Ada catatan", "Tidak tercatat"],
            default="Semua",
            key="sleep_availability",
            help_text="Memilih hari berdasarkan ada atau tidaknya catatan tidur.",
        )
        if st.session_state.get("analysis_topic") in ("Aktivitas", "Hubungan"):
            if "_activity_metric_filter" not in st.session_state:
                st.session_state["_activity_metric_filter"] = st.session_state.get(
                    "activity_metric", "Langkah harian"
                )
            render_select(
                "Metrik aktivitas",
                options=["Langkah harian", "Waktu aktif"],
                key="_activity_metric_filter",
                on_change=_save_activity_metric_filter,
                help_text="Metrik yang digunakan pada visualisasi aktivitas dan hubungannya dengan tidur.",
            )
        render_clear_filter_button(
            key="reset_filters_btn",
            label="Reset filter",
            on_click=_reset_filters,
        )


def _format_file_size(num_bytes: int) -> str:
    """Format byte count into a compact human-readable label (e.g. 82.3 KB)."""
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.1f} MB"


def _clear_uploaded_csv_state() -> None:
    """Remove active uploaded CSV from session state (also clears localStorage on next sync)."""
    st.session_state.pop("uploaded_csv_bytes", None)
    st.session_state.pop("uploaded_csv_name", None)
    st.session_state.pop("uploaded_csv_hash", None)
    st.session_state.pop("uploaded_csv_from_storage", None)
    st.session_state.pop("uploaded_csv_error", None)
    st.session_state.pop("_uploaded_dataset_hash", None)
    st.session_state.pop("_uploaded_dataset_frame", None)
    st.session_state.pop("_uploaded_model_results", None)
    # SERVER360 and Streamlit share one active uploaded CSV on this machine.
    SHARED_UPLOAD_PATH.unlink(missing_ok=True)
    st.session_state["uploaded_csv_widget_nonce"] = (
        int(st.session_state.get("uploaded_csv_widget_nonce", 0)) + 1
    )
    _reset_filters()


@st.dialog("Hapus berkas CSV?")
def _confirm_remove_csv_dialog(file_name: str) -> None:
    """Global confirmation modal before deleting the active/persisted CSV."""
    st.markdown(
        f"Apakah Anda yakin ingin menghapus **{file_name}** dari sesi dan penyimpanan browser? "
        "Anda perlu mengunggah ulang berkas CSV untuk menampilkan data kembali."
    )
    col_cancel, col_confirm = st.columns(2, gap="small")
    with col_cancel:
        if st.button("Batal", width="stretch", key="confirm_csv_cancel_btn"):
            st.rerun()
    with col_confirm:
        if st.button(
            "Hapus",
            type="primary",
            width="stretch",
            key="confirm_csv_delete_btn",
        ):
            _clear_uploaded_csv_state()
            st.rerun()


def sidebar_controls() -> None:
    """Compact AdminCN-style sidebar footer controls that persist across all pages."""
    sync_realtime_data_state(force=False)
    # Pick up uploads made from SERVER360, and notice when its reset button clears
    # the shared file. The file is the bridge between the two local interfaces.
    shared_bytes = SHARED_UPLOAD_PATH.read_bytes() if SHARED_UPLOAD_PATH.is_file() else None
    session_bytes = st.session_state.get("uploaded_csv_bytes")
    if (
        shared_bytes is None
        and session_bytes
        and not st.session_state.get("uploaded_csv_from_storage")
    ):
        _clear_uploaded_csv_state()
    elif shared_bytes is not None and shared_bytes != session_bytes:
        file_hash = hashlib.sha256(shared_bytes).hexdigest()[:16]
        try:
            _load_uploaded_dataset_cached(file_hash, shared_bytes)
            st.session_state["uploaded_csv_bytes"] = shared_bytes
            st.session_state["uploaded_csv_name"] = "uploaded_dataset.csv"
            st.session_state["uploaded_csv_hash"] = file_hash
            st.session_state["uploaded_csv_from_storage"] = False
            st.session_state.pop("uploaded_csv_error", None)
            st.session_state["period_preset"] = "Seluruh File"
            st.session_state.pop("_uploaded_model_results", None)
        except ValueError as exc:
            st.session_state["uploaded_csv_error"] = str(exc)

    min_date, max_date = _dataset_date_bounds()

    if "analysis_period" not in st.session_state:
        st.session_state["analysis_period"] = (
            (min_date, max_date)
            if has_uploaded_dataset()
            else (MAIN_PERIOD_START, max(MAIN_PERIOD_END, max_date))
        )
    if "day_type" not in st.session_state:
        st.session_state["day_type"] = "Semua"

    with st.sidebar:
        st.date_input(
            "Rentang tanggal",
            min_value=min_date,
            max_value=max_date,
            format="DD/MM/YYYY",
            key="analysis_period",
        )
        render_filter_control(
            "Jenis hari",
            options=["Semua", "Hari kerja", "Akhir pekan"],
            default="Semua",
            key="day_type",
        )
        with render_expandable_panel(
            "Sumber data (CSV)",
            expanded=True,
        ):
            active_bytes = st.session_state.get("uploaded_csv_bytes")
            if active_bytes is None:
                nonce = int(st.session_state.get("uploaded_csv_widget_nonce", 0))
                uploaded = st.file_uploader(
                    "Upload CSV Samsung Health terintegrasi",
                    type=["csv"],
                    key=f"uploaded_csv_widget_{nonce}",
                    help=(
                        "Gunakan CSV harian dengan kolom date, sleep_duration_minutes, "
                        "dan step_count. Grafik, ringkasan, audit kualitas, serta benchmark "
                        "akan mengikuti isi file yang memenuhi skema."
                    ),
                )
                if uploaded is not None:
                    raw_bytes = uploaded.getvalue()
                    file_hash = hashlib.sha256(raw_bytes).hexdigest()[:16]
                    st.session_state.pop("uploaded_csv_error", None)
                    try:
                        parsed_df = _load_uploaded_dataset_cached(file_hash, raw_bytes)
                        prev_hash = st.session_state.get("uploaded_csv_hash")
                        st.session_state["uploaded_csv_bytes"] = raw_bytes
                        st.session_state["uploaded_csv_name"] = uploaded.name
                        st.session_state["uploaded_csv_hash"] = file_hash
                        st.session_state["uploaded_csv_from_storage"] = False
                        SHARED_UPLOAD_PATH.parent.mkdir(parents=True, exist_ok=True)
                        SHARED_UPLOAD_PATH.write_bytes(raw_bytes)
                        st.session_state["period_preset"] = "Seluruh File"
                        if prev_hash != file_hash and not parsed_df.empty:
                            up_min = parsed_df["date"].min().date()
                            up_max = parsed_df["date"].max().date()
                            st.session_state["analysis_period"] = (up_min, up_max)
                            st.session_state.pop("_uploaded_model_results", None)
                        st.rerun()
                    except ValueError as exc:
                        st.session_state["uploaded_csv_error"] = str(exc)
                        st.error(f"Format CSV tidak sesuai: {exc}", icon=":material/error:")
            else:
                saved_name = st.session_state.get("uploaded_csv_name") or "dataset.csv"
                saved_hash = st.session_state.get("uploaded_csv_hash") or ""
                size_label = _format_file_size(len(active_bytes))

                st.markdown(
                    '<div class="si-uploaded-label">Upload CSV Samsung Health</div>',
                    unsafe_allow_html=True,
                )
                safe_name = html.escape(saved_name, quote=True)
                with st.container(border=True, key="si_uploaded_file_card"):
                    col_info, col_remove = st.columns([6, 1], vertical_alignment="center")
                    with col_info:
                        st.markdown(
                            f'<div class="si-uploaded-file-row">'
                            f'<div class="si-uploaded-file-icon">CSV</div>'
                            f'<div class="si-uploaded-file-meta">'
                            f'<div class="si-uploaded-file-name" title="{safe_name}">'
                            f'{safe_name}</div>'
                            f'<div class="si-uploaded-file-size">{size_label}</div>'
                            f'</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                    with col_remove:
                        if st.button(
                            "",
                            icon=":material/close:",
                            type="tertiary",
                            help="Hapus berkas CSV",
                            key="remove_uploaded_csv_btn",
                        ):
                            _confirm_remove_csv_dialog(saved_name)

                try:
                    parsed_df = _load_uploaded_dataset_cached(saved_hash, active_bytes)
                    st.caption(
                        f"Aktif: **{safe_name}** ({len(parsed_df):,} baris · "
                        f"{format_date_id(parsed_df['date'].min())} – "
                        f"{format_date_id(parsed_df['date'].max())})"
                    )
                except ValueError as exc:
                    st.session_state["uploaded_csv_error"] = str(exc)
                    st.caption(f"Aktif tetapi tidak valid: **{safe_name}**")

        with render_expandable_panel("Pengaturan sinkronisasi", expanded=False):
            render_toggle(
                "Pembaruan otomatis",
                value=True,
                key="auto_refresh_enabled",
                help_text="Deteksi perubahan dataset secara otomatis dan segarkan seluruh grafik.",
            )
            render_select(
                "Periksa setiap (detik)",
                [2, 5, 10, 30],
                index=1,
                key="auto_refresh_interval_s",
                disabled=not st.session_state.get("auto_refresh_enabled", True),
            )
            if render_button(
                "Segarkan data sekarang",
                icon=":material/refresh:",
                full_width=True,
                key="manual_refresh_btn",
            ):
                sync_realtime_data_state(force=True)
                st.rerun(scope="app")
            render_realtime_watcher()

def _empty_research_dataset() -> pd.DataFrame:
    """Empty canonical DataFrame returned when neither local CSV nor uploaded CSV is available."""
    return pd.DataFrame(
        {
            "date": pd.Series(dtype="datetime64[ns]"),
            "sleep_duration_minutes": pd.Series(dtype="float64"),
            "sleep_interval_minutes": pd.Series(dtype="float64"),
            "bedtime_hour": pd.Series(dtype="float64"),
            "wake_hour": pd.Series(dtype="float64"),
            "step_count": pd.Series(dtype="float64"),
            "active_time_minutes": pd.Series(dtype="float64"),
            "secondary_sleep_session_count": pd.Series(dtype="float64"),
            "duration_h": pd.Series(dtype="float64"),
            "bed_hour": pd.Series(dtype="float64"),
            "active_min": pd.Series(dtype="float64"),
            "weekday": pd.Series(dtype="object"),
            "is_weekend": pd.Series(dtype="bool"),
        }
    )


_REQUIRED_CSV_COLUMNS = {"date", "sleep_duration_minutes", "step_count"}


def _parse_research_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize and validate a Samsung Health merged DataFrame."""
    missing = sorted(_REQUIRED_CSV_COLUMNS - set(df.columns))
    if missing:
        raise ValueError(f"Kolom wajib tidak ditemukan: {', '.join(missing)}")

    df = df.copy()
    dates = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
    if dates.isna().any():
        fallback_dates = pd.to_datetime(
            df["date"], dayfirst=True, format="mixed", errors="coerce"
        )
        dates = dates.fillna(fallback_dates)
    if dates.isna().any():
        invalid_count = int(dates.isna().sum())
        raise ValueError(f"Kolom 'date' memiliki {invalid_count} nilai tanggal tidak valid.")
    df["date"] = dates.dt.normalize()

    numeric_cols = [
        "sleep_duration_minutes",
        "sleep_interval_minutes",
        "bedtime_hour",
        "wake_hour",
        "step_count",
        "active_time_minutes",
        "secondary_sleep_session_count",
    ]
    for col in numeric_cols:
        if col in df.columns:
            values = df[col]
            numeric_values = pd.to_numeric(values, errors="coerce")
            invalid_count = int((values.notna() & numeric_values.isna()).sum())
            if invalid_count:
                raise ValueError(
                    f"Kolom '{col}' memiliki {invalid_count} nilai non-numerik."
                )
            if np.isinf(numeric_values.dropna()).any():
                raise ValueError(f"Kolom '{col}' memiliki nilai tak hingga.")
            df[col] = numeric_values
        else:
            df[col] = np.nan

    df["duration_h"] = df["sleep_duration_minutes"] / 60.0
    df["bed_hour"] = df["bedtime_hour"]
    df["active_min"] = df["active_time_minutes"]
    df["weekday"] = df["date"].dt.day_name()
    df["day_of_week"] = df["date"].dt.dayofweek.astype(int)
    df["is_weekend"] = df["date"].dt.day_of_week.ge(5)
    return df.sort_values("date").reset_index(drop=True)


def _load_uploaded_dataset_cached(file_hash: str, raw_bytes: bytes) -> pd.DataFrame:
    """Parse upload bytes into a session-scoped dataframe keyed by content hash."""
    cached_hash = st.session_state.get("_uploaded_dataset_hash")
    cached_frame = st.session_state.get("_uploaded_dataset_frame")
    if cached_hash == file_hash and isinstance(cached_frame, pd.DataFrame):
        return cached_frame.copy()
    try:
        df = pd.read_csv(io.BytesIO(raw_bytes))
    except (
        UnicodeDecodeError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
        ValueError,
    ) as exc:
        raise ValueError(f"Gagal membaca CSV: {exc}") from exc
    parsed = _parse_research_dataframe(df)
    st.session_state["_uploaded_dataset_hash"] = file_hash
    st.session_state["_uploaded_dataset_frame"] = parsed
    return parsed.copy()


@st.cache_data
def _load_research_dataset_cached(version_token: str, dataset_path_str: str) -> pd.DataFrame:
    """Cached canonical loader keyed by version_token for automatic cache invalidation."""
    _ = version_token  # Explicitly part of Streamlit cache key
    dataset_path = Path(dataset_path_str)
    if not dataset_path.is_file():
        return _empty_research_dataset()
    df = pd.read_csv(dataset_path)
    return _parse_research_dataframe(df)


def load_research_dataset(version_token: str | None = None) -> pd.DataFrame:
    """Load uploaded CSV if present, else canonical Samsung Health merged dataset."""
    uploaded_bytes = st.session_state.get("uploaded_csv_bytes")
    uploaded_hash = st.session_state.get("uploaded_csv_hash")
    if uploaded_bytes and uploaded_hash:
        return _load_uploaded_dataset_cached(str(uploaded_hash), bytes(uploaded_bytes))
    token = version_token or get_data_snapshot().version_token
    return _load_research_dataset_cached(token, str(DATASET_PATH))


def load_uploaded_benchmark_results() -> dict[str, Any]:
    """Run the benchmark once per uploaded file in this session; keep only its summary."""
    upload_hash = st.session_state.get("uploaded_csv_hash")
    if not has_uploaded_dataset() or not upload_hash:
        return {}

    cached = st.session_state.get("_uploaded_model_results")
    if isinstance(cached, dict) and cached.get("file_hash") == upload_hash:
        result = cached.get("results")
        if isinstance(result, dict):
            return result

    try:
        from src.modeling.models import run_chronological_benchmark
    except ImportError:
        results = {
            "status": "UNAVAILABLE",
            "reason": (
                "Benchmark untuk file unggahan memerlukan scikit-learn. "
                "Pasang dependency yang tercantum di dashboard/requirements.txt."
            ),
        }
        st.session_state["_uploaded_model_results"] = {
            "file_hash": upload_hash,
            "results": results,
        }
        return results

    frame = load_research_dataset()
    try:
        results = run_chronological_benchmark(frame)
    except ValueError as exc:
        results = {
            "status": "BLOCKED",
            "reason": str(exc),
            "total_labeled": int(frame["sleep_duration_minutes"].notna().sum()),
        }
    st.session_state["_uploaded_model_results"] = {
        "file_hash": upload_hash,
        "results": results,
    }
    return results


@st.cache_data
def _load_focused_summary_cached(version_token: str, summary_path_str: str) -> dict:
    """Cached focused summary JSON loader keyed by version_token."""
    _ = version_token  # Explicitly part of Streamlit cache key
    summary_path = Path(summary_path_str)
    if not summary_path.exists():
        return {}
    return json.loads(summary_path.read_text(encoding="utf-8"))


def load_focused_summary(version_token: str | None = None) -> dict:
    """Load validated focused analysis summary JSON with automatic cache invalidation."""
    token = version_token or get_data_snapshot().version_token
    return _load_focused_summary_cached(token, str(SUMMARY_JSON_PATH))


def analysis_data() -> pd.DataFrame:
    """Load and filter the canonical research dataset for every analytic page."""
    if not has_active_real_data():
        return _empty_research_dataset()
    try:
        frame = load_research_dataset()
        if frame.empty:
            return frame
        suppress_bar = bool(st.session_state.get("_suppress_filter_bar", False))
        col_info = None
        sleep_pattern_view = False
        if not suppress_bar:
            topic = st.session_state.get("analysis_topic")
            sleep_pattern_view = (
                topic == "Tidur"
                and st.session_state.get("sleep_page_tab", "Pola & distribusi")
                == "Pola & distribusi"
            )
            if topic == "Hubungan" or sleep_pattern_view:
                col_info, col_trend, col_filter = st.columns(
                    [3.8, 2.4, 1.3], vertical_alignment="center"
                )
                with col_trend:
                    if topic == "Hubungan":
                        if "_relationship_trend_filter" not in st.session_state:
                            st.session_state["_relationship_trend_filter"] = st.session_state.get(
                                "relationship_trendline", True
                            )
                        st.toggle(
                            "Tampilkan garis kecenderungan",
                            key="_relationship_trend_filter",
                            help="Garis ini hanya membantu melihat arah umum; bukan garis prediksi.",
                            on_change=_save_relationship_trend_filter,
                        )
                    else:
                        if "_sleep_reference_filter" not in st.session_state:
                            st.session_state["_sleep_reference_filter"] = st.session_state.get(
                                "sleep_patterns_ref_line", True
                            )
                        st.toggle(
                            "Tampilkan garis referensi 7 jam (420 menit)",
                            key="_sleep_reference_filter",
                            help="Pembanding visual saja; bukan target pribadi atau penilaian kesehatan.",
                            on_change=_save_sleep_reference_filter,
                        )
            else:
                col_info, col_filter = st.columns([4.2, 1.3], vertical_alignment="center")
            with col_filter:
                render_analysis_filter_popover()

        period = st.session_state.get("analysis_period", (MAIN_PERIOD_START, MAIN_PERIOD_END))
        if not isinstance(period, (tuple, list)) or len(period) != 2:
            st.info("Lengkapi tanggal awal dan akhir periode.", icon=":material/calendar_today:")
            return frame.iloc[:0]
        start, end = map(pd.Timestamp, period)
        if start > end:
            st.error("Tanggal awal harus mendahului tanggal akhir.", icon=":material/error:")
            return frame.iloc[:0]

        mask = frame["date"].between(start, end)
        day_type = st.session_state.get("day_type") or "Semua"
        if day_type == "Hari kerja":
            mask &= ~frame["is_weekend"]
        elif day_type == "Akhir pekan":
            mask &= frame["is_weekend"]

        sleep_avail = st.session_state.get("sleep_availability") or "Semua"
        if sleep_avail in {"Ada tidur", "Ada catatan"}:
            mask &= frame["sleep_duration_minutes"].notna()
        elif sleep_avail in {"Tanpa tidur", "Tidak tercatat"}:
            mask &= frame["sleep_duration_minutes"].isna()

        result = frame.loc[mask].copy()
        sleep_n = int(result["sleep_duration_minutes"].notna().sum())
        act_n = int(result["step_count"].notna().sum())
        if col_info is not None:
            with col_info:
                render_data_period_indicator(
                    format_date_id(start),
                    format_date_id(end),
                    total_days=len(result),
                    sleep_n=sleep_n,
                    activity_n=act_n,
                )
        if not suppress_bar and sleep_pattern_view:
            valid_sleep = result.dropna(subset=["sleep_duration_minutes"])
            by_day_type = valid_sleep.groupby("is_weekend")["sleep_duration_minutes"].mean()
            if False in by_day_type.index and True in by_day_type.index:
                difference = float(by_day_type.loc[True] - by_day_type.loc[False])
                direction = "lebih panjang" if difference >= 0 else "lebih pendek"
                sleep_finding = (
                    f"Tidur akhir pekan {abs(difference):.1f} menit {direction} daripada "
                    "hari kerja. Perbandingan ini bersifat deskriptif."
                )
            else:
                sleep_finding = "Data kedua jenis hari belum cukup untuk dibandingkan."
            with st.container(border=True):
                finding_label, finding_text = st.columns(
                    [2.2, 7.8], vertical_alignment="center"
                )
                with finding_label:
                    st.markdown("**Temuan utama pada filter aktif**")
                with finding_text:
                    st.write(sleep_finding)
        return result
    except (ValueError, KeyError, TypeError, OSError) as exc:
        render_error_state(f"Dataset penelitian gagal dimuat: {exc}")
        return pd.DataFrame()


def metric_cards(items: Sequence[KPIItem | tuple[str, str] | tuple[str, str, str]]) -> None:
    """Responsive native KPI cards that follow the selected theme."""
    render_kpi_grid(items)


def section_header(title: str, description: str = "", *, icon: str | None = None) -> None:
    """Render a consistent section header with optional muted description."""
    render_section_header(title, description, icon=icon)


def empty_state(message: str = "Data tidak tersedia untuk filter yang dipilih.") -> None:
    """Render a consistent empty-state notice."""
    render_empty_state(message)
