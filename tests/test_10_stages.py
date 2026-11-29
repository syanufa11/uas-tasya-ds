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

    active_views = (
        ("overview", "from views import overview", "overview.render()"),
        (
            "sleep",
            "from views import research_pages",
            "research_pages.render_sleep_page()",
        ),
        (
            "activity",
            "from views import research_pages",
            "research_pages.render_activity_page()",
        ),
        (
            "relationship",
            "from views import research_pages",
            "research_pages.render_relationship_page()",
        ),
        (
            "data_quality",
            "from views import research_pages",
            "research_pages.render_data_quality_page()",
        ),
        (
            "modeling_conclusions",
            "from views import research_pages",
            "research_pages.render_modeling_conclusions_page()",
        ),
        (
            "ten_stages",
            "from views import research_pages",
            "research_pages.render_ten_stages_page()",
        ),
    )
    for view_name, import_stmt, call_stmt in active_views:
        src = (
            f"import sys; sys.path.insert(0, {str(DASHBOARD_DIR)!r})\n"
            "from common import sidebar_controls\n"
            f"{import_stmt}\n"
            "sidebar_controls()\n"
            f"{call_stmt}\n"
        )
        view_at = AppTest.from_string(src).run(timeout=30)
        assert not view_at.exception, f"View {view_name} raised: {view_at.exception}"


if __name__ == "__main__":
    test_stage_registry_has_all_10_stages()
    print("PASS: test_stage_registry_has_all_10_stages")
    test_app_and_all_10_stages_render_without_exception()
    print(
        "PASS: test_app_and_all_10_stages_render_without_exception "
        "(app.py + 10 stages + 7 legacy views)"
    )
