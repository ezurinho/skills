---
name: lowcode-engine
description: Builds on @cdlab996/lowcode-engine 4.x (github.com/wuchendi/lowcode-engine), the low-code designer engine with React, Vue 3 and Vue 2.7 canvases — set up a designer page with createEngine, write plugins (definePlugin), workbench panels, setters (defineSetter) and material packages, render a saved schema in an app or preview page, generate a Vite project from a schema, and migrate 3.x code to 4.0. Triggers when package.json has an @cdlab996/lowcode-* dependency or code uses window.LowCodeEngine / LowCodeEngineExt, and for requests like "embed the low-code designer", "add a panel to the designer", "write a setter", "make my components available in the designer", "render this lowcode schema", "export code from the schema", "the canvas stays blank", or "upgrade lowcode-engine to 4.0". Not for editing the lowcode-engine repository itself (it has its own AGENTS.md), and not for the original @alilc/lowcode-engine, whose API differs.
metadata:
  author: wudi
  version: "2026.12.21"
  source: https://github.com/WuChenDi/skills
---

# lowcode-engine

A low-code designer engine published as `@cdlab996/lowcode-*` (one version for every package). The designer UI is always React 19 + antd 6; the **canvas** renders React, Vue 3 or Vue 2.7 components, depending on which simulator bundle it loads. A page is stored as a JSON **schema**, which a renderer package shows at runtime or the code generator turns into a Vite project.

- Source, docs, releases: `https://github.com/wuchendi/lowcode-engine`
- Live designer: `https://lowcode-engine.pages.dev/` (`?runtime=vue3`, `?runtime=vue2`)
- License: AGPL-3.0-only. Say so once when adding it to a project that is closed source.

**The installed version is the API.** Every package ships its README and types: read `node_modules/@cdlab996/lowcode-<name>/README.md` and `dist/*.d.mts` before relying on a detail that is not here. Articles and examples about `@alilc/lowcode-engine`, and 3.x code (`init()`, `ctx.skeleton`, `registerSetter`, `IPublicModel*`), do not apply to 4.x.

## Pick the task

| The user wants | Read |
| --- | --- |
| A designer page: install, host the files, canvas, assets, save, preview | [references/designer.md](./references/designer.md) |
| A panel, button, command, event, setter, or a change to component settings | [references/extend.md](./references/extend.md) |
| Their own components in the designer, or another component library | [references/materials.md](./references/materials.md) |
| To show a saved schema in an app, or turn one into source code | [references/render-and-codegen.md](./references/render-and-codegen.md) |
| To move 3.x code to 4.0 | "Migrating from 3.x" below |

## Fit check

- Designer page: React 19, antd 6, desktop browser. A host app on another React version or framework keeps the designer on a **page (or iframe) of its own**.
- Canvas: one of React 19, Vue 3.5, Vue 2.7. The runtime decides the simulator, the materials, the renderer and the code generator options; they must all match.
- Only showing schemas needs no engine, no antd and no designer page: just the renderer package and the components.

## Rules that hold everywhere

- **No engine singleton.** `createEngine()` returns an engine; a page may have several (give each an `id`). Code gets it from `ctx` in a plugin, `useEngine()` in a workbench component, or as an argument. `project`, `material`, ... are not exports.
- **Load materials in a plugin or after `start()`**, and `await material.setAssets(...)` before `project.importSchema(...)`.
- **`simulatorUrl` is required.** Nothing defaults to a CDN; the app hosts the files.
- **The engine registers no setters.** Without `SettersPlugin` (or your own) the settings pane has no editors.
- **One copy of the engine, React and antd on a designer page.** The setters bundle reads them from `window`, so the app's own imports have to resolve to the same globals (the Vite config in designer.md).
- **Work on `project.currentDocument`**, not `componentsTree[0]`: a project has several pages, and importing a one-page schema removes the others.
- **In page code `this.state.x`, in every framework.** Expressions are `{ type: 'JSExpression', value: 'this.state.count' }`, handlers `{ type: 'JSFunction', value: 'function () { this.add() }' }`. `state` changes through `this.setState({ ... })`.

## Migrating from 3.x

4.0 has no compatibility layer. The full old-to-new tables are in the migration guide; it is not in the npm packages, so fetch it and work through it rather than from memory:
`https://raw.githubusercontent.com/wuchendi/lowcode-engine/v4.1.0/docs/migration-4.md`

The guide ends with "From 4.0 to 4.1". The public API is the same in both; 4.1 changes the packages below it: the schema guards (`isJSExpression`, `isJSFunction`, `isJSSlot`, `isI18nData`, `isDOMText`, `isNodeSchema`) come from `@cdlab996/lowcode-protocol` instead of `@cdlab996/lowcode-utils`, the designer's node has getters only (`node.children`, not `node.getChildren()`), and the `I*` alias interfaces of `@cdlab996/lowcode-designer` are gone.

1. Start from a clean git state. Set every `@cdlab996/lowcode-*` package to the same 4.x version and apply the renames: `editor-core` → `engine-core`, `editor-skeleton` → `workbench`, `react-renderer` → `lowcode-react`.
2. Rename the types with the repository's script (it edits files in place; read it first, then review the diff):
   ```bash
   curl -fsSLo /tmp/rename-types-4.0.mjs https://raw.githubusercontent.com/wuchendi/lowcode-engine/v4.1.0/scripts/rename-types-4.0.mjs
   node /tmp/rename-types-4.0.mjs src
   ```
3. Find what is left, then change it area by area, the page first:
   ```bash
   grep -rnE "skeleton|simulatorHost|registerSetter|pluginName|ctx\.event\b|commonUI|common\.utils|appHelper|LowCodeReactRenderer|IPublic|onSimulator|\binit\(" src
   ```
   Not every hit is old: `appHelper` is gone from the renderers but still an option of the engine's `config`.
4. Replace the hosted browser files: the React ones have new names (`react.js`, `react-simulator.js`) and a new global (`LowCodeReact`).
5. Check saved **Vue** schemas: page code that read `this.count` now reads `this.state.count`, Vue lifecycle names became `componentDidMount` and the like, and a page kept as the Options API has to be rewritten. React schemas change only where they used `thisRequiredInJSE: false` or a removed lifecycle.
6. Component metas and the designer's CSS classes stay as they are.

## Workflow

1. **Look** — which runtime, which `@cdlab996/lowcode-*` versions (all the same?), whether a designer page exists, how its files are hosted.
2. **Read** the reference for the task, then the README of each package it names.
3. **Build** the smallest working version: one page, one material, the plugin in question.
4. **Verify in a browser**, not only with `tsc`: the canvas shows the page, a selected node has editors in the settings pane, save and reload keeps the change, the preview shows the same page, and the console and the network tab show no error and no request to another host.

## When it does not work

| Symptom | Likely cause |
| --- | --- |
| Canvas stays blank | `simulatorUrl` missing or 404; `setAssets` never called; on Vue, `setupDesignerEnvironment` missing or called after `start()` |
| `does not provide an export named 'jsx'` | the Vite dev server with page globals: use the build in watch mode (designer.md) |
| Canvas says a component is not found | its package is not in `packages`, or `library` is not the global its script sets |
| Settings pane is empty or shows no editor | `SettersPlugin` not in the plugins, or the meta names a setter nobody registered |
| A metadata transducer has no effect | registered after `setAssets`, or it edits `configure.props` at the default level (extend.md) |
| A pane does not follow the selection | not wrapped in `observer`, or `observer` not imported from `@cdlab996/lowcode-engine` |
| Monaco: `Failed to resolve module specifier` in a worker | the worker plugin of the Vite config is missing (designer.md) |
| Generated code: `Component "X" has no import` | the assets given to the generator have no `codegen` manifest (render-and-codegen.md) |
