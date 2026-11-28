"""Unit and integration tests for Phase 2 Real-Time Data & Data Pipeline."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.samsung_health.realtime_pipeline import (
    DataRefreshManager,
    compute_file_fingerprint,
)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "dashboard") not in sys.path:
    sys.path.insert(0, str(ROOT / "dashboard"))

import common  # noqa: E402


def test_compute_file_fingerprint_missing_and_existing(tmp_path: Path) -> None:
    """Missing files return exists=False; existing files produce stable SHA-256."""
    target = tmp_path / "sample.csv"
    missing_fp = compute_file_fingerprint("dataset", target)
    assert not missing_fp.exists
    assert missing_fp.sha256 == "missing"

    target.write_text("date,step_count\n01/10/2025,5000\n", encoding="utf-8")
    fp1 = compute_file_fingerprint("dataset", target)
    fp2 = compute_file_fingerprint("dataset", target)
    assert fp1.exists
    assert fp1.size_bytes > 0
    assert fp1.sha256 == fp2.sha256


def test_data_refresh_manager_detects_create_modify_and_delete(tmp_path: Path) -> None:
    """DataRefreshManager detects changes across CSV and summary JSON sources."""
    csv_path = tmp_path / "merged.csv"
    json_path = tmp_path / "summary.json"
    csv_path.write_text("date,step_count\n01/10/2025,4000\n", encoding="utf-8")
    json_path.write_text(json.dumps({"rows": 1}), encoding="utf-8")

    manager = DataRefreshManager(
        {"dataset": csv_path, "summary": json_path},
        primary_source="dataset",
    )

    # Baseline establishes token without flagging a change
    changed, snap0 = manager.detect_change(None)
    assert not changed
    assert snap0.primary_exists

    # Unchanged files -> no drift
    changed, snap1 = manager.detect_change(snap0.version_token)
    assert not changed
    assert snap1.version_token == snap0.version_token

    # Modify CSV -> drift detected
    csv_path.write_text(
        "date,step_count\n01/10/2025,4000\n02/10/2025,8500\n",
        encoding="utf-8",
    )
    changed, snap2 = manager.detect_change(snap1.version_token)
    assert changed
    assert snap2.version_token != snap1.version_token

    # Modify summary JSON -> drift detected
    json_path.write_text(json.dumps({"rows": 2}), encoding="utf-8")
    changed, snap3 = manager.detect_change(snap2.version_token)
    assert changed
    assert snap3.version_token != snap2.version_token

    # Delete primary CSV -> drift detected and primary_exists becomes False
    csv_path.unlink()
    changed, snap4 = manager.detect_change(snap3.version_token)
    assert changed
    assert not snap4.primary_exists


def test_cache_invalidation_and_consistent_reload_on_csv_change(
    tmp_path: Path, monkeypatch
) -> None:
    """Modifying the underlying CSV automatically invalidates cache and reloads new rows."""
    csv_path = tmp_path / "samsung_health_merged.csv"
    csv_path.write_text(
        "date,sleep_duration_minutes,sleep_interval_minutes,bedtime_hour,wake_hour,"
        "step_count,active_time_minutes,secondary_sleep_session_count,is_weekend\n"
        "01/10/2025,420.0,435.0,23.0,6.0,5000,45,0,False\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(common, "DATASET_PATH", csv_path)
    common.invalidate_data_caches()

    df_initial = common.load_research_dataset()
    assert len(df_initial) == 1
    assert float(df_initial["step_count"].iloc[0]) == 5000.0

    # Append a new row to simulate live dataset update
    csv_path.write_text(
        "date,sleep_duration_minutes,sleep_interval_minutes,bedtime_hour,wake_hour,"
        "step_count,active_time_minutes,secondary_sleep_session_count,is_weekend\n"
        "01/10/2025,420.0,435.0,23.0,6.0,5000,45,0,False\n"
        "02/10/2025,480.0,495.0,22.5,6.5,9200,70,0,False\n",
        encoding="utf-8",
    )

    df_updated = common.load_research_dataset()
    assert len(df_updated) == 2
    assert float(df_updated["step_count"].iloc[-1]) == 9200.0


def test_dashboard_renders_realtime_pipeline_controls() -> None:
    """Smoke test that real-time controls and watcher render cleanly in Streamlit AppTest."""
    app_path = ROOT / "dashboard" / "app.py"
    at = AppTest.from_file(str(app_path))
    at.run(timeout=30)
    assert not at.exception, f"App raised exception: {at.exception}"
    assert "active_data_fingerprint" in at.session_state
    assert at.session_state["auto_refresh_enabled"] is True
    assert at.session_state["auto_refresh_interval_s"] == 5
