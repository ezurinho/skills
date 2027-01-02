---
name: claude-cache-thread-splitter
description: Optimize Claude token and cache-read usage for multi-part projects without losing prior work. Use when the user wants to migrate a long thread or project with many files, images, and messages into a clean project structure, create a compact handoff summary, archive important files into a zip, or split work into focused threads or categories per sub-task.
---

# Claude Cache Thread Splitter

## Summary

Reduce heavy `cache_read` consumption and context bloat in long threads by separating a large project into focused sub-task threads, keeping context lean, and writing a compact handoff summary when moving work forward. Because an assistant cannot directly click UI buttons to open new threads in a desktop app, provide exact thread plans, handoff prompts, and copy-paste instructions the user can run immediately.

## When to Use

* A thread becomes long and accumulates many files, images, or long outputs.
* The user wants to move an existing project into a cleaner project structure without losing prior decisions, calculations, or files.
* The user wants to archive key project deliverables into a `.zip` before resetting context.
* The user wants to split a broad project into separate threads or work categories to stay within session or daily usage windows.
* The user asks for a reusable workflow or ruleset to keep future Claude sessions lean.

## Steps

1. **Preserve existing work before resetting context**
   * Ask the user to export or save finalized files, calculations, BOMs, schematics, notes, and referenced images into a dedicated project folder or artifact list.
   * Provide a ready-to-run shell command or script to pack only the selected important files into a `.zip` archive when a local workspace or file list is available, and clearly note when the user must download or select files manually from the chat UI.
   * Request a concise inventory of what is already finished versus what is still pending so nothing is lost when starting fresh.

2. **Generate a compact handoff brief**
   * Write a short, structured handoff summary containing only active decisions, key parameters, open questions, and exact file names.
   * Strip old trial-and-error chatter, repeated explanations, and large raw outputs from the handoff brief so the next thread starts small.

3. **Split the project into focused threads by category**
   * Group remaining work into independent threads or workstreams (for example: enclosure/acoustics, amplifier/power supply, PCB layout, and BOM/verification).
   * Assign each thread a single goal and list only the 1 to 3 files needed for that specific step.
   * For each thread, output a ready-to-paste starter prompt so the user can open a clean thread immediately.

4. **Set lean rules for ongoing sessions**
   * Reference only specific files, sections, or line ranges instead of asking for broad re-scans of the whole project.
   * Write completed outputs to files or clean summaries, then move to a fresh thread for the next category instead of stacking everything in one long thread.
   * Keep instructions concise and avoid pasting large blocks of unchanged text repeatedly.

## Gotchas

* A single skill or prompt cannot automatically spawn new GUI threads or manage desktop app windows on its own; give the user a clear thread-by-thread plan and starter prompts they can paste into each new thread.
* Do not dump the entire old conversation into the new project or first thread, because a huge initial prompt recreates a heavy cache prefix right away.
* Do not archive temp folders, build caches, or intermediate drafts inside the `.zip` archive of important files.
* When the user hits a usage window limit, prioritize compacting state and planning the next clean thread first rather than running long exploratory turns.
