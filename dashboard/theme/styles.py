"""Global CSS injection derived strictly from theme.tokens."""

from __future__ import annotations

import streamlit as st

from theme.tokens import (
    MOTION,
    RADIUS,
    SHADOWS,
    SIZING,
    SPACING,
    TYPOGRAPHY,
    ThemeMode,
    get_active_theme_mode,
)


def build_global_css(mode: ThemeMode | None = None) -> str:
    """Generate global CSS variables and micro-interaction styles from design tokens."""
    resolved_mode = mode or "light"
    is_dark = resolved_mode == "dark"
    tab_track_bg = "#171717" if is_dark else "#f4f4f5"
    tab_inactive_text = "#a1a1a1" if is_dark else "#737373"
    tab_active_bg = "#262626" if is_dark else "#ffffff"
    tab_active_text = "#fafafa" if is_dark else "#0a0a0a"
    tab_active_border = "rgba(255, 255, 255, 0.18)" if is_dark else "rgba(0, 0, 0, 0.06)"
    tab_active_shadow = (
        "0 1px 2px rgba(0, 0, 0, 0.35)"
        if is_dark
        else "0 1px 3px rgba(0, 0, 0, 0.09), 0 1px 2px rgba(0, 0, 0, 0.05)"
    )
    toggle_on_track = "#fafafa" if is_dark else "#171717"
    toggle_on_thumb = "#0a0a0a" if is_dark else "#ffffff"
    toggle_off_track = "#262626" if is_dark else "#e5e5e5"
    toggle_off_thumb = "#fafafa" if is_dark else "#ffffff"
    tag_bg = "#262626" if is_dark else "#f4f4f5"
    tag_text = "#fafafa" if is_dark else "#171717"
    tag_border = "rgba(255, 255, 255, 0.14)" if is_dark else "#e5e5e5"
    card_bg = "#141416" if is_dark else "#ffffff"
    card_border = "rgba(255, 255, 255, 0.10)" if is_dark else "rgba(0, 0, 0, 0.08)"
    return f"""
<style>
:root {{
  --si-font-sans: {TYPOGRAPHY.font_sans};
  --si-font-mono: {TYPOGRAPHY.font_mono};
  --si-font-xs: {TYPOGRAPHY.size_xs};
  --si-font-sm: {TYPOGRAPHY.size_sm};
  --si-font-base: {TYPOGRAPHY.size_base};
  --si-space-xs: {SPACING.xs};
  --si-space-sm: {SPACING.sm};
  --si-space-md: {SPACING.md};
  --si-space-lg: {SPACING.lg};
  --si-space-xl: {SPACING.xl};
  --si-control-h-sm: {SIZING.control_height_sm};
  --si-control-h-md: {SIZING.control_height_md};
  --si-control-h-lg: {SIZING.control_height_lg};
  --si-toolbar-px: {SIZING.toolbar_padding_x};
  --si-toolbar-py: {SIZING.toolbar_padding_y};
  --si-toolbar-gap: {SIZING.toolbar_gap};
  --si-card-padding: {SIZING.card_padding};
  --si-motion-fast: {MOTION.fast};
  --si-motion-normal: {MOTION.normal};
  --si-motion-ease: {MOTION.ease};
  --si-radius-sm: {RADIUS.sm};
  --si-radius-pill: {RADIUS.md};
  --si-radius-card: {RADIUS.lg};
  --si-shadow-xs: {SHADOWS.xs};
  --si-shadow-sm: {SHADOWS.sm};
  --si-shadow-md: {SHADOWS.md};
  --si-border-subtle: rgba(128, 128, 128, 0.20);
  --si-surface-muted: rgba(128, 128, 128, 0.06);
  --si-surface-hover: rgba(128, 128, 128, 0.12);
}}

html {{
  scroll-behavior: smooth;
}}

/* Prevent accidental horizontal overflow across responsive viewports */
.stApp {{
  overflow-x: clip;
  font-family: var(--si-font-sans);
}}

/* Balanced AdminCN main container rhythm (max-w-360 = 1440px, px-6 py-6) */
.stMainBlockContainer {{
  max-width: 1440px;
  margin-left: auto;
  margin-right: auto;
  padding-left: clamp(1rem, 2vw, 1.5rem);
  padding-right: clamp(1rem, 2vw, 1.5rem);
}}

/* Consistent AdminCN typography hierarchy */
h1, h2, h3, h4 {{
  font-family: var(--si-font-sans);
  letter-spacing: -0.025em;
}}

[data-testid="stCaptionContainer"] {{
  font-size: var(--si-font-xs);
  line-height: 1.5;
  opacity: 0.78;
}}

/* AdminCN sticky top header with crisp hairline border */
[data-testid="stHeader"] {{
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--si-border-subtle);
}}

/* Consistent AdminCN / shadcn bordered card surfaces */
[data-testid="stVerticalBlockBorderWrapper"] {{
  background-color: {card_bg};
  border-radius: var(--si-radius-card);
  border-color: {card_border};
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
  transition: border-color var(--si-motion-fast) var(--si-motion-ease);
}}

/* Unified Global Toolbar surface (AdminCN calendar/analytics toolbar style) */
[class*="st-key-si_toolbar_"] {{
  background-color: var(--si-surface-muted);
  border: 1px solid var(--si-border-subtle);
  border-radius: 0.625rem;
  padding: var(--si-toolbar-py) var(--si-toolbar-px);
  margin-bottom: var(--si-space-sm);
}}

[class*="st-key-si_toolbar_"] [data-testid="stHorizontalBlock"] {{
  gap: var(--si-toolbar-gap);
  align-items: flex-end;
}}

[class*="st-key-si_toolbar_"] label[data-testid="stWidgetLabel"] {{
  font-size: var(--si-font-xs);
  font-weight: 500;
  margin-bottom: 0.25rem;
}}

/* Unified Form, Filter & Toolbar Control Sizing (AdminCN h-9 = 36px) */
[data-testid="stTextInput"] input,
[data-testid="stDateInput"] input {{
  min-height: 2.25rem;
  font-size: var(--si-font-sm);
  border-radius: var(--si-radius-sm);
}}

[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {{
  min-height: 2.25rem;
  font-size: var(--si-font-sm);
  border-radius: var(--si-radius-sm);
}}

.stButton > button,
.stDownloadButton > button {{
  min-height: 2.25rem;
  font-size: var(--si-font-sm);
  font-weight: 500;
  border-radius: var(--si-radius-sm);
  padding: 0.375rem 0.875rem;
}}

/* AdminCN / shadcn/ui Toggle Switch (high-contrast thumb in light & dark mode) */
[data-testid="stToggle"] label[data-baseweb="checkbox"] > div:first-of-type {{
  background-color: {toggle_off_track} !important;
  transition: background-color var(--si-motion-fast) var(--si-motion-ease);
}}

[data-testid="stToggle"] label[data-baseweb="checkbox"] > div:first-of-type > div {{
  background-color: {toggle_off_thumb} !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.25);
}}

[data-testid="stToggle"] label[data-baseweb="checkbox"]:has(input:checked) > div:first-of-type {{
  background-color: {toggle_on_track} !important;
}}

[data-testid="stToggle"]
  label[data-baseweb="checkbox"]:has(input:checked)
  > div:first-of-type
  > div {{
  background-color: {toggle_on_thumb} !important;
}}

/* AdminCN / shadcn/ui MultiSelect Tags (high-contrast chips in light & dark mode) */
span[data-baseweb="tag"],
[data-baseweb="tag"] {{
  background-color: {tag_bg} !important;
  color: {tag_text} !important;
  border: 1px solid {tag_border} !important;
  border-radius: 0.375rem !important;
}}

span[data-baseweb="tag"] *,
[data-baseweb="tag"] span,
[data-baseweb="tag"] svg {{
  color: {tag_text} !important;
  fill: {tag_text} !important;
}}

/* Unified Data Table container styling (keep overflow visible so hover toolbar isn't clipped) */
[data-testid="stDataFrame"] {{
  border-radius: 0.625rem;
  overflow: visible !important;
  font-variant-numeric: tabular-nums;
}}

[data-testid="stDataFrame"] > div {{
  border-radius: 0.625rem;
}}

/* Unified Global Chart & DataFrame Hover Toolbar (matches native Streamlit ElementToolbar) */
.js-plotly-plot .plotly .modebar {{
  background-color: {tab_track_bg} !important;
  border: 1px solid {tab_active_border} !important;
  border-radius: 0.5rem !important;
  padding: 2px 6px !important;
  box-shadow: {tab_active_shadow} !important;
  transition: opacity var(--si-motion-fast) var(--si-motion-ease);
}}

.js-plotly-plot .plotly .modebar.modebar--hover {{
  opacity: 0 !important;
  pointer-events: none;
}}

.js-plotly-plot:hover .plotly .modebar.modebar--hover {{
  opacity: 1 !important;
  pointer-events: auto;
}}

.js-plotly-plot .plotly .modebar-group {{
  background: transparent !important;
  padding-left: 2px !important;
  padding-right: 2px !important;
}}

.js-plotly-plot .plotly .modebar-btn path {{
  fill: {tab_inactive_text} !important;
  transition: fill var(--si-motion-fast) var(--si-motion-ease);
}}

.js-plotly-plot .plotly .modebar-btn:hover path,
.js-plotly-plot .plotly .modebar-btn.active path {{
  fill: {tab_active_text} !important;
}}

/* AdminCN / shadcn/ui-style Soft Rounded Badges (tinted fill + subtle matching ring, 6px radius) */
[data-testid="stBadge"],
span[class*="stBadge"],
[data-testid="stMarkdownContainer"] .is-badge {{
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  border-radius: 0.375rem !important;
  border: none !important;
  box-shadow: inset 0 0 0 1px color-mix(in srgb, currentColor 18%, transparent);
  padding: 0.2rem 0.55rem;
  font-family: var(--si-font-sans);
  font-size: var(--si-font-xs);
  font-weight: 500;
  line-height: 1.25;
  letter-spacing: 0.005em;
  white-space: nowrap;
  transition:
    background-color var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease);
}}

/* Larger, crisp AdminCN-style sidebar brand logo */
[data-testid="stSidebarHeader"] {{
  height: auto !important;
  min-height: 3.5rem !important;
  padding-top: 0.75rem !important;
  padding-bottom: 0.25rem !important;
  margin-bottom: 0 !important;
}}

[data-testid="stSidebarHeader"] img,
img[data-testid="stLogo"] {{
  height: 3rem !important;
  max-height: 3rem !important;
  width: auto !important;
  max-width: 100% !important;
}}

/* AdminCN Sidebar Navigation (neutral monochrome accent, crisp alignment) */
[data-testid="stSidebarNav"] {{
  padding-top: 0 !important;
  padding-bottom: 0.5rem;
}}

[data-testid="stSidebarNavItems"] {{
  padding-top: 0.25rem !important;
}}

[data-testid="stSidebarNav"] ul {{
  gap: 0.125rem;
}}

[data-testid="stSidebarNav"] [data-testid="stNavSectionHeader"] {{
  font-size: 0.7rem;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  opacity: 0.6;
  padding: 0.75rem 0.75rem 0.25rem;
  margin-top: 0.25rem;
}}

[data-testid="stSidebarNav"] ul > header:first-child [data-testid="stNavSectionHeader"],
[data-testid="stSidebarNav"] [data-testid="stNavSectionHeader"]:first-of-type {{
  padding-top: 0.25rem !important;
  margin-top: 0 !important;
}}

[data-testid="stSidebarNavLink"] {{
  border-radius: 0.375rem;
  padding: 0.4rem 0.75rem;
  margin: 0.08rem 0.35rem;
  font-size: 0.875rem;
  font-weight: 400;
  border: 1px solid transparent;
  transition:
    background-color var(--si-motion-fast) var(--si-motion-ease),
    color var(--si-motion-fast) var(--si-motion-ease);
}}

[data-testid="stSidebarNavLink"]:hover {{
  background-color: var(--si-surface-hover);
}}

[data-testid="stSidebarNavLink"][aria-current="page"] {{
  font-weight: 600;
  background-color: var(--si-surface-hover);
  border-color: var(--si-border-subtle);
}}

/* AdminCN / shadcn/ui Segmented Control (Tab Switcher) — track wraps buttons ONLY, not label */
[data-testid="stSegmentedControl"],
[data-testid="stButtonGroup"] {{
  background-color: transparent !important;
  border: none !important;
  padding: 0 !important;
}}

[data-testid="stSegmentedControl"] label[data-testid="stWidgetLabel"],
[data-testid="stButtonGroup"] label[data-testid="stWidgetLabel"] {{
  color: {tab_inactive_text} !important;
  font-size: 0.75rem !important;
  font-weight: 500 !important;
  margin-bottom: 0.35rem !important;
}}

[data-testid="stSegmentedControl"] [role="radiogroup"],
[data-testid="stButtonGroup"] > div:last-child {{
  display: inline-flex !important;
  background-color: {tab_track_bg} !important;
  border: 1px solid {tab_active_border} !important;
  border-radius: 0.5rem !important;
  padding: 0.2rem !important;
  gap: 0.15rem !important;
  width: fit-content !important;
}}

[data-testid="stSegmentedControl"] button,
[data-testid="stButtonGroup"] button,
[data-testid="stBaseButton-segmented_control"] {{
  background-color: transparent !important;
  color: {tab_inactive_text} !important;
  border: 1px solid transparent !important;
  border-radius: 0.45rem !important;
  font-size: 0.875rem !important;
  font-weight: 500 !important;
  padding: 0.35rem 0.85rem !important;
  box-shadow: none !important;
  transition:
    background-color var(--si-motion-fast) var(--si-motion-ease),
    color var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease);
}}

[data-testid="stSegmentedControl"] button:hover,
[data-testid="stButtonGroup"] button:hover,
[data-testid="stBaseButton-segmented_control"]:hover {{
  background-color: transparent !important;
  color: {tab_active_text} !important;
}}

[data-testid="stSegmentedControl"] button[aria-pressed="true"],
[data-testid="stSegmentedControl"] button[aria-checked="true"],
[data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stButtonGroup"] button[aria-checked="true"],
[data-testid="stSegmentedControl"] button[data-testid="stBaseButton-segmented_controlActive"],
[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"],
[data-testid="stButtonGroup"] button[kind="segmented_controlActive"] {{
  background-color: {tab_active_bg} !important;
  color: {tab_active_text} !important;
  border: 1px solid {tab_active_border} !important;
  border-radius: 0.45rem !important;
  font-weight: 500 !important;
  box-shadow: {tab_active_shadow} !important;
}}

/* AdminCN / shadcn/ui Native Tab Panels (st.tabs) */
[data-baseweb="tab-list"] {{
  background-color: {tab_track_bg} !important;
  border: none !important;
  border-radius: 0.625rem !important;
  padding: 0.2rem !important;
  gap: 0.15rem !important;
  width: fit-content !important;
}}

[data-baseweb="tab-highlight"],
[data-baseweb="tab-border"] {{
  display: none !important;
}}

[data-baseweb="tab"] {{
  background-color: transparent !important;
  color: {tab_inactive_text} !important;
  border-radius: 0.45rem !important;
  padding: 0.35rem 0.85rem !important;
  font-size: 0.875rem !important;
  font-weight: 500 !important;
  border: 1px solid transparent !important;
  transition:
    background-color var(--si-motion-fast) var(--si-motion-ease),
    color var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease);
}}

[data-baseweb="tab"]:hover {{
  background-color: transparent !important;
  color: {tab_active_text} !important;
}}

[data-baseweb="tab"][aria-selected="true"] {{
  background-color: {tab_active_bg} !important;
  color: {tab_active_text} !important;
  border: 1px solid {tab_active_border} !important;
  font-weight: 500 !important;
  box-shadow: {tab_active_shadow} !important;
}}

/* Tabular numerals & calm AdminCN KPI cards */
[data-testid="stMetric"] {{
  background-color: {card_bg};
  border-radius: var(--si-radius-card);
  border-color: {card_border};
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
  transition: border-color var(--si-motion-fast) var(--si-motion-ease);
}}

[data-testid="stMetric"]:hover {{
  border-color: rgba(128, 128, 128, 0.38);
}}

[data-testid="stMetricValue"] {{
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.025em;
}}

/* Smooth feedback on interactive controls */
.stButton > button,
.stDownloadButton > button {{
  transition:
    background-color var(--si-motion-fast) var(--si-motion-ease),
    border-color var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease);
}}

/* Crisp focus-visible ring matching AdminCN / shadcn/ui */
.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible,
[data-testid="stSidebarNavLink"]:focus-visible,
[data-baseweb="tab"]:focus-visible {{
  outline: 2px solid #a1a1a1;
  outline-offset: 2px;
}}

/* Reusable Skeleton Loader animation */
@keyframes si-shimmer {{
  0% {{ background-position: 200% 0; }}
  100% {{ background-position: -200% 0; }}
}}

.si-skeleton {{
  background: linear-gradient(
    90deg,
    var(--si-surface-muted) 25%,
    var(--si-surface-hover) 50%,
    var(--si-surface-muted) 75%
  );
  background-size: 200% 100%;
  animation: si-shimmer 1.4s ease-in-out infinite;
  border-radius: var(--si-radius-sm);
}}

/* Reusable Avatar circle */
.si-avatar {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 9999px;
  font-family: var(--si-font-sans);
  font-weight: 600;
  background: rgba(99, 102, 241, 0.16);
  border: 1px solid rgba(99, 102, 241, 0.35);
  color: inherit;
  flex-shrink: 0;
}}

/* Accessible reduced-motion override */
@media (prefers-reduced-motion: reduce) {{
  html {{
    scroll-behavior: auto;
  }}

  .si-skeleton,
  [data-testid="stMetric"],
  .stButton > button,
  .stDownloadButton > button,
  [data-testid="stSidebarNavLink"],
  [data-baseweb="tab"],
  [data-testid="stSegmentedControl"] button,
  [data-testid="stButtonGroup"] button {{
    animation: none !important;
    transition: none !important;
    transform: none !important;
  }}
}}
</style>
"""


GLOBAL_CSS = build_global_css()


def inject_global_styles() -> None:
    """Inject theme-aware global design-token CSS once per run."""
    st.html(build_global_css(get_active_theme_mode()))
