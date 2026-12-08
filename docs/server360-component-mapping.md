# SERVER360 to Data Science Component Mapping

## 1. Framework Compatibility Assessment
- **SERVER360**: Static HTML5 / Bootstrap 4 / jQuery 3.3.1 admin template.
- **Data Science App**: Python **Streamlit** (`streamlit>=1.67,<2`) with `pandas`, `numpy`, `altair`, `plotly>=6,<7`, and `scikit-learn==1.7.2`.
- **Compatibility Verdict**: **Incompatible frameworks** at the DOM/JS runtime level. Bootstrap 4 + jQuery plugins (e.g., DataTables JS, Select2, ApexCharts JS) cannot be dropped directly into Streamlit's React-based runtime.
- **Recommended Strategy**: Preserve Streamlit as the application framework and reproduce SERVER360's **visual design system** (colors, typography, card radii, shadows, KPI layouts, breadcrumb hierarchy) via Streamlit's `.streamlit/config.toml`, `dashboard/theme/tokens.py`, `dashboard/theme/styles.py`, and modular Python UI components.

## 2. Component Mapping

| SERVER360 Component | Source Reference | Data Science Application Equivalent | Implementation Strategy in Streamlit |
|---|---|---|---|
| `.iq-sidebar` & `.iq-sidebar-menu` | `index.html` L29–205 | `st.navigation(..., position="sidebar")` in `dashboard/app.py` | Keep three top-level destinations; place related views in concise page-level selectors. Preserve native navigation, sidebar controls, and logo. |
| `.navbar-breadcrumb` | `index.html` L224–227 | Page header & breadcrumb (`dashboard/app.py` L112–118, `render_breadcrumb`) | Already partially adopted (`si-server360-breadcrumb-root`); align typography, spacing, and subtitle styling with SERVER360. |
| `.iq-card` (KPI Stat Card) | `index.html` L438–478 | `KPIItem` & `render_kpi_grid` in `dashboard/common.py` | Reproduce `.iq-card` (`border-radius: 15px`, soft shadow, `.iq-icon-box`, trend indicator, progress bar) using custom HTML/CSS or styled containers. |
| `.iq-card` (Content / Chart Card) | `index.html` L378–436 | Section containers in `dashboard/views/*.py` | Wrap Plotly/Altair charts and analysis insights in bordered/shadowed card containers matching SERVER360 spacing. |
| DataTable (`data-table.html`) | `data-table.html` | `st.dataframe` / dataset preview tables | Use `st.dataframe` with `use_container_width=True` and styled container headers/search filters. |
| ApexCharts / Morris / Highcharts | `index.html` L1001–1032 | `render_plotly_chart` & `render_altair_chart` (`dashboard/charts.py`) | Keep Plotly & Altair; update `theme/tokens.py` `chart_series` and grid colors to match SERVER360 palette if desired. |
| Form Controls (Select2, Flatpickr) | `index.html` L1006, L1034 | `sidebar_controls`, `render_filter_control`, `render_select` | Keep native Streamlit widgets (`st.date_input`, `st.selectbox`, `st.toggle`) styled via `.streamlit/config.toml` and CSS. |
