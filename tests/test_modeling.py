"""Synthetic-only safety, temporal boundaries and untrained model specifications."""

import sys
from pathlib import Path

import pandas as pd
import pytest

from src.modeling.models import model_specs
from src.modeling.readiness import audit_candidate, load_candidate, require_ready


@pytest.fixture
def candidate(tmp_path):
    """Synthetic data deliberately crossing Jakarta midnight; not research results."""
    path = tmp_path / "synthetic.csv"
    pd.DataFrame(
        {
            "date": ["01/01/2026", "02/01/2026", "03/01/2026"],
            "sleep_start_local": [
                "2026-01-01T01:00:00+07:00",
                "2026-01-02T23:00:00+07:00",
                None,
            ],
            "sleep_end_local": [
                "2026-01-01T08:00:00+07:00",
                "2026-01-03T06:00:00+07:00",
                None,
            ],
            "sleep_duration_minutes": [420, 420, None],
            "step_count": [1000, 2000, 3000],
            "active_time_minutes": [10, 20, 30],
            "day_of_week": [3, 4, 5],
            "is_weekend": [0, 0, 1],
        }
    ).to_csv(path, index=False)
    return path


def test_readiness_fails_closed_even_with_complete_measurements(candidate):
    audit = audit_candidate(load_candidate(candidate))
    assert audit["status"] == "BLOCKED"
    assert audit["effective_training_samples"] == 0
    assert any("Tanggal bangun" in reason for reason in audit["blockers"])
    with pytest.raises(ValueError, match="Training disabled"):
        require_ready(audit)


def test_retrospective_lookup_uses_utc_start_not_wake_date(candidate):
    from src.modeling.readiness import retrospective_pairs

    frame = load_candidate(candidate)
    pairs = retrospective_pairs(frame)
    assert pairs.activity_date.iloc[0] == pd.Timestamp("2025-12-30")
    assert pd.isna(pairs.step_count.iloc[0])  # Missing date is never shifted/backfilled.
    assert pairs.step_count.iloc[1] == 1000
    assert (pairs.activity_end_candidate <= pairs.sleep_start_local).all()


def test_naive_timestamps_rejected(candidate):
    frame = pd.read_csv(candidate)
    frame["sleep_start_local"] = frame.sleep_start_local.str.replace("+07:00", "", regex=False)
    frame.to_csv(candidate, index=False)
    with pytest.raises(ValueError, match="explicitly use"):
        load_candidate(candidate)


def test_iso_timestamp_fractional_seconds_are_supported(candidate):
    frame = pd.read_csv(candidate)
    frame.loc[1, "sleep_start_local"] = "2026-01-02T23:00:00.580000+07:00"
    frame.to_csv(candidate, index=False)
    parsed = load_candidate(candidate)
    assert parsed.sleep_start_local.iloc[1].microsecond == 580000


def test_models_have_no_fitted_state_and_preprocessing_is_in_pipeline():
    specs = model_specs()
    assert set(specs) == {"DummyRegressor", "LinearRegression", "RandomForestRegressor"}
    for pipeline in specs.values():
        assert "imputer" in pipeline.named_steps
        assert not hasattr(pipeline.named_steps["imputer"], "statistics_")
    assert "scaler" in specs["LinearRegression"].named_steps


_MODEL_UPLOAD_SETUP = """\
import hashlib
import pandas as pd
import streamlit as st

_dates = pd.date_range("2025-10-01", periods=35, freq="D")
_csv = pd.DataFrame({
    "date": _dates.strftime("%d/%m/%Y"),
    "sleep_duration_minutes": [400 + (i % 7) * 15 for i in range(35)],
    "sleep_interval_minutes": [430 + (i % 7) * 15 for i in range(35)],
    "bedtime_hour": [23.0 + (i % 3) * 0.25 for i in range(35)],
    "wake_hour": [6.5 + (i % 3) * 0.25 for i in range(35)],
    "step_count": [4500 + i * 120 for i in range(35)],
    "active_time_minutes": [35 + (i % 6) * 5 for i in range(35)],
    "secondary_sleep_session_count": [0] * 35,
    "is_weekend": (_dates.dayofweek >= 5).astype(int),
}).to_csv(index=False).encode("utf-8")
st.session_state["uploaded_csv_bytes"] = _csv
st.session_state["uploaded_csv_name"] = "synthetic_model.csv"
st.session_state["uploaded_csv_hash"] = hashlib.sha256(_csv).hexdigest()[:16]
st.session_state["uploaded_csv_from_storage"] = True
"""


def test_public_model_page_renders_metrics_and_charts():
    from streamlit.testing.v1 import AppTest

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "dashboard"))
    script = (
        _MODEL_UPLOAD_SETUP
        + "import views.stages as stages\n"
        + "from views.research_pages import render_modeling_conclusions_page\n"
        + "orig_loader = stages._load_model_results\n"
        + "_synthetic_results = {\n"
        + "    'train_samples': 28,\n"
        + "    'test_samples': 7,\n"
        + "    'train_date_range': ['2025-10-01', '2025-10-28'],\n"
        + "    'test_date_range': ['2025-10-29', '2025-11-04'],\n"
        + "    'metrics': [\n"
        + "        {'Model': 'DummyRegressor (Baseline Median)', 'Train MAE (menit)': 80.0,\n"
        + "         'Test MAE (menit)': 75.0, 'Test RMSE (menit)': 90.0, 'Test R2': -0.02},\n"
        + "        {'Model': 'LinearRegression', 'Train MAE (menit)': 78.0,\n"
        + "         'Test MAE (menit)': 72.0, 'Test RMSE (menit)': 86.0, 'Test R2': 0.08},\n"
        + "        {'Model': 'RandomForestRegressor', 'Train MAE (menit)': 62.0,\n"
        + "         'Test MAE (menit)': 73.5, 'Test RMSE (menit)': 89.0, 'Test R2': 0.01},\n"
        + "    ],\n"
        + "}\n"
        + "try:\n"
        + "    stages._load_model_results = lambda: _synthetic_results\n"
        + "    render_modeling_conclusions_page()\n"
        + "finally:\n"
        + "    stages._load_model_results = orig_loader\n"
    )
    at = AppTest.from_string(script)
    at.run(timeout=30)
    assert not at.exception
    tables = at.table or at.dataframe
    assert len(tables) == 1
    table_text = tables[0].value.to_string()
    assert "LinearRegression" in table_text
    assert "RandomForestRegressor" in table_text
    assert len(at.get("vega_lite_chart")) >= 3


def test_public_model_page_renders_with_missing_private_results():
    from streamlit.testing.v1 import AppTest

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "dashboard"))
    script_with_missing_results = (
        _MODEL_UPLOAD_SETUP
        + "import views.stages as stages\n"
        + "from views.research_pages import render_modeling_conclusions_page\n"
        + "orig_loader = stages._load_model_results\n"
        + "try:\n"
        + "    stages._load_model_results = lambda: {}\n"
        + "    render_modeling_conclusions_page()\n"
        + "finally:\n"
        + "    stages._load_model_results = orig_loader\n"
    )
    at = AppTest.from_string(script_with_missing_results)
    at.run(timeout=30)
    assert not at.exception

    # Without any active dataset, page shows a clean empty-state prompt.
    script_without_data = (
        "import common\n"
        "from views.research_pages import render_modeling_conclusions_page\n"
        "orig_active = common.has_active_real_data\n"
        "try:\n"
        "    common.has_active_real_data = lambda: False\n"
        "    render_modeling_conclusions_page()\n"
        "finally:\n"
        "    common.has_active_real_data = orig_active\n"
    )
    empty_at = AppTest.from_string(script_without_data)
    empty_at.run(timeout=30)
    assert not empty_at.exception
    assert not (empty_at.table or empty_at.dataframe)


def test_private_model_report_forbidden_in_git():
    from scripts.check_privacy import find_forbidden_paths

    assert find_forbidden_paths(["reports/model_evaluation.md"])


def test_public_notebook_has_unique_cells_and_no_outputs():
    import ast

    import nbformat

    root = Path(__file__).resolve().parents[1]
    notebook = nbformat.read(root / "notebooks/samsung_health_modeling.ipynb", as_version=4)
    nbformat.validate(notebook)
    assert len({cell.id for cell in notebook.cells}) == len(notebook.cells)
    estimator_calls = {
        node.func.attr
        for cell in notebook.cells
        if cell.cell_type == "code"
        for node in ast.walk(ast.parse(cell.source))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    }
    assert not estimator_calls.intersection({"fit", "predict"})
    for cell in notebook.cells:
        if cell.cell_type == "code":
            assert cell.execution_count is None
            assert not cell.outputs
            compile(cell.source, "notebook", "exec")
