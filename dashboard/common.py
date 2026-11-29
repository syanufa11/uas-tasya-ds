"""Shared UI tokens, layout components, and research dataset loaders for Streamlit."""

from __future__ import annotations

import hashlib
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
SUMMARY_JSON_PATH = _REPO_ROOT / "reports" / "focused_analysis" / "focused_analysis_summary.json"

MAIN_PERIOD_START = pd.Timestamp("2025-10-01").date()
MAIN_PERIOD_END = pd.Timestamp("2026-11-18").date()
FULL_PERIOD_START = pd.Timestamp("2024-11-09").date()
FULL_PERIOD_END = pd.Timestamp("2026-11-18").date()

APP_NAME = "Sleep Insights — Sleep & Physical Activity Analytics"
RESEARCH_LABEL = (
    "PENELITIAN FINAL — Descriptive, Exploratory & Chronological Regression Benchmark "
    "(N = 1 · Periode Utama: 1 Okt 2025 – 18 Nov 2026 · 2 Model Regresi: COMPLETED)"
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
    """Render shared page heading and explicit research provenance."""
    if not has_active_real_data():
        render_page_header(title, subtitle)
        return
    render_page_header(
        title,
        subtitle,
        badges=[
            ("N = 1 Personal Data", "blue", ":material/person:"),
            ("10 Tahap Data Science", "violet", ":material/insights:"),
            ("2 Model: Linear & RF", "green", ":material/check_circle:"),
        ],
    )


def _dataset_date_bounds() -> tuple:
    """Return dynamic (min_date, max_date) from active dataset with safe fallbacks."""
    try:
        frame = load_research_dataset()
        if not frame.empty and "date" in frame.columns:
            min_d = min(FULL_PERIOD_START, frame["date"].min().date())
            max_d = max(FULL_PERIOD_END, frame["date"].max().date())
            return min_d, max_d
    except Exception:
        pass
    return FULL_PERIOD_START, FULL_PERIOD_END


def _sync_period_preset() -> None:
    preset = st.session_state.get("period_preset") or "Periode Utama"
    min_d, max_d = _dataset_date_bounds()
    if preset == "Seluruh Dataset":
        st.session_state["analysis_period"] = (min_d, max_d)
    else:
        st.session_state["analysis_period"] = (MAIN_PERIOD_START, max(MAIN_PERIOD_END, max_d))


def _reset_filters() -> None:
    _, max_d = _dataset_date_bounds()
    st.session_state["period_preset"] = "Periode Utama"
    st.session_state["analysis_period"] = (MAIN_PERIOD_START, max(MAIN_PERIOD_END, max_d))
    st.session_state["day_type"] = "Semua"
    st.session_state["sleep_availability"] = "Semua"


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
    return has_uploaded_dataset() or get_data_snapshot().primary_exists


def require_active_dataset() -> bool:
    """Display a uniform notice and return False when no CSV dataset is loaded."""
    if not has_active_real_data():
        render_alert(
            "Data tidak ditemukan.. silahkan upload csv terlebih dahulu.",
            title="Data Tidak Ditemukan",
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
    _load_uploaded_dataset_cached.clear()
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
        status_mode = f"Aktif ({interval}d)" if enabled else "Nonaktif"
        status_color = "#34d399" if enabled else "#94a3b8"
        st.html(
            f"""
            <div class="si-sync-meta">
              <div>
                Status: <span style="color:{status_color};font-weight:500;">{status_mode}</span>
                • Sumber: <span style="color:#cbd5e1;">{source_label}</span>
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
    if (st.session_state.get("period_preset") or "Periode Utama") != "Periode Utama":
        count += 1
    if (st.session_state.get("day_type") or "Semua") != "Semua":
        count += 1
    if (st.session_state.get("sleep_availability") or "Semua") != "Semua":
        count += 1
    return count


def render_analysis_filter_popover() -> None:
    """Render the analysis filter controls inside a compact page-toolbar popover."""
    min_date, max_date = _dataset_date_bounds()
    if "analysis_period" not in st.session_state:
        st.session_state["analysis_period"] = (
            MAIN_PERIOD_START,
            max(MAIN_PERIOD_END, max_date),
        )

    active_count = _active_filter_count()
    label = f"Filter analisis ({active_count})" if active_count > 0 else "Filter analisis"
    with st.popover(label, icon=":material/tune:", use_container_width=True):
        render_filter_control(
            "Cakupan periode",
            options=["Periode Utama", "Seluruh Dataset"],
            default="Periode Utama",
            key="period_preset",
            on_change=_sync_period_preset,
            help_text="Periode Utama: 1 Okt 2025 – 18 Nov 2026 (414 hari). "
            "Seluruh Dataset: 9 Nov 2024 – 18 Nov 2026 (740 hari).",
        )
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
        render_filter_control(
            "Ketersediaan data tidur",
            options=["Semua", "Ada tidur", "Tanpa tidur"],
            default="Semua",
            key="sleep_availability",
            help_text=(
                "Filter observasi berdasarkan kelengkapan catatan tidur (tanpa imputasi)."
            ),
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
    st.session_state["uploaded_csv_widget_nonce"] = (
        int(st.session_state.get("uploaded_csv_widget_nonce", 0)) + 1
    )


@st.dialog("Hapus berkas CSV?")
def _confirm_remove_csv_dialog(file_name: str) -> None:
    """Global confirmation modal before deleting the active/persisted CSV."""
    st.markdown(
        f"Apakah Anda yakin ingin menghapus **{file_name}** dari sesi dan penyimpanan browser? "
        "Anda perlu mengunggah ulang berkas CSV untuk menampilkan data kembali."
    )
    col_cancel, col_confirm = st.columns(2, gap="small")
    with col_cancel:
        if st.button("Batal", use_container_width=True, key="confirm_csv_cancel_btn"):
            st.rerun()
    with col_confirm:
        if st.button(
            "Hapus",
            type="primary",
            use_container_width=True,
            key="confirm_csv_delete_btn",
        ):
            _clear_uploaded_csv_state()
            st.rerun()


def sidebar_controls() -> None:
    """Compact AdminCN-style sidebar footer controls that persist across all pages."""
    sync_realtime_data_state(force=False)
    _, max_date = _dataset_date_bounds()

    if "analysis_period" not in st.session_state:
        st.session_state["analysis_period"] = (
            MAIN_PERIOD_START,
            max(MAIN_PERIOD_END, max_date),
        )

    with st.sidebar:
        with render_expandable_panel(
            ":blue[:material/description:]\u00a0\u00a0Sumber data (CSV)",
            expanded=True,
        ):
            active_bytes = st.session_state.get("uploaded_csv_bytes")
            if active_bytes is None:
                nonce = int(st.session_state.get("uploaded_csv_widget_nonce", 0))
                uploaded = st.file_uploader(
                    "Upload CSV Samsung Health",
                    type=["csv"],
                    key=f"uploaded_csv_widget_{nonce}",
                    help=(
                        "Upload berkas samsung_health_merged.csv agar seluruh grafik, KPI, "
                        "dan tabel mengikuti data asli secara dinamis di sesi ini."
                    ),
                )
                if uploaded is not None:
                    raw_bytes = uploaded.getvalue()
                    file_hash = hashlib.sha256(raw_bytes).hexdigest()[:16]
                    try:
                        parsed_df = _load_uploaded_dataset_cached(file_hash, raw_bytes)
                        prev_hash = st.session_state.get("uploaded_csv_hash")
                        st.session_state["uploaded_csv_bytes"] = raw_bytes
                        st.session_state["uploaded_csv_name"] = uploaded.name
                        st.session_state["uploaded_csv_hash"] = file_hash
                        st.session_state["uploaded_csv_from_storage"] = False
                        if prev_hash != file_hash and not parsed_df.empty:
                            up_min = parsed_df["date"].min().date()
                            up_max = parsed_df["date"].max().date()
                            if up_min <= MAIN_PERIOD_START <= up_max:
                                st.session_state["analysis_period"] = (MAIN_PERIOD_START, up_max)
                            else:
                                st.session_state["analysis_period"] = (up_min, up_max)
                        st.rerun()
                    except ValueError as exc:
                        st.error(f"Format CSV tidak sesuai: {exc}", icon=":material/error:")
            else:
                saved_name = st.session_state.get("uploaded_csv_name") or "dataset.csv"
                saved_hash = st.session_state.get("uploaded_csv_hash") or ""
                size_label = _format_file_size(len(active_bytes))

                st.markdown(
                    '<div class="si-uploaded-label">Upload CSV Samsung Health</div>',
                    unsafe_allow_html=True,
                )
                with st.container(border=True, key="si_uploaded_file_card"):
                    col_info, col_remove = st.columns([6, 1], vertical_alignment="center")
                    with col_info:
                        st.markdown(
                            f'<div class="si-uploaded-file-row">'
                            f'<div class="si-uploaded-file-icon">CSV</div>'
                            f'<div class="si-uploaded-file-meta">'
                            f'<div class="si-uploaded-file-name" title="{saved_name}">'
                            f'{saved_name}</div>'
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
                        f"Aktif: **{saved_name}** ({len(parsed_df):,} baris · "
                        f"{format_date_id(parsed_df['date'].min())} – "
                        f"{format_date_id(parsed_df['date'].max())})"
                    )
                except ValueError:
                    st.caption(f"Aktif: **{saved_name}**")

        with render_expandable_panel(
            ":blue[:material/settings:]\u00a0\u00a0Pengaturan & sync", expanded=True
        ):
            render_toggle(
                "Pembaruan otomatis",
                value=True,
                key="auto_refresh_enabled",
                help_text="Deteksi perubahan dataset secara otomatis dan segarkan seluruh grafik.",
            )
            render_select(
                "Interval cek (detik)",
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
            render_toggle(
                "Developer: UI Playground",
                value=bool(st.session_state.get("dev_ui_playground", False)),
                key="dev_ui_playground",
                help_text=(
                    "Aktifkan halaman katalog komponen UI global di navigasi System & Research."
                ),
            )

        from version import get_version_info

        ver = get_version_info().get("version", "1.2-alpha")
        st.html(
            f"""
            <div class="si-sidebar-footer">
              <div class="si-sidebar-avatar">DS</div>
              <div class="si-sidebar-meta">
                <span class="si-sidebar-meta-title">Samsung Health Pipeline</span>
                <span class="si-sidebar-meta-ver">
                  <span class="si-pulse-dot"></span>v{ver}
                </span>
              </div>
            </div>
            """
        )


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
    try:
        df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y")
    except ValueError:
        df["date"] = pd.to_datetime(df["date"], dayfirst=True, format="mixed")

    if df["date"].isna().all():
        raise ValueError("Kolom 'date' tidak dapat diparse sebagai tanggal.")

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
            df[col] = pd.to_numeric(df[col], errors="coerce")
        else:
            df[col] = np.nan

    df["duration_h"] = df["sleep_duration_minutes"] / 60.0
    df["bed_hour"] = df["bedtime_hour"]
    df["active_min"] = df["active_time_minutes"]
    df["weekday"] = df["date"].dt.day_name()
    if "is_weekend" in df.columns:
        df["is_weekend"] = df["is_weekend"].astype(bool)
    else:
        df["is_weekend"] = (df["date"].dt.day_of_week >= 5).astype(bool)
    return df.sort_values("date").reset_index(drop=True)


@st.cache_data
def _load_uploaded_dataset_cached(file_hash: str, raw_bytes: bytes) -> pd.DataFrame:
    """Cached parser for user-uploaded CSV bytes keyed by content hash."""
    _ = file_hash
    try:
        df = pd.read_csv(io.BytesIO(raw_bytes))
    except Exception as exc:
        raise ValueError(f"Gagal membaca CSV ({exc})") from exc
    return _parse_research_dataframe(df)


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
        if sleep_avail == "Ada tidur":
            mask &= frame["sleep_duration_minutes"].notna()
        elif sleep_avail == "Tanpa tidur":
            mask &= frame["sleep_duration_minutes"].isna()

        result = frame.loc[mask].copy()
        sleep_n = int(result["sleep_duration_minutes"].notna().sum())
        act_n = int(result["step_count"].notna().sum())
        with col_info:
            render_data_period_indicator(
                format_date_id(start),
                format_date_id(end),
                total_days=len(result),
                sleep_n=sleep_n,
                activity_n=act_n,
            )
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
