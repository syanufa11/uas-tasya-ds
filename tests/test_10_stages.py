"""Verification tests for the 10 Lecturer Data Science Stages & Single Source of Truth."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DASHBOARD_DIR = ROOT / "dashboard"
import sys

sys.path.insert(0, str(DASHBOARD_DIR))
import sot  # noqa: E402


def test_stage_registry_has_all_10_stages() -> None:
    """Verify all 10 lecturer stages exist in exact order with valid statuses."""
    assert len(sot.STAGE_REGISTRY) == 10
    assert [s.number for s in sot.STAGE_REGISTRY] == list(range(1, 11))
    valid_statuses = {"COMPLETED", "PARTIALLY COMPLETED", "BLOCKED", "NOT APPLICABLE"}
    for stage in sot.STAGE_REGISTRY:
        assert stage.status in valid_statuses
        assert len(stage.substages) >= 2


