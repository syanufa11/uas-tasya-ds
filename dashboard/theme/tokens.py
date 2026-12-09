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
    primary_hover: str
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
    primary="#4e37b2",
    primary_soft="#dbd7f0",
    primary_hover="#452abb",
    secondary="#a09e9e",
    accent_cyan="#0088b3",
    accent_cyan_bright="#4e37b2",
    background="#fafbfe",
    container="#f4f0ff",
    surface="#ffffff",
    surface_muted="rgba(78, 55, 178, 0.04)",
    surface_hover="rgba(78, 55, 178, 0.08)",
    sidebar_bg="#ffffff",
    text_primary="#20202a",
    text_secondary="#585858",
    text_muted="#737373",
    border="#e7eaf0",
    border_subtle="rgba(0, 0, 0, 0.06)",
    success="#15803d",
    warning="#D97706",
    danger="#c4421d",
    info="#0088b3",
    violet="#4e37b2",
    grid="rgba(0, 0, 0, 0.06)",
    chart_series=("#4e37b2", "#0088b3", "#15803d", "#D97706", "#c4421d", "#a09e9e"),
)

DARK_COLORS = ColorTokens(
    primary="#A78BFA",
    primary_soft="rgba(167, 139, 250, 0.16)",
    primary_hover="#C4B5FD",
    secondary="#A1A1AA",
    accent_cyan="#38BDF8",
    accent_cyan_bright="#C4B5FD",
    background="#0C0D10",
    container="#1B1E24",
    surface="#14161B",
    surface_muted="rgba(255, 255, 255, 0.05)",
    surface_hover="rgba(167, 139, 250, 0.10)",
    sidebar_bg="#101216",
    text_primary="#F4F4F5",
    text_secondary="#A1A1AA",
    text_muted="#71717A",
    border="#27272A",
    border_subtle="rgba(255, 255, 255, 0.08)",
    success="#4ADE80",
    warning="#FBBF24",
    danger="#F87171",
    info="#38BDF8",
    violet="#A78BFA",
    grid="rgba(255, 255, 255, 0.07)",
    chart_series=("#A78BFA", "#38BDF8", "#4ADE80", "#FBBF24", "#F87171", "#A1A1AA"),
)

# Legacy-compatible named brand palette (used across charts and existing tests)
BRAND_PALETTE: dict[str, str] = {
    "navy": "#20202A",
    "navy_surface": "#FFFFFF",
    "indigo": "#4e37b2",
    "indigo_soft": "#7566C1",
    "cyan": "#0088b3",
    "cyan_bright": "#4B9B91",
    "amber": "#D97706",
    "emerald": "#15803D",
    "rose": "#c4421d",
}


@dataclass(frozen=True)
class TypographyTokens:
    """Font families, size scale, and weight scale."""

    font_sans: str = (
        "'Poppins', system-ui, -apple-system, BlinkMacSystemFont, "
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
    """Border radius tokens — SERVER360 15px card geometry."""

    sm: str = "0.375rem"    # 6px (buttons, inputs)
    md: str = "0.5rem"      # 8px (pills, nav items)
    lg: str = "0.9375rem"   # 15px (SERVER360 cards, panels)
    full: str = "9999px"    # avatars, circular badges


@dataclass(frozen=True)
class ShadowTokens:
    """SERVER360 soft elevation shadows."""

    xs: str = "0 1px 3px rgba(44, 101, 144, 0.06)"
    sm: str = "0px 0px 20px 0px rgba(44, 101, 144, 0.1)"
    md: str = "0px 4px 24px 0px rgba(44, 101, 144, 0.14)"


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
