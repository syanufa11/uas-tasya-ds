# Data Science Application UI & Architecture Audit

> Source inspected: `D:\KULIAH\S2\SEMESTER-2\Data Science\uas-tasya-ds`

## 1. Application Structure & Tech Stack
- **Entry Point**: `dashboard/app.py` (run via `streamlit run dashboard/app.py`)
- **Dependencies** (`dashboard/requirements.txt`): `streamlit>=1.67,<2`, `pandas`, `numpy`, `altair`, `plotly>=6,<7`, `scikit-learn==1.7.2`
- **Configuration**: `dashboard/.streamlit/config.toml` (defines `Inter` + `IBM Plex Mono` fonts, `baseRadius = "0.375rem"`, and `[theme.light]` / `[theme.dark]` palettes).

## 2. Current Pages & Navigation (`dashboard/app.py`)
Navigation is built with `build_sidebar_navigation(_SECTION_ITEMS)` and `st.navigation(nav_sections, position="sidebar")` across 3 sections:
1. **Ringkasan Penelitian**:
   - `Ringkasan & Temuan Utama` (`overview.py`)
2. **Hasil Analisis Pola**:
   - `Pola & Konsistensi Tidur` (`research_pages.render_sleep_page`)
   - `Pola Aktivitas Fisik` (`research_pages.render_activity_page`)
   - `Hubungan Aktivitas & Tidur` (`research_pages.render_relationship_page`)
3. **Data, Model & Kesimpulan**:
   - `Data & Kualitas Dataset` (`research_pages.render_data_quality_page`)
   - `Benchmark Model & Kesimpulan` (`research_pages.render_modeling_conclusions_page`)
   - `10 Tahap Data Science` (`research_pages.render_ten_stages_page`)

## 3. Dataset, Pipeline & Analytical Logic
- **Primary Dataset**: `data_processed/samsung_health_merged.csv`
- **Summary Artifacts**: `reports/focused_analysis/focused_analysis_summary.json`
- **Core Modules (`src/`)**:
  - `src/samsung_health/`: `dashboard_data.py`, `merged.py`, `metrics.py`, `realtime_pipeline.py` (`DataRefreshManager`, `PipelineSnapshot`), `sleep.py`
  - `src/modeling/`: `eda.py`, `models.py`, `readiness.py`
- **Periods**: Main period `2025-10-01` to `2026-11-18`; Full period `2024-11-09` to `2026-11-18`.

## 4. Existing UI System & Reusable Components
- **Theme Tokens**: `dashboard/theme/tokens.py` (`ColorTokens`, `LIGHT_COLORS`, `DARK_COLORS`, `TYPOGRAPHY`)
- **Global Styles**: `dashboard/theme/styles.py` (`inject_global_styles()`)
- **Charts**: `dashboard/charts.py` (`show_chart`, `show_altair_chart`) delegating to `components/charts.py` (`render_plotly_chart`, `render_altair_chart`)
- **Shared UI**: `dashboard/common.py` and `dashboard/components/` (`KPIItem`, `render_kpi_grid`, `render_breadcrumb`, `render_page_header`, `render_section_header`, `render_filter_control`, `render_alert`, `render_empty_state`, `render_error_state`)
- **Note**: `dashboard/app.py` already contains initial SERVER360 breadcrumb classes (`si-server360-breadcrumb-root`, `si-server360-breadcrumb-separator`).

## 5. Recommended Implementation Order (For Future UI Phase)
1. **Design Tokens & Config**: Align `dashboard/theme/tokens.py` and `dashboard/.streamlit/config.toml` with SERVER360 color variables (`#4e37b2`, `#fafbfe`, `#1ee2ac`, `#ff7750`, `#00d0ff`) and `Poppins` font if desired.
2. **Layout & Breadcrumb**: Refine `dashboard/theme/styles.py` for `.iq-card` (`15px` radius, soft shadow) and top breadcrumb bar.
3. **KPI & Content Cards**: Upgrade `render_kpi_grid` and section cards in `dashboard/components/` to match SERVER360 `.iq-icon-box` + progress bar styling.
4. **Charts & Tables**: Apply SERVER360 color series to `dashboard/charts.py` and wrap `st.dataframe` in styled card containers.
