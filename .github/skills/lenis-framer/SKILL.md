---
name: lenis-framer
description: Add and configure Lenis smooth scrolling in Framer projects using the official Lenis Framer component, from first use through publish-time troubleshooting.
---

# Lenis in Framer

Use the official Lenis Framer component and remix workflow at https://framer.lenis.dev/ when working in Framer's visual editor. The official page currently exposes controls for enabling smooth scrolling, intensity, infinite mode, orientation, target page/stack, and horizontal section behavior. The exact UI may change; check the live component's controls instead of inventing property names.

## Beginner workflow

1. Start from the official Framer component/remix instructions and add the component once to the site in the documented location.
2. Enable Lenis and adjust one control at a time. Start with defaults; choose the target and orientation to match the page's actual layout.
3. Preview vertical and horizontal breakpoints, navigation links, forms, modal/nested scroll areas, and published output.
4. Keep motion accessible. Preserve native links and honor reduced-motion preferences when the component exposes the setting or when adding custom code.

## Professional workflow

- Avoid placing duplicate Lenis initialization code alongside the official component. Multiple controllers can compete for the same scroll container.
- Inspect whether the project targets the page or a stack, and align Lenis orientation with the layout and overflow model.
- Check custom interactions, anchor offsets, dynamic page transitions, third-party scroll or animation systems, and any embedded iframe. Diagnose one integration at a time.
- Framer's component is a Framer-specific workflow; for a custom-coded React application use `lenis-react`, and for GSAP synchronization use `lenis-gsap`.
- If an exact control or capability is unclear, consult the live component and current Framer project settings before writing code. Do not assume the full core constructor API is exposed in the visual component.

Official component: https://framer.lenis.dev/
