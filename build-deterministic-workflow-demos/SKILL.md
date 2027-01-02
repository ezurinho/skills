---
name: build-deterministic-workflow-demos
description: Build, revise, diagnose, render, and independently audit deterministic HTML/CSS/JavaScript product-workflow demos delivered as GIF, MP4, WebM, posters, or contact sheets. Use for workflow GIFs, product demo animations, screenshot-and-prose reconstruction, demo story or pacing overhauls, real browser interaction choreography, semantic-summary/full-diff presentations, Timeline or history interactions, decoded-media QA, staged release promotion, or regressions such as opening shifts, premature state changes, disappearing content, unreadable agent output, blue GIF tint, abrupt fades, stale manifests, and mixed render generations. Do not use for ordinary screen recordings, general video editing, production UI automation, or standalone image generation.
---

# Build Deterministic Workflow Demos

Treat the demo as a causal, testable product simulation. Build evidence for what the audience sees, what caused each state change, and which exact source produced each artifact.

## Route the request

Classify the work before editing:

| Request | Load |
| --- | --- |
| New story, content overhaul, or realism review | `references/story-and-content.md`, then `references/workflow-and-gates.md` |
| Screenshots and descriptions only | `references/screenshot-intake.md`, then `references/story-and-content.md` |
| Need visual examples of the contracts | `references/example-evidence.md` |
| Pacing, typing, agent output, or idle-gap repair | `references/timing-and-readability.md` |
| Click, Send, persistence, Timeline, diff, or scene-state repair | `references/interaction-and-state.md` |
| GIF colour, disposal, fade, clipping, or media integrity | `references/rendering-and-colour.md`, then `references/evidence-and-release.md` |
| Release, promotion, or cleanup | `references/evidence-and-release.md` |
| Independent source or artifact review | `references/reviewer-roles.md`, then the relevant gate reference |
| Recurring symptom or regression | `references/anti-patterns.md` |
| Simmis demo work | Load `references/simmis-profile.md` in addition to the relevant generic references |

Read `references/workflow-and-gates.md` for any end-to-end build.

## Establish the evidence tier

Use the strongest available tier and label conclusions accurately:

1. **Source + runtime + media**: prove causal interaction, geometry, timing, encoding, and release integrity.
2. **Rendered media + manifests**: prove decoded visual behaviour and container properties, but not source causality unless manifests bind source hashes.
3. **Screenshots + descriptions**: derive expected states, hierarchy, persistence, and visual defects. Mark unobserved behaviour as described or inferred; do not claim trusted input, timing, looping, or encoding integrity.

Never silently promote a visual-only inference into a product capability.

## Freeze scope before editing

Create or update a project contract using `assets/templates/`. Record:

- Editable content, timing, presentation, features, and outputs.
- Protected content, layout, feature order, selectors, relative action offsets, dimensions, and canonical files.
- Authoritative terminology and capability boundaries.
- Baseline source hashes, screenshots, artifacts, and known nonblocking diagnostics.
- The exact gates that must be rerun after the change.

Preserve unrelated dirty work. Treat every requested narrow change as an allowlisted delta.

## Follow the gated workflow

1. **Discover and freeze**
   - Inspect the product architecture, current fixtures, renderer, capture driver, QA, artifacts, and output destination.
   - Capture baseline hashes and named visual states before mutation.
   - Stop if the requested outcome depends on an unsupported capability claim.

2. **Build story truth**
   - Define a believable prior state, consequential ambiguity, evidence, preparation, independent review or counterexample, corrected proposal, human authority, durable result, history, and safe recurrence.
   - Keep human dialogue natural and role-appropriate. Keep agent dialogue neutral and precise.
   - Reconcile every identifier and result across chat, work evidence, proposal, diff, Wiki or durable state, history, and schedule.

3. **Compile state and timing**
   - Model `compose -> ready -> Send -> cue -> reveal -> read -> approach -> down -> release -> transition -> settle` as dependencies.
   - Declare persistent state explicitly; later surfaces must be semantic supersets unless a trusted navigation action replaces the view.
   - Classify every quiet interval as reading, typing, pointer travel, transition, or intentional hold.
   - Generate human-readable storyboard clocks from the executable timing source whenever possible.

4. **Implement deterministic rendering**
   - Make identical timestamps and interaction state render identically, including after backward seek.
   - Change semantic state only after the trusted event that causes it.
   - Keep pre-action, held, released, and settled states distinguishable.
   - Keep essential content visible on camera, not merely present in the DOM.

5. **Pass source gates**
   - Run syntax, schema, story, domain, timing, geometry, clipping, visibility, reset/seek, and real-input checks.
   - Exercise every scenario when the defect is renderer-, pacing-, interaction-, transition-, or encoding-level.
   - Freeze the complete source set after the final passing replay. Restart the gate if a frozen file changes.

6. **Render to fresh staging**
   - Smoke-test briefly at production dimensions first.
   - Render masters before GIFs. Never render production directly into canonical output.
   - Treat an interrupted or partial generation as invalid.
   - Record source fingerprints, runtime versions, commands, interaction logs, artifact hashes, and staging paths.

7. **Audit decoded artifacts**
   - Decode MP4, WebM, and GIF rather than trusting browser screenshots.
   - Check dimensions, duration, frame count, loop, delays, disposal, colour neutrality, smoothness, fades, clipping, interaction boundaries, reading holds, and narrative checkpoints.
   - Generate standard evidence sheets and compare them with source/runtime states.

8. **Review and release**
   - Separate implementation from final source and artifact verdicts. Use an independent read-only reviewer when available.
   - Promote only an explicit artifact allowlist after a PASS verdict.
   - Verify staging and canonical hashes; rebase manifest paths without changing semantics.
   - Inventory cleanup candidates, retain approved evidence, and delete only exact resolved paths after promotion.

## Use the bundled utilities

- Scaffold project contracts: `python scripts/scaffold_contract.py TARGET_DIR`
- Fingerprint source: `python scripts/fingerprint_sources.py --root PROJECT --path RELATIVE_PATH ... --output source-lock.json`
- Index screenshots: `python scripts/index_screenshots.py SCREENSHOT_DIR --output screenshot-index.json`
- Validate compiled timing: `python scripts/validate_timing_manifest.py timing-manifest.json --output timing-report.json`
- Inventory staged media: `python scripts/inventory_artifacts.py STAGING_DIR --output RUN_ROOT/artifact-inventory.json` (keep the inventory outside staging)
- Build a visual evidence sheet: `python scripts/make_contact_sheet.py IMAGE... --output contact-sheet.png`
- Dry-run promotion: `python scripts/promote_artifacts.py artifact-inventory.json CANONICAL_DIR`
- Apply promotion only after approval: add `--apply --receipt promotion-receipt.json`

Run utilities with `--help` before first use. Keep destructive operations dry-run by default.

Keep language boundaries pragmatic. Preserve the target renderer and story validators in their native HTML/JavaScript or project language. Use the bundled Python utilities only for portable, deterministic filesystem, hashing, screenshot, media-metadata, and promotion work; they rely mostly on the standard library and optional Pillow/FFprobe. Wrap a proven project command instead of rewriting it merely to make the pipeline single-language.

## Require standard evidence

For each scenario, capture at least:

- Opening stability and first useful state.
- Typing start, mid-prefix, Send-ready, pressed, released, and posted states.
- Incoming human and agent cue states.
- Work intro, every authored row onset, completion, review, and navigation boundary.
- Semantic summary; full diff top, middle, and bottom.
- Timeline Now, held marker, released selection, a second arbitrary marker, and Back to now.
- History and schedule response dwell.
- Final settled state and source/GIF fade sequence.
- Source/master/GIF colour comparison and narrative contact sheet.

Bind screenshots and reports to source and artifact hashes. Screenshots illustrate declared invariants; they do not replace causal or decoded-media checks.

## Report truthfully

Use explicit gate states: `PASS`, `FAIL`, or `HELD`. Include the failed invariant, scenario, timestamp or frame, expected state, observed state, and evidence path. Do not call a run complete because a command exited successfully.

When only screenshots or descriptions are available, report a visual assessment and a missing-evidence list. When media are approved, report the exact candidate path and hashes. When promoted, report canonical byte equality and any manifest path-only differences.
