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
    page_title="Sleep Insights — Analisis Pola Tidur & Aktivitas Fisik",
    page_icon=str(FAVICON_PATH) if FAVICON_PATH.is_file() else ":material/bedtime:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from common import sidebar_controls  # noqa: E402
from components import NavItem, build_sidebar_navigation  # noqa: E402
from local_storage import (  # noqa: E402
    hydrate_preferences_from_local_storage,
    persist_preferences_to_local_storage,
)
from theme import inject_global_styles  # noqa: E402
from version import render_app_footer  # noqa: E402
from views import overview, stages, ui_playground  # noqa: E402


def _configure_brand_logo() -> None:
    """Render theme-aware Sleep Insights brand logo in the sidebar header."""
    theme_type = getattr(getattr(st.context, "theme", None), "type", None)
    full_logo = LOGO_DARK_PATH if theme_type == "dark" else LOGO_LIGHT_PATH
    if full_logo.is_file() and LOGO_MARK_PATH.is_file():
        st.logo(str(full_logo), icon_image=str(LOGO_MARK_PATH), size="large")


hydrate_preferences_from_local_storage()

_dev_mode = bool(
    st.session_state.get("dev_ui_playground", False)
    or st.query_params.get("dev") == "1"
)

eval_items = [
    NavItem("8. Menentukan Label Data", "stage-8", ":material/label:", stages.render_stage_8),
    NavItem("9. Membangun Model", "stage-9", ":material/model_training:", stages.render_stage_9),
    NavItem(
        "10. Mengevaluasi Hasil Pemodelan",
        "stage-10",
        ":material/science:",
        stages.render_stage_10,
    ),
]
if _dev_mode:
    eval_items.append(
        NavItem("UI Playground", "ui-playground", ":material/widgets:", ui_playground.render)
    )

nav_sections = build_sidebar_navigation(
    {
        "Ringkasan Eksekutif": [
            NavItem(
                "Ringkasan & Peta 10 Tahap",
                "overview",
                ":material/dashboard:",
                overview.render,
                default=True,
            ),
        ],
        "Tahap 1–2: Bisnis & Data": [
            NavItem(
                "1. Business Understanding",
                "stage-1",
                ":material/business_center:",
                stages.render_stage_1,
            ),
            NavItem(
                "2. Mengumpulkan Data",
                "stage-2",
                ":material/cloud_download:",
                stages.render_stage_2,
            ),
        ],
        "Tahap 3–4: Telaah & Validasi": [
            NavItem(
                "3. Menelaah Data",
                "stage-3",
                ":material/analytics:",
                stages.render_stage_3,
            ),
            NavItem(
                "4. Memvalidasi Data",
                "stage-4",
                ":material/verified_user:",
                stages.render_stage_4,
            ),
        ],
        "Tahap 5–7: Persiapan & Konstruksi": [
            NavItem(
                "5. Menentukan Objek Data",
                "stage-5",
                ":material/filter_alt:",
                stages.render_stage_5,
            ),
            NavItem(
                "6. Membersihkan Data",
                "stage-6",
                ":material/cleaning_services:",
                stages.render_stage_6,
            ),
            NavItem(
                "7. Mengkonstruksi Data",
                "stage-7",
                ":material/build:",
                stages.render_stage_7,
            ),
        ],
        "Tahap 8–10: Label, Model & Evaluasi": eval_items,
    }
)

_configure_brand_logo()
selected = st.navigation(nav_sections, position="sidebar")
inject_global_styles()
sidebar_controls()
if st.session_state.pop("data_just_refreshed", False):
    st.toast("Dataset diperbarui otomatis — statistik & grafik disegarkan.", icon=":material/sync:")
selected.run()
persist_preferences_to_local_storage()
render_app_footer()
