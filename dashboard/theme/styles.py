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
    tab_track_bg = "rgba(15, 23, 42, 0.90)" if is_dark else "#f1f5f9"
    tab_track_border = "#1e293b" if is_dark else "#e2e8f0"
    tab_inactive_text = "#94a3b8" if is_dark else "#64748b"
    tab_active_bg = "rgba(30, 41, 59, 0.92)" if is_dark else "#ffffff"
    tab_active_text = "#ffffff" if is_dark else "#0f172a"
    tab_active_border = "rgba(51, 65, 85, 0.65)" if is_dark else "rgba(15, 23, 42, 0.08)"
    tab_active_shadow = (
        "0 1px 2px rgba(0, 0, 0, 0.45)"
        if is_dark
        else "0 1px 3px rgba(15, 23, 42, 0.09), 0 1px 2px rgba(15, 23, 42, 0.05)"
    )
    toggle_on_track = "#2563eb" if is_dark else "#2563eb"
    toggle_on_thumb = "#ffffff"
    toggle_off_track = "#334155" if is_dark else "#cbd5e1"
    toggle_off_thumb = "#ffffff"
    tag_bg = "#1e293b" if is_dark else "#f1f5f9"
    tag_text = "#e2e8f0" if is_dark else "#0f172a"
    tag_border = "rgba(51, 65, 85, 0.80)" if is_dark else "#e2e8f0"
    card_bg = "#0d1321" if is_dark else "#ffffff"
    card_border = "rgba(30, 41, 59, 0.85)" if is_dark else "#e2e8f0"
    card_hover_border = "rgba(51, 65, 85, 0.95)" if is_dark else "#cbd5e1"
    nav_active_bg = "rgba(37, 99, 235, 0.15)" if is_dark else "rgba(37, 99, 235, 0.10)"
    nav_active_border = "rgba(59, 130, 246, 0.35)" if is_dark else "rgba(37, 99, 235, 0.28)"
    nav_active_shadow = (
        "0 0 16px -2px rgba(59, 130, 246, 0.35)"
        if is_dark
        else "0 1px 3px rgba(37, 99, 235, 0.12)"
    )
    nav_active_text = "#ffffff" if is_dark else "#1d4ed8"
    nav_active_icon = "#60a5fa" if is_dark else "#2563eb"
    expander_bg = "#0e1320" if is_dark else "#ffffff"
    expander_header_bg = "rgba(20, 27, 45, 0.85)" if is_dark else "#f8fafc"
    expander_border = "#1e293b" if is_dark else "#e2e8f0"
    info_alert_bg = (
        (
            "linear-gradient(90deg, rgba(23, 37, 84, 0.42) 0%, "
            "rgba(30, 27, 75, 0.32) 50%, rgba(15, 23, 42, 0.50) 100%)"
        )
        if is_dark
        else "linear-gradient(90deg, rgba(239, 246, 255, 0.95) 0%, rgba(238, 242, 255, 0.85) 100%)"
    )
    info_alert_border = "rgba(30, 64, 175, 0.55)" if is_dark else "rgba(59, 130, 246, 0.30)"
    scrollbar_track = "#090d16" if is_dark else "#f8fafc"
    scrollbar_thumb = "#1e293b" if is_dark else "#cbd5e1"
    scrollbar_thumb_hover = "#334155" if is_dark else "#94a3b8"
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

/* Sleek thin scrollbar matching reference UI */
::-webkit-scrollbar {{
  width: 5px;
  height: 5px;
}}
::-webkit-scrollbar-track {{
  background: {scrollbar_track};
}}
::-webkit-scrollbar-thumb {{
  background: {scrollbar_thumb};
  border-radius: 9999px;
}}
::-webkit-scrollbar-thumb:hover {{
  background: {scrollbar_thumb_hover};
}}

/* Compact KPI metric delta caption so date ranges fit cleanly on 4-column grids */
[data-testid="stMetricDelta"],
[data-testid="stMetricDelta"] > div {{
  font-size: 0.72rem !important;
  line-height: 1.25 !important;
  white-space: normal !important;
  overflow: visible !important;
  text-overflow: clip !important;
}}

/* Allow long sub-stage labels in segmented control tabs to wrap cleanly */
[data-testid="stSegmentedControl"] button,
[data-testid="stSegmentedControl"] button p {{
  white-space: normal !important;
  height: auto !important;
  text-align: left !important;
  line-height: 1.3 !important;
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

/* Consistent deep-navy bordered card surfaces */
[data-testid="stVerticalBlockBorderWrapper"] {{
  background-color: {card_bg};
  border-radius: var(--si-radius-card);
  border-color: {card_border};
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.08);
  transition: border-color var(--si-motion-fast) var(--si-motion-ease);
}}

[data-testid="stVerticalBlockBorderWrapper"]:hover {{
  border-color: {card_hover_border};
}}

/* Sidebar & main accordion / expander cards */
[data-testid="stExpander"],
[data-testid="stExpander"] details {{
  background-color: {expander_bg} !important;
  border: 1px solid {expander_border} !important;
  border-radius: 0.75rem !important;
  overflow: hidden;
}}

[data-testid="stExpander"] details {{
  border: none !important;
}}

[data-testid="stExpander"] summary {{
  background-color: {expander_header_bg} !important;
  color: #e2e8f0 !important;
  transition: background-color var(--si-motion-fast) var(--si-motion-ease);
  display: flex !important;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}}

[data-testid="stExpander"] summary:hover {{
  background-color: #1a233a !important;
}}

[data-testid="stExpander"] summary > span {{
  display: flex !important;
  flex-direction: row-reverse !important;
  justify-content: space-between !important;
  align-items: center !important;
  width: 100% !important;
  gap: 0.5rem !important;
}}

[data-testid="stExpander"] summary [data-testid="stExpanderToggleIcon"],
[data-testid="stExpander"] summary [data-testid="stExpanderToggleIcon"] span,
[data-testid="stExpander"] summary [data-testid="stExpanderToggleIcon"] svg {{
  opacity: 1 !important;
  visibility: visible !important;
  color: #f1f5f9 !important;
  fill: #f1f5f9 !important;
  flex-shrink: 0 !important;
}}

[data-testid="stExpanderDetails"] {{
  background-color: {expander_bg} !important;
}}

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
  background-color: transparent !important;
  border: none !important;
  padding: 0 !important;
  min-height: auto !important;
  outline: none !important;
  box-shadow: none !important;
}}

[data-testid="stSidebar"]
  [data-testid="stFileUploaderDropzone"]:has(
    [data-testid="stFileUploaderDropzoneInstructions"]
  ) {{
  display: flex !important;
  flex-direction: column !important;
  align-items: stretch !important;
  gap: 0.5rem !important;
  background-color: rgba(15, 23, 42, 0.45) !important;
  border: 1px dashed rgba(71, 85, 105, 0.85) !important;
  border-radius: 0.65rem !important;
  padding: 0.75rem !important;
}}

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button[aria-label="Add files"] {{
  display: none !important;
}}

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"],
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] div,
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] ul {{
  overflow-x: hidden !important;
  scrollbar-width: none !important;
  max-width: 100% !important;
}}

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]::-webkit-scrollbar,
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] *::-webkit-scrollbar {{
  display: none !important;
  height: 0 !important;
  width: 0 !important;
}}

[data-testid="stSidebar"]
  [data-testid="stFileUploaderDropzone"]
  button[data-testid="stBaseButton-secondary"] {{
  width: 100% !important;
  background-color: #141b2d !important;
  border: 1px solid #334155 !important;
  border-radius: 0.5rem !important;
  padding: 0.55rem 1rem !important;
  color: #e2e8f0 !important;
  font-weight: 600 !important;
  justify-content: center !important;
}}

[data-testid="stSidebar"]
  [data-testid="stFileUploaderDropzone"]
  button[data-testid="stBaseButton-secondary"]:hover {{
  background-color: #1a233a !important;
  border-color: #475569 !important;
}}

[data-testid="stSidebar"] [data-testid="stFileUploaderDeleteBtn"] button,
[data-testid="stSidebar"] [data-testid="stFileUploaderDeleteBtn"] button:hover {{
  width: auto !important;
  min-width: auto !important;
  background: transparent !important;
  border: none !important;
  padding: 0 !important;
  box-shadow: none !important;
}}

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small,
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"] {{
  text-align: center !important;
  justify-content: center !important;
  color: #64748b !important;
  font-size: 0.68rem !important;
  width: 100% !important;
}}

.si-uploaded-label {{
  font-size: 0.85rem;
  font-weight: 500;
  color: #e2e8f0;
  margin-bottom: 0.35rem;
}}

[data-testid="stSidebar"] .st-key-si_uploaded_file_card {{
  background-color: #0b101d !important;
  border: 1px solid rgba(51, 65, 85, 0.75) !important;
  border-radius: 0.65rem !important;
  padding: 0.6rem 0.7rem !important;
}}

[data-testid="stSidebar"] .st-key-si_uploaded_file_card [data-testid="stHorizontalBlock"] {{
  align-items: center !important;
  gap: 0.35rem !important;
}}

[data-testid="stSidebar"] .st-key-si_uploaded_file_card [data-testid="stElementContainer"],
[data-testid="stSidebar"] .st-key-si_uploaded_file_card [data-testid="stMarkdownContainer"] {{
  margin: 0 !important;
  padding: 0 !important;
}}

.si-uploaded-file-row {{
  display: flex;
  align-items: center;
  gap: 0.6rem;
  min-width: 0;
  padding: 0.05rem 0;
}}

.si-uploaded-file-icon {{
  width: 2rem;
  height: 2rem;
  border-radius: 0.45rem;
  background-color: #f1f5f9;
  color: #0f172a;
  font-size: 0.62rem;
  font-weight: 800;
  letter-spacing: 0.03em;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}}

.si-uploaded-file-meta {{
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 0.1rem;
}}

.si-uploaded-file-name {{
  font-size: 0.82rem;
  font-weight: 600;
  color: #f1f5f9;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  line-height: 1.2;
}}

.si-uploaded-file-size {{
  font-size: 0.72rem;
  color: #94a3b8;
  line-height: 1.2;
}}

[data-testid="stSidebar"] .st-key-remove_uploaded_csv_btn {{
  display: flex !important;
  justify-content: flex-end !important;
  align-items: center !important;
}}

[data-testid="stSidebar"] .st-key-remove_uploaded_csv_btn button,
[data-testid="stSidebar"] .st-key-remove_uploaded_csv_btn button:hover {{
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0.15rem !important;
  min-height: auto !important;
  height: auto !important;
  width: auto !important;
  color: #94a3b8 !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
}}

[data-testid="stSidebar"] .st-key-remove_uploaded_csv_btn button:hover {{
  color: #f87171 !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] label[data-testid="stWidgetLabel"] p {{
  font-size: 0.72rem !important;
  color: #94a3b8 !important;
  font-weight: 500 !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] .stButton > button {{
  background-color: #161c2c !important;
  border: 1px solid rgba(51, 65, 85, 0.85) !important;
  border-radius: 0.5rem !important;
}}

[data-testid="stSidebar"] .stButton > button:hover {{
  background-color: #1f273d !important;
  border-color: #475569 !important;
}}

[data-testid="stSidebar"] [data-testid="stToggle"] label,
[data-testid="stSidebar"] [data-testid="stToggle"] label[data-baseweb="checkbox"] {{
  display: flex !important;
  flex-direction: row-reverse !important;
  justify-content: space-between !important;
  align-items: center !important;
  width: 100% !important;
}}

[data-testid="stSidebar"] [data-testid="stToggle"] [data-testid="stWidgetLabel"] {{
  margin-right: auto !important;
}}

.si-sync-meta {{
  margin-top: 0.25rem;
  margin-bottom: 0.5rem;
  padding: 0.6rem 0;
  border-top: 1px solid #1e293b;
  border-bottom: 1px solid #1e293b;
  font-family: var(--si-font-mono);
  font-size: 0.68rem;
  line-height: 1.65;
  color: #94a3b8;
}}

.si-sync-meta-row {{
  display: flex;
  align-items: center;
  gap: 0.35rem;
  flex-wrap: wrap;
}}

.si-sync-ver {{
  padding: 0.05rem 0.35rem;
  border-radius: 0.25rem;
  background: #1e293b;
  color: #e2e8f0;
  border: 1px solid rgba(51, 65, 85, 0.7);
  font-size: 0.64rem;
}}

[data-testid="stExpander"] summary > :has([data-testid="stExpanderToggleIcon"]) {{
  display: flex !important;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  gap: 0.5rem;
}}

[data-testid="stExpander"] summary [data-testid="stExpanderToggleIcon"] {{
  order: 2 !important;
  margin-left: auto !important;
  flex-shrink: 0;
}}

/* Gradient info callout banner (e.g., Batasan Objektif Bisnis) */
[data-testid="stAlert"] div[role="alert"] {{
  border-radius: 0.75rem !important;
}}

[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) div[role="alert"],
div[data-baseweb="notification"][kind="info"] {{
  background: {info_alert_bg} !important;
  border: 1px solid {info_alert_border} !important;
  border-radius: 0.75rem !important;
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

/* Soft Rounded Badges matching reference UI (tinted fill + crisp matching border ring) */
[data-testid="stBadge"],
span[class*="stBadge"],
[data-testid="stMarkdownContainer"] .is-badge {{
  display: inline-flex;
  align-items: center;
  gap: 0.375rem;
  border-radius: 0.375rem !important;
  border: none !important;
  box-shadow: inset 0 0 0 1px color-mix(in srgb, currentColor 38%, transparent);
  padding: 0.3rem 0.75rem;
  font-family: var(--si-font-sans);
  font-size: 0.75rem;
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
  border-radius: 0.5rem;
  padding: 0.42rem 0.75rem;
  margin: 0.08rem 0.35rem;
  font-size: 0.84rem;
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
  color: {nav_active_text} !important;
  background-color: {nav_active_bg} !important;
  border-color: {nav_active_border} !important;
  box-shadow: {nav_active_shadow};
  position: relative;
}}

[data-testid="stSidebarNavLink"][aria-current="page"]::after {{
  content: "";
  margin-left: auto;
  width: 6px;
  height: 6px;
  border-radius: 9999px;
  background-color: #60a5fa;
  box-shadow: 0 0 0 4px rgba(96, 165, 250, 0.22);
  flex-shrink: 0;
}}

[data-testid="stSidebarNavLink"][aria-current="page"] span[data-testid="stIconMaterial"] {{
  color: {nav_active_icon} !important;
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
  border: 1px solid {tab_track_border} !important;
  border-radius: 0.75rem !important;
  padding: 0.25rem !important;
  gap: 0.2rem !important;
  width: fit-content !important;
}}

[data-testid="stSegmentedControl"] button,
[data-testid="stButtonGroup"] button,
[data-testid="stBaseButton-segmented_control"] {{
  background-color: transparent !important;
  color: {tab_inactive_text} !important;
  border: 1px solid transparent !important;
  border-radius: 0.5rem !important;
  font-size: 0.78rem !important;
  font-weight: 500 !important;
  padding: 0.45rem 1rem !important;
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

/* Crisp focus-visible ring */
.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible,
[data-testid="stSidebarNavLink"]:focus-visible,
[data-baseweb="tab"]:focus-visible {{
  outline: 2px solid #3b82f6;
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

/* Reference UI (1.html) exact cards, icon boxes, gradient callout & sidebar pipeline footer */
.si-ref-section-head {{
  display: flex;
  align-items: center;
  gap: 0.625rem;
  margin-top: 0.5rem;
  margin-bottom: 0.75rem;
}}

.si-ref-section-icon {{
  width: 1.75rem;
  height: 1.75rem;
  border-radius: 0.5rem;
  background: rgba(59, 130, 246, 0.10);
  border: 1px solid rgba(59, 130, 246, 0.22);
  color: #60a5fa;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}}

.si-ref-section-title {{
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  margin: 0;
}}

.si-ref-grid {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
  margin-bottom: 0.25rem;
}}

@media (max-width: 768px) {{
  .si-ref-grid {{
    grid-template-columns: 1fr;
  }}
}}

.si-ref-status-row {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
  margin-top: 0.25rem;
  margin-bottom: 0.75rem;
  font-size: 0.75rem;
  color: #cbd5e1;
}}

.si-ref-status-pill {{
  display: inline-flex;
  align-items: center;
  gap: 0.375rem;
  padding: 0.2rem 0.65rem;
  border-radius: 9999px;
  font-size: 0.6875rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}}

.si-ref-status-completed {{
  background: rgba(16, 185, 129, 0.10);
  border: 1px solid rgba(16, 185, 129, 0.40);
  color: #34d399;
}}

.si-ref-status-partial {{
  background: rgba(245, 158, 11, 0.10);
  border: 1px solid rgba(245, 158, 11, 0.40);
  color: #fbbf24;
}}

.si-ref-status-other {{
  background: rgba(148, 163, 184, 0.10);
  border: 1px solid rgba(148, 163, 184, 0.35);
  color: #cbd5e1;
}}

.si-ref-code {{
  padding: 0.15rem 0.4rem;
  border-radius: 0.25rem;
  background: #1e293b;
  color: #93c5fd;
  font-family: var(--si-font-mono);
  font-size: 0.6875rem;
  border: 1px solid rgba(51, 65, 85, 0.7);
}}

.si-ref-card {{
  background-color: {card_bg};
  border: 1px solid {card_border};
  border-radius: 0.75rem;
  padding: 1.25rem;
  height: 100%;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.08);
  transition: border-color var(--si-motion-fast) var(--si-motion-ease);
}}

.si-ref-card:hover {{
  border-color: {card_hover_border};
}}

.si-ref-card-head {{
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.75rem;
}}

.si-ref-icon-box {{
  width: 2rem;
  height: 2rem;
  border-radius: 0.5rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}}

.si-ref-icon-blue {{
  background: rgba(59, 130, 246, 0.10);
  border: 1px solid rgba(59, 130, 246, 0.30);
  color: #60a5fa;
}}

.si-ref-icon-amber {{
  background: rgba(245, 158, 11, 0.10);
  border: 1px solid rgba(245, 158, 11, 0.30);
  color: #fbbf24;
}}

.si-ref-icon-emerald {{
  background: rgba(16, 185, 129, 0.10);
  border: 1px solid rgba(16, 185, 129, 0.30);
  color: #34d399;
}}

.si-ref-icon-purple {{
  background: rgba(192, 132, 252, 0.10);
  border: 1px solid rgba(126, 34, 206, 0.50);
  color: #d8b4fe;
}}

.si-ref-card-title {{
  font-size: 0.875rem;
  font-weight: 600;
  letter-spacing: 0.01em;
  margin: 0;
}}

.si-ref-card-body {{
  font-size: 0.8125rem;
  line-height: 1.625;
  opacity: 0.86;
  margin: 0;
}}

.si-ref-callout {{
  background: {info_alert_bg};
  border: 1px solid {info_alert_border};
  border-radius: 0.75rem;
  padding: 1.25rem;
  margin-top: 1rem;
  display: flex;
  align-items: flex-start;
  gap: 0.875rem;
  box-shadow: 0 10px 25px -10px rgba(23, 37, 84, 0.25);
}}

.si-ref-callout-icon {{
  width: 2.25rem;
  height: 2.25rem;
  border-radius: 0.5rem;
  background: rgba(37, 99, 235, 0.20);
  border: 1px solid rgba(59, 130, 246, 0.30);
  color: #60a5fa;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 0.125rem;
}}

.si-ref-callout-title {{
  font-size: 0.875rem;
  font-weight: 700;
  color: #93c5fd;
  margin: 0 0 0.25rem 0;
}}

.si-ref-callout-body {{
  font-size: 0.84rem;
  line-height: 1.6;
  margin: 0;
  opacity: 0.90;
}}

.si-ref-underline {{
  font-weight: 700;
  text-decoration: underline;
  text-decoration-color: #60a5fa;
  text-underline-offset: 2px;
}}

.si-sidebar-footer {{
  position: sticky;
  bottom: 0;
  z-index: 20;
  margin-top: 1rem;
  padding: 0.75rem 0.5rem;
  background-color: #070b13;
  border-top: 1px solid {expander_border};
  display: flex;
  align-items: center;
  gap: 0.75rem;
}}

.si-sidebar-avatar {{
  width: 1.75rem;
  height: 1.75rem;
  border-radius: 9999px;
  background: #1e293b;
  border: 1px solid #334155;
  color: #cbd5e1;
  font-size: 0.75rem;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}}

.si-sidebar-meta {{
  display: flex;
  flex-direction: column;
  min-width: 0;
}}

.si-sidebar-meta-title {{
  font-size: 0.75rem;
  font-weight: 500;
  line-height: 1.3;
}}

.si-sidebar-meta-ver {{
  font-size: 0.65rem;
  font-family: var(--si-font-mono);
  color: #34d399;
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
}}

.si-pulse-dot {{
  width: 6px;
  height: 6px;
  border-radius: 9999px;
  background-color: #34d399;
  display: inline-block;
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
