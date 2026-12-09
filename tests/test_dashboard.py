"""Unit and smoke tests for the Streamlit dashboard (synthetic demo mode)."""

import sys
import tomllib
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "dashboard") not in sys.path:
    sys.path.insert(0, str(ROOT / "dashboard"))

import common  # noqa: E402
import ui_components  # noqa: E402


def test_streamlit_configs_are_valid_toml() -> None:
    """Verify root and dashboard Streamlit configs parse cleanly."""
    for rel_path in (".streamlit/config.toml", "dashboard/.streamlit/config.toml"):
        cfg_path = ROOT / rel_path
        assert cfg_path.is_file(), f"Missing config: {rel_path}"
        parsed = tomllib.loads(cfg_path.read_text(encoding="utf-8"))
        assert "theme" in parsed


def test_requirements_files_include_core_dependencies() -> None:
    """Verify root and dashboard requirements include required packages."""
    for rel_path in ("requirements.txt", "requirements/modeling.txt"):
        req_path = ROOT / rel_path
        assert req_path.is_file(), f"Missing requirements file: {rel_path}"
        content = req_path.read_text(encoding="utf-8").lower()
        required = (
            ("fastapi", "pandas", "numpy")
            if rel_path == "requirements.txt"
            else ("scikit-learn", "nbformat", "nbclient")
        )
        for pkg in required:
            assert pkg in content, f"{pkg} missing in {rel_path}"


def test_research_dataset_loads_with_expected_schema_and_label() -> None:
    """Verify research dataset loader produces bounded data and explicit provenance label."""
    assert "PENELITIAN FINAL" in common.RESEARCH_LABEL.upper()
    assert "COMPLETED" in common.RESEARCH_LABEL.upper()

    df1 = common.load_research_dataset()
    df2 = common.load_research_dataset()
    pd.testing.assert_frame_equal(df1, df2)

    expected_cols = {
        "date",
        "bed_hour",
        "duration_h",
        "wake_hour",
        "step_count",
        "active_min",
        "weekday",
        "is_weekend",
    }
    assert expected_cols.issubset(df1.columns)
    if common.has_active_real_data():
        assert len(df1) > 0
        valid_dur = df1["duration_h"].dropna()
        assert (valid_dur > 0).all() and (valid_dur <= 24.0).all()
    else:
        assert df1.empty


def test_theme_config_supports_dark_and_light_modes() -> None:
    """Verify native Streamlit AdminCN / shadcn-inspired theme tokens for both modes."""
    assert common.PALETTE["navy"] == "#20202A"
    assert common.PALETTE["indigo"] == "#4e37b2"
    assert common.PALETTE["cyan"] == "#0088b3"
    config = tomllib.loads((ROOT / ".streamlit/config.toml").read_text(encoding="utf-8"))
    assert config["theme"]["light"]["backgroundColor"] == "#fafbfe"
    assert config["theme"]["dark"]["backgroundColor"] == "#fafbfe"
    assert config["theme"]["showWidgetBorder"] is True
    assert config["theme"]["showSidebarBorder"] is True


def test_tailwind_skill_structure_present() -> None:
    """Verify tailwind-4-docs skill is installed with required metadata and references."""
    skill_dir = ROOT / ".github" / "skills" / "tailwind-4-docs"
    assert (skill_dir / "SKILL.md").is_file()
    assert (skill_dir / "LICENSE.md").is_file()
    assert (skill_dir / "references" / "engineering-playbook.md").is_file()
    assert (skill_dir / "references" / "gotchas.md").is_file()
    assert (skill_dir / "scripts" / "sync_tailwind_docs.py").is_file()


def test_dashboard_app_runs_without_private_data() -> None:
    """Smoke test that dashboard/app.py renders without exceptions in demo mode."""
    app_path = ROOT / "dashboard" / "app.py"
    at = AppTest.from_file(str(app_path))
    at.run(timeout=30)
    assert not at.exception, f"App raised exception: {at.exception}"
    assert len(at.title) >= 1


def test_motion_styles_include_reduced_motion_and_tokens() -> None:
    """Verify motion micro-interaction CSS defines timing tokens and reduced-motion override."""
    css = ui_components.MOTION_CSS
    assert "--si-motion-fast" in css
    assert "--si-motion-ease" in css
    assert "prefers-reduced-motion: reduce" in css
    assert "scroll-behavior: smooth" in css
