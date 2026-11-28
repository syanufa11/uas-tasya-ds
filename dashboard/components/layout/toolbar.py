"""Global Toolbar Component — unified visual container for Chart and Table toolbars.

Provides a single AdminCN/shadcn-inspired toolbar surface with consistent height,
padding, border, radius, typography, and control alignment across the entire app.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from typing import Any

import streamlit as st


@contextmanager
def render_toolbar(
    *,
    key: str,
    title: str | None = None,
    subtitle: str = "",
) -> Iterator[None]:
    """Render a standardized Global Toolbar container shared by charts and tables.

    Uses the `si_toolbar_<key>` container key so global CSS tokens apply identical
    surface, border, radius, padding, and control alignment to every toolbar.
    """
    toolbar_key = key if key.startswith("si_toolbar_") else f"si_toolbar_{key}"
    with st.container(key=toolbar_key):
        if title:
            st.caption(f"**{title}**" + (f" · {subtitle}" if subtitle else ""))
        yield


def render_toolbar_columns(
    ratios: Sequence[int | float],
    *,
    gap: str = "small",
) -> list[Any]:
    """Create bottom-aligned toolbar control columns with consistent spacing."""
    return list(st.columns(list(ratios), gap=gap, vertical_alignment="bottom"))
