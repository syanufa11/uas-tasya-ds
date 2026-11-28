"""Reusable Badge / Status Badge component."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Literal

import streamlit as st
from theme.tokens import VARIANT_TO_BADGE_COLOR, ComponentSize

BadgeColor = Literal["blue", "green", "orange", "red", "violet", "gray", "primary"]
BadgeVariant = Literal[
    "default",
    "primary",
    "secondary",
    "success",
    "warning",
    "danger",
    "info",
    "muted",
    "violet",
    "blue",
    "green",
    "orange",
    "red",
    "gray",
]


def resolve_badge_color(variant: BadgeVariant = "default") -> BadgeColor:
    """Map semantic badge variant names to Streamlit native badge colors."""
    return VARIANT_TO_BADGE_COLOR.get(variant, "gray")


def render_badge(
    label: str,
    *,
    variant: BadgeVariant = "default",
    icon: str | None = None,
    size: ComponentSize = "md",
) -> None:
    """Render a consistent status badge using native st.badge and design tokens.

    Parameters
    ----------
    label:
        Badge text.
    variant:
        Semantic variant ('default', 'primary', 'secondary', 'success', 'warning',
        'danger', 'info', 'muted', 'violet') or direct Streamlit badge color.
    icon:
        Optional Material Symbol icon (e.g., ':material/check_circle:').
    size:
        Visual density hint ('sm', 'md', 'lg'); preserved for API consistency.
    """
    _ = size  # Native st.badge manages responsive sizing via global theme tokens.
    st.badge(label, icon=icon, color=resolve_badge_color(variant))


def render_badge_group(
    badges: Sequence[tuple[str, BadgeVariant, str | None]],
) -> None:
    """Render a horizontal row of badges with consistent spacing."""
    if not badges:
        return
    with st.container(horizontal=True, gap="small"):
        for label, variant, icon in badges:
            render_badge(label, variant=variant, icon=icon)
