---
name: motion-dna
description: Reverse-engineer and reproduce UI motion from a URL, screenshot, or source code. Use when asked to analyze, audit, copy, or adapt an animation; extract timing, easing, transforms, scroll triggers, or choreography; and generate animation code, including GSAP-based output.
---

# Motion DNA

Use this skill to analyze or reproduce interface motion while adapting the result to the current project's design system and technology stack.

## Workflow

1. Identify whether the task is to reproduce one animation or audit the motion across a page. If the scope is unclear, ask which one the user wants.
2. Inspect the supplied URL, screenshot, video, or source code. Use browser automation when available; otherwise state which values are estimated and why.
3. Identify the animated element, trigger, properties, duration, delay, easing, stagger, and scroll behavior. Do not invent exact values. Label estimates as estimates.
4. Inspect the target project and component before choosing an implementation. Follow its existing framework, animation libraries, code style, and design tokens.
5. Keep motion parameters from the reference where appropriate, but adapt colors, shadows, and other visual styling to the project's tokens.
6. Implement only in the requested component or file. Include reduced-motion behavior and clean up animations/listeners according to the framework lifecycle.
7. Summarize what was identified and changed, and call out estimates, dependencies, or limitations.

## GSAP and scroll motion

- For GSAP work, use the relevant `gsap-*` skill when available.
- For scroll-linked animation, inspect existing scroll behavior before combining GSAP ScrollTrigger with Lenis.
- Keep Lenis and ScrollTrigger synchronized using the installed versions' documented integration pattern.
- Do not add a new animation dependency without checking the project's existing dependencies and conventions.

## Motion audit

For a full-page audit, group animations by page section and report the observed trigger, target, timing, properties, and confidence. Provide structured JSON only when requested or useful as an explicit audit artifact.
