# SERVER360 Design System Reference

> Source inspected: `D:\template\SERVER360_3\SERVER360\html`

## 1. Framework, Libraries & Dependencies
- **CSS Framework**: Bootstrap 4 (`css/bootstrap.min.css`, `js/bootstrap.min.js`, `js/popper.min.js`)
- **JavaScript Core**: jQuery 3.3.1 (`js/jquery.min.js` / `js/jquery-3.3.1.min.js`)
- **Typography**: Google Fonts `Poppins` (`200;300;400;500;600;700;800`), imported in `css/typography.css`
- **Iconography**: Remixicon (`css/remixicon.css`), Line Awesome (`css/line-awesome.min.css`), FontAwesome 5 (`css/fontawesome.css`), Dripicons (`css/dripicons.css`), Ionicons (`css/ionicons.min.css`)
- **Charts**: ApexCharts (`js/apexcharts.js`), Morris.js (`js/morris.min.js` + `js/raphael-min.js`), Highcharts (`js/highcharts.js`), amCharts (`js/core.js`, `js/charts.js`), Chart.js (`css/Chart.min.css`)
- **Tables & Forms**: DataTables (`data-table.html`), Select2 (`css/select2.min.css`, `js/select2.min.js`), Flatpickr (`css/flatpickr.min.css`, `js/flatpickr.js`)
- **Utilities**: Smooth Scrollbar (`js/smooth-scrollbar.js`), Animate.css (`css/animate.css`), WOW.js (`js/wow.min.js`), Owl Carousel, Slick

## 2. Color Palette (`css/variable.css`)
Defined via CSS custom properties in `:root`:
- **Primary**: `--iq-primary: #4e37b2` (hover: `#452abb`, soft: `--iq-light-primary: #dbd7f0`)
- **Secondary**: `--iq-secondary: #a09e9e` (hover: `#3948e8`, soft: `--iq-light-secondary: #f1f2f1`)
- **Semantic Status**:
  - Success: `--iq-success: #1ee2ac` (soft: `#e1fff7`)
  - Warning: `--iq-warning: #ffdd31` (soft: `#fefaee`)
  - Danger: `--iq-danger: #ff7750` (soft: `#ffe4dc`)
  - Info: `--iq-info: #00d0ff` (soft: `#f4f0ff`)
- **Surfaces & Text**:
  - Body background: `--iq-body-bg: #fafbfe`
  - Card surface: `--iq-light-card: #ffffff` (`--iq-white: #ffffff`)
  - Title text: `--iq-title-text: #000000`
  - Body text: `--iq-body-text: #585858`
  - Border light: `--iq-border-light: #f1f1f1`

## 3. Typography (`css/typography.css`)
- **Body**: `'Poppins', sans-serif`, `font-weight: 400`, `font-size: 14px`, `line-height: 1.8`, `letter-spacing: 1px`
- **Headings (`h1`–`h6`)**: `'Poppins', sans-serif`, `font-weight: 500`, `line-height: 1.5`, `color: var(--iq-title-text)`

## 4. Layout Dimensions & Structure (`index.html`, `css/style.css`, `css/responsive.css`)
- **Wrapper**: `.wrapper` containing `.iq-sidebar`, `.iq-top-navbar`, and `#content-page.content-page`
- **Sidebar (`.iq-sidebar`)**:
  - Fixed left navigation with `.iq-sidebar-logo` and `#sidebar-scrollbar`
  - Collapsible on desktop (`@media(min-width:1300px)`): `body.sidebar-main .iq-sidebar { width: 80px; }`, expanding to `300px` on `:hover`
  - Mobile/tablet (`@media(max-width:1299px)`): off-canvas drawer (`left: -260px`), toggled to `left: 0; width: 260px`
- **Top Navbar (`.iq-top-navbar`)**:
  - Contains `.iq-menu-bt` (sidebar toggle), `.navbar-breadcrumb` (page title + subtitle greeting), `.iq-search-bar`, notification/mail dropdowns, and user profile menu
  - On `<1299px`, `.navbar-breadcrumb` is hidden (`display: none`)
- **Main Content (`.content-page`)**:
  - Uses `.container-fluid` and Bootstrap `.row.content-body` grid

## 5. Cards, Widgets & UI Patterns (`index.html`, `css/style.css`)
- **Cards (`.iq-card`)**:
  - Standard structure: `.iq-card.iq-card-block.iq-card-stretch.iq-card-height` with `.iq-card-header` and `.iq-card-body`
  - Border radius: `15px` (used consistently across `.dropdown-menu`, `.iq-progress-bar`, `.sign-in-page-data`)
  - Soft shadow: `0px 0px 20px 0px rgba(44, 101, 144, 0.1)`
- **KPI / Stat Cards**:
  - `.iq-icon-box` (`64px × 64px`, `font-size: 26px`, rounded, paired with `.iq-bg-primary`, `.iq-bg-danger`, etc.)
  - Metric title (`h5.text-uppercase`), large value (`h3`), trend arrow (`ri-arrow-up-line` / `ri-arrow-down-line`), and `.iq-progress-bar` (`height: 6px`, `border-radius: 15px`)
- **DataTables (`data-table.html`)**:
  - Bootstrap 4 styled table with search, pagination, sorting, and responsive wrapper
- **Forms & Modals**:
  - `.form-control` inputs, Select2 dropdowns, Flatpickr date pickers, and Bootstrap 4 modals
