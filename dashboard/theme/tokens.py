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
    container: str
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
    primary="#18181B",
    primary_soft="#3F3F46",
    secondary="#52525B",
    accent_cyan="#6366F1",
    accent_cyan_bright="#818CF8",
    background="#FAFAFA",
    container="#F4F4F5",
    surface="#FFFFFF",
    surface_muted="rgba(24, 24, 27, 0.04)",
    surface_hover="rgba(99, 102, 241, 0.06)",
    sidebar_bg="#F4F4F5",
    text_primary="#18181B",
    text_secondary="#52525B",
    text_muted="#71717A",
    border="#E4E4E7",
    border_subtle="rgba(24, 24, 27, 0.09)",
    success="#059669",
    warning="#D97706",
    danger="#DC2626",
    info="#4F46E5",
    violet="#7C3AED",
    grid="rgba(24, 24, 27, 0.09)",
    chart_series=("#6366F1", "#10B981", "#F59E0B", "#8B5CF6", "#EF4444", "#06B6D4"),
)

DARK_COLORS = ColorTokens(
    primary="#818CF8",
    primary_soft="#A5B4FC",
    secondary="#A1A1AA",
    accent_cyan="#818CF8",
    accent_cyan_bright="#A5B4FC",
    background="#09090B",
    container="#18181B",
    surface="#18181B",
    surface_muted="rgba(255, 255, 255, 0.04)",
    surface_hover="rgba(129, 140, 248, 0.10)",
    sidebar_bg="#09090B",
    text_primary="#FAFAFA",
    text_secondary="#D4D4D8",
    text_muted="#A1A1AA",
    border="#27272A",
    border_subtle="rgba(255, 255, 255, 0.08)",
    success="#34D399",
    warning="#FBBF24",
    danger="#F87171",
    info="#818CF8",
    violet="#A78BFA",
    grid="rgba(255, 255, 255, 0.08)",
    chart_series=("#818CF8", "#34D399", "#FBBF24", "#A78BFA", "#F87171", "#22D3EE"),
)

# Legacy-compatible named brand palette (used across charts and existing tests)
BRAND_PALETTE: dict[str, str] = {
    "navy": "#09090B",
    "navy_surface": "#18181B",
    "indigo": "#6366F1",
    "indigo_soft": "#818CF8",
    "cyan": "#6366F1",
    "cyan_bright": "#818CF8",
    "amber": "#F59E0B",
    "emerald": "#10B981",
    "rose": "#EF4444",
}


@dataclass(frozen=True)
class TypographyTokens:
    """Font families, size scale, and weight scale."""

    font_sans: str = (
        "'IBM Plex Sans', system-ui, -apple-system, BlinkMacSystemFont, "
        "'Segoe UI', Roboto, sans-serif"
    )
    font_mono: str = "'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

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
