"""Global CSS injection derived strictly from theme.tokens."""

from __future__ import annotations

import streamlit as st

from theme.tokens import MOTION, RADIUS, SHADOWS, SIZING, SPACING, TYPOGRAPHY


def build_global_css() -> str:
    """Generate global CSS variables and micro-interaction styles from design tokens."""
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

/* Balanced main container rhythm */
.stMainBlockContainer {{
  padding-left: clamp(1rem, 2.2vw, 2rem);
  padding-right: clamp(1rem, 2.2vw, 2rem);
}}

/* Consistent typography hierarchy */
h1, h2, h3, h4 {{
  font-family: var(--si-font-sans);
  letter-spacing: -0.02em;
}}

[data-testid="stCaptionContainer"] {{
  font-size: var(--si-font-xs);
  line-height: 1.45;
  opacity: 0.78;
}}

/* Modern translucent top navbar with crisp hairline divider */
[data-testid="stHeader"] {{
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--si-border-subtle);
}}

/* Consistent AdminCN / shadcn bordered card surfaces */
[data-testid="stVerticalBlockBorderWrapper"] {{
  border-radius: var(--si-radius-card);
  border-color: var(--si-border-subtle);
  box-shadow: var(--si-shadow-xs);
  transition: border-color var(--si-motion-fast) var(--si-motion-ease);
}}

/* Unified Global Toolbar surface (shared by Chart Toolbars & Table Toolbars) */
[class*="st-key-si_toolbar_"] {{
  background-color: var(--si-surface-muted);
  border: 1px solid var(--si-border-subtle);
  border-radius: var(--si-radius-pill);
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

/* Unified Form, Filter & Toolbar Control Sizing */
[data-testid="stTextInput"] input,
[data-testid="stDateInput"] input {{
  min-height: var(--si-control-h-md);
  font-size: var(--si-font-sm);
  border-radius: var(--si-radius-sm);
}}

[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {{
  min-height: var(--si-control-h-md);
  font-size: var(--si-font-sm);
  border-radius: var(--si-radius-sm);
}}

.stButton > button,
.stDownloadButton > button {{
  min-height: var(--si-control-h-md);
  font-size: var(--si-font-sm);
  font-weight: 500;
  border-radius: var(--si-radius-sm);
  padding: 0.375rem 0.875rem;
}}

/* Unified Data Table container styling */
[data-testid="stDataFrame"] {{
  border-radius: var(--si-radius-pill);
  overflow: hidden;
  font-variant-numeric: tabular-nums;
}}

[data-testid="stDataFrame"] > div {{
  border-radius: var(--si-radius-pill);
}}

/* AdminCN / shadcn/ui-style Pill Badges (applies to native st.badge & render_badge) */
[data-testid="stBadge"],
span[class*="stBadge"],
[data-testid="stMarkdownContainer"] .is-badge {{
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  border-radius: 9999px;
  border: 1px solid color-mix(in srgb, currentColor 22%, transparent);
  padding: 0.175rem 0.625rem;
  font-family: var(--si-font-sans);
  font-size: var(--si-font-xs);
  font-weight: 500;
  line-height: 1.25;
  letter-spacing: 0.01em;
  white-space: nowrap;
  transition:
    background-color var(--si-motion-fast) var(--si-motion-ease),
    border-color var(--si-motion-fast) var(--si-motion-ease);
}}

/* AdminCN / shadcn-inspired Sidebar Navigation */
[data-testid="stSidebarNav"] {{
  padding-top: 0.25rem;
  padding-bottom: 0.5rem;
}}

[data-testid="stSidebarNav"] ul {{
  gap: 0.15rem;
}}

[data-testid="stSidebarNav"] [data-testid="stNavSectionHeader"] {{
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  opacity: 0.65;
  padding: 0.75rem 0.75rem 0.25rem;
  margin-top: 0.25rem;
}}

[data-testid="stSidebarNavLink"] {{
  border-radius: var(--si-radius-pill);
  padding: 0.45rem 0.75rem;
  margin: 0.1rem 0.35rem;
  font-size: 0.875rem;
  font-weight: 500;
  border: 1px solid transparent;
  transition:
    background-color var(--si-motion-fast) var(--si-motion-ease),
    border-color var(--si-motion-fast) var(--si-motion-ease),
    color var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease);
}}

[data-testid="stSidebarNavLink"]:hover {{
  background-color: var(--si-surface-hover);
}}

[data-testid="stSidebarNavLink"][aria-current="page"] {{
  font-weight: 600;
  background-color: rgba(99, 102, 241, 0.14);
  border-color: rgba(99, 102, 241, 0.32);
  box-shadow: var(--si-shadow-xs);
}}

/* Modern shadcn/ui-style Segmented Control (Tab Switcher) */
[data-testid="stSegmentedControl"] [role="radiogroup"],
[data-testid="stButtonGroup"] {{
  background-color: var(--si-surface-muted);
  border: 1px solid var(--si-border-subtle);
  border-radius: 0.625rem;
  padding: 0.2rem;
  gap: 0.2rem;
}}

[data-testid="stSegmentedControl"] button,
[data-testid="stButtonGroup"] button {{
  border-radius: 0.45rem !important;
  border: 1px solid transparent !important;
  font-size: 0.84rem !important;
  font-weight: 500 !important;
  padding: 0.35rem 0.8rem !important;
  transition:
    background-color var(--si-motion-fast) var(--si-motion-ease),
    color var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease);
}}

[data-testid="stSegmentedControl"] button:hover,
[data-testid="stButtonGroup"] button:hover {{
  background-color: var(--si-surface-hover) !important;
}}

[data-testid="stSegmentedControl"] button[aria-pressed="true"],
[data-testid="stButtonGroup"] button[kind="segmented_controlActive"] {{
  background-color: var(--primary-color, #6366f1) !important;
  color: #ffffff !important;
  font-weight: 600 !important;
  box-shadow: var(--si-shadow-sm);
}}

/* Modern shadcn/ui-style Native Tab Panels (st.tabs) */
[data-baseweb="tab-list"] {{
  background-color: var(--si-surface-muted);
  border: 1px solid var(--si-border-subtle);
  border-radius: 0.625rem;
  padding: 0.25rem;
  gap: 0.25rem;
  width: fit-content;
}}

[data-baseweb="tab-highlight"],
[data-baseweb="tab-border"] {{
  display: none !important;
}}

[data-baseweb="tab"] {{
  border-radius: 0.45rem !important;
  padding: 0.4rem 0.95rem !important;
  font-size: 0.85rem !important;
  font-weight: 500 !important;
  border: none !important;
  transition:
    background-color var(--si-motion-fast) var(--si-motion-ease),
    color var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease);
}}

[data-baseweb="tab"]:hover {{
  background-color: var(--si-surface-hover) !important;
}}

[data-baseweb="tab"][aria-selected="true"] {{
  background-color: var(--primary-color, #6366f1) !important;
  color: #ffffff !important;
  font-weight: 600 !important;
  box-shadow: var(--si-shadow-sm);
}}

/* Tabular numerals & refined micro-interactions for KPI cards */
[data-testid="stMetric"] {{
  border-radius: var(--si-radius-card);
  transition:
    transform var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease),
    border-color var(--si-motion-fast) var(--si-motion-ease);
}}

[data-testid="stMetric"]:hover {{
  transform: translateY(-2px);
  box-shadow: var(--si-shadow-md);
}}

[data-testid="stMetricValue"] {{
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.02em;
}}

/* Smooth feedback on interactive controls */
.stButton > button,
.stDownloadButton > button {{
  transition:
    transform var(--si-motion-fast) var(--si-motion-ease),
    background-color var(--si-motion-fast) var(--si-motion-ease),
    border-color var(--si-motion-fast) var(--si-motion-ease),
    box-shadow var(--si-motion-fast) var(--si-motion-ease);
}}

.stButton > button:active,
.stDownloadButton > button:active {{
  transform: scale(0.985);
}}

/* Crisp focus-visible ring matching shadcn/ui */
.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible,
[data-testid="stSidebarNavLink"]:focus-visible,
[data-baseweb="tab"]:focus-visible {{
  outline: 2px solid var(--primary-color, #6366f1);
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
    """Inject global design-token CSS once per run."""
    st.html(GLOBAL_CSS)
