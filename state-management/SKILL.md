# State Management

> **Version:** 1.0.0 | **Updated:** 2026-04-06 | **Category:** Frontend Architecture

## When to Activate

- Choosing a state management approach for a new feature or project
- Working with Redux Toolkit, Zustand, TanStack Query, or Signals
- Managing server state (API data caching, fetching, mutations)
- Managing client state (UI state, form state, user preferences)
- Sharing state across micro-frontends or independently deployed modules
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, SerenaTech, or Piscilimp

## Core Rules (always enforce)

1. **Separate server state from client state.** Server state (API data) belongs in TanStack Query or RTK Query. Client state (UI toggles, form drafts, theme) belongs in Zustand, Redux, or React state. Never mix them in the same store.
2. **Start with the simplest tool.** `useState` > `useReducer` > Zustand > Redux Toolkit. Only escalate when the simpler tool cannot handle the requirement. Most features need only React state + TanStack Query.
3. **Server state = TanStack Query (default).** All API data fetching, caching, background refetching, and optimistic mutations go through TanStack Query. Never hand-roll fetch-in-useEffect + useState for API data.
4. **Client state = Zustand (default).** For global client state that multiple components share (sidebar open, user preferences, active filters). Zustand is simpler than Redux for most apps.
5. **Redux Toolkit only when needed.** Use Redux when you need: complex state machines with many reducers, middleware pipelines (logging, analytics, undo/redo), or your team already has Redux infrastructure.
6. **Selectors prevent re-renders.** Always select the minimum slice of state your component needs. Never subscribe to the entire store. Use Zustand selectors or Redux `useSelector` with shallow comparison.
7. **Unidirectional data flow.** State flows down via props/context/selectors. Events flow up via actions/callbacks. Never mutate state directly -- always through the designated update mechanism (dispatch, set, mutate).
8. **Colocate state with its consumer.** State used by one component stays in that component (`useState`). State used by a subtree uses context or prop drilling. Global state is the last resort.
9. **Normalise relational data.** If your state contains relational data (users, projects, tasks), normalise into `{ byId: Record<string, Entity>, allIds: string[] }` to avoid duplicates and O(1) lookups.
10. **Persist sparingly.** Only persist state that must survive page reload (auth tokens, user preferences, draft content). Use Zustand `persist` middleware or localStorage. Never persist derived or server-cacheable data.

## Tool Decision Matrix

| Need | Tool | Why |
|---|---|---|
| API data (fetch, cache, refetch) | **TanStack Query** | Built for server state: caching, dedup, background sync, optimistic |
| Simple local UI state | **useState / useReducer** | React built-in, no dependency needed |
| Global client state (theme, sidebar, filters) | **Zustand** | Tiny (1KB), no boilerplate, selectors, middleware |
| Complex state machines, middleware | **Redux Toolkit** | Mature ecosystem, devtools, middleware, time-travel |
| API data with Redux ecosystem | **RTK Query** | Integrated with Redux, auto-generates hooks from endpoints |
| Form state | **React Hook Form** or **Formik** | Specialised for forms, validation, field-level state |
| URL-derived state | **URL search params** | Framework router handles it (Next.js `useSearchParams`) |
| Cross-micro-frontend state | **Custom events + Zustand** | Decoupled, no shared runtime dependency |

## Anti-Patterns (never do)

- Fetching API data in useEffect + useState (use TanStack Query)
- Storing server data in Redux/Zustand (use TanStack Query cache)
- Subscribing to entire store without selectors (causes full re-renders)
- Mutating state directly instead of through actions/set
- Global state for component-local concerns (colocate instead)
- Persisting server-cacheable data to localStorage
- Multiple sources of truth for the same data
- Prop drilling through 5+ levels (use context or store)
- Normalising simple flat lists (only normalise relational data)

## File Map

| What | File | Use for |
|---|---|---|
| TanStack Query patterns | `templates/tanstack-query.tsx` | useQuery, useMutation, QueryClient, caching, optimistic |
| Zustand patterns | `templates/zustand-patterns.ts` | Store creation, selectors, middleware, persist, devtools |
| Redux Toolkit patterns | `templates/redux-toolkit.ts` | createSlice, createAsyncThunk, RTK Query, middleware |
| State architecture | `templates/state-architecture.ts` | Decision flow, normalisation, cross-MFE, unidirectional |
| Sources | `references/sources.md` | Official docs |
| Full example | `examples/feature-state.tsx` | Feature with TanStack Query + Zustand together |

## Quality Gate

Before shipping any state management:

- [ ] Server state in TanStack Query / RTK Query (not useState+useEffect)
- [ ] Client state in the simplest sufficient tool
- [ ] Components select minimum state slice (no full-store subscriptions)
- [ ] Unidirectional flow: state down, events up
- [ ] State colocated as close to consumer as possible
- [ ] No duplicated sources of truth
- [ ] Relational data normalised (if applicable)
- [ ] Persisted state is only what must survive reload
- [ ] DevTools enabled in development (Zustand/Redux)
- [ ] Loading, error, and empty states handled for async data

## Authoritative Sources

| Topic | Source |
|---|---|
| TanStack Query v5 | [tanstack.com/query/v5](https://tanstack.com/query/v5/docs/react/overview) |
| TanStack Query: useQuery | [tanstack.com](https://tanstack.com/query/v5/docs/react/reference/useQuery) |
| TanStack Query: useMutation | [tanstack.com](https://tanstack.com/query/v5/docs/react/reference/useMutation) |
| TanStack Query: Caching | [tanstack.com](https://tanstack.com/query/v5/docs/react/guides/caching) |
| TanStack Query: Important Defaults | [tanstack.com](https://tanstack.com/query/v5/docs/react/guides/important-defaults) |
| Zustand | [zustand.docs.pmnd.rs](https://zustand.docs.pmnd.rs/) |
| Zustand: Auto Selectors | [zustand.docs.pmnd.rs](https://zustand.docs.pmnd.rs/guides/auto-generating-selectors) |
| Zustand: DevTools | [zustand.docs.pmnd.rs](https://zustand.docs.pmnd.rs/reference/middlewares/devtools) |
| Redux Toolkit | [redux-toolkit.js.org](https://redux-toolkit.js.org/) |
| RTK: createSlice | [redux-toolkit.js.org](https://redux-toolkit.js.org/api/createSlice) |
| RTK: createAsyncThunk | [redux-toolkit.js.org](https://redux-toolkit.js.org/api/createAsyncThunk) |
| RTK Query | [redux-toolkit.js.org](https://redux-toolkit.js.org/rtk-query/overview) |
| React: useState | [react.dev](https://react.dev/reference/react/useState) |
| React: useReducer | [react.dev](https://react.dev/reference/react/useReducer) |
| React: useOptimistic | [react.dev](https://react.dev/reference/react/useOptimistic) |

See `references/sources.md` for expanded notes.
