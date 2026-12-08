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
    get_color_tokens,
)


def build_global_css(mode: ThemeMode | None = None) -> str:
    """Generate global CSS variables and micro-interaction styles from design tokens."""
    resolved_mode = mode or "light"
    is_dark = resolved_mode == "dark"
    colors = get_color_tokens(resolved_mode)
    tab_track_bg = "#14161B" if is_dark else "#F1EFEA"
    tab_track_border = "#27272A" if is_dark else "#E4E2DD"
    tab_inactive_text = "#A1A1AA" if is_dark else "#52525B"
    tab_active_bg = "#1B1E24" if is_dark else "#FFFFFF"
    tab_active_text = "#F4F4F5" if is_dark else "#4e37b2"
    tab_active_border = "#3F3F46" if is_dark else "#D4D2CC"
    tab_active_shadow = (
        "0 1px 2px rgba(0, 0, 0, 0.25)"
        if is_dark
        else "0 1px 2px rgba(0, 0, 0, 0.05)"
    )
    toggle_on_track = colors.primary
    toggle_on_thumb = "#FFFFFF"
    toggle_off_track = "#3F3F46" if is_dark else "#D4D4D8"
    toggle_off_thumb = "#FFFFFF"
    tag_bg = "#1B1E24" if is_dark else "#F1EFEA"
    tag_text = colors.text_primary
    tag_border = "#27272A" if is_dark else "#E4E2DD"
    card_bg = colors.surface
    container_bg = colors.container
    card_border = colors.border
    card_hover_border = "#3F3F46" if is_dark else "#C8C5BE"
    nav_active_bg = "rgba(45, 212, 191, 0.10)" if is_dark else "rgba(78, 55, 178, 0.08)"
    nav_active_border = "rgba(45, 212, 191, 0.24)" if is_dark else "rgba(78, 55, 178, 0.20)"
    nav_active_shadow = "none"
    nav_active_text = "#5EEAD4" if is_dark else "#4e37b2"
    nav_active_icon = colors.primary
    nav_active_dot_ring = (
        "rgba(45, 212, 191, 0.20)" if is_dark else "rgba(15, 76, 92, 0.16)"
    )
    expander_bg = colors.surface
    expander_header_hover_bg = "#1B1E24" if is_dark else "#F1EFEA"
    expander_text = colors.text_primary
    expander_icon = "#A1A1AA" if is_dark else "#52525B"
    expander_border = colors.border
    dropzone_bg = "#14161B" if is_dark else "#F8F7F4"
    dropzone_border = "#27272A" if is_dark else "#D4D2CC"
    dropzone_btn_bg = "#1B1E24" if is_dark else "#FFFFFF"
    dropzone_btn_border = "#3F3F46" if is_dark else "#D4D2CC"
    dropzone_btn_text = colors.text_primary
    dropzone_btn_hover_bg = "#27272A" if is_dark else "#F1EFEA"
    sidebar_ctrl_bg = "#14161B" if is_dark else "#FFFFFF"
    sidebar_ctrl_border = "#27272A" if is_dark else "#E4E2DD"
    sidebar_ctrl_hover_bg = "#1B1E24" if is_dark else "#EAE7E1"
    uploaded_card_bg = "#14161B" if is_dark else "#FFFFFF"
    uploaded_icon_bg = "#1B1E24" if is_dark else "#F1EFEA"
    uploaded_icon_text = "#5EEAD4" if is_dark else "#0F4C5C"
    sync_ver_bg = "#1B1E24" if is_dark else "#F1EFEA"
    sidebar_footer_bg = colors.sidebar_bg
    sidebar_avatar_bg = "#1B1E24" if is_dark else "#EAE7E1"
    sidebar_avatar_border = "#27272A" if is_dark else "#D4D2CC"
    gauge_track_bg = "#27272A" if is_dark else "#E4E2DD"
    info_alert_bg = "#0C2335" if is_dark else "#F0F9FF"
    info_alert_border = "rgba(56, 189, 248, 0.25)" if is_dark else "rgba(3, 105, 161, 0.20)"
    ref_code_bg = "#1B1E24" if is_dark else "#F1EFEA"
    ref_code_text = "#5EEAD4" if is_dark else "#0F4C5C"
    ref_blue_bg = "rgba(56, 189, 248, 0.10)" if is_dark else "#F0F9FF"
    ref_blue_border = "rgba(56, 189, 248, 0.24)" if is_dark else "#BAE6FD"
    ref_amber_bg = "rgba(251, 191, 36, 0.10)" if is_dark else "#FFFBEB"
    ref_amber_border = "rgba(251, 191, 36, 0.24)" if is_dark else "#FDE68A"
    ref_emerald_bg = "rgba(74, 222, 128, 0.10)" if is_dark else "#F0FDF4"
    ref_emerald_border = "rgba(74, 222, 128, 0.24)" if is_dark else "#BBF7D0"
    ref_purple_bg = "rgba(167, 139, 250, 0.10)" if is_dark else "#F5F3FF"
    ref_purple_border = "rgba(167, 139, 250, 0.24)" if is_dark else "#DDD6FE"
    ref_other_bg = "rgba(161, 161, 170, 0.10)" if is_dark else "#F1EFEA"
    ref_other_border = "rgba(161, 161, 170, 0.22)" if is_dark else "#E4E2DD"
    ref_callout_shadow = "none"
    hero_grid_line = "transparent"
    hero_banner_bg = "#14161B" if is_dark else "#F1EFEA"
    hero_avatar_bg = "#2DD4BF" if is_dark else "#0F4C5C"
    hero_avatar_shadow = "none"
    sub_active_bg = "rgba(45, 212, 191, 0.10)" if is_dark else "rgba(15, 76, 92, 0.08)"
    sub_hover_bg = "rgba(255, 255, 255, 0.04)" if is_dark else "rgba(24, 24, 27, 0.04)"
    stage_pill_neutral_bg = "#1B1E24" if is_dark else "#F1EFEA"
    stage_avatar_bg = "rgba(45, 212, 191, 0.12)" if is_dark else "rgba(15, 76, 92, 0.08)"
    scrollbar_track = colors.background
    scrollbar_thumb = "#27272A" if is_dark else "#D4D2CC"
    scrollbar_thumb_hover = "#3F3F46" if is_dark else "#A1A1AA"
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

/* SERVER360 uses a fluid Bootstrap container with 15px gutters. */
.stMainBlockContainer {{
  max-width: none;
  margin-left: auto;
  margin-right: auto;
  padding-left: clamp(0.9375rem, 2vw, 1.875rem);
  padding-right: clamp(0.9375rem, 2vw, 1.875rem);
}}

/* Give the sidebar its own surface, distinct from the main body background (#fafbfe). */
[data-testid="stAppViewContainer"] > .main {{
  background-color: {colors.background};
}}

[data-testid="stSidebar"] {{
  background-color: {colors.sidebar_bg} !important;
}}

/* SERVER360 body and heading typography */
body, .stApp {{
  color: {colors.text_secondary};
  font-size: 14px;
  font-weight: 400;
  line-height: 1.8;
  letter-spacing: 1px;
}}

h1, h2, h3, h4 {{
  font-family: var(--si-font-sans);
  color: {colors.text_primary};
  font-weight: 500;
  line-height: 1.5;
  letter-spacing: normal;
}}

[data-testid="stMainBlockContainer"] h1 {{
  font-size: clamp(1.5rem, 2vw, 1.875rem);
  margin-top: 0.35rem;
  margin-bottom: 0.25rem;
}}

.si-page-description {{
  margin: 0;
  color: {colors.text_secondary};
  font-size: 0.875rem;
  line-height: 1.8;
}}

[data-testid="stCaptionContainer"] {{
  font-size: var(--si-font-xs);
  line-height: 1.5;
  opacity: 0.78;
}}

/* Editorial top header with crisp 1px structural hairline */
[data-testid="stHeader"] {{
  min-height: 73px;
  height: 73px;
  background: {colors.surface};
  box-shadow: none;
  border-bottom: 1px solid {card_border};
}}

/* Server360-inspired top workspace bar */
.si-server360-topbar {{
  position: fixed;
  z-index: 99;
  top: 0;
  left: max(300px, calc((100vw - 300px) * 0.16));
  right: 0;
  height: 73px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0 clamp(1rem, 2vw, 1.5rem);
  border-bottom: 1px solid {card_border};
  background: {colors.surface};
  font-family: var(--si-font-sans);
  pointer-events: none;
}}

.si-server360-breadcrumb {{
  display: flex;
  align-items: center;
  gap: 0.55rem;
  min-width: 0;
  color: {colors.text_muted};
  font-size: 0.82rem;
  letter-spacing: 0;
}}

.si-server360-breadcrumb strong {{
  overflow: hidden;
  color: {colors.text_primary};
  text-overflow: ellipsis;
  white-space: nowrap;
}}

.si-server360-breadcrumb-separator {{
  opacity: 0.65;
}}

.si-server360-status {{
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  flex: none;
  color: {colors.text_secondary};
  font-size: 0.78rem;
  letter-spacing: 0;
}}

.si-server360-status-dot {{
  width: 8px;
  height: 8px;
  border-radius: 999px;
  background: {colors.success};
  box-shadow: 0 0 0 4px color-mix(in srgb, {colors.success} 16%, transparent);
}}

/* Native Streamlit navigation approximates the SERVER360 300px desktop sidebar. */
[data-testid="stSidebar"] {{
  width: 300px !important;
  border-right: 1px solid {card_border};
}}

[data-testid="stMainBlockContainer"] {{
  padding-top: 6.5rem;
  padding-bottom: 2rem;
}}

[data-testid="stSidebarNavSectionHeader"] {{
  color: {colors.text_muted};
  font-weight: 500;
  letter-spacing: 0;
}}

[data-testid="stSidebarNavLink"] {{
  min-height: 42px;
  border-radius: 0.375rem;
  letter-spacing: 0;
}}

[data-testid="stSidebarNavLink"][aria-current="page"] {{
  color: {nav_active_text} !important;
  background: {colors.primary_soft} !important;
  border-color: transparent !important;
  box-shadow: none;
}}

@media (max-width: 768px) {{
  [data-testid="stHeader"] {{
    min-height: 64px;
    height: 64px;
  }}

  .si-server360-topbar {{
    left: 0;
    right: 0;
    height: 64px;
    padding: 0 0.875rem 0 3.75rem;
  }}

  .si-server360-breadcrumb-root,
  .si-server360-breadcrumb-separator,
  .si-server360-status {{
    display: none;
  }}

  [data-testid="stSidebar"] {{
    width: min(300px, 88dvw) !important;
  }}

  [data-testid="stMainBlockContainer"] {{
    padding-top: 5.75rem;
    padding-left: 0.875rem;
    padding-right: 0.875rem;
  }}

  [data-testid="stSidebarNavLink"] {{
    min-height: 44px;
  }}
}}

/* Hide Deploy button, Stop/Status icon, Streamlit footer, and Print/version in 3-dot menu */
[data-testid="stAppDeployButton"],
.stDeployButton,
[data-testid="stStatusWidget"],
footer,
[data-testid="stFooter"],
[class^="viewerBadge_"],
[data-testid="manage-app-button"],
[data-testid="stMainMenuList"] + div,
[data-testid="stMainMenuList"] > :nth-last-child(1 of [role="separator"])
  + button[role="menuitem"] {{
  display: none !important;
  visibility: hidden !important;
}}

/* Matte editorial card surfaces with crisp 1px structural hairline */
[data-testid="stVerticalBlockBorderWrapper"] {{
  background: {card_bg};
  border-radius: 15px;
  border-color: {card_border};
  box-shadow: 0 4px 20px rgba(44, 101, 144, 0.08);
  transition: border-color 0.18s ease;
}}

[data-testid="stVerticalBlockBorderWrapper"]:hover {{
  border-color: {card_hover_border};
}}

/* Tight, clean header & divider spacing inside bordered cards */
[data-testid="stVerticalBlockBorderWrapper"] h4 {{
  padding-top: 0 !important;
  padding-bottom: 0 !important;
  margin-top: 0 !important;
  margin-bottom: 0 !important;
}}

[data-testid="stVerticalBlockBorderWrapper"] hr {{
  margin-top: 0.35rem !important;
  margin-bottom: 0.55rem !important;
  border-color: {card_border} !important;
}}

/* Tabular-numeral KPI metric cards (matte, zero hover-lift) */
[data-testid="stMetric"] {{
  background: {card_bg};
  border-radius: 0.375rem;
  border-color: {card_border} !important;
  transition: border-color 0.18s ease;
}}

[data-testid="stMetric"]:hover {{
  border-color: {card_hover_border} !important;
}}

[data-testid="stMetricValue"] {{
  font-family: var(--si-font-mono) !important;
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.02em;
}}

/* Clinical single-tone completion bar for KPI coverage card */
.si-gauge-track {{
  width: 100%;
  height: 6px;
  background: {gauge_track_bg};
  border-radius: 2px;
  overflow: hidden;
  margin-top: 0.5rem;
}}

.si-gauge-fill {{
  height: 100%;
  border-radius: 2px;
  background: {toggle_on_track};
}}

/* Sidebar & main accordion / expander cards */
[data-testid="stExpander"],
[data-testid="stExpander"] details {{
  background-color: {expander_bg} !important;
  border: 1px solid {expander_border} !important;
  border-radius: 0.375rem !important;
  overflow: hidden;
}}

[data-testid="stExpander"] details {{
  border: none !important;
}}

[data-testid="stExpander"] summary {{
  background-color: {card_bg} !important;
  color: {expander_text} !important;
  transition: background-color var(--si-motion-fast) var(--si-motion-ease);
  display: flex !important;
  flex-direction: row !important;
  align-items: center !important;
  justify-content: space-between !important;
  gap: 0.625rem !important;
  padding: 0.75rem 1rem !important;
}}

[data-testid="stExpander"] details[open] > summary {{
  border-bottom: 1px solid {card_border} !important;
}}

[data-testid="stExpander"] summary:hover {{
  background-color: {expander_header_hover_bg} !important;
}}

[data-testid="stExpander"] summary > span {{
  display: flex !important;
  flex-direction: row-reverse !important;
  justify-content: space-between !important;
  align-items: center !important;
  width: 100% !important;
  gap: 0.625rem !important;
}}

[data-testid="stExpander"] summary [data-testid="stExpanderToggleIcon"],
[data-testid="stExpander"] summary [data-testid="stExpanderToggleIcon"] span,
[data-testid="stExpander"] summary [data-testid="stExpanderToggleIcon"] svg {{
  width: auto !important;
  height: auto !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  opacity: 1 !important;
  visibility: visible !important;
  color: {expander_icon} !important;
  fill: {expander_icon} !important;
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
  background-color: {dropzone_bg} !important;
  border: 1px dashed {dropzone_border} !important;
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
  background-color: {dropzone_btn_bg} !important;
  border: 1px solid {dropzone_btn_border} !important;
  border-radius: 0.5rem !important;
  padding: 0.55rem 1rem !important;
  color: {dropzone_btn_text} !important;
  font-weight: 600 !important;
  justify-content: center !important;
}}

[data-testid="stSidebar"]
  [data-testid="stFileUploaderDropzone"]
  button[data-testid="stBaseButton-secondary"]:hover {{
  background-color: {dropzone_btn_hover_bg} !important;
  border-color: {card_hover_border} !important;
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
  color: {colors.text_muted} !important;
  font-size: 0.68rem !important;
  width: 100% !important;
}}

.si-uploaded-label {{
  font-size: 0.85rem;
  font-weight: 500;
  color: {colors.text_primary};
  margin-bottom: 0.35rem;
}}

[data-testid="stSidebar"] .st-key-si_uploaded_file_card {{
  background-color: {uploaded_card_bg} !important;
  border: 1px solid {card_border} !important;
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
  background-color: {uploaded_icon_bg};
  color: {uploaded_icon_text};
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
  color: {colors.text_primary};
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  line-height: 1.2;
}}

.si-uploaded-file-size {{
  font-size: 0.72rem;
  color: {colors.text_muted};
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
  color: {colors.text_muted} !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
}}

[data-testid="stSidebar"] .st-key-remove_uploaded_csv_btn button:hover {{
  color: {colors.danger} !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] label[data-testid="stWidgetLabel"] p {{
  font-size: 0.72rem !important;
  color: {colors.text_muted} !important;
  font-weight: 500 !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] .stButton > button {{
  background-color: {sidebar_ctrl_bg} !important;
  border: 1px solid {sidebar_ctrl_border} !important;
  border-radius: 0.5rem !important;
  color: {colors.text_primary} !important;
}}

[data-testid="stSidebar"] .stButton > button:hover {{
  background-color: {sidebar_ctrl_hover_bg} !important;
  border-color: {card_hover_border} !important;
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
  border-top: 1px solid {card_border};
  border-bottom: 1px solid {card_border};
  font-family: var(--si-font-mono);
  font-size: 0.68rem;
  line-height: 1.65;
  color: {colors.text_muted};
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
  background: {sync_ver_bg};
  color: {colors.text_primary};
  border: 1px solid {card_border};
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
  min-height: 44px;
  border-radius: 0.75rem;
  padding: 0.56rem 0.75rem;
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
  background-color: {nav_active_icon};
  box-shadow: 0 0 0 4px {nav_active_dot_ring};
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
  outline: 2px solid {colors.primary};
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
  background: {ref_blue_bg};
  border: 1px solid {ref_blue_border};
  color: {colors.primary};
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}}

.si-ref-section-title {{
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: {colors.text_primary};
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
  color: {colors.text_secondary};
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
  background: {ref_emerald_bg};
  border: 1px solid {ref_emerald_border};
  color: {colors.success};
}}

.si-ref-status-partial {{
  background: {ref_amber_bg};
  border: 1px solid {ref_amber_border};
  color: {colors.warning};
}}

.si-ref-status-other {{
  background: {ref_other_bg};
  border: 1px solid {ref_other_border};
  color: {colors.text_secondary};
}}

.si-ref-code {{
  padding: 0.15rem 0.4rem;
  border-radius: 0.25rem;
  background: {ref_code_bg};
  color: {ref_code_text};
  font-family: var(--si-font-mono);
  font-size: 0.6875rem;
  border: 1px solid {card_border};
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
  background: {ref_blue_bg};
  border: 1px solid {ref_blue_border};
  color: {colors.primary};
}}

.si-ref-icon-amber {{
  background: {ref_amber_bg};
  border: 1px solid {ref_amber_border};
  color: {colors.warning};
}}

.si-ref-icon-emerald {{
  background: {ref_emerald_bg};
  border: 1px solid {ref_emerald_border};
  color: {colors.success};
}}

.si-ref-icon-purple {{
  background: {ref_purple_bg};
  border: 1px solid {ref_purple_border};
  color: {colors.violet};
}}

.si-ref-card-title {{
  font-size: 0.875rem;
  font-weight: 600;
  letter-spacing: 0.01em;
  color: {colors.text_primary};
  margin: 0;
}}

.si-ref-card-body {{
  font-size: 0.8125rem;
  line-height: 1.625;
  color: {colors.text_secondary};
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
  box-shadow: {ref_callout_shadow};
}}

.si-ref-callout-icon {{
  width: 2.25rem;
  height: 2.25rem;
  border-radius: 0.5rem;
  background: {ref_blue_bg};
  border: 1px solid {ref_blue_border};
  color: {colors.primary};
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 0.125rem;
}}

.si-ref-callout-title {{
  font-size: 0.875rem;
  font-weight: 700;
  color: {nav_active_text};
  margin: 0 0 0.25rem 0;
}}

.si-ref-callout-body {{
  font-size: 0.84rem;
  line-height: 1.6;
  color: {colors.text_secondary};
  margin: 0;
}}

.si-ref-underline {{
  font-weight: 700;
  color: {colors.text_primary};
  text-decoration: underline;
  text-decoration-color: {colors.primary};
  text-underline-offset: 2px;
}}

.si-sidebar-footer {{
  position: sticky;
  bottom: 0;
  z-index: 20;
  margin-top: 1rem;
  padding: 0.75rem 0.5rem;
  background-color: {sidebar_footer_bg};
  border-top: 1px solid {expander_border};
  display: flex;
  align-items: center;
  gap: 0.75rem;
}}

.si-sidebar-avatar {{
  width: 1.75rem;
  height: 1.75rem;
  border-radius: 9999px;
  background: {sidebar_avatar_bg};
  border: 1px solid {sidebar_avatar_border};
  color: {colors.text_secondary};
  font-size: 0.75rem;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}}

.si-pagination-info {{
  color: {"#8B8B8B" if is_dark else colors.text_muted};
  font-size: 0.875rem;
  white-space: nowrap;
  padding: 0 0.25rem;
  min-width: max-content;
}}

.si-pagination-ellipsis {{
  color: {"#D4D4D4" if is_dark else colors.text_muted};
  padding: 0 0.25rem;
  font-weight: 600;
}}

[class*="st-key-si_pagination_controls_"] {{
  width: 100%;
}}

[class*="st-key-si_pagination_controls_"] [data-testid="stHorizontalBlock"] {{
  display: flex;
  justify-content: flex-end;
  width: 100%;
  align-items: center;
  gap: 0.45rem;
}}

[class*="st-key-si_pagination_controls_"] [data-testid="stElementContainer"] {{
  flex: 0 0 auto;
  width: auto;
}}

[class*="st-key-si_pagination_controls_"]
[data-testid="stElementContainer"]:has(.si-pagination-spacer) {{
  flex: 1 1 auto !important;
  min-width: 1rem;
}}

.si-pagination-spacer {{
  flex: 1 1 auto;
  width: 100%;
}}

[class*="st-key-si_pagination_controls_"] .si-pagination-ellipsis {{
  min-width: 1.5rem;
  text-align: center;
  align-self: center;
}}

[class*="st-key-si_pagination_controls_"] button[kind="secondary"] {{
  background: {"#292929" if is_dark else "#E4E4E7"};
  border-color: {"#292929" if is_dark else "#E4E4E7"};
  color: {"#F4F4F4" if is_dark else "#18181B"};
  border-radius: 0.55rem;
  min-height: 2.625rem;
  padding: 0 0.85rem;
  font-weight: 500;
}}

[class*="st-key-si_pagination_controls_"] button[kind="primary"] {{
  background: {"#E7E7E7" if is_dark else "#18181B"};
  border-color: {"#E7E7E7" if is_dark else "#18181B"};
  color: {"#171717" if is_dark else "#FFFFFF"};
  border-radius: 0.55rem;
  min-height: 2.625rem;
  padding: 0 0.85rem;
  font-weight: 600;
}}

[class*="st-key-si_pagination_controls_"] button[kind="secondary"]:hover:not(:disabled) {{
  background: {colors.surface_hover};
  border-color: {colors.border};
}}

[class*="st-key-si_pagination_controls_"] button:disabled {{
  color: {"#777777" if is_dark else colors.text_muted};
  opacity: 1;
  background: transparent;
  border-color: transparent;
}}

/* 10 Stages Grid & Detail Profile (kept global so rerun transitions never flash unstyled text) */
.si-hero-wrap {{
  border: 1px solid {colors.border};
  border-radius: 14px;
  overflow: hidden;
  background: {colors.surface};
  margin-bottom: 1rem;
}}

.si-hero-banner {{
  height: 76px;
  background-color: {hero_banner_bg};
  background-image:
    linear-gradient({hero_grid_line} 1px, transparent 1px),
    linear-gradient(90deg, {hero_grid_line} 1px, transparent 1px);
  background-size: 28px 28px;
  border-bottom: 1px solid {colors.border};
}}

.si-hero-body {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.95rem 1.4rem 1.05rem 1.4rem;
  flex-wrap: wrap;
}}

.si-hero-left {{
  display: flex;
  align-items: center;
  gap: 1rem;
}}

.si-hero-avatar {{
  width: 68px;
  height: 68px;
  margin-top: -36px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.6rem;
  font-weight: 750;
  color: #FFFFFF;
  background: {hero_avatar_bg};
  border: 3px solid {colors.surface};
  box-shadow: {hero_avatar_shadow};
  flex-shrink: 0;
}}

.si-hero-name {{
  font-size: 1.35rem;
  font-weight: 700;
  color: {colors.text_primary};
  margin: 0 0 0.2rem 0;
  line-height: 1.2;
}}

.si-hero-meta {{
  font-size: 0.82rem;
  color: {colors.text_muted};
  display: flex;
  flex-wrap: wrap;
  gap: 0.85rem;
}}

.si-hero-badge {{
  font-size: 0.76rem;
  font-weight: 600;
  padding: 0.35rem 0.85rem;
  border-radius: 9999px;
  white-space: nowrap;
}}

.si-hero-badge-ok {{
  color: {colors.success};
  background: {ref_emerald_bg};
  border: 1px solid {ref_emerald_border};
}}

.si-hero-badge-warn {{
  color: {colors.warning};
  background: {ref_amber_bg};
  border: 1px solid {ref_amber_border};
}}

.st-key-si_substage_nav [data-testid="stVerticalBlock"] {{
  gap: 0.25rem !important;
}}

.st-key-si_substage_nav button {{
  display: flex !important;
  justify-content: flex-start !important;
  align-items: flex-start !important;
  text-align: left !important;
  padding: 0.48rem 0.7rem !important;
  border-radius: 10px !important;
  border: none !important;
  min-height: 0 !important;
  height: auto !important;
  width: 100% !important;
}}

.st-key-si_substage_nav button > div,
.st-key-si_substage_nav button [data-testid="stMarkdownContainer"] {{
  display: flex !important;
  justify-content: flex-start !important;
  text-align: left !important;
  width: 100% !important;
}}

.st-key-si_substage_nav button p {{
  white-space: normal !important;
  text-align: left !important;
  line-height: 1.35 !important;
  font-size: 0.84rem !important;
  width: 100% !important;
}}

.st-key-si_substage_nav button[kind="secondary"] {{
  background: {sub_active_bg} !important;
  color: {colors.text_primary} !important;
  font-weight: 600 !important;
}}

.st-key-si_substage_nav button[kind="tertiary"] {{
  background: transparent !important;
  color: {colors.text_muted} !important;
}}

.st-key-si_substage_nav button[kind="tertiary"]:hover {{
  background: {sub_hover_bg} !important;
  color: {colors.text_primary} !important;
}}

.si-stage-card {{
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 0.75rem 0.4rem 0.4rem 0.4rem;
}}

.si-stage-avatar {{
  width: 58px;
  height: 58px;
  border-radius: 9999px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: {colors.primary};
  background: {stage_avatar_bg};
  border: 1px solid {colors.border};
  margin-bottom: 0.75rem;
}}

.si-stage-title {{
  font-size: 1.02rem;
  font-weight: 650;
  color: {colors.text_primary};
  margin: 0 0 0.25rem 0;
  line-height: 1.3;
}}

.si-stage-sub {{
  font-size: 0.80rem;
  color: {colors.text_muted};
  margin: 0 0 0.75rem 0;
  min-height: 2.4rem;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}}

.si-stage-pills {{
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.4rem;
  margin-bottom: 0.85rem;
}}

.si-stage-pill {{
  font-size: 0.72rem;
  font-weight: 500;
  padding: 0.22rem 0.65rem;
  border-radius: 9999px;
  border: 1px solid {colors.border};
  color: {colors.text_secondary};
  background: {stage_pill_neutral_bg};
}}

.si-stage-pill-ok {{
  color: {colors.success};
  border-color: {ref_emerald_border};
  background: {ref_emerald_bg};
}}

.si-stage-pill-warn {{
  color: {colors.warning};
  border-color: {ref_amber_border};
  background: {ref_amber_bg};
}}

.si-stage-stats {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  width: 100%;
  padding: 0.55rem 0;
  margin-bottom: 0.5rem;
  border-top: 1px solid {colors.border};
  border-bottom: 1px solid {colors.border};
}}

.si-stage-stat {{
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 0 0.25rem;
}}

.si-stage-stat + .si-stage-stat {{
  border-left: 1px solid {colors.border};
}}

.si-stage-stat-val {{
  font-size: 0.92rem;
  font-weight: 700;
  color: {colors.text_primary};
}}

.si-stage-stat-lbl {{
  font-size: 0.70rem;
  color: {colors.text_muted};
}}

/* SERVER360 Breadcrumb */
.si-bc-nav {{
  margin-top: 0;
  margin-bottom: 0.5rem;
}}
.si-bc-list {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
  list-style: none;
  margin: 0;
  padding: 0;
  font-size: 0.8125rem;
  font-weight: 500;
  letter-spacing: 0;
}}
.si-bc-item {{
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  color: {colors.primary};
}}
.si-bc-item.active {{
  color: {colors.text_muted};
  font-weight: 400;
}}
.si-bc-sep {{
  color: {colors.text_muted};
  user-select: none;
}}
.si-bc-home {{
  display: inline-flex;
  align-items: center;
}}

/* SERVER360 Card & Statistic Box Polish */
[data-testid="stVerticalBlockBorderWrapper"] {{
  border-radius: 15px !important;
  box-shadow: 0px 4px 20px 0px rgba(44, 101, 144, 0.08) !important;
  border-color: {colors.border} !important;
  background-color: {colors.surface} !important;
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

  .si-server360-topbar {{
    left: 0 !important;
    right: 0 !important;
  }}
}}
</style>
"""


GLOBAL_CSS = build_global_css()


def inject_global_styles() -> None:
    """Inject theme-aware global design-token CSS once per run."""
    st.html(build_global_css(get_active_theme_mode()))
