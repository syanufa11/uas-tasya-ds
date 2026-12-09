"""Persist sidebar filters, display preferences, and uploaded CSV in browser localStorage."""

from __future__ import annotations

import base64
import json
from datetime import date
from pathlib import Path
from typing import Any

import streamlit as st

STORAGE_KEY = "sleep_insights_prefs_v1"
CSV_STORAGE_KEY = "sleep_insights_uploaded_csv_v1"
_MAX_PERSISTED_CSV_BYTES = 3_500_000  # ~3.5 MB raw (~4.6 MB base64) to stay under 5 MB quota
_SHARED_UPLOAD_PATH = Path(__file__).resolve().parents[1] / "web" / "uploaded_dataset.csv"

_VALID_PERIOD_PRESETS = {"Periode Utama", "Seluruh Dataset"}
_VALID_DAY_TYPES = {"Semua", "Hari kerja", "Akhir pekan"}
_VALID_SLEEP_AVAILABILITY = {"Semua", "Ada catatan", "Tidak tercatat"}
_VALID_INTERVALS = {2, 5, 10, 30}

_JS = """
export default function(component) {
    const { data, setTriggerValue } = component;
    if (!data || !data.storageKey) return;

    const key = data.storageKey;
    const csvKey = data.csvStorageKey;
    try {
        if (data.mode === "hydrate") {
            const prefs = window.localStorage.getItem(key) || "{}";
            const csv = csvKey ? (window.localStorage.getItem(csvKey) || "") : "";
            setTriggerValue("hydrated", JSON.stringify({ prefs, csv }));
        } else if (data.mode === "save") {
            if (typeof data.payload === "string") {
                window.localStorage.setItem(key, data.payload);
            }
            if (csvKey) {
                if (data.clearCsv) {
                    window.localStorage.removeItem(csvKey);
                } else if (typeof data.csvPayload === "string") {
                    window.localStorage.setItem(csvKey, data.csvPayload);
                }
            }
        }
    } catch (_err) {
        if (data.mode === "hydrate") {
            setTriggerValue("hydrated", JSON.stringify({ prefs: "{}", csv: "" }));
        }
    }
}
"""

_local_storage_component = st.components.v2.component(
    "sleep_insights_local_storage",
    html="",
    js=_JS,
)


def _serialize_preferences() -> dict[str, Any]:
    """Extract current persistable preferences from st.session_state."""
    prefs: dict[str, Any] = {}

    preset = st.session_state.get("period_preset")
    if preset in _VALID_PERIOD_PRESETS:
        prefs["period_preset"] = preset

    period = st.session_state.get("analysis_period")
    if isinstance(period, (tuple, list)) and len(period) == 2:
        start_d, end_d = period
        if isinstance(start_d, date) and isinstance(end_d, date):
            prefs["analysis_period"] = [start_d.isoformat(), end_d.isoformat()]

    day_type = st.session_state.get("day_type")
    if day_type in _VALID_DAY_TYPES:
        prefs["day_type"] = day_type

    sleep_avail = st.session_state.get("sleep_availability")
    if sleep_avail in _VALID_SLEEP_AVAILABILITY:
        prefs["sleep_availability"] = sleep_avail

    if "auto_refresh_enabled" in st.session_state:
        prefs["auto_refresh_enabled"] = bool(st.session_state["auto_refresh_enabled"])

    interval = st.session_state.get("auto_refresh_interval_s")
    if interval in _VALID_INTERVALS:
        prefs["auto_refresh_interval_s"] = int(interval)

    if "dev_ui_playground" in st.session_state:
        prefs["dev_ui_playground"] = bool(st.session_state["dev_ui_playground"])

    return prefs


def _apply_restored_preferences(raw_json: str) -> bool:
    """Validate and apply restored JSON preferences into st.session_state."""
    try:
        parsed = json.loads(raw_json)
    except Exception:
        return False
    if not isinstance(parsed, dict) or not parsed:
        return False

    applied = False

    preset = parsed.get("period_preset")
    if preset in _VALID_PERIOD_PRESETS:
        st.session_state["period_preset"] = preset
        applied = True

    period = parsed.get("analysis_period")
    if isinstance(period, list) and len(period) == 2:
        try:
            start_d = date.fromisoformat(str(period[0]))
            end_d = date.fromisoformat(str(period[1]))
            if start_d <= end_d:
                st.session_state["analysis_period"] = (start_d, end_d)
                applied = True
        except ValueError:
            pass

    day_type = parsed.get("day_type")
    if day_type in _VALID_DAY_TYPES:
        st.session_state["day_type"] = day_type
        applied = True

    sleep_avail = parsed.get("sleep_availability")
    sleep_avail = {
        "Ada tidur": "Ada catatan",
        "Tanpa tidur": "Tidak tercatat",
    }.get(sleep_avail, sleep_avail)
    if sleep_avail in _VALID_SLEEP_AVAILABILITY:
        st.session_state["sleep_availability"] = sleep_avail
        applied = True

    if isinstance(parsed.get("auto_refresh_enabled"), bool):
        st.session_state["auto_refresh_enabled"] = parsed["auto_refresh_enabled"]
        applied = True

    interval = parsed.get("auto_refresh_interval_s")
    if isinstance(interval, int) and interval in _VALID_INTERVALS:
        st.session_state["auto_refresh_interval_s"] = interval
        applied = True

    if isinstance(parsed.get("dev_ui_playground"), bool):
        st.session_state["dev_ui_playground"] = parsed["dev_ui_playground"]
        applied = True

    return applied


def _apply_restored_csv(raw_csv_json: str) -> bool:
    """Restore persisted uploaded CSV bytes from localStorage into st.session_state."""
    if not raw_csv_json:
        return False
    try:
        parsed = json.loads(raw_csv_json)
        if not isinstance(parsed, dict):
            return False
        name = parsed.get("name")
        file_hash = parsed.get("hash")
        content_b64 = parsed.get("content_b64")
        if not (
            isinstance(name, str)
            and isinstance(file_hash, str)
            and isinstance(content_b64, str)
            and content_b64
        ):
            return False
        raw_bytes = base64.b64decode(content_b64.encode("ascii"))
        if not raw_bytes or len(raw_bytes) > _MAX_PERSISTED_CSV_BYTES:
            return False
        _SHARED_UPLOAD_PATH.parent.mkdir(parents=True, exist_ok=True)
        _SHARED_UPLOAD_PATH.write_bytes(raw_bytes)
        st.session_state["uploaded_csv_bytes"] = raw_bytes
        st.session_state["uploaded_csv_name"] = name
        st.session_state["uploaded_csv_hash"] = file_hash
        st.session_state["uploaded_csv_from_storage"] = True
        st.session_state["_ls_last_saved_csv_hash"] = file_hash
        return True
    except Exception:
        return False


def hydrate_preferences_from_local_storage() -> None:
    """Restore saved preferences and uploaded CSV once per browser session."""
    if st.session_state.get("_ls_hydrated", False):
        return

    result = _local_storage_component(
        key="sleep_insights_ls_hydrate",
        data={
            "mode": "hydrate",
            "storageKey": STORAGE_KEY,
            "csvStorageKey": CSV_STORAGE_KEY,
        },
        on_hydrated_change=lambda: None,
    )
    raw = getattr(result, "hydrated", None) if result is not None else None
    if raw is not None:
        st.session_state["_ls_hydrated"] = True
        try:
            bundle = json.loads(str(raw))
        except Exception:
            bundle = {}
        prefs_applied = _apply_restored_preferences(str(bundle.get("prefs", "{}")))
        csv_applied = _apply_restored_csv(str(bundle.get("csv", "")))
        if prefs_applied or csv_applied:
            st.session_state["_ls_last_saved"] = _serialize_preferences()
            st.rerun()


def persist_preferences_to_local_storage() -> None:
    """Save updated preferences and uploaded CSV to browser localStorage."""
    if not st.session_state.get("_ls_hydrated", False):
        return

    current_prefs = _serialize_preferences()
    prefs_changed = bool(current_prefs) and current_prefs != st.session_state.get("_ls_last_saved")

    current_csv_hash = st.session_state.get("uploaded_csv_hash")
    last_csv_hash = st.session_state.get("_ls_last_saved_csv_hash")
    csv_changed = current_csv_hash != last_csv_hash

    if not prefs_changed and not csv_changed:
        return

    data: dict[str, Any] = {
        "mode": "save",
        "storageKey": STORAGE_KEY,
        "csvStorageKey": CSV_STORAGE_KEY,
    }
    if prefs_changed:
        data["payload"] = json.dumps(current_prefs, separators=(",", ":"))

    if csv_changed:
        raw_bytes = st.session_state.get("uploaded_csv_bytes")
        name = st.session_state.get("uploaded_csv_name") or "dataset.csv"
        if isinstance(raw_bytes, (bytes, bytearray)) and len(raw_bytes) <= _MAX_PERSISTED_CSV_BYTES:
            data["csvPayload"] = json.dumps(
                {
                    "name": name,
                    "hash": current_csv_hash,
                    "content_b64": base64.b64encode(bytes(raw_bytes)).decode("ascii"),
                },
                separators=(",", ":"),
            )
        else:
            data["clearCsv"] = True

    _local_storage_component(key="sleep_insights_ls_save", data=data)
    if prefs_changed:
        st.session_state["_ls_last_saved"] = current_prefs
    if csv_changed:
        st.session_state["_ls_last_saved_csv_hash"] = current_csv_hash
