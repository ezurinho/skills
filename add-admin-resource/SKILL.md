---
name: add-admin-resource
description: Scaffolds a new admin resource with mock JSON storage, Express routes, and a client list page in Granite. Use when adding CRUD-style demo resources such as projects, invoices, or teams.
---

# Add admin resource

## Goal

Create a new demo resource with list view + basic API, following Granite conventions.

## Steps

1. Create `server/data/<resource>.json` with 3–5 seed records.
2. Add `server/src/routes/<resource>.ts`:
   - `GET /` returns `{ <resource>: Item[] }`
   - `POST /` validates required fields and appends to JSON
3. Mount the router in `server/src/index.ts` at `/api/<resource>`.
4. Add API helpers in `client/src/lib/api.ts`.
5. Create `client/src/pages/<Resource>Page.tsx` with:
   - search/filter if the list is table-based
   - minimal create form if POST exists
6. Wire navigation:
   - sidebar item in `client/src/components/Sidebar.tsx`
   - page switch in `client/src/App.tsx`
7. Run `npm run lint` and `npm run build`.

## Naming

- Resource names are plural in routes (`/api/projects`).
- Page titles use singular or plural consistently with existing pages.
