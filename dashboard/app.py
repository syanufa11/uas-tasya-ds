"""Entry point. Run: streamlit run dashboard/app.py"""

import html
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
    page_title="Analisis Pola Tidur dan Aktivitas Fisik Menggunakan Data Samsung Health",
    page_icon=str(FAVICON_PATH) if FAVICON_PATH.is_file() else ":material/bedtime:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from common import sidebar_controls  # noqa: E402
from components import (  # noqa: E402
    NavItem,
    build_sidebar_navigation,
    show_page_skeleton_on_transition,
)
from local_storage import (  # noqa: E402
    hydrate_preferences_from_local_storage,
    persist_preferences_to_local_storage,
)
from theme import inject_global_styles  # noqa: E402
from views import overview, research_pages  # noqa: E402


def _configure_brand_logo() -> None:
    """Render theme-aware Sleep Insights brand logo in the sidebar header."""
    theme_type = getattr(getattr(st.context, "theme", None), "type", None)
    full_logo = LOGO_DARK_PATH if theme_type == "dark" else LOGO_LIGHT_PATH
    if full_logo.is_file() and LOGO_MARK_PATH.is_file():
        st.logo(str(full_logo), icon_image=str(LOGO_MARK_PATH), size="large")


hydrate_preferences_from_local_storage()

data_model_items = [
    NavItem(
        "Data & Kualitas Dataset",
        "data-quality",
        ":material/database:",
        research_pages.render_data_quality_page,
    ),
    NavItem(
        "Benchmark Model & Kesimpulan",
        "modeling-conclusions",
        ":material/science:",
        research_pages.render_modeling_conclusions_page,
    ),
    NavItem(
        "10 Tahap Data Science",
        "ten-stages",
        ":material/map:",
        research_pages.render_ten_stages_page,
    ),
]

_SECTION_ITEMS = {
    "Ringkasan Penelitian": [
        NavItem(
            "Ringkasan & Temuan Utama",
            "overview",
            ":material/dashboard:",
            overview.render,
            default=True,
        ),
    ],
    "Hasil Analisis Pola": [
        NavItem(
            "Pola & Konsistensi Tidur",
            "sleep-patterns",
            ":material/bedtime:",
            research_pages.render_sleep_page,
        ),
        NavItem(
            "Pola Aktivitas Fisik",
            "physical-activity",
            ":material/directions_walk:",
            research_pages.render_activity_page,
        ),
        NavItem(
            "Hubungan Aktivitas & Tidur",
            "relationship",
            ":material/scatter_plot:",
            research_pages.render_relationship_page,
        ),
    ],
    "Data, Model & Kesimpulan": data_model_items,
}
_SECTION_BY_URL = {
    item.url_path: section_name
    for section_name, items in _SECTION_ITEMS.items()
    for item in items
}
nav_sections = build_sidebar_navigation(_SECTION_ITEMS)

_configure_brand_logo()
selected = st.navigation(nav_sections, position="sidebar")
inject_global_styles()

_current_section = _SECTION_BY_URL.get(selected.url_path, "")
_section_crumb = (
    f'<span class="si-server360-breadcrumb-root">{html.escape(_current_section)}</span>'
    '<span class="si-server360-breadcrumb-separator" aria-hidden="true">/</span>'
    if _current_section
    else ""
)

_is_stage_detail = (
    selected.url_path == "ten-stages"
    and isinstance(st.session_state.get("ten_stages_open_detail"), int)
)
_title_crumb = (
    f'<a href="/ten-stages" target="_self" style="color:inherit;text-decoration:none;font-weight:600;">{html.escape(selected.title)}</a>'
    if _is_stage_detail
    else f"<strong>{html.escape(selected.title)}</strong>"
)

st.html(
    f"""
    <div class="si-server360-topbar" role="banner" aria-label="Baris informasi workspace">
      <div class="si-server360-breadcrumb">
        <span class="si-server360-breadcrumb-root">Sleep Insights</span>
        <span class="si-server360-breadcrumb-separator" aria-hidden="true">/</span>
        {_section_crumb}
        {_title_crumb}
      </div>
      <div class="si-server360-status" aria-label="Status dataset aktif">
        <span class="si-server360-status-dot" aria-hidden="true"></span>
        <span>Dataset aktif</span>
      </div>
    </div>
    """
)

sidebar_controls()
if st.session_state.pop("data_just_refreshed", False):
    st.toast("Dataset diperbarui otomatis — statistik & grafik disegarkan.", icon=":material/sync:")
show_page_skeleton_on_transition(selected.url_path)
selected.run()
persist_preferences_to_local_storage()
