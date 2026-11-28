"""Basic UI primitives: Divider, Tooltip, Avatar, Loading, Skeleton, Empty/Error States, Alert."""

from __future__ import annotations

import html
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Literal

import streamlit as st
from theme.tokens import SIZING, ComponentSize

AlertKind = Literal["info", "warning", "success", "error"]

_ALERT_DEFAULT_ICONS: dict[AlertKind, str] = {
    "info": ":material/info:",
    "warning": ":material/warning:",
    "success": ":material/check_circle:",
    "error": ":material/error:",
}


def render_divider(label: str | None = None) -> None:
    """Render a horizontal divider, optionally with a muted section caption."""
    if label:
        st.caption(label)
    st.divider()


def render_tooltip(
    label: str,
    content: str,
    *,
    icon: str = ":material/help_outline:",
    full_width: bool = False,
) -> None:
    """Render an accessible interactive tooltip/popover with explanatory content."""
    width: Literal["stretch", "content"] = "stretch" if full_width else "content"
    with st.popover(label, icon=icon, width=width):
        st.markdown(content)


def render_avatar(
    name: str,
    *,
    subtitle: str = "",
    initials: str | None = None,
    size: ComponentSize = "md",
) -> None:
    """Render a sanitized circular profile/subject avatar indicator."""
    px_map = {"sm": SIZING.avatar_sm, "md": SIZING.avatar_md, "lg": SIZING.avatar_lg}
    px = px_map.get(size, SIZING.avatar_md)
    font_px = max(11, int(px * 0.38))

    if initials:
        computed = initials[:2].upper()
    else:
        parts = [p for p in name.strip().split() if p]
        computed = "".join(p[0].upper() for p in parts[:2]) or "?"

    safe_initials = html.escape(computed)
    safe_name = html.escape(name)
    safe_sub = html.escape(subtitle)

    sub_html = (
        f'<div style="font-size:0.78rem;opacity:0.72;line-height:1.2;">{safe_sub}</div>'
        if safe_sub
        else ""
    )
    st.html(
        f"""
        <div style="display:flex;align-items:center;gap:0.625rem;">
          <div class="si-avatar" style="width:{px}px;height:{px}px;font-size:{font_px}px;"
               aria-label="{safe_name}">{safe_initials}</div>
          <div>
            <div style="font-weight:600;font-size:0.9rem;line-height:1.25;">{safe_name}</div>
            {sub_html}
          </div>
        </div>
        """
    )


@contextmanager
def render_loading(message: str = "Memuat data...") -> Iterator[None]:
    """Context manager wrapping native st.spinner for consistent loading feedback."""
    with st.spinner(message):
        yield


def render_skeleton(
    *,
    variant: Literal["text", "card", "chart"] = "card",
    lines: int = 3,
    height_px: int | None = None,
) -> None:
    """Render a shimmer skeleton placeholder for loading states (reduced-motion safe)."""
    if variant == "chart":
        h = height_px or 240
        st.html(
            f'<div class="si-skeleton" style="width:100%;height:{h}px;" aria-hidden="true"></div>'
        )
        return

    if variant == "card":
        h = height_px or 108
        st.html(
            f"""
            <div style="display:flex;flex-direction:column;gap:0.5rem;padding:0.75rem;
                        border:1px solid var(--si-border-subtle);
                        border-radius:var(--si-radius-card);"
                 aria-hidden="true">
              <div class="si-skeleton" style="width:38%;height:14px;"></div>
              <div class="si-skeleton" style="width:62%;height:{max(24, h - 56)}px;"></div>
              <div class="si-skeleton" style="width:80%;height:12px;"></div>
            </div>
            """
        )
        return

    count = max(1, min(lines, 10))
    bars = []
    for idx in range(count):
        width_pct = 100 if idx < count - 1 else 68
        bars.append(
            f'<div class="si-skeleton" '
            f'style="width:{width_pct}%;height:14px;margin-bottom:0.45rem;"></div>'
        )
    st.html(f'<div aria-hidden="true">{"".join(bars)}</div>')


def render_alert(
    body: str,
    *,
    title: str,
    kind: AlertKind = "info",
    icon: str | None = None,
) -> None:
    """Render a semantic alert / notification with an explicit accessible title."""
    chosen_icon = icon or _ALERT_DEFAULT_ICONS[kind]
    getattr(st, kind)(body, title=title, icon=chosen_icon)


def render_empty_state(
    message: str = "Data tidak tersedia untuk filter yang dipilih.",
    *,
    title: str = "Tidak ada data",
    icon: str = ":material/inbox:",
) -> None:
    """Render a consistent empty-state notice."""
    st.info(message, title=title, icon=icon)


def render_error_state(
    message: str = "Terjadi kesalahan saat memuat data.",
    *,
    title: str = "Gagal memuat data",
    icon: str = ":material/error:",
) -> None:
    """Render a consistent error-state notice."""
    st.error(message, title=title, icon=icon)
