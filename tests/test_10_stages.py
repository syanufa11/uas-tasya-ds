"""Verification tests for the 10 Lecturer Data Science Stages & Single Source of Truth."""

import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
DASHBOARD_DIR = ROOT / "dashboard"
if str(DASHBOARD_DIR) not in sys.path:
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


def test_app_and_all_10_stages_render_without_exception() -> None:
    """Smoke test dashboard/app.py, all 10 stages, and legacy views."""
    at = AppTest.from_file(str(DASHBOARD_DIR / "app.py")).run(timeout=30)
    assert not at.exception, f"app.py error: {at.exception}"

    for i in range(1, 11):
        src = (
            f"import sys; sys.path.insert(0, {str(DASHBOARD_DIR)!r})\n"
            "from common import sidebar_controls\n"
            "from views import stages\n"
            "sidebar_controls()\n"
            f"stages.render_stage_{i}()\n"
        )
        stage_at = AppTest.from_string(src).run(timeout=30)
        assert not stage_at.exception, f"Stage {i} raised: {stage_at.exception}"

    for view_name in (
        "overview",
        "sleep",
        "activity",
        "relationship",
        "quality",
        "methodology",
        "model_evaluation",
    ):
        src = (
            f"import sys; sys.path.insert(0, {str(DASHBOARD_DIR)!r})\n"
            "from common import sidebar_controls\n"
            f"from views import {view_name}\n"
            "sidebar_controls()\n"
            f"{view_name}.render()\n"
        )
        view_at = AppTest.from_string(src).run(timeout=30)
        assert not view_at.exception, f"Legacy view {view_name} raised: {view_at.exception}"


if __name__ == "__main__":
    test_stage_registry_has_all_10_stages()
    print("PASS: test_stage_registry_has_all_10_stages")
    test_app_and_all_10_stages_render_without_exception()
    print(
        "PASS: test_app_and_all_10_stages_render_without_exception "
        "(app.py + 10 stages + 7 legacy views)"
    )
