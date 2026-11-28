# Phase 4 — Animation & Interaction Evaluation

This document records the implementation and architectural evaluation for **Phase 4 (Items 17–19)** of the Samsung Health Streamlit Research Dashboard (`dashboard/`).

---

## 17. Motion & Micro-Interactions (Implemented)

Lightweight, GPU-composited CSS micro-interactions are injected once per run via `inject_motion_styles()` in [`dashboard/ui_components.py`](../dashboard/ui_components.py) and wired into [`dashboard/app.py`](../dashboard/app.py).

### Design Principles & Tokens
- **Timing tokens**:
  - `--motion-fast: 150ms` for hover/press feedback on metric cards, buttons, and sidebar navigation links.
  - `--motion-base: 220ms` for subtle page entrance (`shFadeInUp`: `opacity 0 -> 1`, `translateY(6px) -> 0`).
  - `--motion-ease: cubic-bezier(0.22, 1, 0.36, 1)` (smooth deceleration curve).
- **Theme safety**: Only `transform`, `opacity`, and subtle `box-shadow` are animated; light/dark colors remain 100% controlled by `.streamlit/config.toml`.
- **Accessibility (`prefers-reduced-motion`)**: A `@media (prefers-reduced-motion: reduce)` rule disables all transitions, keyframe animations, transforms, and smooth scrolling so users with motion sensitivity experience zero motion.

---

## 18. GSAP Advanced Animation Evaluation

### Decision: **Not Adopted** for the core Streamlit dashboard runtime

| Criterion | Assessment |
| --- | --- |
| **Streamlit Runtime Fit** | Streamlit re-renders React subtrees on every widget interaction and fragment poll (`@st.fragment(run_every=...)`). Imperative GSAP tweens/timelines targeting Streamlit DOM nodes risk stale targets, duplicate animations on rerun, and memory leaks unless manually wrapped in `gsap.context()` inside a custom `st.components.v2` component. |
| **UX & Domain Fit** | This is an academic/research analytical dashboard (`N = 1`, descriptive & exploratory). Heavy choreographed animations or scroll-scrubbed timelines distract from reading statistical tables, confidence intervals, and Altair charts. |
| **Performance & Bundle Overhead** | Loading GSAP (+ ScrollTrigger) from CDN or bundling it adds JavaScript execution overhead and external network dependencies (problematic in offline/CI environments) for effects that CSS transitions already handle at 60fps. |
| **Maintainability** | Pure CSS micro-interactions + native Altair/Vega-Lite interactivity require zero JS build steps and work seamlessly with `st.testing.v1.AppTest`. |

### When GSAP *Would* Be Appropriate
- Standalone HTML/JS presentation decks (`presentations/`) or marketing/storytelling landing pages.
- An isolated `st.components.v2` custom visualization component where React/JS owns the DOM lifecycle and needs complex timeline choreography.

---

## 19. Lenis Smooth Scrolling Evaluation

### Decision: **Not Adopted** for the core Streamlit dashboard runtime

| Criterion | Assessment |
| --- | --- |
| **Nested Scroll Architecture** | Streamlit uses internal overflow containers (`.stMain`, `[data-testid="stSidebar"]`, and virtualized canvas/grid scrollers inside `st.dataframe`) rather than a single document `window` scroller. Hijacking wheel events with Lenis frequently conflicts with sidebar scrolling, dropdowns, and virtualized data tables. |
| **Streamlit Sandbox & Reruns** | Running Lenis requires injecting persistent `requestAnimationFrame` loops via `st.html(..., unsafe_allow_javascript=True)` or a custom component, which can leak RAF loops across reruns or fail to bind to the outer parent container. |
| **Accessibility & Native Feel** | Overriding native browser/OS trackpad inertia can degrade accessibility and feel unnatural in data-heavy analytical tools. |
| **Chosen Alternative** | Native CSS `html { scroll-behavior: smooth; }` paired with `@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }` provides smooth anchor scrolling with zero JS overhead and full compatibility with virtualized `st.dataframe` widgets. |
