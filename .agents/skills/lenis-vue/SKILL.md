---
name: lenis-vue
description: Implement Lenis smooth scrolling in Vue or Nuxt using lenis/vue, VueLenis, useLenis, the Nuxt module, and framework lifecycle cleanup.
---

# Lenis in Vue and Nuxt

Use the official `lenis/vue` adapter for Vue, and the repository's `lenis/nuxt` module for Nuxt. Install `lenis` and include `lenis/dist/lenis.css` in the app's global styles.

## Beginner Vue setup

```vue
<script setup>
import { VueLenis, useLenis } from 'lenis/vue'
import 'lenis/dist/lenis.css'

const lenis = useLenis((instance) => console.log(instance.scroll))
</script>

<template>
  <VueLenis root>
    <main><!-- page content --></main>
  </VueLenis>
</template>
```

`root` uses document scrolling and makes the instance globally available to `useLenis`. The adapter owns the instance lifecycle and RAF by default. For advanced work, avoid adding a second loop and clean up any callbacks or GSAP ticker handlers created by the app.

## Vue adapter

- Use `<VueLenis root>` for document scrolling. Provide core configuration with `options`; access the instance with `useLenis` or a component ref when imperative control is needed.
- Register the plugin globally only when that matches the app's component conventions. Direct imports from `lenis/vue` are also supported.
- When bridging GSAP, ensure the ref has a live `.lenis` instance before registering callbacks. Set `autoRaf: false`, convert GSAP ticker seconds to milliseconds, and remove the exact callback in the Vue effect invalidation/unmount cleanup.
- Use Vue lifecycle APIs for browser-only work and remove listeners/RAF callbacks when the component unmounts. Do not initialize browser-dependent behavior during SSR.

## Nuxt

Configure the supported `lenis/nuxt` module in `nuxt.config` rather than manually duplicating its integration. Check the installed Lenis version and Nuxt configuration before relying on module options; use client-only lifecycle for browser interactions.

## Official reference

- https://github.com/darkroomengineering/lenis/blob/main/packages/vue/README.md
- https://github.com/darkroomengineering/lenis
