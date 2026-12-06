"""Meaningful public-demo regression checks, independent of private data."""

import logging
import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.samsung_health.dashboard_data import (
    association,
    demo_dataset,
    filter_period,
    quality_checks,
    validate_dataset,
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dashboard"))


def test_stable_filters_and_schema():
    frame = demo_dataset()
    validate_dataset(frame)
    selected = filter_period(frame, "2000-01-05", "2000-01-20", "Akhir pekan")
    assert not selected.empty
    assert selected.date.between("2000-01-05", "2000-01-20").all()
    assert selected.is_weekend.all()
    pd.testing.assert_frame_equal(selected, frame.loc[selected.index])
    with pytest.raises(ValueError):
        validate_dataset(frame.drop(columns="active_min"))


def test_quality_is_computed_and_correlation_handles_insufficient_data():
    frame = demo_dataset()
    assert quality_checks(frame).Temuan.sum() == 0
    frame.loc[0, "duration_h"] = float("nan")
    frame.loc[1, "step_count"] = -1
    assert quality_checks(frame).Temuan.sum() == 2
    assert association(frame.iloc[:2], "step_count")[1] is None
    constant = frame.assign(step_count=1)
    assert association(constant, "step_count")[1] is None
    linear = pd.DataFrame({"step_count": [1, 2, 3], "duration_h": [2, 4, 6]})
    assert association(linear, "step_count") == (3, 1.0)


def test_filter_control_preserves_preloaded_value_without_default_warning(caplog):
    source = (
        "import streamlit as st\n"
        "st.session_state['period_preset'] = 'Seluruh Dataset'\n"
        "from components import render_filter_control\n"
        "render_filter_control('Cakupan periode', ['Periode Utama', 'Seluruh Dataset'], "
        "default='Periode Utama', key='period_preset')\n"
    )
    caplog.set_level(logging.WARNING)
    at = AppTest.from_string(source).run()

    assert not at.exception
    assert at.segmented_control(key="period_preset").value == "Seluruh Dataset"
    assert not any(
        "created with a default value but also had its value set via the Session State API"
        in record.getMessage()
        for record in caplog.records
    )


_SEED_UPLOAD_SETUP = """\
import hashlib
import pandas as pd
import streamlit as st

_dates = pd.date_range("2025-10-01", periods=30, freq="D")
_csv = pd.DataFrame({
    "date": _dates.strftime("%d/%m/%Y"),
    "sleep_duration_minutes": [420 + (i % 5) * 15 for i in range(30)],
    "sleep_interval_minutes": [450 + (i % 5) * 15 for i in range(30)],
    "bedtime_hour": [23.0 + (i % 3) * 0.25 for i in range(30)],
    "wake_hour": [6.5 + (i % 3) * 0.25 for i in range(30)],
    "step_count": [5000 + i * 150 for i in range(30)],
    "active_time_minutes": [40 + (i % 6) * 5 for i in range(30)],
    "secondary_sleep_session_count": [0] * 30,
    "is_weekend": (_dates.dayofweek >= 5).astype(int),
}).to_csv(index=False).encode("utf-8")
st.session_state["uploaded_csv_bytes"] = _csv
st.session_state["uploaded_csv_name"] = "synthetic_test.csv"
st.session_state["uploaded_csv_hash"] = hashlib.sha256(_csv).hexdigest()[:16]
st.session_state["uploaded_csv_from_storage"] = True
"""


_PAGE_RENDERERS = {
    "overview": ("from views import overview", "overview.render()"),
    "sleep": ("from views import research_pages", "research_pages.render_sleep_page()"),
    "activity": ("from views import research_pages", "research_pages.render_activity_page()"),
    "relationship": (
        "from views import research_pages",
        "research_pages.render_relationship_page()",
    ),
    "data_quality": (
        "from views import research_pages",
        "research_pages.render_data_quality_page()",
    ),
    "modeling_conclusions": (
        "from views import research_pages",
        "research_pages.render_modeling_conclusions_page()",
    ),
    "ten_stages": (
        "from views import research_pages",
        "research_pages.render_ten_stages_page()",
    ),
}


@pytest.mark.parametrize("page", list(_PAGE_RENDERERS))
def test_all_pages_and_shared_filters(page):
    import_stmt, call_stmt = _PAGE_RENDERERS[page]
    source = (
        _SEED_UPLOAD_SETUP
        + "from common import sidebar_controls\n"
        + f"{import_stmt}\nsidebar_controls()\n{call_stmt}"
    )
    at = AppTest.from_string(source).run(timeout=30)
    assert not at.exception
    if page in {"overview", "sleep", "activity", "relationship"}:
        at.segmented_control(key="period_preset").set_value("Seluruh Dataset").run()
        at.segmented_control(key="day_type").set_value("Akhir pekan").run()
        assert not at.exception
    if page == "sleep":
        at.segmented_control(key="sleep_page_tab").set_value("Konsistensi & Tren Mingguan").run()
        assert not at.exception
    if page == "activity":
        at.segmented_control(key="activity_metric").set_value(
            "Waktu aktif (active_time_minutes)"
        ).run()
        assert not at.exception
    if page == "relationship":
        at.segmented_control(key="relationship_metric").set_value(
            "Waktu aktif (active_time_minutes)*"
        ).run()
        assert not at.exception


def test_empty_incomplete_and_error_states():
    source = (
        _SEED_UPLOAD_SETUP
        + "from common import sidebar_controls\nfrom views import overview\n"
    )
    at = AppTest.from_string(source + "sidebar_controls()\noverview.render()")
    at.run(timeout=30)
    # 2025-10-01 is a Wednesday (weekday) within the valid dataset range.
    weekday_date = pd.Timestamp("2025-10-01").date()
    at.date_input[0].set_value((weekday_date,)).run()
    assert not at.exception
    assert any("Lengkapi" in item.value for item in at.info)
    at.date_input[0].set_value((weekday_date, weekday_date))
    at.segmented_control(key="day_type").set_value("Akhir pekan").run()
    assert not at.exception
    assert any("tidak tersedia" in item.value for item in at.info)
    broken = AppTest.from_string(
        "import common\nimport pandas as pd\n"
        "original = common.load_research_dataset\n"
        "original_active = common.has_active_real_data\n"
        "try:\n"
        "    common.has_active_real_data = lambda: True\n"
        "    common.load_research_dataset = lambda: pd.DataFrame({'bad': [1]})\n"
        "    common.analysis_data()\n"
        "finally:\n"
        "    common.load_research_dataset = original\n"
        "    common.has_active_real_data = original_active\n"
    ).run()
    assert not broken.exception
    assert broken.error
