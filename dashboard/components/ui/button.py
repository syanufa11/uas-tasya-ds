"""Reusable Button and Icon Button components."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Literal

import streamlit as st

ButtonVariant = Literal["primary", "secondary", "outline", "ghost", "danger"]


def _resolve_st_button_type(variant: ButtonVariant) -> Literal["primary", "secondary", "tertiary"]:
    """Map semantic button variants to Streamlit native button types."""
    if variant in ("primary", "danger"):
        return "primary"
    if variant == "ghost":
        return "tertiary"
    # 'secondary' and 'outline' both use native bordered secondary style
    return "secondary"


def render_button(
    label: str,
    *,
    key: str | None = None,
    variant: ButtonVariant = "secondary",
    icon: str | None = None,
    help_text: str | None = None,
    disabled: bool = False,
    full_width: bool = False,
    on_click: Callable[..., Any] | None = None,
    args: tuple[Any, ...] | None = None,
    kwargs: dict[str, Any] | None = None,
) -> bool:
    """Render a standardized action button with semantic variant support."""
    btn_type = _resolve_st_button_type(variant)
    width: Literal["stretch", "content"] = "stretch" if full_width else "content"
    return st.button(
        label,
        key=key,
        type=btn_type,
        icon=icon,
        help=help_text,
        disabled=disabled,
        on_click=on_click,
        args=args,
        kwargs=kwargs,
        width=width,
    )


def render_icon_button(
    icon: str,
    *,
    key: str,
    tooltip: str,
    variant: ButtonVariant = "ghost",
    disabled: bool = False,
    on_click: Callable[..., Any] | None = None,
) -> bool:
    """Render a compact icon-only button with an accessible tooltip."""
    return render_button(
        "",
        key=key,
        variant=variant,
        icon=icon,
        help_text=tooltip,
        disabled=disabled,
        full_width=False,
        on_click=on_click,
    )


def render_download_button(
    label: str,
    *,
    data: bytes | str,
    file_name: str,
    mime: str = "text/csv",
    key: str | None = None,
    icon: str = ":material/download:",
    variant: ButtonVariant = "secondary",
    full_width: bool = True,
    disabled: bool = False,
) -> bool:
    """Render a standardized download button."""
    width: Literal["stretch", "content"] = "stretch" if full_width else "content"
    return st.download_button(
        label,
        data=data,
        file_name=file_name,
        mime=mime,
        key=key,
        icon=icon,
        type=_resolve_st_button_type(variant),
        disabled=disabled,
        width=width,
    )
