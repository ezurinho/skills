---
name: docs-workflow
description: Create, organize, update, audit, and locally browse repository documentation, including scoped searchable Python API docs and subsystem guides. Use for documentation tied to source changes, docs structure or drift, and opt-in docs review before a Git Workflow push.
---

# Docs Workflow

1. Run `scripts/docs-workflow --cwd "$repo" inspect`.
   Read the project's docs instructions and use its canonical owner and native commands when present.
   Use a new root only when the project has no applicable docs setup or the user chooses it explicitly.
2. For a new site, choose a narrow source scope and scaffold the default `agent-docs/` layout.
   Use the group map to give each source file one owner and keep existing guide URLs stable.
   Check local source and tests before writing claims.
   Start each guide with the reader's task, a concrete input or command, and what they should see.
   Explain surprising behavior at the point where it affects the task.
   Give the source-supported field, file, or setting to inspect when the result differs.
   Label illustrative outputs and mention whether runnable examples were exercised.
   Give API pages a short reader-facing title and link to a guide when it explains when to use the API.
   Use a note for context, a tip for an optional shortcut, and a warning for a consequential failure mode.
3. Keep onboarding in READMEs, stable agent guidance in the repository's agent instructions, subsystem behavior and examples in guides, and signatures and API detail near the code.
   Link to existing planning or decision records where relevant.
   Edit the canonical owner before its navigation links.
4. Preview deletions and grouped edits.
   Run both audit directions, build the site, and record reviewed source coverage only after checking the related guide.
   Open the built site to verify search, guide-to-API navigation, and diagrams when they change.

Read [the command reference and examples](README.md) for the CLI and its evidence conventions.
Use `audit --review` for a read-only semantic pass or `update --review` to apply verified fixes.
Graphify can help narrow related evidence when available.
Automation uses the saved Autonomy preference through Git Workflow and binds review to the intended revision.
A docs review supplies no commit or push authority.
