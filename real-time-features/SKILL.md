# Real-Time Features

> **Version:** 1.0.0 | **Updated:** 2026-04-02 | **Category:** Full-Stack

## When to Activate

- Building any feature that pushes data to the client without a page refresh
- Implementing WebSockets, Server-Sent Events, or long-polling
- Adding live data feeds, dashboards, or collaborative editing
- Building optimistic UI (update before server confirms)
- Creating notification systems (in-app, push, toast)
- Implementing presence (who's online), typing indicators, or cursors
- Syncing client state with a real-time database (Supabase Realtime, Firebase)
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, or SerenaTech

## Core Rules (always enforce)

1. **Reconnect automatically with exponential backoff.** Every WebSocket/SSE connection MUST have reconnection logic. Start at 1s, double to 30s max, add jitter. Never leave the user silently disconnected.
2. **Show connection state in the UI.** Users must see: connected (green), reconnecting (amber), offline (red). Never hide a broken connection behind a normal-looking interface.
3. **Buffer and batch on the client.** Never re-render on every incoming message. Buffer into a queue, flush at 30-60fps via `requestAnimationFrame`. See the Animation & Interactions skill's `useDataBuffer` pattern.
4. **Implement backpressure on the server.** If a client can't consume fast enough, drop or aggregate messages server-side. Never let an unbounded queue OOM your server.
5. **Guarantee idempotency.** Every message must carry a unique ID. Clients must deduplicate by ID. Servers must handle duplicate submissions safely.
6. **Preserve message ordering.** Use monotonic sequence numbers or timestamps. If a message arrives out of order, buffer it until the gap is filled or request a resync.
7. **Authenticate on connect, not per-message.** Pass JWT or session token during the WebSocket upgrade handshake (query param or first message). Validate before joining any channel. Re-authenticate on reconnect.
8. **Optimistic UI must always have a rollback path.** Show the optimistic state immediately, but if the server rejects or the network fails, revert to the previous state and notify the user.
9. **Use channels/rooms for scoping.** Never broadcast to all clients. Scope events to channels (e.g., `project:123`, `chat:456`). Authorize channel access server-side.
10. **Observe everything.** Log: connection events, dropped messages, reconnect count, round-trip latency, sync failures. Alert on: reconnect rate > threshold, message delivery lag > 5s, sync drift.

## Transport Decision Matrix

| Use Case | Transport | Why |
|---|---|---|
| Bidirectional, low-latency (chat, collab) | **WebSocket** | Full-duplex, persistent connection |
| Server-to-client only (feeds, notifications) | **SSE (EventSource)** | Simpler, auto-reconnect, HTTP/2 multiplexed |
| Server-to-client, AI streaming | **SSE via fetch** | Custom headers, POST body, abort controller |
| High-level abstraction with rooms/presence | **Socket.IO** | Auto-reconnect, rooms, namespaces, fallback |
| Database-driven real-time | **Supabase Realtime** | Postgres CDC, presence, broadcast, RLS auth |
| Mobile push / background | **Web Push API + Service Worker** | Works when app is closed |

## Reconnection Strategy

```
attempt 1: wait 1s
attempt 2: wait 2s
attempt 3: wait 4s
attempt 4: wait 8s
attempt 5: wait 16s
attempt 6+: wait 30s (cap)
+ random jitter: 0-1s added to each wait
```

On reconnect: re-authenticate, re-subscribe to channels, request missed events since last sequence number.

## Optimistic UI Flow

```
1. User acts (click, submit, toggle)
2. Immediately update local state (optimistic)
3. Send mutation to server
4. Server responds:
   - Success -> keep optimistic state, optionally refetch for server truth
   - Failure -> ROLLBACK to previous state, show error toast
5. Cancel in-flight queries that would overwrite the optimistic state
```

## Anti-Patterns (never do)

- Silent disconnection (no UI feedback when connection drops)
- Re-render per message without buffering
- Unbounded server-side message queue (no backpressure)
- Missing idempotency keys (duplicate messages corrupt state)
- Auth token in WebSocket URL without TLS (exposes credentials)
- Optimistic update without rollback logic
- Broadcasting to all clients instead of scoped channels
- Polling when SSE or WebSocket would work (wastes bandwidth)
- Missing sequence numbers (out-of-order messages corrupt state)
- No observability on connection health or message delivery

## File Map

| What | File | Use for |
|---|---|---|
| WebSocket patterns | `templates/websocket-patterns.ts` | Connection, reconnect, auth, channels, hooks |
| Optimistic UI | `templates/optimistic-ui.tsx` | useOptimistic, React Query rollback, TanStack patterns |
| Notification systems | `templates/notification-systems.tsx` | In-app toasts, notification centre, Web Push |
| Event-driven architecture | `templates/event-driven-architecture.ts` | Event bus, pub/sub, message envelope, ordering |
| Real-time DB sync | `templates/realtime-db-sync.ts` | Supabase Realtime, Postgres CDC, presence |
| Sources | `references/sources.md` | Official docs, protocol specs |
| Full example | `examples/live-dashboard.tsx` | Dashboard with WebSocket feed, toasts, presence |

## Quality Gate

Before shipping any real-time feature:

- [ ] Auto-reconnect with exponential backoff + jitter
- [ ] Connection state visible in UI (connected/reconnecting/offline)
- [ ] Client-side message buffering (not per-message re-render)
- [ ] Server-side backpressure (bounded queues, drop/aggregate policy)
- [ ] Idempotency keys on all messages
- [ ] Sequence numbers for ordering
- [ ] Auth on WebSocket handshake (JWT/session), re-auth on reconnect
- [ ] Optimistic UI has rollback on failure
- [ ] Events scoped to channels/rooms (not global broadcast)
- [ ] Observability: connection events, lag, drops, sync failures logged
- [ ] Stale state recovery: resync after reconnect
- [ ] TLS (wss://) in production, never ws://
- [ ] Graceful degradation: app remains usable if real-time fails

## Authoritative Sources

| Topic | Source |
|---|---|
| WebSocket API | [MDN: WebSocket](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket) |
| WebSocket client guide | [MDN: Writing WebSocket clients](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API/Writing_WebSocket_client_applications) |
| CloseEvent codes | [MDN: CloseEvent/code](https://developer.mozilla.org/en-US/docs/Web/API/CloseEvent/code) |
| Server-Sent Events | [MDN: EventSource](https://developer.mozilla.org/en-US/docs/Web/API/EventSource) |
| SSE guide | [MDN: Using SSE](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) |
| Socket.IO v4 docs | [socket.io/docs/v4](https://socket.io/docs/v4/) |
| Socket.IO rooms | [socket.io/docs/v4/rooms](https://socket.io/docs/v4/rooms/) |
| Supabase Realtime | [supabase.com/docs/guides/realtime](https://supabase.com/docs/guides/realtime) |
| Supabase Presence | [supabase.com/docs/guides/realtime/presence](https://supabase.com/docs/guides/realtime/presence) |
| React useOptimistic | [react.dev/reference/react/useOptimistic](https://react.dev/reference/react/useOptimistic) |
| TanStack Query optimistic | [tanstack.com/query optimistic-updates](https://tanstack.com/query/v4/docs/framework/react/guides/optimistic-updates) |
| Web Push API | [MDN: Push API](https://developer.mozilla.org/en-US/docs/Web/API/Push_API) |

See `references/sources.md` for expanded notes.
