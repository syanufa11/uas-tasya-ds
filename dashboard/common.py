"""Shared UI tokens, layout components, and research dataset loaders for Streamlit."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from icons import PAGE_ICONS, icon_caption, leading_icon, metric_icon, svg

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from src.samsung_health.metrics import synthetic_sleep_data  # noqa: E402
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

APP_NAME = "Analisis Pola Tidur dan Aktivitas Fisik Menggunakan Data Samsung Health"
RESEARCH_LABEL = (
    "PENELITIAN FINAL — Descriptive Data Science & Exploratory Relationship Analysis "
    "(N = 1 · Periode Utama: 1 Okt 2025 – 18 Nov 2026 · Pemodelan: BLOCKED)"
)

PALETTE = {
    "navy": "#0B1120",
    "navy_surface": "#131C31",
    "indigo": "#4F46E5",
    "indigo_soft": "#818CF8",
    "cyan": "#06B6D4",
    "cyan_bright": "#22D3EE",
    "amber": "#F59E0B",
    "emerald": "#10B981",
    "rose": "#F43F5E",
}


def setup(title: str, subtitle: str = "") -> None:
    """Render shared page heading and explicit research provenance."""
    st.caption("SAMSUNG HEALTH / UAS DATA SCIENCE RESEARCH DASHBOARD")
    leading_icon("page_title", "h1", PAGE_ICONS.get(title, "moon"), 24)
    with st.container(key="page_title"):
        st.title(title)
    if subtitle:
        st.caption(subtitle)
    leading_icon("research_notice", "p", "flask-conical", 20)
    with st.container(key="research_notice"):
        st.info(RESEARCH_LABEL)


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
    preset = st.session_state.get("period_preset", "Periode Utama")
    min_d, max_d = _dataset_date_bounds()
    if preset == "Seluruh Dataset":
        st.session_state["analysis_period"] = (min_d, max_d)
    else:
        st.session_state["analysis_period"] = (MAIN_PERIOD_START, max(MAIN_PERIOD_END, max_d))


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
        source_label = "CSV Kanonik" if snap.primary_exists else "Synthetic Fallback"
        refresh_count = int(st.session_state.get("data_refresh_count", 0))
        last_refresh = st.session_state.get("last_data_refresh_at", snap.checked_at)
        status_mode = f"Aktif ({interval}d)" if enabled else "Nonaktif"
        st.caption(
            f"Status: **{status_mode}** · Sumber: {source_label}\n\n"
            f"Versi: `{snap.version_token[:8]}` · Pembaruan: {refresh_count}×\n\n"
            f"Terakhir sinkron: {last_refresh}"
        )

    _poll_sources()


def sidebar_controls() -> None:
    """Entrypoint controls persist across all pages via Streamlit's common frame."""
    # Ensure baseline fingerprint is initialized before loading data
    sync_realtime_data_state(force=False)
    min_date, max_date = _dataset_date_bounds()

    with st.sidebar:
        st.caption("RESEARCH WORKSPACE · UAS DATA SCIENCE")
        st.subheader("Filter Analisis", anchor=False)
        st.caption("Sumber: data_processed/samsung_health_merged.csv")
        icon_caption("Preset periode", "sliders-horizontal", "analysis_filter_heading")
        st.radio(
            "Cakupan periode",
            ["Periode Utama", "Seluruh Dataset"],
            captions=[
                "1 Okt 2025 – 18 Nov 2026 (414 hari)",
                "9 Nov 2024 – 18 Nov 2026 (740 hari)",
            ],
            key="period_preset",
            on_change=_sync_period_preset,
        )
        icon_caption("Kalender pengamatan", "calendar-days", "analysis_calendar_heading")
        if "analysis_period" not in st.session_state:
            st.session_state["analysis_period"] = (MAIN_PERIOD_START, max(MAIN_PERIOD_END, max_date))
        st.date_input(
            "Rentang tanggal",
            min_value=min_date,
            max_value=max_date,
            key="analysis_period",
        )
        st.selectbox("Jenis hari", ["Semua", "Hari kerja", "Akhir pekan"], key="day_type")
        st.divider()
        st.subheader("Real-Time Data Pipeline", anchor=False)
        st.toggle(
            "Pembaruan Otomatis (Real-Time)",
            value=True,
            key="auto_refresh_enabled",
            help="Deteksi perubahan dataset secara otomatis dan segarkan seluruh grafik.",
        )
        st.selectbox(
            "Interval cek (detik)",
            [2, 5, 10, 30],
            index=1,
            key="auto_refresh_interval_s",
            disabled=not st.session_state.get("auto_refresh_enabled", True),
        )
        if st.button("Segarkan Data Sekarang", width="stretch", key="manual_refresh_btn"):
            sync_realtime_data_state(force=True)
            st.rerun(scope="app")
        render_realtime_watcher()
        st.divider()
        icon_caption(
            "Tampilan terang/gelap: menu ⋮ → Settings → Appearance.",
            "settings",
            "appearance_help",
        )
        st.caption(
            "Preprocessing non-destruktif: nilai tidur hilang tidak diimputasi "
            "dan outlier aktivitas tidak dihapus."
        )


def _fallback_synthetic_dataset() -> pd.DataFrame:
    """Deterministic synthetic fallback when private processed CSV is absent (e.g. CI)."""
    dates = pd.date_range(FULL_PERIOD_START, FULL_PERIOD_END, freq="D")
    synth = synthetic_sleep_data(days=len(dates), seed=42)
    rng = np.random.default_rng(104)
    df = pd.DataFrame(
        {
            "date": dates,
            "sleep_duration_minutes": (synth["duration_h"].to_numpy() * 60.0).round(1),
            "sleep_interval_minutes": (synth["duration_h"].to_numpy() * 60.0 + 15.0).round(1),
            "bedtime_hour": synth["bed_hour"].to_numpy(),
            "wake_hour": synth["wake_hour"].to_numpy(),
            "step_count": rng.integers(500, 12000, len(dates)).astype(float),
            "active_time_minutes": rng.integers(5, 120, len(dates)).astype(float),
            "secondary_sleep_session_count": np.zeros(len(dates), dtype=float),
        }
    )
    df["duration_h"] = df["sleep_duration_minutes"] / 60.0
    df["bed_hour"] = df["bedtime_hour"]
    df["active_min"] = df["active_time_minutes"]
    df["weekday"] = df["date"].dt.day_name()
    df["is_weekend"] = (df["date"].dt.day_of_week >= 5).astype(bool)
    return df.sort_values("date").reset_index(drop=True)


@st.cache_data
def _load_research_dataset_cached(version_token: str, dataset_path_str: str) -> pd.DataFrame:
    """Cached canonical loader keyed by version_token for automatic cache invalidation."""
    _ = version_token  # Explicitly part of Streamlit cache key
    dataset_path = Path(dataset_path_str)
    if not dataset_path.is_file():
        return _fallback_synthetic_dataset()
    df = pd.read_csv(dataset_path)
    try:
        df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y")
    except ValueError:
        df["date"] = pd.to_datetime(df["date"], dayfirst=True, format="mixed")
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

    df["duration_h"] = df["sleep_duration_minutes"] / 60.0
    df["bed_hour"] = df["bedtime_hour"]
    df["active_min"] = df["active_time_minutes"]
    df["weekday"] = df["date"].dt.day_name()
    df["is_weekend"] = df["is_weekend"].astype(bool)
    return df.sort_values("date").reset_index(drop=True)


def load_research_dataset(version_token: str | None = None) -> pd.DataFrame:
    """Load canonical Samsung Health merged dataset with automatic cache invalidation."""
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
    try:
        frame = load_research_dataset()
        period = st.session_state.get("analysis_period", (MAIN_PERIOD_START, MAIN_PERIOD_END))
        if not isinstance(period, (tuple, list)) or len(period) != 2:
            st.info("Lengkapi tanggal awal dan akhir periode.")
            return frame.iloc[:0]
        start, end = map(pd.Timestamp, period)
        if start > end:
            st.error("Tanggal awal harus mendahului tanggal akhir.")
            return frame.iloc[:0]
        mask = frame["date"].between(start, end)
        day_type = st.session_state.get("day_type", "Semua")
        if day_type == "Hari kerja":
            mask &= ~frame["is_weekend"]
        elif day_type == "Akhir pekan":
            mask &= frame["is_weekend"]
        result = frame.loc[mask].copy()
        sleep_n = int(result["sleep_duration_minutes"].notna().sum())
        act_n = int(result["step_count"].notna().sum())
        st.caption(
            f"Periode aktif: {start:%d %b %Y} – {end:%d %b %Y} · "
            f"{len(result)} hari kalender · {sleep_n} observasi tidur · "
            f"{act_n} observasi aktivitas"
        )
        return result
    except (ValueError, KeyError, TypeError, OSError) as exc:
        st.error(f"Dataset penelitian gagal dimuat: {exc}")
        return pd.DataFrame()


def metric_cards(items: list[tuple[str, str] | tuple[str, str, str]]) -> None:
    """Responsive native cards follow the selected theme."""
    with st.container(horizontal=True):
        for item in items:
            with st.container(width=220, border=True):
                st.html(svg(metric_icon(str(item[0])), 24), width="content")
                st.metric(str(item[0]), str(item[1]))
                if len(item) > 2:
                    st.caption(str(item[2]))


def section_header(title: str, description: str = "") -> None:
    """Render a consistent section header with optional muted description."""
    st.subheader(title, anchor=False)
    if description:
        st.caption(description)


def empty_state(message: str = "Data tidak tersedia untuk filter yang dipilih.") -> None:
    """Render a consistent empty-state notice."""
    leading_icon("empty_notice", "p", "info", 20)
    with st.container(key="empty_notice"):
        st.info(message)
