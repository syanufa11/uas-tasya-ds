"""Synthetic-only safety, temporal boundaries and untrained model specifications."""

import json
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


def test_readiness_keeps_methodological_warnings_non_blocking(candidate):
    audit = audit_candidate(load_candidate(candidate))
    assert audit["status"] == "READY"
    assert audit["effective_training_samples"] == 2
    assert any("Tanggal bangun" in reason for reason in audit["warnings"])
    require_ready(audit)


def test_readiness_passes_on_valid_synthetic_dataset(tmp_path):
    path = tmp_path / "valid_synthetic.csv"
    pd.DataFrame(
        {
            "date": ["01/01/2026", "02/01/2026", "03/01/2026", "04/01/2026", "05/01/2026"],
            "sleep_start_local": [
                "2026-01-01T00:30:00+07:00",
                "2026-01-02T00:30:00+07:00",
                "2026-01-03T00:30:00+07:00",
                "2026-01-04T00:30:00+07:00",
                "2026-01-05T00:30:00+07:00",
            ],
            "sleep_end_local": [
                "2026-01-01T07:30:00+07:00",
                "2026-01-02T07:30:00+07:00",
                "2026-01-03T07:30:00+07:00",
                "2026-01-04T07:30:00+07:00",
                "2026-01-05T07:30:00+07:00",
            ],
            "sleep_duration_minutes": [420, 410, 430, 400, 440],
            "step_count": [1000, 2000, 3000, 2500, 1500],
            "active_time_minutes": [10, 20, 30, 25, 15],
            "day_of_week": [3, 4, 5, 6, 0],
            "is_weekend": [0, 0, 1, 1, 0],
        }
    ).to_csv(path, index=False)
    audit = audit_candidate(load_candidate(path))
    assert audit["status"] == "READY"
    assert audit["integrity_errors"] == []
    assert len(audit["data_limitations"]) == 4
    assert audit["effective_training_samples"] == 5
    assert audit["train_samples"] == 4
    assert audit["test_samples"] == 1
    require_ready(audit)


def test_diagnostics_write_ready_audit_and_completed_benchmark(tmp_path):
    from src.modeling.eda import write_diagnostics

    dates = pd.date_range("2026-01-01", periods=10)
    frame = pd.DataFrame(
        {
            "date": dates.strftime("%d/%m/%Y"),
            "sleep_start_local": [
                f"{date:%Y-%m-%d}T00:30:00+07:00" for date in dates
            ],
            "sleep_end_local": [
                f"{date:%Y-%m-%d}T07:30:00+07:00" for date in dates
            ],
            "sleep_duration_minutes": [400 + index * 3 for index in range(10)],
            "step_count": [1000 + index * 100 for index in range(10)],
            "active_time_minutes": [10 + index for index in range(10)],
            "day_of_week": dates.dayofweek,
            "is_weekend": [int(day >= 5) for day in dates.dayofweek],
        }
    )
    source = tmp_path / "synthetic.csv"
    frame.to_csv(source, index=False)
    output = tmp_path / "diagnostics"

    audit = write_diagnostics(source, output)

    results = json.loads((output / "model_results.json").read_text(encoding="utf-8"))
    assert audit["status"] == "READY"
    assert audit["effective_training_samples"] == 10
    assert audit["train_samples"] == 8
    assert audit["test_samples"] == 2
    assert results["status"] == "COMPLETED (Exploratory Chronological Benchmark)"
    assert results["train_samples"] == 8
    assert results["test_samples"] == 2


def test_readiness_rejects_zero_effective_samples(tmp_path):
    path = tmp_path / "unlabeled.csv"
    pd.DataFrame(
        {
            "date": ["01/01/2026", "02/01/2026"],
            "sleep_start_local": [None, None],
            "sleep_end_local": [None, None],
            "sleep_duration_minutes": [None, None],
            "step_count": [1000, 2000],
            "active_time_minutes": [10, 20],
            "day_of_week": [3, 4],
            "is_weekend": [0, 0],
        }
    ).to_csv(path, index=False)
    audit = audit_candidate(load_candidate(path))
    assert audit["status"] == "INVALID"
    assert audit["effective_training_samples"] == 0
    with pytest.raises(ValueError, match="Data integrity check failed"):
        require_ready(audit)


def test_readiness_rejects_missing_required_columns():
    audit = audit_candidate(pd.DataFrame())
    assert audit["status"] == "INVALID"
    assert any("Kolom wajib hilang" in reason for reason in audit["integrity_errors"])
    with pytest.raises(ValueError, match="Data integrity check failed"):
        require_ready(audit)


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("step_count", -1, "Nilai negatif"),
        ("active_time_minutes", float("inf"), "tak hingga"),
    ],
)
def test_readiness_rejects_negative_or_infinite_values(candidate, column, value, message):
    frame = load_candidate(candidate)
    frame[column] = frame[column].astype(float)
    frame.loc[0, column] = value
    audit = audit_candidate(frame)
    assert audit["status"] == "INVALID"
    assert any(message in reason for reason in audit["integrity_errors"])
    with pytest.raises(ValueError, match="Data integrity check failed"):
        require_ready(audit)


def test_readiness_rejects_duplicate_dates(candidate):
    frame = load_candidate(candidate)
    frame.loc[1, "date"] = frame.loc[0, "date"]
    audit = audit_candidate(frame)
    assert audit["status"] == "INVALID"
    assert audit["duplicate_dates"] == 1
    with pytest.raises(ValueError, match="Data integrity check failed"):
        require_ready(audit)


def test_require_ready_ignores_non_ready_label_without_hard_violations():
    require_ready(
        {
            "status": "BLOCKED",
            "effective_training_samples": 1,
            "integrity_errors": [],
        }
    )


def test_canonical_benchmark_matches_official_model_results():
    import json

    from src.modeling.models import run_chronological_benchmark

    root = Path(__file__).resolve().parents[1]
    csv_path = root / "data_processed" / "samsung_health_merged.csv"
    results_path = root / "reports" / "focused_analysis" / "model_results.json"
    if not csv_path.is_file() or not results_path.is_file():
        pytest.skip("Private canonical CSV or model_results.json not present")

    frame = load_candidate(csv_path)
    audit = audit_candidate(frame)
    require_ready(audit)
    assert audit["status"] == "READY"
    assert audit["effective_training_samples"] == 419
    assert audit["train_samples"] == 335
    assert audit["test_samples"] == 84

    benchmark = run_chronological_benchmark(frame)
    official = json.loads(results_path.read_text(encoding="utf-8"))
    assert benchmark["train_samples"] == official["train_samples"] == 335
    assert benchmark["test_samples"] == official["test_samples"] == 84
    assert benchmark["metrics"] == official["metrics"]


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


def test_benchmark_features_do_not_treat_missing_date_as_previous_day():
    from src.modeling.models import build_benchmark_features

    frame = pd.DataFrame(
        {
            "date": ["2026-01-01", "2026-01-03", "2026-01-04"],
            "sleep_duration_minutes": [400, 420, 440],
            "step_count": [100, 300, 400],
            "active_time_minutes": [10, 30, 40],
        }
    )

    featured = build_benchmark_features(frame)
    jan_3 = featured.loc[featured["date"] == pd.Timestamp("2026-01-03")].iloc[0]

    assert pd.isna(jan_3["prev_step_count"])
    assert jan_3["rolling_7d_steps"] == 100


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


def _synthetic_model_upload_frame() -> pd.DataFrame:
    """Return the same deterministic upload used by the dashboard AppTest."""
    dates = pd.date_range("2025-10-01", periods=35, freq="D")
    return pd.DataFrame(
        {
            "date": dates,
            "sleep_duration_minutes": [400 + (i % 7) * 15 for i in range(35)],
            "step_count": [4500 + i * 120 for i in range(35)],
            "active_time_minutes": [35 + (i % 6) * 5 for i in range(35)],
        }
    )


def test_public_model_page_renders_metrics_and_charts():
    from streamlit.testing.v1 import AppTest

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "dashboard"))
    script = (
        _MODEL_UPLOAD_SETUP
        + "from views.research_pages import render_modeling_conclusions_page\n"
        + "render_modeling_conclusions_page()\n"
    )
    at = AppTest.from_string(script)
    at.run(timeout=30)
    assert not at.exception
    tables = at.table or at.dataframe
    assert len(tables) == 1
    table_text = tables[0].value.to_string()
    assert "LinearRegression" in table_text
    assert "RandomForestRegressor" in table_text
    assert "DummyRegressor" in table_text
    assert len(at.get("vega_lite_chart")) >= 3

    from src.modeling.models import run_chronological_benchmark

    expected_metrics = pd.DataFrame(
        run_chronological_benchmark(_synthetic_model_upload_frame())["metrics"]
    )
    actual_metrics = tables[0].value.reset_index(drop=True)
    pd.testing.assert_frame_equal(
        actual_metrics[expected_metrics.columns],
        expected_metrics,
        check_dtype=False,
    )


def test_public_model_page_renders_conclusion_tab():
    from streamlit.testing.v1 import AppTest

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "dashboard"))
    script = (
        _MODEL_UPLOAD_SETUP
        + "import views.research_pages as research_pages\n"
        + 'st.session_state["modeling_conclusions_tab"] = "Kesimpulan"\n'
        + "def capture_insight(title, bullets, **kwargs):\n"
        + '    st.session_state["conclusion_bullets"] = list(bullets)\n'
        + "research_pages.render_insight_panel = capture_insight\n"
        + "research_pages.render_modeling_conclusions_page()\n"
    )
    at = AppTest.from_string(script)
    at.run(timeout=30)

    assert not at.exception
    assert "Galat rata-rata terkecil pada periode uji berasal dari" in at.session_state[
        "conclusion_bullets"
    ][1]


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


def test_public_model_page_does_not_fall_back_when_upload_is_too_small():
    from streamlit.testing.v1 import AppTest

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "dashboard"))
    source = """\
import hashlib
import pandas as pd
import streamlit as st

_dates = pd.date_range("2026-01-01", periods=5, freq="D")
_csv = pd.DataFrame({
    "date": _dates.strftime("%d/%m/%Y"),
    "sleep_duration_minutes": [400, 420, 410, 430, 415],
    "step_count": [1000, 1200, 900, 1400, 1100],
}).to_csv(index=False).encode("utf-8")
st.session_state["uploaded_csv_bytes"] = _csv
st.session_state["uploaded_csv_name"] = "small_synthetic.csv"
st.session_state["uploaded_csv_hash"] = hashlib.sha256(_csv).hexdigest()[:16]
st.session_state["uploaded_csv_from_storage"] = True

import views.stages as stages
from views.research_pages import render_modeling_conclusions_page
_original_loader = stages._load_model_results
try:
    stages._load_model_results = lambda: {
        "metrics": [
            {"Model": "Stale canonical result", "Test MAE (menit)": 1.0, "Test R2": 1.0}
        ]
    }
    render_modeling_conclusions_page()
finally:
    stages._load_model_results = _original_loader
"""
    at = AppTest.from_string(source).run(timeout=30)

    assert not at.exception
    assert not (at.table or at.dataframe)
    assert not at.get("vega_lite_chart")


def test_private_model_report_forbidden_in_git():
    from scripts.check_privacy import find_forbidden_paths

    assert find_forbidden_paths(["reports/model_evaluation.md"])


def test_public_notebook_has_unique_cells_and_no_outputs():
    import nbformat

    root = Path(__file__).resolve().parents[1]
    notebook = nbformat.read(root / "notebooks/samsung_health_modeling.ipynb", as_version=4)
    nbformat.validate(notebook)
    assert len({cell.id for cell in notebook.cells}) == len(notebook.cells)
    full_text = "\n".join(cell.source for cell in notebook.cells)
    assert "BLOCKED" not in full_text
    assert "run_chronological_benchmark" in full_text
    for cell in notebook.cells:
        if cell.cell_type == "code":
            assert cell.execution_count is None
            assert not cell.outputs
            compile(cell.source, "notebook", "exec")
