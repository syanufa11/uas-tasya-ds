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


STATUS_BADGE_MAP: dict[str, tuple[BadgeVariant, str]] = {
    "COMPLETED": ("success", ":material/check_circle:"),
    "PARTIALLY COMPLETED": ("warning", ":material/pending:"),
    "IN PROGRESS": ("info", ":material/autorenew:"),
    "BLOCKED": ("danger", ":material/block:"),
    "NOT APPLICABLE": ("muted", ":material/remove_circle_outline:"),
}

STATUS_BADGE_OPTIONS: tuple[str, ...] = tuple(STATUS_BADGE_MAP.keys())
STATUS_BADGE_COLORS: tuple[BadgeColor, ...] = tuple(
    resolve_badge_color(variant) for variant, _ in STATUS_BADGE_MAP.values()
)

_POSITIVE_KEYWORDS = (
    "completed",
    "pass",
    "valid",
    "lulus",
    "tersedia",
    "aktif",
    "selesai",
    "aman",
    "siap",
    "baik",
    "ok",
    "terpenuhi",
    "bersih",
)
_WARNING_KEYWORDS = (
    "partially",
    "parsial",
    "warning",
    "peringatan",
    "perlu",
    "mitigasi",
    "catatan",
    "terbatas",
    "sedang",
)
_DANGER_KEYWORDS = (
    "blocked",
    "fail",
    "gagal",
    "error",
    "invalid",
    "kritis",
    "hilang",
    "kosong",
    "tidak tersedia",
    "bocor",
)
_MUTED_KEYWORDS = (
    "not applicable",
    "tidak berlaku",
    "tidak signifikan",
    "nonaktif",
    "manual",
    "n/a",
    "-",
)


def resolve_status_badge_color(status: str) -> BadgeColor:
    """Resolve any status string to a consistent global badge color."""
    normalized = status.strip().upper()
    if normalized in STATUS_BADGE_MAP:
        return resolve_badge_color(STATUS_BADGE_MAP[normalized][0])
    low = status.strip().casefold()
    if any(k in low for k in _MUTED_KEYWORDS):
        return "gray"
    if any(k in low for k in _DANGER_KEYWORDS):
        return "red"
    if any(k in low for k in _WARNING_KEYWORDS):
        return "orange"
    if any(k in low for k in _POSITIVE_KEYWORDS) or "signifikan" in low:
        return "green"
    return "blue"


def render_status_badge(
    status: str,
    *,
    prefix: str = "",
    size: ComponentSize = "md",
) -> None:
    """Render a global standardized badge for academic/workflow statuses."""
    normalized = status.strip().upper()
    variant, icon = STATUS_BADGE_MAP.get(normalized, ("default", ":material/info:"))
    label = f"{prefix}{normalized}" if prefix else normalized
    render_badge(label, variant=variant, icon=icon, size=size)
