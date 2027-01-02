---
name: ojs-pkp-plugins-and-themes
description: "Develop, review, and release Open Journal Systems (OJS) plugins and themes. Use for PKP plugin categories, version.xml, hooks, Smarty overrides, and editorial confidentiality. Extend to OMP or OPS only when explicitly targeted and verified."
license: MIT
---

# OJS / PKP Plugins and Themes

Use this skill for an Open Journal Systems plugin or theme. For Open Monograph Press or Open Preprint Systems, use it only when the requested app is explicit and you verify its own contracts. PKP is shared infrastructure, not an interchangeable host application.

## Start with the installed application

- Resolve app version/branch, matching `lib/pkp` revision, PHP/database, target plugin category, enabled contexts, and locale/build conventions. Read a working plugin or theme from that release; do not mix legacy `.inc.php`/wrapper loading with modern namespaced classes unless the loader supports it.
- Record plugin product/directory, category, descriptor type, class/namespace, registered runtime identity, and repository name separately. For modern OJS, a descriptive repository can install into `plugins/generic/journalTools/`; the descriptor's `<application>` identifies `journalTools`, not the OJS compatibility range. Check older releases rather than renaming installed plugins.
- Separate public reader pages, editorial UI, API, CLI and task paths. Preserve core, `lib/pkp`, unrelated plugins, and parent themes; a review reports evidence before implementing requested changes.

## Choose what to read

- [Application, plugin category, identity, and loader](references/plugin-contract.md) — Read before scaffolding or changing discovery, names, or hooks.
- [Publication data, editorial access, and privacy](references/editorial-data-and-access.md) — Read for editorial records, private files, journal scoping, exports, and external disclosures.
- [Smarty, theme inheritance, assets, and locales](references/smarty-and-themes.md) — Read for public overrides, editor UI, locale maps, and RTL.
- [Version descriptor, migrations, and background effects](references/migrations-and-jobs.md) — Read for schema/setup, version alignment, queue/scheduler, or retryable integrations.
- [Compatibility testing and Plugin Gallery releases](references/testing-and-gallery.md) — Read for package install, supported application matrix, and Gallery metadata.

## Implement the affected publishing contract

1. **Category, hooks, and lifecycle:** Verify the supported base class and hook call sites. Register with the parent and guard operational hooks by enabled context. Use the target's plugin installation/migration mechanisms and preserve disable/uninstall data contracts. Record app compatibility separately in Gallery metadata.
2. **Editorial data:** Enforce authorization by journal, submission, stage, assignment, and operation. Preserve anonymous-review boundaries; a galley template or visible menu does not enforce access. Keep drafts and private editorial files behind authorized delivery; preserve public citation metadata, publication versions, and identifiers.
3. **Themes and jobs:** Resolve the registered parent key from the target loader and preserve Smarty template variable/asset/hook contracts. Do not expect a public theme to restyle editorial interfaces. Keep UI locale independent of publication locale maps. For outbound deposits/notifications, scope retries by context, reconcile ambiguous results, and do not use live editorial records or payment/deposit credentials in tests.

## Verify on the declared app and branch

Use isolated data and branch-matched tests. Include relevant author/reviewer/editor and cross-journal cases, clean install/upgrade, public page rendering, and accessibility/RTL when affected. For published packages verify the actual `.tar.gz` with one product directory and aligned version, URL, and Gallery integrity metadata. Report actual combinations tested without extrapolating to OMP/OPS. See [worked scenarios](examples/worked-scenarios.md).

Use the user's language for the report unless they request another.
