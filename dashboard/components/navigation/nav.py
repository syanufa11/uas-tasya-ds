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
    if key in {"analysis_topic", "research_topic"}:
        st.markdown(
            f'<div class="si-tab-context">{label}</div>',
            unsafe_allow_html=True,
        )
    selected = st.segmented_control(
        label,
        options=list(tabs),
        default=fallback,
        key=key,
        label_visibility="collapsed",
        width="content",
    )
    return selected or fallback


def render_breadcrumb(items: Sequence[str], *, separator: str = "/") -> None:
    """Render SERVER360-style breadcrumb trail with home icon and '/' separator."""
    if not items:
        return
    from html import escape

    parts: list[str] = []
    for idx, item in enumerate(items):
        safe_item = escape(str(item))
        is_last = idx == len(items) - 1
        home_icon = (
            '<span class="si-bc-home" aria-hidden="true">'
            '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
            '<polyline points="9 22 9 12 15 12 15 22"/>'
            "</svg></span>"
            if idx == 0
            else ""
        )
        if is_last:
            parts.append(
                f'<li class="si-bc-item active" aria-current="page">{home_icon}{safe_item}</li>'
            )
        else:
            parts.append(f'<li class="si-bc-item">{home_icon}<span>{safe_item}</span></li>')
            parts.append(f'<li class="si-bc-sep" aria-hidden="true">{escape(separator)}</li>')

    st.html(
        '<nav aria-label="breadcrumb" class="si-bc-nav">'
        f'<ol class="si-bc-list">{"".join(parts)}</ol>'
        "</nav>"
    )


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

    start_idx = (current - 1) * page_size
    end_idx = min(total_items, start_idx + page_size)
    first_entry = start_idx + 1 if total_items else 0
    page_slots = min(total_pages, 3)
    window_start = max(1, min(current - 1, total_pages - page_slots + 1))
    window_end = min(total_pages, window_start + page_slots - 1)
    controls: list[tuple[str, int | None, str]] = [("‹ Previous", current - 1, "Previous")]
    controls.extend(
        (str(page), page, f"Page {page}") for page in range(window_start, window_end + 1)
    )
    controls.append(("Next ›", current + 1, "Next"))

    # One horizontal toolbar: count on the left, compact pagination aligned right.
    with st.container(horizontal=True, vertical_alignment="center", gap="small", key=f"{key}_bar"):
        st.html(
            f'<div class="si-pagination-info">Showing {first_entry:,} to {end_idx:,} '
            f'of {total_items:,} entries</div>'
        )
        st.html('<div class="si-pagination-spacer"></div>')
        for label, target_page, accessible_label in controls:
            active = target_page == current
            disabled = (label.startswith("‹") and current <= 1) or (
                label.startswith("Next") and current >= total_pages
            )
            if st.button(
                label,
                key=f"{key}_page_{target_page}_{label}",
                disabled=disabled,
                help=accessible_label,
                type="primary" if active else "secondary",
                width="content",
            ) and not active:
                st.session_state[state_key] = target_page
                st.rerun()

    start_idx = (current - 1) * page_size
    end_idx = min(total_items, start_idx + page_size)
    return current, start_idx, end_idx


def render_pagination_bar(
    total_items: int,
    *,
    page_size: int = 20,
    key: str = "pagination",
) -> None:
    """Render the AdminCN-style entry count and page controls on one horizontal row."""
    total_pages = max(1, math.ceil(total_items / max(1, page_size)))
    state_key = f"{key}_page"
    current = max(1, min(int(st.session_state.get(state_key, 1)), total_pages))
    st.session_state[state_key] = current
    start_idx = (current - 1) * page_size
    end_idx = min(total_items, start_idx + page_size)
    first_entry = start_idx + 1 if total_items else 0
    page_slots = min(total_pages, 2)
    window_start = max(1, min(current, total_pages - page_slots + 1))
    window_end = min(total_pages, window_start + page_slots - 1)
    controls: list[tuple[str, int | None, str]] = [("Previous", current - 1, "Previous")]
    controls.extend(
        (str(page), page, f"Page {page}") for page in range(window_start, window_end + 1)
    )
    if window_end < total_pages:
        controls.append(("\u2026", None, "More pages"))
    controls.append(("Next", current + 1, "Next"))

    info_text = f"Showing {first_entry:,} to {end_idx:,} of {total_items:,} entries"
    with st.container(
        horizontal=True,
        vertical_alignment="center",
        gap="small",
        key=f"si_pagination_controls_{key}",
    ):
        st.html(f'<div class="si-pagination-info">{info_text}</div>')
        st.html('<div class="si-pagination-spacer"></div>')
        for label, target_page, accessible_label in controls:
            if target_page is None:
                st.button(
                    "…",
                    key=f"{key}_more_pages",
                    disabled=True,
                    help=accessible_label,
                    width="content",
                )
                continue
            active = target_page == current
            disabled = (label == "Previous" and current <= 1) or (
                label == "Next" and current >= total_pages
            )
            if st.button(
                label,
                key=f"{key}_page_{target_page}_{label}",
                disabled=disabled,
                help=accessible_label,
                type="primary" if active else "secondary",
                width="content",
                icon=(":material/chevron_left:" if label == "Previous" else
                      ":material/chevron_right:" if label == "Next" else None),
                icon_position="right" if label == "Next" else "left",
            ) and not active:
                st.session_state[state_key] = target_page
                st.rerun()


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
