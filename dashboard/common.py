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


def _sync_period_preset() -> None:
    preset = st.session_state.get("period_preset", "Periode Utama")
    if preset == "Seluruh Dataset":
        st.session_state["analysis_period"] = (FULL_PERIOD_START, FULL_PERIOD_END)
    else:
        st.session_state["analysis_period"] = (MAIN_PERIOD_START, MAIN_PERIOD_END)


def sidebar_controls() -> None:
    """Entrypoint controls persist across all pages via Streamlit's common frame."""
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
            st.session_state["analysis_period"] = (MAIN_PERIOD_START, MAIN_PERIOD_END)
        st.date_input(
            "Rentang tanggal",
            min_value=FULL_PERIOD_START,
            max_value=FULL_PERIOD_END,
            key="analysis_period",
        )
        st.selectbox("Jenis hari", ["Semua", "Hari kerja", "Akhir pekan"], key="day_type")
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
def load_research_dataset() -> pd.DataFrame:
    """Load canonical Samsung Health merged dataset without destructive imputation."""
    if not DATASET_PATH.is_file():
        return _fallback_synthetic_dataset()
    df = pd.read_csv(DATASET_PATH)
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y")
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


@st.cache_data
def load_focused_summary() -> dict:
    """Load validated focused analysis summary JSON."""
    if not SUMMARY_JSON_PATH.exists():
        return {}
    return json.loads(SUMMARY_JSON_PATH.read_text(encoding="utf-8"))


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
