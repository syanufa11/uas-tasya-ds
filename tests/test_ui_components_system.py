"""Tests for the Global Reusable UI Component System, design tokens, and UI Playground."""

from __future__ import annotations

import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
DASHBOARD_DIR = ROOT / "dashboard"
if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))


def test_theme_tokens_and_global_css() -> None:
    """Verify design tokens and generated CSS contain expected light/dark and motion tokens."""
    from theme import (
        BRAND_PALETTE,
        DARK_COLORS,
        GLOBAL_CSS,
        LIGHT_COLORS,
        MOTION,
        RADIUS,
        SHADOWS,
        SIZING,
        SPACING,
        TYPOGRAPHY,
        get_color_tokens,
    )

    assert LIGHT_COLORS.background == "#FAFAFA"
    assert DARK_COLORS.background == "#09090B"
    assert get_color_tokens("light") == LIGHT_COLORS
    assert get_color_tokens("dark") == DARK_COLORS
    assert BRAND_PALETTE["indigo"] == "#6366F1"
    assert "IBM Plex Sans" in TYPOGRAPHY.font_sans
    assert SPACING.md == "0.75rem"
    assert RADIUS.lg == "0.75rem"
    assert SHADOWS.md
    assert SIZING.kpi_min_col_width == 215
    assert MOTION.fast == "160ms"
    assert "--si-motion-fast" in GLOBAL_CSS
    assert ".si-skeleton" in GLOBAL_CSS
    assert ".si-avatar" in GLOBAL_CSS
    assert "width: 300px" in GLOBAL_CSS
    assert "min-height: 73px" in GLOBAL_CSS
    assert "border-radius: 15px" in GLOBAL_CSS
    assert "88dvw" in GLOBAL_CSS
    assert "si-server360-topbar" in GLOBAL_CSS
    assert "si-server360-status-dot" in GLOBAL_CSS
    assert "prefers-reduced-motion: reduce" in GLOBAL_CSS


def test_global_components_exports_and_no_circular_imports() -> None:
    """Verify all global component categories import cleanly and facades remain compatible."""
    import charts
    import components
    import ui_components

    expected_exports = [
        # Basic
        "render_badge",
        "render_badge_group",
        "render_button",
        "render_icon_button",
        "render_download_button",
        "render_divider",
        "render_tooltip",
        "render_avatar",
        "render_loading",
        "render_skeleton",
        "render_empty_state",
        "render_error_state",
        "render_alert",
        # Inputs
        "render_search",
        "render_text_input",
        "render_select",
        "render_multi_select",
        "render_date_picker",
        "render_date_range",
        "render_checkbox",
        "render_radio",
        "render_toggle",
        "render_slider",
        "render_filter_control",
        "render_clear_filter_button",
        # Navigation
        "render_tabs",
        "render_breadcrumb",
        "render_pagination",
        "render_nav_group",
        "render_active_nav_indicator",
        "build_sidebar_navigation",
        # Layout & Cards
        "render_page_header",
        "render_page_container",
        "render_section_header",
        "render_content_panel",
        "render_grid",
        "render_two_column",
        "render_expandable_panel",
        "render_card",
        "render_kpi_card",
        "render_kpi_grid",
        "render_statistics_card",
        "render_trend_cards",
        "render_insight_card",
        "render_chart_card",
        "render_info_card",
        # Charts
        "ChartConfig",
        "apply_chart_theme",
        "render_line_chart",
        "render_bar_chart",
        "render_area_chart",
        "render_histogram",
        "render_box_plot",
        "render_scatter_plot",
        "render_heatmap",
        "render_chart_header",
        "render_chart_empty_state",
        # Data Display
        "render_data_table",
        "render_data_explorer",
        "render_metric_summary",
        "render_statistical_summary",
        "render_data_info_panel",
        "render_insight_panel",
        "render_data_period_indicator",
        "render_last_updated_indicator",
    ]
    for name in expected_exports:
        assert hasattr(components, name), f"Missing export in components: {name}"
        assert hasattr(ui_components, name), f"Missing facade export in ui_components: {name}"

    assert ui_components.resolve_badge_color("success") == "green"
    assert ui_components.resolve_badge_color("danger") == "red"
    assert ui_components.resolve_badge_color("warning") == "orange"
    assert (
        charts.CHART_FONT == components.ChartConfig().hovermode
        or "IBM Plex Sans" in charts.CHART_FONT
    )


def test_ui_playground_renders_without_exceptions() -> None:
    """Smoke test UI Playground across its primary tabs using Streamlit AppTest."""
    script = f"""
import sys
sys.path.insert(0, r"{DASHBOARD_DIR}")
from theme import inject_global_styles
from views import ui_playground
inject_global_styles()
ui_playground.render()
"""
    at = AppTest.from_string(script)
    at.run(timeout=30)
    assert not at.exception, f"UI Playground raised exception: {at.exception}"
    assert len(at.title) >= 1
