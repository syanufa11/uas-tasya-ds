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
    page_title="Sleep Insights — Samsung Health Analytics",
    page_icon=str(FAVICON_PATH) if FAVICON_PATH.is_file() else ":material/bedtime:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from common import sidebar_controls  # noqa: E402
from ui_components import inject_motion_styles  # noqa: E402
from views import (  # noqa: E402
    activity,
    methodology,
    model_evaluation,
    overview,
    quality,
    relationship,
    sleep,
)


def _configure_brand_logo() -> None:
    """Render theme-aware Sleep Insights brand logo in the sidebar header."""
    theme_type = getattr(getattr(st.context, "theme", None), "type", "dark")
    full_logo = LOGO_LIGHT_PATH if theme_type == "light" else LOGO_DARK_PATH
    if full_logo.is_file() and LOGO_MARK_PATH.is_file():
        st.logo(str(full_logo), icon_image=str(LOGO_MARK_PATH), size="large")


nav_sections = {
    "Overview": [
        st.Page(
            overview.render,
            title="Dashboard",
            icon=":material/dashboard:",
            url_path="overview",
            default=True,
        ),
    ],
    "Sleep Analytics": [
        st.Page(
            sleep.render,
            title="Sleep Overview & Patterns",
            icon=":material/bedtime:",
            url_path="sleep",
        ),
    ],
    "Physical Activity": [
        st.Page(
            activity.render,
            title="Activity Overview",
            icon=":material/directions_walk:",
            url_path="activity",
        ),
    ],
    "Data Insights": [
        st.Page(
            relationship.render,
            title="Sleep vs Activity",
            icon=":material/monitoring:",
            url_path="relationship",
        ),
    ],
    "System & Research": [
        st.Page(
            quality.render,
            title="Data Quality",
            icon=":material/verified_user:",
            url_path="quality",
        ),
        st.Page(
            model_evaluation.render,
            title="Model Evaluation",
            icon=":material/science:",
            url_path="model-evaluation",
        ),
        st.Page(
            methodology.render,
            title="Methodology",
            icon=":material/menu_book:",
            url_path="methodology",
        ),
    ],
}

_configure_brand_logo()
selected = st.navigation(nav_sections, position="sidebar")
inject_motion_styles()
sidebar_controls()
if st.session_state.pop("data_just_refreshed", False):
    st.toast("Dataset diperbarui otomatis — statistik & grafik disegarkan.", icon=":material/sync:")
selected.run()
