---
name: laravel-packages-and-themes
description: "Develop, review, and release Laravel Composer packages and application themes. Use for service providers, package discovery, migrations, Blade or Livewire components, Inertia and Vite integration, or compatibility testing in a consumer app."
license: MIT
---

# Laravel Packages and Themes

Use this skill when the deliverable is a Composer package, Laravel integration, or reusable application UI/theme. A one-off change in an ordinary Laravel app, a localization-only task, or a third-party Laravel CMS plugin does not automatically need a package or theme architecture.

## Start with the consumer contract

- Inspect `composer.json`, lockfiles, framework/bootstrap layout, and the build and test setup. Record minimum PHP/Laravel or Illuminate versions, supported databases and optional integrations, and the actual Blade, Livewire, or Inertia stack. Match docs and APIs to the minimum supported branch.
- Decide whether this is an independent PHP library, Laravel-aware package, host module/adapter, starter kit, or UI bundle. Laravel has no universal theme activation, parent-theme, or CMS-plugin API; use the chosen host product's extension contract when applicable.
- Preserve published Composer identity, PSR-4 namespaces, config keys, named routes, view/component namespaces, and schema ownership. A review request produces findings and verification evidence; edit only for implementation or remediation requests.

## Choose what to read

- [Package type, identity, and compatibility](references/package-contract.md) — Read before creating a package or changing a public identifier or version constraint.
- [Provider registration and data lifecycle](references/provider-and-migrations.md) — Read when changing discovery, container lifetimes, publishing, configuration, or migrations.
- [Blade, Livewire, Inertia, assets, and localization](references/ui-and-assets.md) — Read for package UI, app themes, client data, and build contracts.
- [Authorization, privacy, tenancy, and workers](references/boundaries-and-workers.md) — Read for routes, protected data, integration I/O, jobs, or persistent workers.
- [Consumer testing and release packaging](references/testing-and-release.md) — Read when planning verification or packaging; use applicable rows only.

## Implement the affected contract

1. **Package and provider:** Use ordinary Composer library metadata for normal packages, not a Composer execution plugin. Keep `register()` for bindings/defaults and `boot()` for resource integration. Verify discovery and the manual registration path. Bootstrap must work on a clean install, in CLI/cached mode, and without external services or unmigrated tables. Pick scoped bindings when state depends on the request, user, or tenant.
2. **Configuration and schema:** Use unique publish tags and preserve host-owned overrides. Test partial nested config overrides; the default merge is not recursive. Choose either load or publish migrations as supported; prevent duplicate copies. Write forward migrations; do not run them in provider boot or delete consumer data on dependency removal.
3. **HTTP, data, and jobs:** Declare middleware for package routes and enforce object/tenant policies on the server. Map validated writable fields explicitly and keep sensitive fields out of views, Inertia props, jobs, and logs. Use the consumer's privacy and tenancy design. Test duplicate effects, transaction timing, or worker state leakage when touched.
4. **UI and assets:** Extend the selected stack only: namespaced Blade/components, version-matched Livewire or Inertia APIs, and either prebuilt assets or a documented consumer build. Verify overrides, accessibility, and RTL where applicable; theme switches must not change authorization.

## Verify in a consumer

Use version-matched Testbench or a minimal real consumer. For resource/lifecycle changes, test package discovery, fresh and upgraded consumers, and applicable caches; for UI, test the rendered artifact and client assets. Verify both authorized success and denial without side effects when boundaries change. For a release, test representative minimum and current compatible dependency resolutions before claiming support. Report actual commands/results, untested combinations, and any consumer steps. See [worked scenarios](examples/worked-scenarios.md) for scope and test selection.

Use the user's language for the report unless they request another.
