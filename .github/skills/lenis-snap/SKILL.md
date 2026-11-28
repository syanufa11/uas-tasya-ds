---
name: lenis-snap
description: Add section or point-based scroll snapping to Lenis with the official lenis/snap plugin, including snap registration, navigation, options, and resize handling.
---

# Lenis Snap

Lenis core does not provide CSS `scroll-snap` support; use the `lenis/snap` plugin for Lenis-compatible snapping. Install the `lenis` package and import `Snap` from `lenis/snap`.

## Beginner setup

```js
import Lenis from 'lenis'
import Snap from 'lenis/snap'

const lenis = new Lenis({ autoRaf: true })
const snap = new Snap(lenis)
const removeSections = snap.addElements(
  [...document.querySelectorAll('section')],
  { align: 'start' },
)

// On teardown:
removeSections()
snap.destroy()
lenis.destroy()
```

Use this when the user wants snapping, then explain that it is an additional plugin attached to one Lenis instance. Do not also run a manual RAF loop when `autoRaf` is true. Advanced use can add numeric snap points, navigate with `next()`/`previous()`/`goTo()`, or tune callbacks and thresholds.

## Set up snap points

- Construct `Snap` with the active Lenis instance after that instance exists.
- Register points with `add(number)`, elements with `addElement(element, options)`, or groups with `addElements(elements, options)`. Select alignment (`start`, `center`, or `end`) to fit the content and viewport.
- These registration methods return cleanup functions; retain and call them when elements are removed or the feature is disabled.
- Use the plugin's navigation methods (`next`, `previous`, `goTo`) for controls instead of implementing a competing scroll animation.
- Recalculate with `resize()` after meaningful layout or viewport changes. Start/stop snapping with the corresponding plugin methods when the UI temporarily makes snapping inappropriate.
- Call `snap.destroy()` when the plugin is no longer used; this removes its Lenis and window listeners and destroys tracked element helpers.
- Choose `proximity`, `mandatory`, or `lock` deliberately. `distanceThreshold` is ignored by mandatory mode; percentage thresholds are relative to viewport size. Use debounce and animation settings according to the intended interaction, not as unexplained defaults.
- Manage the plugin and Lenis instance in the same component lifecycle; avoid stale element references after route changes and unregister external callbacks on teardown.

## Official reference

- https://github.com/darkroomengineering/lenis/blob/main/packages/snap/README.md
- https://github.com/darkroomengineering/lenis
