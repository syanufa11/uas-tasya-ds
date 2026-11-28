"""Entry point. Run: streamlit run dashboard/app.py"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

from icons import data_uri  # noqa: E402

st.set_page_config(
    page_title="Analisis Pola Tidur dan Aktivitas Fisik Menggunakan Data Samsung Health",
    page_icon=data_uri("moon", favicon=True),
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

nav_sections = {
    "Analisis utama": [
        st.Page(
            overview.render,
            title="Overview",
            icon=":material/dashboard:",
            url_path="overview",
            default=True,
        ),
        st.Page(
            sleep.render,
            title="Sleep Analytics",
            icon=":material/bedtime:",
            url_path="sleep",
        ),
        st.Page(
            activity.render,
            title="Physical Activity",
            icon=":material/directions_walk:",
            url_path="activity",
        ),
        st.Page(
            relationship.render,
            title="Sleep & Activity Relationship",
            icon=":material/monitoring:",
            url_path="relationship",
        ),
    ],
    "Kualitas & metodologi": [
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

selected = st.navigation(nav_sections, position="sidebar")
inject_motion_styles()
sidebar_controls()
if st.session_state.pop("data_just_refreshed", False):
    st.toast("Dataset diperbarui otomatis — statistik & grafik disegarkan.", icon=":material/sync:")
selected.run()
