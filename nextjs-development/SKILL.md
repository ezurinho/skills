---
name: nextjs-development
description: "Use when building or changing pages, layouts, route handlers, middleware, server components, client components or data fetching in the PromptForge V2 Next.js app. Invoke for App Router work (app/ directory, route groups, layouts, loading and error boundaries), server/client component boundaries, 'use client' decisions, next/navigation usage, middleware and session handling, environment variables, and build or bundling configuration. Skip for pure CSS styling, plain TypeScript utilities with no Next.js surface, and database schema design."
---

# Next.js development (PromptForge V2)

PromptForge V2 lives in `v2/` and is a Next.js 14 App Router application with
React, TypeScript, Tailwind CSS and Supabase. V1 sits in the repository root and
must never be modified.

## Hard rules

- Work only inside `v2/`. Never edit V1 files (`app/`, `components/`, `lib/`,
  `db/`, `middleware.ts`, `next.config.js` at the repository root).
- Never move a secret to the client. Anything under `lib/supabase/admin.ts`,
  `lib/ai/key-manager.ts` or `lib/crypto.ts` is server-only and must not be
  imported from a `"use client"` component.
- Never report untested work as finished. If a page was not loaded and a build
  was not run, say so.

## App Router layout

```
v2/app/
  layout.tsx              root layout, metadata, viewport
  globals.css             Tailwind layers and design tokens
  (auth)/                 login, signup  (route group, no shared chrome)
  (app)/                  authenticated shell: layout.tsx + dashboard
  auth/callback/route.ts  Supabase OAuth callback
```

- Route groups `(auth)` and `(app)` separate the public and authenticated
  surfaces. Put a new authenticated page inside `(app)/` so it inherits the
  shell layout automatically.
- Server Components are the default. Add `"use client"` only when the component
  needs state, effects, event handlers or browser APIs.

## Server and client boundary

- Fetch data in a Server Component or a route handler, then pass plain serialisable
  props down. Do not pass class instances, functions or Dates across the boundary.
- Keep the Supabase browser client (`lib/supabase/client.ts`) in client components
  and the server client (`lib/supabase/server.ts`) in server code. Never mix them.
- `lib/supabase/admin.ts` uses the service role. It is server-only. Importing it
  into a client component leaks privileges — the guard in that file throws in the
  browser, but do not rely on the guard, just do not import it.

## Routing and navigation

- Use `next/navigation` (`useRouter`, `usePathname`, `useSearchParams`) rather than
  `next/router`.
- Any page that calls `useSearchParams` must be wrapped in a `<Suspense>` boundary
  or the production build fails with a missing-suspense-with-csr-bailout error.
- Use `next/link` for internal navigation. Use a plain `<a>` only for external URLs.

## Middleware and sessions

- `v2/middleware.ts` delegates to `lib/supabase/middleware.ts` (`updateSession`),
  which refreshes the Supabase session and guards protected routes.
- Keep the middleware matcher narrow. A broad matcher runs on every request and
  slows everything down.
- Do not read secrets from middleware beyond what Supabase needs, and never log
  request headers or bodies.

## Data fetching and caching

- Prefer the Supabase server client in Server Components for reads.
- Mark data that changes per request as dynamic instead of caching it by accident.
- Do not add a second data layer (another ORM, a raw pg pool) while Supabase is
  the project's database client.

## Environment variables

- `NEXT_PUBLIC_*` variables are inlined into the client bundle. Never put a secret
  there.
- Server-only values: Supabase service role, provider API keys, the encryption
  secret for `lib/crypto.ts`.
- `.env.example` documents the names with empty values. Keep it current when you
  add a variable, and never commit a real `.env` or `.env.local`.

## Build and verification

- Run `npm run build` in `v2/` before claiming a change works. The sandbox has
  little RAM; if the build is killed, report the out-of-memory failure instead of
  claiming success.
- Run `npx tsc --noEmit` for type errors and `npm test` for the Vitest suites.
- Load the page with the preview check tool and confirm there are no console
  errors or blank screens.

## Common pitfalls

- Adding `"use client"` at the top of a layout and accidentally pulling server-only
  code into the browser bundle.
- Using `useSearchParams` without a Suspense boundary.
- Importing `lib/supabase/admin.ts` from a client component.
- Creating a new page outside a route group and losing the shared shell.
- Assuming a production build passed when it was actually killed by the sandbox.