# Micro-Frontend Architecture

> **Version:** 1.0.0 | **Updated:** 2026-04-06 | **Category:** Architecture

## When to Activate

- Splitting a monolith frontend into independently deployable modules
- Setting up Module Federation (webpack, Rspack, or Vite)
- Designing communication between separately deployed UI modules
- Sharing design tokens, themes, or component libraries across micro-frontends
- Ensuring consistent UX across distributed teams and deployments
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, SerenaTech, or Piscilimp

## Core Rules (always enforce)

1. **Each micro-frontend (MFE) deploys independently.** An MFE has its own repo (or monorepo package), its own CI/CD, and its own release cycle. Deploying MFE-A must never require redeploying MFE-B. ([webpack Module Federation](https://webpack.js.org/concepts/module-federation/))
2. **Share runtime dependencies as singletons.** React, ReactDOM, and router MUST be shared with `singleton: true` and `requiredVersion` pinned. Multiple React instances on one page break hooks and context.
3. **Communicate less, through stronger contracts.** MFEs should be loosely coupled. Prefer custom events with a typed contract over shared global state. If two MFEs need tight coupling, they should be one MFE.
4. **Own your data.** Each MFE fetches its own data from the API. Never pass large data blobs between MFEs -- share IDs and let each module fetch what it needs.
5. **Share design tokens, not components.** Export CSS custom properties or a token JSON package. Shared component libraries are fine as a versioned package but never as a runtime-federated module (version drift breaks UI).
6. **Version your integration contracts.** Custom event payloads, URL params, and shared context shapes are contracts. Version them (`event:v1:user.login`). Breaking changes require a new version, not a mutation.
7. **App shell owns the layout and routing.** A thin host/shell application handles: top-level routing, global navigation, authentication, and MFE mounting. MFEs own their internal routes.
8. **Isolate CSS.** Each MFE must not leak styles. Use CSS Modules, CSS-in-JS scoping, Shadow DOM, or a strict naming convention (`[mfe-name]__class`). Global styles come from the shared token package only.
9. **Graceful degradation on load failure.** If a remote MFE fails to load (network, deploy mismatch), show a fallback UI in its slot -- never crash the entire page. Use error boundaries.
10. **Monitor each MFE independently.** Each MFE reports its own errors, performance, and vitals. The shell aggregates health status. Alert on: remote load failures, version mismatches, and cross-MFE event delivery failures.

## Composition Strategies

| Strategy | How | Best for |
|---|---|---|
| **Module Federation** | Webpack/Rspack shares modules at runtime | React/Vue SPAs, same-framework teams |
| **iframes** | Each MFE in an iframe, postMessage comms | Total isolation, different frameworks |
| **Web Components** | MFEs export custom elements | Framework-agnostic, design system widgets |
| **Route-based** | Shell routes to separate deployed apps | Independent teams, few shared interactions |
| **Build-time** | npm packages composed at build | Shared component libraries (not true MFE) |

**Default: Module Federation** for same-framework projects. Route-based for maximum independence.

## Communication Decision Matrix

| Need | Pattern | Coupling |
|---|---|---|
| Auth state, user context | Shared singleton store (shell provides) | Low |
| Navigation events | URL / router (shell owns) | Lowest |
| Cross-MFE notifications | Custom events (`window.dispatchEvent`) | Low |
| Shared UI state (filters) | Custom events + local store sync | Medium |
| Large data transfer | Don't. Share IDs, each MFE fetches own data | Lowest |

## Anti-Patterns (never do)

- Shared mutable global state between MFEs (hidden coupling)
- Sharing React component library via Module Federation at runtime (version drift)
- MFE-A importing from MFE-B's internals (breaks independent deploy)
- CSS leaking between MFEs (no scoping strategy)
- Missing error boundary around remote MFE mount points
- Deploying all MFEs together (defeats the purpose)
- Multiple React instances on the page (missing singleton config)
- Unversioned event contracts (silent breaking changes)
- Shell doing data fetching for MFEs (MFEs own their data)
- No health monitoring per MFE

## File Map

| What | File | Use for |
|---|---|---|
| Module Federation config | `templates/module-federation.ts` | Host/remote config, shared deps, dynamic remotes |
| Inter-module communication | `templates/inter-module-communication.ts` | Custom events, typed contracts, event bus |
| Shared tokens & theming | `templates/shared-tokens-theming.ts` | Token package, CSS vars, theme sync |
| Deployment & versioning | `templates/deployment-versioning.ts` | Independent deploy, version contracts, error boundaries |
| Sources | `references/sources.md` | Official docs |
| Full example | `examples/shell-and-remote.ts` | App shell + remote MFE with federation |

## Quality Gate

Before shipping any micro-frontend:

- [ ] MFE deploys independently (own CI/CD, no coupled releases)
- [ ] React/ReactDOM shared as singletons with version pinned
- [ ] Communication via typed custom events (not shared global state)
- [ ] Event contracts versioned
- [ ] Each MFE fetches its own data (shares IDs, not payloads)
- [ ] Design tokens shared via CSS vars / token package (not runtime federation)
- [ ] CSS isolated (modules, scoped, or Shadow DOM)
- [ ] Error boundary around every remote mount point
- [ ] Fallback UI shown when remote fails to load
- [ ] Independent monitoring per MFE (errors, vitals, remote load health)

## Authoritative Sources

| Topic | Source |
|---|---|
| Module Federation | [webpack.js.org/concepts/module-federation](https://webpack.js.org/concepts/module-federation/) |
| ModuleFederationPlugin | [webpack.js.org/plugins/module-federation-plugin](https://webpack.js.org/plugins/module-federation-plugin/) |
| Module Federation guide | [docs.webpack.js.org/guides/module-federation](https://docs.webpack.js.org/guides/module-federation) |
| Rspack Module Federation | [rspack.rs/plugins/webpack/module-federation-plugin](https://rspack.rs/plugins/webpack/module-federation-plugin) |
| Micro Frontends (Fowler) | [martinfowler.com/articles/micro-frontends](https://martinfowler.com/articles/micro-frontends.html) |
| micro-frontends.org | [micro-frontends.org](https://micro-frontends.org/) |
| MDN: CustomEvent | [MDN](https://developer.mozilla.org/en-US/docs/Web/API/CustomEvent) |
| MDN: Web Components | [MDN](https://developer.mozilla.org/en-US/docs/Web/API/Web_components) |

See `references/sources.md` for expanded notes.
