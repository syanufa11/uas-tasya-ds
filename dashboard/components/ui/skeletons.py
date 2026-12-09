"""Exact content-matched page skeleton loaders for every dashboard page."""

from __future__ import annotations

import time

import streamlit as st

_CARD_STYLE = (
    "border:1px solid var(--si-border-subtle);"
    "border-radius:var(--si-radius-card, 12px);"
    "padding:1rem;"
    "background:var(--si-surface-card, transparent);"
)


def _bar(width: str, height: int = 14, *, radius: str = "", extra: str = "") -> str:
    r = f"border-radius:{radius};" if radius else ""
    return (
        f'<div class="si-skeleton" style="width:{width};height:{height}px;{r}{extra}" '
        f'aria-hidden="true"></div>'
    )


def _page_header_html() -> str:
    return f"""
    <div style="display:flex;flex-direction:column;gap:0.55rem;margin-bottom:1.25rem;"
         aria-hidden="true">
      {_bar("42%", 28, radius="8px")}
      {_bar("74%", 14)}
      {_bar("52%", 14)}
    </div>
    """


def _section_header_html() -> str:
    return f"""
    <div style="display:flex;flex-direction:column;gap:0.4rem;margin:0.25rem 0 0.75rem 0;"
         aria-hidden="true">
      <div style="display:flex;align-items:center;gap:0.5rem;">
        {_bar("20px", 20, radius="6px")}
        {_bar("34%", 18, radius="6px")}
      </div>
      {_bar("62%", 12)}
    </div>
    """


def _kpi_row_html(count: int = 4, *, with_sparkline: bool = False) -> str:
    cards = []
    for idx in range(count):
        spark = (
            _bar("100%", 26, radius="6px", extra="margin-top:0.2rem;")
            if with_sparkline and idx < 3
            else (
                _bar("100%", 8, radius="999px", extra="margin-top:0.35rem;")
                if with_sparkline
                else ""
            )
        )
        cards.append(
            f"""
            <div style="{_CARD_STYLE}display:flex;flex-direction:column;gap:0.5rem;">
              {_bar("56%", 12)}
              {_bar("48%", 30, radius="8px")}
              {spark}
              {_bar("72%", 11)}
            </div>
            """
        )
    return (
        f'<div class="si-skeleton-kpi-grid" '
        f'style="display:grid;grid-template-columns:repeat({count},minmax(0,1fr));'
        f'gap:0.9rem;margin-bottom:1.1rem;" aria-hidden="true">{"".join(cards)}</div>'
    )


def _panel_html(lines: int = 4, *, with_bullets: bool = False) -> str:
    body_rows = []
    for idx in range(lines):
        w = "96%" if idx < lines - 1 else "74%"
        if with_bullets:
            body_rows.append(
                f'<div style="display:flex;align-items:center;gap:0.5rem;">'
                f'{_bar("8px", 8, radius="999px")}{_bar(w, 13)}</div>'
            )
        else:
            body_rows.append(_bar(w, 13))
    return f"""
    <div style="{_CARD_STYLE}display:flex;flex-direction:column;gap:0.65rem;" aria-hidden="true">
      <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.15rem;">
        {_bar("20px", 20, radius="6px")}
        {_bar("46%", 17, radius="6px")}
      </div>
      {"".join(body_rows)}
    </div>
    """


def _chart_card_html(height: int = 280, *, with_select: bool = False) -> str:
    right_ctrl = _bar("140px", 34, radius="8px") if with_select else ""
    return f"""
    <div style="{_CARD_STYLE}display:flex;flex-direction:column;gap:0.75rem;" aria-hidden="true">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;">
        <div style="flex:1;display:flex;flex-direction:column;gap:0.4rem;">
          <div style="display:flex;align-items:center;gap:0.5rem;">
            {_bar("18px", 18, radius="5px")}
            {_bar("48%", 16, radius="6px")}
          </div>
          {_bar("72%", 12)}
        </div>
        {right_ctrl}
      </div>
      {_bar("100%", height, radius="10px")}
    </div>
    """


def _callout_html() -> str:
    return f"""
    <div style="{_CARD_STYLE}display:flex;flex-direction:column;gap:0.45rem;margin:0.85rem 0;"
         aria-hidden="true">
      <div style="display:flex;align-items:center;gap:0.5rem;">
        {_bar("18px", 18, radius="999px")}
        {_bar("30%", 15, radius="6px")}
      </div>
      {_bar("92%", 12)}
      {_bar("68%", 12)}
    </div>
    """


def _table_html(rows: int = 5, *, bordered: bool = True) -> str:
    wrap_style = f"{_CARD_STYLE}" if bordered else ""
    row_blocks = [
        f'<div style="display:grid;grid-template-columns:1.2fr 1fr 1fr 1fr;gap:0.75rem;'
        f'padding:0.45rem 0;border-bottom:1px solid var(--si-border-subtle);">'
        f'{_bar("82%", 13)}{_bar("70%", 13)}{_bar("64%", 13)}{_bar("76%", 13)}</div>'
        for _ in range(rows)
    ]
    return f"""
    <div style="{wrap_style}display:flex;flex-direction:column;gap:0.35rem;margin-bottom:0.9rem;"
         aria-hidden="true">
      <div style="display:grid;grid-template-columns:1.2fr 1fr 1fr 1fr;gap:0.75rem;
                  padding-bottom:0.5rem;border-bottom:1px solid var(--si-border-subtle);">
        {_bar("60%", 14)}{_bar("52%", 14)}{_bar("58%", 14)}{_bar("48%", 14)}
      </div>
      {"".join(row_blocks)}
    </div>
    """


def _tabs_bar_html(count: int = 3, *, with_right_toggle: bool = False) -> str:
    pills = "".join(_bar("150px", 34, radius="999px") for _ in range(count))
    toggle = (
        f'<div style="display:flex;align-items:center;gap:0.5rem;">'
        f'{_bar("36px", 20, radius="999px")}{_bar("180px", 13)}</div>'
        if with_right_toggle
        else ""
    )
    return f"""
    <div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;
                flex-wrap:wrap;margin:0.4rem 0 1rem 0;" aria-hidden="true">
      <div style="display:flex;gap:0.5rem;flex-wrap:wrap;">{pills}</div>
      {toggle}
    </div>
    """


def _two_col_html(left: str, right: str, *, ratio: str = "1fr 1fr") -> str:
    return (
        f'<div class="si-skeleton-two-col" '
        f'style="display:grid;grid-template-columns:{ratio};gap:1rem;margin-bottom:1rem;" '
        f'aria-hidden="true">{left}{right}</div>'
    )


def _render_overview_skeleton() -> str:
    info_cells = "".join(
        f'<div style="display:flex;flex-direction:column;gap:0.35rem;">'
        f'{_bar("55%", 11)}{_bar("82%", 14)}</div>'
        for _ in range(4)
    )
    info_card = f"""
    <div style="{_CARD_STYLE}display:flex;flex-direction:column;gap:0.75rem;margin-bottom:1rem;"
         aria-hidden="true">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        {_bar("34%", 16, radius="6px")}
        {_bar("110px", 24, radius="999px")}
      </div>
      <div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0.75rem;">
        {info_cells}
      </div>
    </div>
    """
    explorer = f"""
    <div style="{_CARD_STYLE}display:flex;flex-direction:column;gap:0.75rem;" aria-hidden="true">
      {_section_header_html()}
      <div style="display:grid;grid-template-columns:2fr 2fr 1fr;gap:0.75rem;">
        {_bar("100%", 36, radius="8px")}
        {_bar("100%", 36, radius="8px")}
        {_bar("100%", 36, radius="8px")}
      </div>
      {_table_html(6, bordered=False)}
    </div>
    """
    return "".join(
        [
            _page_header_html(),
            _kpi_row_html(4, with_sparkline=True),
            _two_col_html(_panel_html(5), _panel_html(5)),
            _section_header_html(),
            _two_col_html(_panel_html(4, with_bullets=True), _panel_html(4, with_bullets=True)),
            _callout_html(),
            info_card,
            explorer,
        ]
    )


def _render_sleep_skeleton(tab: str) -> str:
    if tab == "Jadwal & konsistensi":
        body = "".join(
            [
                _kpi_row_html(4),
                f'<div style="margin-bottom:1rem;">{_chart_card_html(290)}</div>',
                _two_col_html(_chart_card_html(270), _chart_card_html(270)),
                _callout_html(),
            ]
        )
    else:
        body = "".join(
            [
                _two_col_html(_chart_card_html(280), _chart_card_html(280)),
                _two_col_html(_chart_card_html(280), _chart_card_html(280)),
                _table_html(3),
                _callout_html(),
            ]
        )
    return _page_header_html() + _tabs_bar_html(2, with_right_toggle=True) + body


def _render_activity_skeleton() -> str:
    right_col = (
        f'<div style="display:flex;flex-direction:column;gap:0.85rem;">'
        f"{_panel_html(5, with_bullets=True)}"
        f'<div style="{_CARD_STYLE}">{_bar("55%", 15, radius="6px")}</div>'
        f"</div>"
    )
    return "".join(
        [
            _page_header_html(),
            _tabs_bar_html(2),
            _two_col_html(_chart_card_html(360, with_select=True), right_col, ratio="2fr 1fr"),
            _two_col_html(_chart_card_html(300), _chart_card_html(300)),
        ]
    )


def _render_relationship_skeleton() -> str:
    right_table_card = (
        f'<div style="{_CARD_STYLE}display:flex;flex-direction:column;gap:0.65rem;">'
        f"{_section_header_html()}{_table_html(3, bordered=False)}{_bar('80%', 11)}</div>"
    )
    return "".join(
        [
            _page_header_html(),
            _tabs_bar_html(2, with_right_toggle=True),
            _kpi_row_html(4),
            _callout_html(),
            _two_col_html(
                _chart_card_html(370), _panel_html(5, with_bullets=True), ratio="2fr 1fr"
            ),
            _two_col_html(_chart_card_html(260), right_table_card),
            _section_header_html(),
            _table_html(4),
        ]
    )


def _render_data_quality_skeleton(tab: str) -> str:
    if tab == "Pemeriksaan":
        body = "".join(
            [
                _section_header_html(),
                _table_html(5),
                _section_header_html(),
                _table_html(5),
            ]
        )
    elif tab == "Batasan":
        body = _panel_html(6, with_bullets=True)
    else:
        body = "".join(
            [
                _two_col_html(_panel_html(5), _panel_html(5), ratio="5fr 7fr"),
                _section_header_html(),
                _table_html(6),
            ]
        )
    return _page_header_html() + _kpi_row_html(4) + body


def _render_modeling_conclusions_skeleton(tab: str) -> str:
    if tab == "Fitur penting":
        body = _two_col_html(_chart_card_html(280), _chart_card_html(280)) + _panel_html(
            4, with_bullets=True
        )
    elif tab == "Kesimpulan":
        body = _two_col_html(_panel_html(6, with_bullets=True), _panel_html(6, with_bullets=True))
    else:
        body = "".join(
            [
                _kpi_row_html(4),
                f'<div style="margin-bottom:1rem;">{_chart_card_html(260)}</div>',
                _two_col_html(_chart_card_html(260), _chart_card_html(260)),
                _section_header_html(),
                _table_html(3),
                _callout_html(),
            ]
        )
    return _page_header_html() + _callout_html() + body


def _render_ten_stages_grid_skeleton() -> str:
    cards = []
    for _ in range(9):
        cards.append(
            f"""
            <div style="{_CARD_STYLE}display:flex;flex-direction:column;align-items:center;
                        gap:0.6rem;text-align:center;">
              {_bar("48px", 48, radius="999px")}
              {_bar("65%", 16, radius="6px")}
              {_bar("88%", 12)}
              {_bar("72%", 12)}
              <div style="display:flex;gap:0.4rem;justify-content:center;width:100%;">
                {_bar("78px", 22, radius="999px")}
                {_bar("62px", 22, radius="999px")}
              </div>
              <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:0.5rem;
                          width:100%;margin-top:0.25rem;">
                {_bar("100%", 28, radius="6px")}
                {_bar("100%", 28, radius="6px")}
                {_bar("100%", 28, radius="6px")}
              </div>
              {_bar("100%", 36, radius="8px", extra="margin-top:0.35rem;")}
            </div>
            """
        )
    grid = (
        '<div class="si-skeleton-stage-grid" '
        'style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem;" '
        f'aria-hidden="true">{"".join(cards)}</div>'
    )
    return _page_header_html() + grid


def _render_ten_stages_detail_skeleton() -> str:
    breadcrumb = f"""
    <div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:0.85rem;"
         aria-hidden="true">
      {_bar("160px", 30, radius="8px")}
      {_bar("220px", 14)}
    </div>
    """
    hero = f"""
    <div style="{_CARD_STYLE}padding:0;overflow:hidden;margin-bottom:1rem;" aria-hidden="true">
      {_bar("100%", 84, radius="0px")}
      <div style="display:flex;justify-content:space-between;align-items:center;
                  padding:0.9rem 1.1rem;">
        <div style="display:flex;align-items:center;gap:0.85rem;flex:1;">
          {_bar("54px", 54, radius="999px")}
          <div style="display:flex;flex-direction:column;gap:0.4rem;flex:1;">
            {_bar("38%", 20, radius="6px")}
            {_bar("52%", 12)}
          </div>
        </div>
        {_bar("96px", 26, radius="999px")}
      </div>
    </div>
    """
    left_rail = (
        '<div style="display:flex;flex-direction:column;gap:0.85rem;">'
        f"{_panel_html(4)}"
        f"{_panel_html(4, with_bullets=True)}"
        f"{_panel_html(3)}"
        "</div>"
    )
    main_area = (
        '<div style="display:flex;flex-direction:column;gap:0.9rem;">'
        f"{_kpi_row_html(3)}"
        f"{_chart_card_html(280)}"
        f"{_table_html(4)}"
        "</div>"
    )
    return breadcrumb + hero + _two_col_html(left_rail, main_area, ratio="3.4fr 8.6fr")


def resolve_page_skeleton_key(page_key: str) -> str:
    """Resolve the exact skeleton variant key for the current page & active sub-view."""
    if page_key == "ten-stages":
        active_detail = st.session_state.get("ten_stages_open_detail")
        if isinstance(active_detail, int) and 1 <= active_detail <= 10:
            return f"ten-stages:detail:{active_detail}"
        return "ten-stages:grid"
    if page_key == "sleep-patterns":
        topic = st.session_state.get("analysis_topic", "Tidur")
        return f"analysis:{topic}"
    if page_key == "data-quality":
        topic = st.session_state.get("research_topic", "Data")
        return f"research:{topic}"
    return page_key


def render_page_skeleton(page_key: str) -> None:
    """Render an exact content-matched skeleton placeholder for the given dashboard page."""
    if page_key == "overview":
        markup = _render_overview_skeleton()
    elif page_key == "sleep-patterns":
        topic = str(st.session_state.get("analysis_topic", "Tidur"))
        if topic == "Aktivitas":
            markup = _render_activity_skeleton()
        elif topic == "Hubungan":
            markup = _render_relationship_skeleton()
        else:
            tab = str(st.session_state.get("sleep_page_tab", "Pola & distribusi"))
            markup = _render_sleep_skeleton(tab)
    elif page_key == "data-quality":
        topic = str(st.session_state.get("research_topic", "Data"))
        if topic == "Model":
            tab = str(
                st.session_state.get("modeling_conclusions_tab", "Hasil model")
            )
            markup = _render_modeling_conclusions_skeleton(tab)
        elif topic == "Tahap":
            active_detail = st.session_state.get("ten_stages_open_detail")
            if isinstance(active_detail, int) and 1 <= active_detail <= 10:
                markup = _render_ten_stages_detail_skeleton()
            else:
                markup = _render_ten_stages_grid_skeleton()
        else:
            tab = str(st.session_state.get("data_quality_tab", "Sumber data"))
            markup = _render_data_quality_skeleton(tab)
    else:
        markup = _page_header_html() + _kpi_row_html(4) + _chart_card_html(280)

    st.html(markup)


def show_page_skeleton_on_transition(page_key: str, *, duration_s: float = 0.4) -> None:
    """Display the exact page skeleton briefly when navigating to a new page or sub-view."""
    effective_key = resolve_page_skeleton_key(page_key)
    last_key = st.session_state.get("_skeleton_last_view_key")
    if last_key == effective_key:
        return

    slot = st.empty()
    with slot.container():
        render_page_skeleton(page_key)
    if duration_s > 0:
        time.sleep(duration_s)
    slot.empty()
    st.session_state["_skeleton_last_view_key"] = effective_key
