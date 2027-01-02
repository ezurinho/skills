---
name: supabase-engineering
description: "Use when working with Supabase in PromptForge V2: auth, sessions, SSR cookies, row level security, the service-role admin client, database queries, or the auth callback route. Invoke for login, signup, logout, session refresh, middleware guards, RLS policy review, user isolation, and any question about which Supabase client to use on the server versus the browser. Skip for AI provider work that does not touch Supabase and for pure UI styling."
---

# Supabase engineering (PromptForge V2)

PromptForge V2 uses Supabase for authentication, Postgres data and storage. The
SSR helpers live in `v2/lib/supabase/`. V1 has its own Supabase setup and must not
be touched.

## Hard rules

- Work only inside `v2/`. Never edit V1 Supabase files, V1 auth or V1 policies.
- The service-role key bypasses row level security. It belongs on the server only
  and must never reach the browser bundle.
- Never create or run SQL migrations without explicit user approval.
- Never report an auth flow as working unless it was actually exercised.

## Which client to use

| File | Client | Use in |
|------|--------|--------|
| `lib/supabase/client.ts` | browser client (`createBrowserClient`) | client components, forms, sign-in |
| `lib/supabase/server.ts` | server client bound to cookies | server components, route handlers, actions |
| `lib/supabase/admin.ts` | service-role client | privileged server-only tasks |
| `lib/supabase/middleware.ts` | `updateSession` | middleware session refresh |

Pick by where the code runs, not by convenience:

- Client Component that needs the session → browser client.
- Server Component or route handler → server client.
- Task that must bypass RLS (admin listing, key decryption) → admin client, server
  only, and keep the call site narrow.
- Every request → middleware, which refreshes the session and guards routes.

## Auth flows

- Login and signup post to Supabase, then refresh the server session. After a
  successful sign-in, call `router.refresh()` so Server Components re-render with
  the new session instead of showing stale data.
- The OAuth callback lives at `app/auth/callback/route.ts`. It exchanges the code
  for a session and redirects. Keep it a route handler, not a client page.
- Middleware (`middleware.ts` → `updateSession`) must run before a protected page
  renders. Do not duplicate session logic in the page.
- Logout must clear the session and then refresh, otherwise the shell keeps
  rendering the authenticated chrome.

## Row level security

- Every table that holds user data needs RLS enabled with policies scoped to
  `auth.uid()`. A table without policies is either fully open or fully closed —
  check which before assuming it is safe.
- Never design a query that depends on the service role to enforce user isolation.
  The service role bypasses RLS; isolation must come from the policy, not from the
  query.
- When adding a table, add the policy in the same change and state that the
  migration has not been run.
- Do not expose the service-role key to the client to "simplify" a query.

## Server-only code and the browser bundle

- `lib/supabase/admin.ts` and `lib/ai/key-manager.ts` are server-only. They carry
  guards that throw in the browser, but a guard is a safety net, not a design.
- Never import an admin or key module from a `"use client"` component.
- Keep secrets in server-only variables. `NEXT_PUBLIC_*` is inlined into the
  client bundle and is public by definition.

## Environment

- `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY` are public.
- The service role and the AI encryption secret are server-only.
- `.env.example` lists names with empty values. Update it when you add a variable
  and never commit a real `.env`.

## Verification

- Exercise login, logout and a protected page, and confirm the session survives a
  refresh.
- Confirm a protected route redirects when unauthenticated.
- Run `npx tsc --noEmit` and `npm test`.
- Do not claim RLS is correct because a query returned rows; verify the policy.

## Common pitfalls

- Using the admin client in a client component.
- Assuming RLS protects a table that has no policies.
- Forgetting `router.refresh()` after sign-in, leaving stale server data.
- Running a migration without approval.
- Editing V1 auth or V1 policies while fixing V2.