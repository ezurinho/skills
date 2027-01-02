---
name: nextjs-project-structure
description: Use this skill when scaffolding a new Next.js application from scratch or structuring/ reorganizing an existing one with the App Router. Covers the file-system conventions, special files, folder organization, and colocation patterns from the official Next.js docs (https://nextjs.org/docs/app/getting-started/project-structure). Use it for layout, routing, and where-does-this-file-go decisions.
---

# Next.js Project Structure

Guides scaffolding and organizing Next.js App Router projects so they follow the
official file-system conventions. Apply these when creating a new project, adding
routes, or deciding where a file belongs.

> Scope: this skill is about **structure and routing conventions**. For rendering,
> data-fetching, and bundle performance, defer to the `vercel-react-best-practices`
> skill instead.

## 1. Top-level layout

Next.js supports an **optional `src/` directory**. Both layouts are official and
acceptable — pick one and stay consistent:

- **Root `app/`** (no `src/`) — the App Router lives directly at the project root.
- **`src/app/`** — application code is nested under `src/`, separating it from
  top-level config.

```
my-app/                      my-app/
├── app/                     ├── src/
│   ...        — or —        │   └── app/      # App Router — routes, layouts, pages
├── public/                  ├── public/       # static assets served from /
├── next.config.ts           ├── next.config.ts
├── tsconfig.json            ├── tsconfig.json
├── package.json             ├── package.json
└── .env / .env.local        └── .env / .env.local
```

- Put **all application code under `app/`** (or `src/app/` when using the `src/`
  directory).
- `public/` holds static assets referenced from the root URL (`/logo.png`).
- Top-level config files (`next.config.ts`, `tsconfig.json`, `package.json`, `.env`)
  always stay at the **project root** — never inside `src/` or `app/`.

## 2. Routing is folder-based

In the App Router, **folders define routes** and **special files define UI**. A route
becomes publicly accessible only when it contains a `page` or `route` file.

```
app/ (or src/app/)
├── layout.tsx            # root layout (required) — must render <html> and <body>
├── page.tsx              # route: /
├── dashboard/
│   ├── layout.tsx        # nested layout, wraps everything under /dashboard
│   ├── page.tsx          # route: /dashboard
│   └── settings/
│       └── page.tsx      # route: /dashboard/settings
```

### Special files (memorize these)

| File           | Purpose                                                                                     |
| -------------- | ------------------------------------------------------------------------------------------- |
| `layout`       | Shared UI for a segment and its children; preserves state, does not re-render on navigation |
| `page`         | Unique UI of a route; **makes the route publicly accessible**                               |
| `loading`      | Loading UI via React Suspense boundary                                                      |
| `error`        | Error UI via React Error Boundary (must be a Client Component)                              |
| `not-found`    | UI for `notFound()` and unmatched URLs                                                      |
| `route`        | Server-side API endpoint (`route.ts`) — cannot coexist with `page` in the same folder       |
| `template`     | Like `layout` but creates a new instance on each navigation                                 |
| `default`      | Fallback UI for parallel routes                                                             |
| `global-error` | Root-level error boundary                                                                   |

- The **root `layout.tsx` is mandatory** and is the only layout that must include the
  `<html>` and `<body>` tags.
- `page` and `route` are mutually exclusive in the same folder.
- File extensions: `.js`, `.jsx`, `.ts`, or `.tsx`. Default to `.tsx` for TypeScript projects.

## 3. Route organization patterns

These let you organize folders without affecting the URL:

- **Route Groups** `(folder)` — group routes or apply a shared layout **without** adding
  a URL segment. e.g. `(marketing)/about/page.tsx` → `/about`. Useful for splitting
  `(marketing)` vs `(shop)` sections that need different root layouts.
- **Private Folders** `_folder` — opt a folder **out of routing** entirely. Use for
  colocated implementation files you never want to be routable (e.g. `_components`,
  `_lib`).
- **Dynamic Segments** `[folder]` — single dynamic param (`[id]`).
- **Catch-all** `[...folder]` and **optional catch-all** `[[...folder]]`.
- **Parallel Routes** `@folder` and **Intercepting Routes** `(.)`, `(..)`, `(...)`
  for advanced layouts (modals, dashboards with simultaneous views).

## 4. Colocation

Folders under `app/` are safe for colocation: **a file is only routable if it is a
`page` or `route` file.** Everything else (components, styles, tests, utilities) can
live next to the route that uses it without becoming a URL.

Two viable strategies — pick one and stay consistent:

**A. Colocate per-feature (recommended for most apps):**

```
app/ (or src/app/)
└── dashboard/
    ├── page.tsx
    ├── _components/       # private folder, not routable
    │   └── chart.tsx
    └── _lib/
        └── get-data.ts
```

**B. Shared code outside `app/`:**

```
<root>/                   # project root, or src/ if using the src/ directory
├── app/                  # routing only
├── components/           # shared, cross-route components
├── lib/                  # shared utilities, data access
└── styles/
```

(When `src/` is enabled, these sit at `src/app`, `src/components`, `src/lib`, etc.)

Rule of thumb: keep code as close as possible to where it's used; promote it up to a
shared `components/` or `lib/` directory (at the root, or under `src/` if you use it)
only once a second route needs it. You can pre-emptively promote something to a shared
folder if it is obvious that it will be shared. For example, a util function like
debounce.
