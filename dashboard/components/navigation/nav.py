"""Reusable Navigation components: Tabs, Breadcrumb, Pagination, Nav Group, Sidebar Navigation."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import streamlit as st

from components.ui.badge import render_badge


@dataclass(frozen=True)
class NavItem:
    """Declarative navigation item specification."""

    title: str
    url_path: str
    icon: str
    render_fn: Any
    default: bool = False


def render_tabs(
    tabs: Sequence[str],
    *,
    key: str,
    default: str | None = None,
    label: str = "Pilih bagian",
    mode: str = "segmented",
) -> Any:
    """Render tab navigation.

    - `mode="segmented"` (default): renders a shadcn-style `st.segmented_control`
      and returns the active tab string (avoids running hidden tab bodies).
    - `mode="native"`: returns native `st.tabs(list(tabs))` containers.
    """
    if mode == "native":
        return st.tabs(list(tabs))
    fallback = default if default is not None else (tabs[0] if tabs else "")
    selected = st.segmented_control(
        label,
        options=list(tabs),
        default=fallback,
        key=key,
        label_visibility="collapsed",
        width="stretch",
    )
    return selected or fallback


def render_breadcrumb(items: Sequence[str], *, separator: str = "/") -> None:
    """Render a clean muted breadcrumb trail."""
    if not items:
        return
    trail = f" {separator} ".join(
        f"**{item}**" if idx == len(items) - 1 else item for idx, item in enumerate(items)
    )
    st.caption(f":material/home: {trail}")


def render_pagination(
    total_items: int,
    *,
    page_size: int = 20,
    key: str = "pagination",
) -> tuple[int, int, int]:
    """Render stateful pagination controls and return (current_page, start_idx, end_idx)."""
    total_pages = max(1, math.ceil(total_items / max(1, page_size)))
    state_key = f"{key}_page"
    current = int(st.session_state.get(state_key, 1))
    current = max(1, min(current, total_pages))
    st.session_state[state_key] = current

    c_prev, c_info, c_next = st.columns([1, 2, 1], vertical_alignment="center")
    with c_prev:
        if st.button(
            "Sebelumnya",
            key=f"{key}_prev",
            icon=":material/chevron_left:",
            disabled=current <= 1,
            width="stretch",
        ):
            st.session_state[state_key] = current - 1
            st.rerun()
    with c_info:
        st.caption(f"Halaman **{current}** dari **{total_pages}** ({total_items} item)")
    with c_next:
        if st.button(
            "Berikutnya",
            key=f"{key}_next",
            icon=":material/chevron_right:",
            disabled=current >= total_pages,
            width="stretch",
        ):
            st.session_state[state_key] = current + 1
            st.rerun()

    start_idx = (current - 1) * page_size
    end_idx = min(total_items, start_idx + page_size)
    return current, start_idx, end_idx


def render_nav_group(title: str, items: Sequence[tuple[str, str]], *, active: str = "") -> None:
    """Render a compact visual navigation group list with active indicator."""
    st.caption(title.upper())
    for label, icon in items:
        if label == active:
            render_active_nav_indicator(label, icon=icon)
        else:
            st.markdown(f"{icon} {label}")


def render_active_nav_indicator(
    label: str, *, icon: str = ":material/radio_button_checked:"
) -> None:
    """Render an explicit active navigation indicator badge."""
    render_badge(label, variant="primary", icon=icon)


def build_sidebar_navigation(sections: dict[str, Sequence[NavItem]]) -> dict[str, list[st.Page]]:
    """Build native st.navigation section dictionary from declarative NavItem specs."""
    built: dict[str, list[st.Page]] = {}
    for group_name, items in sections.items():
        built[group_name] = [
            st.Page(
                item.render_fn,
                title=item.title,
                icon=item.icon,
                url_path=item.url_path,
                default=item.default,
            )
            for item in items
        ]
    return built
