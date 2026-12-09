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


