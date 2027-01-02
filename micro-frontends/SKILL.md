---
name: micro-frontends
description: Use when splitting a frontend across teams — module federation, shell/spoke topology, contracts, and failure isolation.
---

# Micro-Frontends

## When to Use
- Multiple teams ship to the same URL and release cadences differ.
- A monolithic frontend has become a deployment bottleneck.
- You need to run different frameworks or versions in one application.
- Incremental migration from a legacy frontend without a big-bang rewrite.
- Tenant-specific or plugin-driven UIs where third parties contribute.
- Organizational boundaries map cleanly to product domains.

## When NOT to Use
- Small teams where coordination cost is lower than architectural overhead.
- Highly interactive apps with tight state coupling across surfaces.
- Performance-critical landing pages where extra runtime is a tax.
- Prototype or MVP stages where the boundaries are still unclear.

## Core Principles
1. **Independent deployability.** Each micro-frontend ships on its own pipeline without blocking others.
2. **Clear contracts.** The shell and each remote agree on typed boundaries — props, events, and routes.
3. **Fail-soft isolation.** One remote's failure must not take down the shell or other remotes.
4. **Shared state is a smell.** Prefer events and URLs over a central store.
5. **One runtime per page.** Avoid loading React three times; share framework libraries.
6. **Versioning is explicit.** Remotes advertise a contract version; the shell negotiates.
7. **Cross-team UX discipline.** Design tokens and a component library keep the result feeling like one product.

## Step-by-Step Execution
1. **Map ownership.** Draw domain boundaries and assign each to a team. Remotes should align with boundaries.
2. **Choose a topology** — shell/spoke (one shell orchestrates many remotes), edge composition (server-side assembly), or iframe-based isolation.
3. **Pick an integration method.** Module Federation (Webpack/Rspack/Vite), import maps, Web Components, or server includes.
4. **Define the contract**: route prefix, props, custom events, shared libs, shared tokens.
5. **Share framework libraries** via federation `shared` config or import maps to avoid duplicate runtimes.
6. **Set up CI/CD per remote.** Each has its own build, test, and deploy; the shell points to a manifest.
7. **Wrap each remote in an error boundary** in the shell; show a fallback and log telemetry.
8. **Implement contract tests** between shell and remotes (consumer-driven) so breaking changes fail fast.
9. **Establish shared design tokens** and a component library published as its own package.
10. **Monitor independently.** Each remote reports its own performance and error budgets.

## Key Patterns / Examples

**Module Federation (Webpack 5) — host:**
```js
new ModuleFederationPlugin({
  name: 'shell',
  remotes: {
    billing: 'billing@https://cdn.example/billing/remoteEntry.js',
    catalog: 'catalog@https://cdn.example/catalog/remoteEntry.js',
  },
  shared: {
    react: { singleton: true, requiredVersion: '^18.3.0' },
    'react-dom': { singleton: true, requiredVersion: '^18.3.0' },
  },
});
```

**Module Federation — remote:**
```js
new ModuleFederationPlugin({
  name: 'billing',
  filename: 'remoteEntry.js',
  exposes: { './Routes': './src/Routes' },
  shared: { react: { singleton: true }, 'react-dom': { singleton: true } },
});
```

**Lazy-loaded remote with error boundary:**
```tsx
const BillingRoutes = React.lazy(() => import('billing/Routes'));

export function BillingSection() {
  return (
    <ErrorBoundary fallback={<RemoteUnavailable name="billing" />}>
      <Suspense fallback={<Skeleton />}>
        <BillingRoutes />
      </Suspense>
    </ErrorBoundary>
  );
}
```

**Event-based communication (no shared store):**
```ts
// Remote dispatches
window.dispatchEvent(new CustomEvent('billing:plan-changed', { detail: { plan: 'pro' } }));

// Shell subscribes
window.addEventListener('billing:plan-changed', (e: CustomEvent) => {
  analytics.track('plan_changed', e.detail);
});
```

## Anti-Patterns

**Bad:**
```tsx
// Global Redux store shared across remotes
const state = useSelector(s => s.global.user);
// Couples remotes, breaks independent deployment
```
**Good:**
```tsx
// Each remote reads user from a JWT or a narrow prop passed by the shell
<BillingApp userId={session.userId} />
```

**Bad:**
```js
// Two React copies loaded
remotes: { a: '...', b: '...' },
shared: {} // forgot to share react
```
**Good:**
```js
shared: { react: { singleton: true, requiredVersion: '^18.3.0' } }
```

**Bad:**
```tsx
<BillingRoutes />
// Remote crash crashes the shell
```
**Good:**
```tsx
<ErrorBoundary fallback={<RemoteUnavailable />}><BillingRoutes /></ErrorBoundary>
```

## Checklist
- [ ] Domain boundaries documented and match team ownership.
- [ ] Topology (shell/spoke, edge, iframe) chosen and justified.
- [ ] Framework libs shared as singletons; duplication eliminated.
- [ ] Each remote ships on its own CI/CD pipeline.
- [ ] Error boundaries wrap every remote mount point.
- [ ] Contracts versioned and enforced with consumer-driven tests.
- [ ] Shared design tokens and component library in use.
- [ ] No cross-remote global store; events or URL state only.
- [ ] Bundle size per remote monitored against a budget.
- [ ] Observability separated per remote (errors, RUM, logs).
- [ ] Authentication contract defined once (token propagation).
- [ ] Incremental migration plan documented from legacy if applicable.

## Common Pitfalls
- **Multiple React versions** — breaks hooks, context, and reconciliation. Always share singletons.
- **Chatty cross-remote communication** — every event roundtrip is a coupling. Push shared concerns into the shell.
- **Unbounded remote bundle size** — page weight balloons. Enforce budgets per remote and fail CI.
- **Different design languages** — the app feels disjointed. Enforce a shared tokens + component library.
- **Shell and remotes pinned to same deploy** — defeats the purpose. Decouple with a remote manifest.
- **Shared store leaking** — one team's state shape changes, others break. Communicate via events and typed APIs.

## Further Reading
- Michael Geers "Micro Frontends in Action" — canonical book on patterns and trade-offs.
- Webpack Module Federation docs — current reference for federated modules.
- Zack Jackson "Module Federation Examples" GitHub — real patterns and anti-patterns.
- Luca Mezzalira "Building Micro-Frontends" (O'Reilly) — architectural decision framework.
- Import Maps specification — MF alternative using native browser support.
