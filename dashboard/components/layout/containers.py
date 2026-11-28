"""Reusable Layout components: Page Header, Page Container, Section Header, Panels, Grids."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from typing import Literal

import streamlit as st

from components.ui.badge import BadgeVariant, render_badge_group

PAGE_MATERIAL_ICONS: dict[str, str] = {
    "Dashboard": ":material/dashboard:",
    "Overview": ":material/dashboard:",
    "Sleep Overview & Patterns": ":material/bedtime:",
    "Sleep Analytics": ":material/bedtime:",
    "Activity Overview": ":material/directions_walk:",
    "Physical Activity": ":material/directions_walk:",
    "Sleep vs Activity": ":material/monitoring:",
    "Sleep & Activity Relationship": ":material/monitoring:",
    "Data Quality": ":material/verified_user:",
    "Model Evaluation": ":material/science:",
    "Methodology": ":material/menu_book:",
    "UI Component Playground": ":material/widgets:",
}


PAGE_BREADCRUMB_SECTIONS: dict[str, str] = {
    "Dashboard": "Overview",
    "Overview": "Overview",
    "Sleep Overview & Patterns": "Sleep Analytics",
    "Sleep Analytics": "Sleep Analytics",
    "Activity Overview": "Physical Activity",
    "Physical Activity": "Physical Activity",
    "Sleep vs Activity": "Data Insights",
    "Sleep & Activity Relationship": "Data Insights",
    "Data Quality": "System & Research",
    "Model Evaluation": "System & Research",
    "Methodology": "System & Research",
    "UI Component Playground": "System & Research",
}


def render_page_header(
    title: str,
    subtitle: str = "",
    *,
    research_label: str = "",
    badges: Sequence[tuple[str, BadgeVariant, str | None]] = (),
    icon: str | None = None,
) -> None:
    """Render an AdminCN-style page header with breadcrumb trail, title, and provenance popover."""
    section_name = PAGE_BREADCRUMB_SECTIONS.get(title, "Analytics")
    st.caption(f"Sleep Insights  /  {section_name}  /  **{title}**")

    h_left, h_right = st.columns([3.5, 1], vertical_alignment="bottom")
    with h_left:
        st.title(title, anchor=False)
        if subtitle:
            st.caption(subtitle)
    with h_right:
        if research_label:
            with st.popover("Konteks penelitian", icon=":material/info:", width="stretch"):
                st.markdown(f"**Ruang lingkup final**\n\n{research_label}")

    if badges:
        render_badge_group(badges)


@contextmanager
def render_page_container(*, border: bool = False) -> Iterator[None]:
    """Top-level page content wrapper."""
    with st.container(border=border):
        yield


def render_section_header(
    title: str,
    description: str = "",
    *,
    icon: str | None = None,
) -> None:
    """Render a consistent section header with optional muted description."""
    heading = f"{icon} {title}" if icon else title
    st.subheader(heading, anchor=False)
    if description:
        st.caption(description)


@contextmanager
def render_content_panel(
    title: str | None = None,
    *,
    description: str = "",
    icon: str | None = None,
    border: bool = True,
) -> Iterator[None]:
    """Render a bordered content panel with optional header."""
    with st.container(border=border):
        if title:
            render_section_header(title, description, icon=icon)
        yield


def render_grid(
    columns: int,
    *,
    min_column_width: int = 220,
    gap: Literal["small", "medium", "large"] = "medium",
):
    """Return a responsive native st.grid context manager."""
    return st.grid(columns, min_column_width=min_column_width, gap=gap)


def render_two_column(
    ratios: tuple[int | float, int | float] = (1, 1),
    *,
    gap: Literal["small", "medium", "large"] = "medium",
    vertical_alignment: Literal["top", "center", "bottom"] = "top",
):
    """Return a standardized two-column layout tuple."""
    return st.columns(list(ratios), gap=gap, vertical_alignment=vertical_alignment)


@contextmanager
def render_expandable_panel(
    title: str,
    *,
    icon: str | None = None,
    expanded: bool = False,
) -> Iterator[None]:
    """Render a standardized collapsible/expandable panel."""
    with st.expander(title, icon=icon, expanded=expanded):
        yield
