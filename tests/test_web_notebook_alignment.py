"""Website outputs must equal an independent notebook-style computation on the same CSV."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from web import main

DATA = Path(__file__).resolve().parent.parent / "data_processed" / "samsung_health_merged.csv"


@pytest.fixture(autouse=True)
def _reset_upload():
    main._ACTIVE_UPLOAD = None
    main._ACTIVE_UPLOAD_FILE.unlink(missing_ok=True)
    yield
    main._ACTIVE_UPLOAD = None
    main._ACTIVE_UPLOAD_FILE.unlink(missing_ok=True)


def test_no_dataset_without_upload():
    assert main.get_notebook_output().status_code == 404
    assert main.get_dashboard_data("all").status_code == 404


@pytest.mark.skipif(not DATA.is_file(), reason="private notebook dataset not available")
def test_matches_notebook_logic():
    raw = pd.read_csv(DATA)
    raw["date"] = pd.to_datetime(raw["date"], format="%d/%m/%Y")
    raw = raw.sort_values("date").reset_index(drop=True)
    # Oracle periode utama: definisi notebook (pemantauan padat, label tidur >= 90%/bulan).
    monthly = raw.set_index("date")["sleep_duration_minutes"].notna().resample("MS").mean()
    start = monthly[monthly.ge(0.9)].index.min()
    expected = raw[raw["date"] >= start]
    sleep = expected["sleep_duration_minutes"]

    main._ACTIVE_UPLOAD, _ = main._validate_upload(DATA.read_text(encoding="utf-8"))
    body = json.loads(main.get_notebook_output().body)
    assert (body["full_rows"], body["main_rows"]) == (len(raw), len(expected))
    assert body["main_start"] == expected["date"].min().strftime("%d-%m-%Y")
    assert body["main_end"] == expected["date"].max().strftime("%d-%m-%Y")
    c = body["conclusion"]
    assert c["sleep_n"] == sleep.notna().sum()
    assert c["sleep_mean"] == round(sleep.mean(), 2)
    assert c["sleep_median"] == round(sleep.median(), 2)
    pair = expected[["step_count", "sleep_duration_minutes"]].dropna()
    assert body["correlations"][0]["Pearson r"] == round(
        float(np.corrcoef(pair["step_count"], pair["sleep_duration_minutes"])[0, 1]), 4
    )
    labeled = raw["sleep_duration_minutes"].notna().sum()
    r = body["readiness"]
    assert r["effective_training_samples"] == labeled
    assert r["train_samples"] == int(labeled * 0.8)
    assert r["test_samples"] == labeled - int(labeled * 0.8)
    dash = json.loads(main.get_dashboard_data("all").body)
    assert dash["kpis"]["total_days"] == len(expected)
    assert dash["kpis"]["sleep_days"] == sleep.notna().sum()
