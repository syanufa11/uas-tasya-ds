---
name: realtime-react
description: Real-time UI architecture for React applications using WebSockets, Server-Sent Events (SSE), and TanStack Query synchronization, including reconnection backoff, optimistic updates, and accessible live announcements. Use when building live dashboards, streaming feeds, collaborative state, or real-time notifications in React.
---

# Real-Time React Patterns

## When to Use
- Building live dashboards, streaming metrics, chat/activity feeds, or real-time alerts in React.
- Integrating WebSockets or Server-Sent Events (SSE) with React state or TanStack Query.
- Ensuring real-time DOM updates remain performant and accessible (WCAG 2.2 AA).

## Core Guidelines

### 1. Transport Selection
- **Server-Sent Events (`EventSource`)**: Prefer for unidirectional server-to-client streams (live metrics, logs, notifications, AI token streaming). Automatically handles reconnection.
- **WebSockets (`WebSocket`)**: Use for bidirectional, low-latency communication (collaborative editing, chat, interactive controls).

### 2. Connection Lifecycle & Resilience
- Encapsulate connection logic in a dedicated custom hook or singleton client outside React render cycles.
- Always clean up listeners and close sockets in `useEffect` cleanup functions to prevent duplicate subscriptions under React StrictMode.
- Implement **exponential backoff with jitter** for WebSocket reconnections, capped at a maximum delay (e.g., 30s), and expose explicit connection states: `connecting | open | reconnecting | closed | error`.
- Pause or throttle non-critical streams when `document.visibilityState === 'hidden'` to save bandwidth and battery.

### 3. State & Performance Hygiene
- **Batch High-Frequency Updates**: Buffer rapid incoming messages (e.g., >10 msg/sec) using `requestAnimationFrame` or a short interval (100–250ms) before calling `setState` to avoid render thrashing.
- **TanStack Query Integration**: Update cache directly via `queryClient.setQueryData()` for targeted entity updates, or `queryClient.invalidateQueries()` for coarse-grained refreshes.
- **Bounded Buffers**: Always cap in-memory arrays (e.g., latest 200 log/event rows) to prevent memory leaks in long-lived dashboard sessions.

### 4. Accessibility for Live Updates
- Announce critical status changes (e.g., connection lost, new alert) using `aria-live="polite"` (or `"assertive"` for urgent errors) on a dedicated, always-mounted status region.
- Never hijack keyboard focus when new real-time items arrive in a table, feed, or MUI DataGrid.
- Provide a visible **"Pause live updates"** control for rapidly changing feeds so screen-reader and keyboard users can inspect rows comfortably.
