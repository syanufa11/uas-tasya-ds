---
name: lenis-react
description: Implement Lenis smooth scrolling in React or Next.js with the official lenis/react adapter, ReactLenis, useLenis, refs, and correct effect cleanup.
---

# Lenis in React

Use the supported adapter from `lenis/react` rather than creating unmanaged instances during render. Install `lenis` and include `lenis/dist/lenis.css` where the application loads global styles.

## Beginner setup

```jsx
import { ReactLenis, useLenis } from 'lenis/react'
import 'lenis/dist/lenis.css'

function ScrollLogger() {
  useLenis((lenis) => console.log(lenis.scroll))
  return null
}

export function App() {
  return (
    <ReactLenis root>
      <ScrollLogger />
      <main>{/* page content */}</main>
    </ReactLenis>
  )
}
```

Explain that `root` targets document scrolling and the adapter owns instance lifecycle and its default RAF behavior. For advanced work, manage only callbacks the app adds and avoid remounting the root unnecessarily.

## Adapter use

- Use `<ReactLenis root />` for the document scroll container. For a custom scroll area, follow the installed adapter's documented `root`/`asChild` behavior and ensure the wrapper/content structure matches the intended scroller.
- Pass core configuration through `options` and read the instance through `useLenis` in descendants. The hook callback can subscribe to scroll updates; keep callback dependencies intentional to avoid unnecessary re-subscription.
- For imperative access or a custom frame loop, use the ref shape (`ref.current?.lenis`) from the installed version's types/docs. Do not assume the ref is the Lenis instance itself.
- If using a GSAP ticker, set `autoRaf: false`, bridge ticker timestamps to `lenis.raf(time * 1000)`, and remove the same callback in the effect cleanup. Add ScrollTrigger synchronization only when ScrollTrigger is present.
- Let the adapter own instance creation/destruction. Clean up any external listeners, RAF callbacks, or GSAP ticker callbacks that the component adds.

## Next.js and rendering

If a component uses hooks, refs, or browser APIs, keep it in a client component boundary. Avoid reading `window` or constructing Lenis during server rendering. Place a root adapter high enough for the desired global access, but avoid mounting multiple root instances for the same page.

## Official reference

- https://github.com/darkroomengineering/lenis/blob/main/packages/react/README.md
- https://github.com/darkroomengineering/lenis
