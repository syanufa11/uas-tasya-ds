"""Reusable Input & Filter components with consistent labels, keys, and validation."""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable, Sequence
from typing import Any, Literal

import streamlit as st

from components.ui.button import render_button

LabelVisibility = Literal["visible", "hidden", "collapsed"]


def render_search(
    *,
    key: str,
    label: str = "Cari",
    placeholder: str = "Cari data...",
    help_text: str | None = None,
    disabled: bool = False,
    label_visibility: LabelVisibility = "visible",
) -> str:
    """Render a standardized search input with search icon and trimmed return value."""
    val = st.text_input(
        label,
        placeholder=placeholder,
        key=key,
        type="search",
        icon=":material/search:",
        help=help_text,
        disabled=disabled,
        label_visibility=label_visibility,
        live=True,
    )
    return (val or "").strip()


def render_text_input(
    label: str,
    *,
    key: str,
    value: str = "",
    placeholder: str = "",
    help_text: str | None = None,
    disabled: bool = False,
    max_chars: int | None = None,
    label_visibility: LabelVisibility = "visible",
) -> str:
    """Render a standardized text input."""
    return st.text_input(
        label,
        value=value,
        placeholder=placeholder,
        key=key,
        help=help_text,
        disabled=disabled,
        max_chars=max_chars,
        label_visibility=label_visibility,
    )


def render_select(
    label: str,
    options: Sequence[Any],
    *,
    key: str,
    index: int = 0,
    placeholder: str = "Pilih opsi...",
    help_text: str | None = None,
    disabled: bool = False,
    on_change: Callable[..., Any] | None = None,
    label_visibility: LabelVisibility = "visible",
) -> Any:
    """Render a standardized select / dropdown input."""
    safe_index = min(index, len(options) - 1) if options else None
    return st.selectbox(
        label,
        options=options,
        index=safe_index,
        placeholder=placeholder,
        key=key,
        help=help_text,
        disabled=disabled,
        on_change=on_change,
        label_visibility=label_visibility,
    )


def render_multi_select(
    label: str,
    options: Sequence[Any],
    *,
    key: str,
    default: Sequence[Any] | None = None,
    placeholder: str = "Pilih satu atau lebih...",
    help_text: str | None = None,
    disabled: bool = False,
    label_visibility: LabelVisibility = "visible",
) -> list[Any]:
    """Render a standardized multi-select input."""
    return st.multiselect(
        label,
        options=options,
        default=list(default) if default is not None else None,
        placeholder=placeholder,
        key=key,
        help=help_text,
        disabled=disabled,
        label_visibility=label_visibility,
    )


def render_date_picker(
    label: str,
    *,
    key: str,
    value: dt.date | None = None,
    min_value: dt.date | None = None,
    max_value: dt.date | None = None,
    help_text: str | None = None,
    disabled: bool = False,
) -> dt.date:
    """Render a standardized single date picker."""
    kwargs: dict[str, Any] = {
        "key": key,
        "min_value": min_value,
        "max_value": max_value,
        "format": "DD/MM/YYYY",
        "help": help_text,
        "disabled": disabled,
    }
    if value is not None and key not in st.session_state:
        kwargs["value"] = value
    result = st.date_input(label, **kwargs)
    if isinstance(result, tuple) and result:
        return result[0]
    return result  # type: ignore[return-value]


def render_date_range(
    label: str = "Rentang tanggal",
    *,
    key: str,
    start_date: dt.date | None = None,
    end_date: dt.date | None = None,
    min_value: dt.date | None = None,
    max_value: dt.date | None = None,
    help_text: str | None = None,
    disabled: bool = False,
) -> tuple[dt.date, dt.date] | None:
    """Render a validated date range picker returning (start, end) or None if incomplete."""
    if key not in st.session_state and start_date is not None and end_date is not None:
        st.session_state[key] = (start_date, end_date)

    raw = st.date_input(
        label,
        min_value=min_value,
        max_value=max_value,
        format="DD/MM/YYYY",
        key=key,
        help=help_text,
        disabled=disabled,
    )
    if not isinstance(raw, (tuple, list)) or len(raw) != 2:
        st.caption(":material/info: Pilih tanggal awal dan tanggal akhir untuk melengkapi rentang.")
        return None
    s_date, e_date = raw[0], raw[1]
    if s_date > e_date:
        st.error("Tanggal awal harus mendahului tanggal akhir.", icon=":material/error:")
        return None
    return s_date, e_date


def render_checkbox(
    label: str,
    *,
    key: str,
    value: bool = False,
    help_text: str | None = None,
    disabled: bool = False,
) -> bool:
    """Render a standardized checkbox."""
    return st.checkbox(label, value=value, key=key, help=help_text, disabled=disabled)


def render_radio(
    label: str,
    options: Sequence[Any],
    *,
    key: str,
    index: int = 0,
    horizontal: bool = False,
    help_text: str | None = None,
    disabled: bool = False,
) -> Any:
    """Render a standardized radio button group."""
    return st.radio(
        label,
        options=options,
        index=min(index, len(options) - 1) if options else 0,
        horizontal=horizontal,
        key=key,
        help=help_text,
        disabled=disabled,
    )


def render_toggle(
    label: str,
    *,
    key: str,
    value: bool = False,
    help_text: str | None = None,
    disabled: bool = False,
) -> bool:
    """Render a standardized toggle switch."""
    return st.toggle(label, value=value, key=key, help=help_text, disabled=disabled)


def render_slider(
    label: str,
    *,
    key: str,
    min_value: int | float,
    max_value: int | float,
    value: int | float | tuple[int | float, int | float],
    step: int | float | None = None,
    help_text: str | None = None,
    disabled: bool = False,
) -> Any:
    """Render a standardized numeric slider."""
    return st.slider(
        label,
        min_value=min_value,
        max_value=max_value,
        value=value,
        step=step,
        key=key,
        help=help_text,
        disabled=disabled,
    )


def render_filter_control(
    label: str,
    options: Sequence[str],
    *,
    key: str,
    default: str | None = None,
    help_text: str | None = None,
    on_change: Callable[..., Any] | None = None,
    full_width: bool = True,
    label_visibility: LabelVisibility = "visible",
) -> str:
    """Render a segmented filter, using its default only when session state is unset."""
    fallback = default if default is not None else (options[0] if options else "")
    width: Literal["stretch", "content"] = "stretch" if full_width else "content"
    widget_default = fallback if key not in st.session_state else None
    selected = st.segmented_control(
        label,
        options=list(options),
        default=widget_default,
        key=key,
        help=help_text,
        on_change=on_change,
        width=width,
        label_visibility=label_visibility,
    )
    return selected or fallback


def render_clear_filter_button(
    *,
    key: str = "clear_filters_btn",
    label: str = "Reset filter",
    on_click: Callable[..., Any] | None = None,
    full_width: bool = True,
) -> bool:
    """Render a standardized clear/reset filter action button."""
    return render_button(
        label,
        key=key,
        variant="secondary",
        icon=":material/restart_alt:",
        full_width=full_width,
        on_click=on_click,
    )
