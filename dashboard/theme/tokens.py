"""Global design tokens for Sleep Insights (AdminCN / shadcn-inspired, light & dark).

Single source of truth for colors, typography, spacing, radii, shadows, and sizing.
All global UI components and chart helpers must reference tokens from this module.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

ThemeMode = Literal["light", "dark"]
SemanticVariant = Literal[
    "default", "primary", "secondary", "success", "warning", "danger", "info", "muted"
]
ComponentSize = Literal["sm", "md", "lg"]


@dataclass(frozen=True)
class ColorTokens:
    """Semantic and brand color palette."""

    # Brand & accent
    primary: str
    primary_soft: str
    secondary: str
    accent_cyan: str
    accent_cyan_bright: str

    # Surfaces
    background: str
    surface: str
    surface_muted: str
    surface_hover: str
    sidebar_bg: str

    # Text
    text_primary: str
    text_secondary: str
    text_muted: str

    # Borders
    border: str
    border_subtle: str

    # Semantic status
    success: str
    warning: str
    danger: str
    info: str
    violet: str

    # Chart grid & categorical series
    grid: str
    chart_series: tuple[str, ...]


LIGHT_COLORS = ColorTokens(
    primary="#2563EB",
    primary_soft="#3B82F6",
    secondary="#475569",
    accent_cyan="#0891B2",
    accent_cyan_bright="#06B6D4",
    background="#FFFFFF",
    surface="#F8FAFC",
    surface_muted="rgba(100, 116, 139, 0.08)",
    surface_hover="rgba(59, 130, 246, 0.08)",
    sidebar_bg="#F8FAFC",
    text_primary="#0F172A",
    text_secondary="#334155",
    text_muted="#64748B",
    border="#E2E8F0",
    border_subtle="rgba(148, 163, 184, 0.25)",
    success="#10B981",
    warning="#D97706",
    danger="#E11D48",
    info="#2563EB",
    violet="#7C3AED",
    grid="rgba(100, 116, 139, 0.16)",
    chart_series=("#3B82F6", "#06B6D4", "#10B981", "#F59E0B", "#F43F5E", "#8B5CF6"),
)

DARK_COLORS = ColorTokens(
    primary="#3B82F6",
    primary_soft="#60A5FA",
    secondary="#94A3B8",
    accent_cyan="#0891B2",
    accent_cyan_bright="#22D3EE",
    background="#090D16",
    surface="#0D1321",
    surface_muted="rgba(255, 255, 255, 0.04)",
    surface_hover="rgba(30, 41, 59, 0.55)",
    sidebar_bg="#090D16",
    text_primary="#F1F5F9",
    text_secondary="#CBD5E1",
    text_muted="#94A3B8",
    border="#1E293B",
    border_subtle="rgba(30, 41, 59, 0.80)",
    success="#34D399",
    warning="#FBBF24",
    danger="#FB7185",
    info="#60A5FA",
    violet="#C084FC",
    grid="rgba(148, 163, 184, 0.16)",
    chart_series=("#3B82F6", "#22D3EE", "#34D399", "#FBBF24", "#FB7185", "#A78BFA"),
)

# Legacy-compatible named brand palette (used across charts and existing tests)
BRAND_PALETTE: dict[str, str] = {
    "navy": "#0B1120",
    "navy_surface": "#131C31",
    "indigo": "#4338CA",
    "indigo_soft": "#818CF8",
    "cyan": "#0891B2",
    "cyan_bright": "#22D3EE",
    "amber": "#D97706",
    "emerald": "#059669",
    "rose": "#E11D48",
}


@dataclass(frozen=True)
class TypographyTokens:
    """Font families, size scale, and weight scale."""

    font_sans: str = "'Plus Jakarta Sans', system-ui, -apple-system, BlinkMacSystemFont, sans-serif"
    font_mono: str = "'JetBrains Mono', ui-monospace, SFMono-Regular, monospace"

    size_xs: str = "0.75rem"     # 12px
    size_sm: str = "0.875rem"    # 14px
    size_base: str = "1rem"      # 16px
    size_lg: str = "1.125rem"    # 18px
    size_xl: str = "1.25rem"     # 20px
    size_2xl: str = "1.5rem"     # 24px
    size_3xl: str = "1.875rem"   # 30px

    weight_regular: int = 400
    weight_medium: int = 500
    weight_semibold: int = 600
    weight_bold: int = 700


@dataclass(frozen=True)
class SpacingTokens:
    """Consistent 4px-based spacing scale."""

    xs: str = "0.25rem"   # 4px
    sm: str = "0.5rem"    # 8px
    md: str = "0.75rem"   # 12px
    lg: str = "1rem"      # 16px
    xl: str = "1.5rem"    # 24px
    xxl: str = "2rem"     # 32px


@dataclass(frozen=True)
class RadiusTokens:
    """Border radius tokens."""

    sm: str = "0.375rem"    # 6px (buttons, inputs)
    md: str = "0.5rem"      # 8px (pills, nav items)
    lg: str = "0.75rem"     # 12px (cards, panels)
    full: str = "9999px"    # avatars, circular badges


@dataclass(frozen=True)
class ShadowTokens:
    """Subtle elevation shadows."""

    xs: str = "0 1px 2px rgba(15, 23, 42, 0.08)"
    sm: str = "0 1px 3px rgba(15, 23, 42, 0.16)"
    md: str = "0 10px 24px -14px rgba(15, 23, 42, 0.25)"


@dataclass(frozen=True)
class SizingTokens:
    """Icon, control, toolbar, card, table, and chart sizing tokens."""

    icon_sm: int = 16
    icon_md: int = 20
    icon_lg: int = 24

    avatar_sm: int = 28
    avatar_md: int = 36
    avatar_lg: int = 48

    control_height_sm: str = "2rem"       # 32px
    control_height_md: str = "2.375rem"   # 38px (standard toolbar/form input height)
    control_height_lg: str = "2.75rem"    # 44px

    toolbar_padding_x: str = "0.875rem"   # 14px
    toolbar_padding_y: str = "0.625rem"   # 10px
    toolbar_gap: str = "0.75rem"          # 12px

    card_padding: str = "1.125rem"        # 18px
    table_row_height: int = 36
    table_header_height: int = 40

    chart_height_sm: int = 260
    chart_height_md: int = 350
    chart_height_lg: int = 440

    kpi_min_col_width: int = 215
    trend_min_col_width: int = 220


@dataclass(frozen=True)
class MotionTokens:
    """Motion timing and easing tokens."""

    fast: str = "160ms"
    normal: str = "240ms"
    ease: str = "cubic-bezier(0.22, 1, 0.36, 1)"


TYPOGRAPHY = TypographyTokens()
SPACING = SpacingTokens()
RADIUS = RadiusTokens()
SHADOWS = ShadowTokens()
SIZING = SizingTokens()
MOTION = MotionTokens()

# Semantic variant -> Streamlit native st.badge color mapping
BadgeColorName = Literal["blue", "green", "orange", "red", "violet", "gray", "primary"]
VARIANT_TO_BADGE_COLOR: dict[str, BadgeColorName] = {
    "default": "gray",
    "primary": "primary",
    "secondary": "gray",
    "success": "green",
    "warning": "orange",
    "danger": "red",
    "info": "blue",
    "muted": "gray",
    "violet": "violet",
    # Direct Streamlit color passthroughs
    "blue": "blue",
    "green": "green",
    "orange": "orange",
    "red": "red",
    "gray": "gray",
}


def get_active_theme_mode() -> ThemeMode:
    """Return active Streamlit theme mode ('light' or 'dark'), defaulting safely to 'dark'."""
    try:
        import streamlit as st

        mode = getattr(getattr(st.context, "theme", None), "type", "dark")
        return "light" if mode == "light" else "dark"
    except Exception:
        return "dark"


def get_color_tokens(mode: ThemeMode | None = None) -> ColorTokens:
    """Return ColorTokens for the given mode or the active Streamlit theme."""
    resolved = mode or get_active_theme_mode()
    return LIGHT_COLORS if resolved == "light" else DARK_COLORS
