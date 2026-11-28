"""Entry point. Run: streamlit run dashboard/app.py"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

BRAND_DIR = Path(__file__).parent / "assets" / "brand"
FAVICON_PATH = BRAND_DIR / "favicon.svg"
LOGO_MARK_PATH = BRAND_DIR / "logo_mark.svg"
LOGO_LIGHT_PATH = BRAND_DIR / "logo_full_light.svg"
LOGO_DARK_PATH = BRAND_DIR / "logo_full_dark.svg"

st.set_page_config(
    page_title="Sleep Insights — Sleep & Physical Activity Analytics",
    page_icon=str(FAVICON_PATH) if FAVICON_PATH.is_file() else ":material/bedtime:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from common import sidebar_controls  # noqa: E402
from components import NavItem, build_sidebar_navigation  # noqa: E402
from theme import inject_global_styles  # noqa: E402
from views import (  # noqa: E402
    activity,
    methodology,
    model_evaluation,
    overview,
    quality,
    relationship,
    sleep,
    ui_playground,
)


def _configure_brand_logo() -> None:
    """Render theme-aware Sleep Insights brand logo in the sidebar header."""
    theme_type = getattr(getattr(st.context, "theme", None), "type", None)
    full_logo = LOGO_DARK_PATH if theme_type == "dark" else LOGO_LIGHT_PATH
    if full_logo.is_file() and LOGO_MARK_PATH.is_file():
        st.logo(str(full_logo), icon_image=str(LOGO_MARK_PATH), size="large")


_dev_mode = bool(
    st.session_state.get("dev_ui_playground", False)
    or st.query_params.get("dev") == "1"
)

system_items = [
    NavItem("Data Quality", "quality", ":material/verified_user:", quality.render),
    NavItem("Model Evaluation", "model-evaluation", ":material/science:", model_evaluation.render),
    NavItem("Methodology", "methodology", ":material/menu_book:", methodology.render),
]
if _dev_mode:
    system_items.append(
        NavItem("UI Playground", "ui-playground", ":material/widgets:", ui_playground.render)
    )

nav_sections = build_sidebar_navigation(
    {
        "Overview": [
            NavItem("Dashboard", "overview", ":material/dashboard:", overview.render, default=True),
        ],
        "Sleep Analytics": [
            NavItem("Sleep Overview & Patterns", "sleep", ":material/bedtime:", sleep.render),
        ],
        "Physical Activity": [
            NavItem("Activity Overview", "activity", ":material/directions_walk:", activity.render),
        ],
        "Data Insights": [
            NavItem(
                "Sleep vs Activity",
                "relationship",
                ":material/monitoring:",
                relationship.render,
            ),
        ],
        "System & Research": system_items,
    }
)

_configure_brand_logo()
selected = st.navigation(nav_sections, position="sidebar")
inject_global_styles()
sidebar_controls()
if st.session_state.pop("data_just_refreshed", False):
    st.toast("Dataset diperbarui otomatis — statistik & grafik disegarkan.", icon=":material/sync:")
selected.run()
