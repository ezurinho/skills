---
name: progressive-web-apps
description: Use when adding PWA capabilities — manifest, service worker, offline strategy, install prompt, and push notifications.
---

# Progressive Web Apps

## When to Use
- Users need offline access to parts of a web application.
- Adding installability and home-screen presence without a native app.
- Building an app shell with fast repeat loads on flaky networks.
- Implementing web push notifications for engagement or alerts.
- Caching API responses with explicit invalidation and versioning.
- Hybrid replacement for a low-engagement native app.

## When NOT to Use
- Transactional content where stale data is unacceptable (banking balances, live auctions).
- Sites that live entirely in one session and never benefit from cache.
- Native-only capabilities (Bluetooth LE, deep OS integration) that PWAs cannot reach.
- Small marketing sites where a service worker adds complexity with no user benefit.

## Core Principles
1. **HTTPS or nothing.** Service workers only run on secure origins (or `localhost`).
2. **Cache with intent.** Pick a strategy per resource type: cache-first for app shell, network-first for data, stale-while-revalidate for hybrid.
3. **Version the cache.** Every deploy bumps a cache name and cleans old ones in `activate`.
4. **Never cache sensitive data.** Service workers persist across users on shared devices.
5. **Offline is a feature, not a fallback.** Design the offline experience as an explicit product state.
6. **Push is permission-gated.** Ask after clear value, not on first load.
7. **Installability is earned.** Meet the criteria (manifest + SW + HTTPS + engagement), then prompt at the right moment.

## Step-by-Step Execution
1. **Serve over HTTPS.** Confirm HSTS and that the origin is secure.
2. **Write a manifest** (`manifest.webmanifest`) with name, icons (192, 512, maskable), start URL, display, theme, and background colors.
3. **Register a service worker** from a top-level script with scope `/`.
4. **Precache the app shell** (HTML, CSS, JS, icons) at `install` using a versioned cache name.
5. **Choose a runtime strategy** per route: cache-first for immutable static, network-first for navigations, SWR for API GETs.
6. **Clean up old caches** in `activate` to avoid unbounded growth.
7. **Handle offline navigation** with a dedicated fallback page.
8. **Implement background sync / background fetch** for deferred writes where supported.
9. **Add push notifications** using VAPID and a backend that stores subscriptions per user.
10. **Test with DevTools** Application panel: force offline, simulate updates, inspect caches.

## Key Patterns / Examples

**Minimal manifest:**
```json
{
  "name": "Acme App",
  "short_name": "Acme",
  "start_url": "/?source=pwa",
  "display": "standalone",
  "background_color": "#ffffff",
  "theme_color": "#0b5cff",
  "icons": [
    { "src": "/icons/192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "/icons/512.png", "sizes": "512x512", "type": "image/png" },
    { "src": "/icons/maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}
```

**Service worker skeleton:**
```js
const VERSION = 'v2026-04-11-1';
const SHELL = [ '/', '/offline', '/app.css', '/app.js', '/icons/192.png' ];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)));
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names.filter(n => n !== VERSION).map(n => caches.delete(n)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', e => {
  const { request } = e;
  if (request.mode === 'navigate') {
    e.respondWith((async () => {
      try {
        const net = await fetch(request);
        const cache = await caches.open(VERSION);
        cache.put(request, net.clone());
        return net;
      } catch {
        return (await caches.match(request)) || caches.match('/offline');
      }
    })());
    return;
  }
  if (request.url.includes('/api/')) {
    e.respondWith(staleWhileRevalidate(request));
  }
});

async function staleWhileRevalidate(request) {
  const cache = await caches.open(VERSION);
  const cached = await cache.match(request);
  const network = fetch(request).then(r => { cache.put(request, r.clone()); return r; });
  return cached || network;
}
```

**Registering from the page:**
```js
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(err => console.error('sw register failed', err));
  });
}
```

## Anti-Patterns

**Bad:**
```js
// Service worker caches everything forever
self.addEventListener('fetch', e => e.respondWith(caches.match(e.request).then(r => r || fetch(e.request))));
```
**Good:**
```js
// Strategy-per-type with versioned cache and cleanup
```

**Bad:**
```js
Notification.requestPermission(); // on first page load
```
**Good:**
```js
settingsButton.addEventListener('click', async () => {
  const perm = await Notification.requestPermission();
  if (perm === 'granted') await subscribePush();
});
```

**Bad:**
```json
{ "display": "standalone" }
// No icons, no start_url, no name — unfinished manifest
```
**Good:**
```json
{ "name": "...", "start_url": "/", "display": "standalone", "icons": [/* ...maskable + 192 + 512 */] }
```

## Checklist
- [ ] Site served over HTTPS with HSTS.
- [ ] Valid `manifest.webmanifest` with `name`, `start_url`, `display`, and full icon set.
- [ ] Maskable icon included for adaptive platforms.
- [ ] Service worker registered and versioned per deploy.
- [ ] Install event precaches app shell; activate cleans old caches.
- [ ] Navigation requests have an offline fallback page.
- [ ] API requests use an explicit strategy (NF, SWR, cache-first) per endpoint.
- [ ] No sensitive data (tokens, PII) cached in the SW.
- [ ] Push prompt gated behind user action and clear value.
- [ ] Update flow notifies user and reloads after `skipWaiting`.
- [ ] DevTools offline mode tested on top user flows.
- [ ] Storage quotas considered; old data evicted with LRU.

## Common Pitfalls
- **SW updates never apply** — forgetting `skipWaiting` / `clients.claim` leaves users on the old version. Add an update banner.
- **Caching authenticated responses** — leaks data across users. Bypass SW for auth endpoints or namespace cache per user.
- **Broken offline page** that references uncached assets — renders a blank page. Inline critical CSS and use data URLs.
- **Manifest icons too small** — install prompt fails silently. Provide 192 and 512.
- **Push subscription not refreshed** — VAPID keys or subscriptions expire. Re-subscribe on `pushsubscriptionchange`.
- **Service worker loops on precache failure** — one broken URL aborts install. Mark non-critical entries as optional with `addAll` alternatives.

## Further Reading
- web.dev Learn PWA — current official guide to manifest, SW, and install.
- Workbox docs — battle-tested library for common SW strategies.
- MDN Service Worker API — cross-browser compatibility and event reference.
- W3C Web Application Manifest spec — normative manifest fields.
- Push API / Notifications API — permission model and VAPID details.
