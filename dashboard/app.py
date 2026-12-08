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
    page_title="Sleep Insights | Pola Tidur & Aktivitas",
    page_icon=str(FAVICON_PATH) if FAVICON_PATH.is_file() else ":material/bedtime:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from common import has_active_real_data, sidebar_controls  # noqa: E402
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

_SECTION_ITEMS = {
    "Laporan Penelitian": [
        NavItem(
            "Ringkasan",
            "overview",
            ":material/dashboard:",
            overview.render,
            default=True,
        ),
        NavItem(
            "Hasil Analisis",
            "sleep-patterns",
            ":material/analytics:",
            research_pages.render_analysis_page,
        ),
        NavItem(
            "Data & Kesimpulan",
            "data-quality",
            ":material/menu_book:",
            research_pages.render_research_page,
        ),
    ]
}
nav_sections = build_sidebar_navigation(_SECTION_ITEMS)

_configure_brand_logo()
selected = st.navigation(nav_sections, position="sidebar")
inject_global_styles()

_title_crumb = f"<strong>{html.escape(selected.title)}</strong>"
_dataset_status = "Data siap" if has_active_real_data() else "Menunggu CSV"

st.html(
    f"""
    <div class="si-server360-topbar" role="banner" aria-label="Baris informasi workspace">
      <div class="si-server360-breadcrumb">
        <span class="si-server360-breadcrumb-root">Sleep Insights</span>
        <span class="si-server360-breadcrumb-separator" aria-hidden="true">/</span>
        {_title_crumb}
      </div>
      <div class="si-server360-status" aria-label="Status data: {_dataset_status}">
        <span class="si-server360-status-dot" aria-hidden="true"></span>
        <span>{_dataset_status}</span>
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
