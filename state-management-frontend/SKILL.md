---
name: state-management-frontend
description: Use when choosing and structuring frontend state — local vs shared, server state, caching, and optimistic updates.
---

# Frontend State Management

## When to Use
- Choosing between local component state, context, and a global store.
- Adding server-state caching (React Query, SWR, Apollo, urql, RTK Query).
- Implementing optimistic updates, mutations, and rollback.
- Refactoring prop-drilling or tangled Redux slices.
- Deciding where URL state, form state, and transient UI state live.
- Reducing re-renders caused by poorly-scoped state.

## When NOT to Use
- Trivial apps with no shared state (local `useState` is enough).
- Back-end or server-render-only systems.
- Design-system components where state is intentionally local.
- Premature optimization before you have a real bottleneck.

## Core Principles
1. **Put state where it is used.** Lift only as far as the nearest common ancestor that needs it.
2. **Server state is not UI state.** Cache, revalidate, and invalidate it with a library built for that job.
3. **Single source of truth per value.** Duplicated state diverges; derive everything else.
4. **URL owns shareable state.** Filters, pagination, tabs, selected IDs belong in the URL.
5. **Form state is local until submit.** Do not pipe every keystroke through a global store.
6. **Optimism needs rollback.** Every optimistic update must handle the server saying no.
7. **Minimize subscriptions.** Selectors and memoization prevent cascading renders.

## Step-by-Step Execution
1. **Classify each piece of state** into: local UI, form, URL, server, cross-cutting client (auth, theme, flags).
2. **Choose tools per class.** `useState`/`useReducer` for local, React Hook Form or similar for forms, router for URL, React Query/SWR for server state, Zustand/Redux/Context for cross-cutting.
3. **Define query keys** that uniquely identify server data, hierarchical by resource and filters.
4. **Set caching policy** per query: stale time, cache time, refetch on focus, refetch interval.
5. **Implement mutations with rollback.** Snapshot previous data, apply optimistic, rollback on error, invalidate on success.
6. **Place cross-cutting stores at the top** of the tree; expose small selectors, not entire state objects.
7. **Use React DevTools Profiler** to spot unnecessary renders; add `React.memo`, `useCallback`, or selector-based stores.
8. **Test state transitions** with unit tests (store logic) and integration tests (component + store).
9. **Audit SSR hydration** — server and client must render the same initial state.
10. **Document the state map** in the repo so new contributors know where to add what.

## Key Patterns / Examples

**React Query mutation with optimistic update:**
```ts
const updateTodo = useMutation({
  mutationFn: (t: Todo) => api.updateTodo(t),
  onMutate: async (next) => {
    await queryClient.cancelQueries({ queryKey: ['todos'] });
    const prev = queryClient.getQueryData<Todo[]>(['todos']);
    queryClient.setQueryData<Todo[]>(['todos'], (old = []) =>
      old.map(t => t.id === next.id ? next : t)
    );
    return { prev };
  },
  onError: (_err, _next, ctx) => {
    if (ctx?.prev) queryClient.setQueryData(['todos'], ctx.prev);
  },
  onSettled: () => queryClient.invalidateQueries({ queryKey: ['todos'] }),
});
```

**Zustand slice with selectors (no over-subscription):**
```ts
import { create } from 'zustand';

interface UIState {
  sidebarOpen: boolean;
  theme: 'light' | 'dark';
  setSidebarOpen: (v: boolean) => void;
  setTheme: (t: 'light' | 'dark') => void;
}

export const useUI = create<UIState>((set) => ({
  sidebarOpen: false,
  theme: 'light',
  setSidebarOpen: (v) => set({ sidebarOpen: v }),
  setTheme: (t) => set({ theme: t }),
}));

// Component only re-renders when theme changes
const theme = useUI(s => s.theme);
```

**URL as source of truth for filters:**
```ts
const [params, setParams] = useSearchParams();
const status = params.get('status') ?? 'all';
const page = Number(params.get('page') ?? '1');

const { data } = useQuery({
  queryKey: ['issues', { status, page }],
  queryFn: () => fetchIssues({ status, page }),
  staleTime: 30_000,
});
```

## Anti-Patterns

**Bad:**
```tsx
// Global Redux store for a modal that only one component uses
const isOpen = useSelector(s => s.ui.modal.signUpOpen);
dispatch(openSignUpModal());
```
**Good:**
```tsx
const [open, setOpen] = useState(false);
```

**Bad:**
```tsx
// Fetch in useEffect, store result in useState, no caching, refetch on every mount
useEffect(() => { fetch('/api/me').then(r => r.json()).then(setUser); }, []);
```
**Good:**
```tsx
const { data: user } = useQuery({ queryKey: ['me'], queryFn: fetchMe });
```

**Bad:**
```tsx
const [filter, setFilter] = useState('all');
// Filter lost on refresh, not shareable
```
**Good:**
```tsx
const [params, setParams] = useSearchParams();
const filter = params.get('filter') ?? 'all';
```

## Checklist
- [ ] Each state value classified (local, form, URL, server, cross-cutting).
- [ ] Server state lives in a caching library, not `useState`.
- [ ] URL holds anything a user should be able to share or bookmark.
- [ ] Forms use a form library with field-level subscription.
- [ ] Cross-cutting stores expose selectors, not full state.
- [ ] Query keys are hierarchical and stable.
- [ ] Mutations handle optimistic update + rollback + invalidation.
- [ ] No duplicated state; derived values computed, not stored.
- [ ] DevTools Profiler used to eliminate unnecessary renders.
- [ ] SSR hydration verified with no mismatch warnings.
- [ ] Store logic covered by unit tests independent of UI.
- [ ] State architecture documented with a short diagram.

## Common Pitfalls
- **One giant global store** — every unrelated change triggers renders everywhere. Split by domain.
- **Caching fetches with `useState` + `useEffect`** — no dedup, no refetch-on-focus, no cache invalidation. Use a query library.
- **Optimistic update without rollback** — UI drifts from server on failure. Always snapshot and restore.
- **`useContext` for high-frequency data** — every subscriber re-renders on change. Prefer a store with selectors.
- **Form state lifted to Redux** — hundreds of dispatches per keystroke. Keep it local until submit.
- **Query keys as plain strings** — impossible to invalidate subsets. Use arrays with hierarchy.

## Further Reading
- TanStack Query docs — canonical patterns for server-state caching and mutations.
- Redux Toolkit Essentials — modern Redux with much less boilerplate.
- Zustand README — minimal store with selector-based subscriptions.
- Kent C. Dodds "Application State Management" — classification framework for state.
- React docs "You Might Not Need Redux / Context" — guidance on scope boundaries.
