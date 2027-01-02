---
name: generate-commit-message
description: Read git staged changes and suggest a branch name plus a Chinese Conventional Commit message. Use when Codex is asked to draft, review, or improve a branch name or commit message from the staged index/diff, especially when the commit must be in Chinese, include header and body, use scope for larger changes, or explain background for substantial changes.
---

# Generate Commit Message

## Overview

Generate a suggested branch name and commit message from the git staging area only. Produce a concise branch name that reflects the staged intent and a message that follows Conventional Commits, uses English structural keywords, and includes Chinese content with at least a header and body.

Generate suggestions only; do not stage changes, commit, or push unless the user explicitly asks. When referenced inside an authorized commit workflow solely to draft the commit message, reuse the message-selection and formatting rules below without applying the "suggest branch only / do not commit" wrapper.

## Workflow

1. Inspect the current branch with `git branch --show-current` and staged changes with `git diff --cached --stat` and `git diff --cached`.
2. If no staged changes exist, state that the staging area is empty and stop. Do not generate a message from unstaged files unless the user explicitly asks.
3. Identify the commit type from intent:
   - `feat`: user-visible feature or new capability
   - `fix`: bug fix or incorrect behavior
   - `refactor`: internal restructure without behavior change
   - `perf`: performance improvement
   - `test`: tests only or test infrastructure
   - `docs`: documentation only
   - `style`: formatting, lint, naming, or non-behavioral style
   - `chore`: build, tooling, dependency, config, or maintenance
   - `ci`: CI/CD workflow changes
   - `revert`: revert a previous change
4. Suggest a branch name that represents the same primary intent as the commit type. Use a lowercase category prefix and a concise English kebab-case slug:
   - `feat` -> `feature/`
   - `fix` -> `fix/`
   - `refactor` -> `refactor/`
   - `perf` -> `perf/`
   - `test` -> `test/`
   - `docs` -> `docs/`
   - `style` -> `style/`
   - `chore` -> `chore/`
   - `ci` -> `ci/`
   - `revert` -> `revert/`
5. Prefer established repository branch conventions when they are visible locally and conflict with the default mapping. Do not run network commands merely to discover conventions. Do not switch, create, rename, or delete a branch.
6. Unless using an established issue-ID header convention, add a scope when the staged diff has a clear bounded area, especially for multi-file or larger changes. Prefer package, layer, component, feature, or subsystem names, for example `api`, `auth`, `router`, `service`, `db`, `docs`, `ci`.
7. Decide whether background is needed. Include a `Background:` section when the change is large, spans multiple areas, changes behavior or contracts, fixes a non-obvious issue, or depends on historical context. Omit background for small obvious edits.
8. Draft the final answer with the suggested branch first and the ready-to-use commit message second. If uncertainty matters, provide a brief note after both outputs instead of weakening them.

## Select Meaningful Changes

A commit message explains why the change exists, what changed compared with the previous behavior, and which consequences matter to a reviewer or future debugger. Scale detail to the size of the change: keep small fixes crisp, and reserve fuller context for complex decisions rather than listing implementation branches.

- Match sentence structure to change complexity instead of forcing “原先……，现在……” on every bullet. For small or single-point bug fixes (such as a missing branch, filter, prop, or count), use one short sentence such as `<对象> <补充/改为……>，避免 <原问题>` or `<对象> 改为……，原先……导致……`; do not repeat the same condition twice in stiff “原先仅在……时做 X；现于……时统一做 X” phrasing. Use explicit “原先……，现在……” contrast when the old behavior reflects a non-obvious historical rule or flawed strategy that “避免什么” alone would not make clear. Do not invent a previous behavior or motivation absent from the diff or confirmed context.
- Describe only behaviors actually changed by the staged diff. Do not mention unchanged behaviors, omitted actions, or rejected conversation options in the body (for example, do not write “保持弹窗打开且不重复弹出全局报错” when the diff touched neither modal closing nor error toasts). Supporting safeguards and follow-up actions (such as stopping after a save failure, clearing cached fields, or restoring a path) normally fold into the main bullet unless they are themselves the main change or a contract change. Never turn a bullet into a step-by-step code execution trace, and do not omit important failure behavior when it is the core fix.
- Cap identifier density to 1–2 locating names per bullet (typically the component, method, or API name plus a key external field or persisted artifact, such as `ShareClientProjectModal` or `getProjectListByCastType` + `order`). Do not pack an entire call chain into one sentence, and do not copy UI component props, local state setters, or self-explanatory enum constants (such as `showSearch`, `optionFilterProp="label"`, `setLoading(false)`, `onlineTaskIds`, or `enumTaskStatus.queued`) into prose—state them as plain actions or business terms (“按用户名搜索”, “清空任务选项并结束加载”, “排队中的任务数”, “取消排队后恢复为未计算”). Explain an unfamiliar persisted artifact on first mention when needed, such as `taskSubmitConfig（提交配置文件）`.
- Explain quantities in terms of the behavior that changed. For example, “由每组并发 3 次单任务查询，改为每次批量查询最多 20 个提交号” distinguishes request concurrency from batch size. Avoid a list of final constants such as “每批 20 个、每组 3 个、间隔 100ms” when it obscures that change. Verify the units and before/after meaning from the staged code.
- Give each bullet one distinct problem or review point. Combine mechanisms serving the same goal, such as sharing a file lock and checking the job ID to avoid deleting a new submission. Do not combine unrelated effects merely because they touch the same code: clearing submission information and correcting a computation-status inference are different points. Use short sentences to connect the change and its purpose instead of packing multiple actions behind semicolons.
- Lead with the main intent, then cover independently meaningful accompanying fixes and tests. “另外更新：” can distinguish an accompanying fix when useful or requested; it is not mandatory. Summarize tests in one short bullet covering 2–3 core business scenarios rather than cataloging every edge assertion, fixture, real-file write, mock, or lock step, unless test infrastructure is the main change. Routine comment improvements can be mentioned briefly with the related work; do not give comment placement, wording, or deduplication a separate bullet unless documentation is the primary purpose. Never claim tests passed unless verified for the relevant version.
- Keep `Background:` focused on the original problem and motivation. Do not repeat the body or recount the conversation and abandoned approaches.

Examples (prefer concise behavior and reason over code-trace prose):

Too verbose (repeats conditions, dumps props/setters, mentions unchanged behavior):

```text
- ShareClientProjectModal 的接收用户多选下拉框原先默认按选项 value（数字 userId）匹配，输入用户名关键字无法筛出候选项；现补充 showSearch 与 optionFilterProp="label"，改为按用户名进行不区分大小写的模糊搜索。
- ShareClientProjectModal 的 getTaskList 原先仅在 getOnlineTaskByProjectId 请求成功且返回 tasks 时调用 setLoading(false)，返回错误时一直处于加载态；现于请求失败或无任务列表时统一清空任务选项、重置表单 onlineTaskIds 并关闭 loading，保持弹窗打开且不重复弹出全局拦截器已提示的报错。
```

Preferred:

```text
- ShareClientProjectModal 的接收用户下拉框改为按用户名搜索，原先按 userId 匹配，输入用户名筛不出候选项。
- ShareClientProjectModal 获取在线任务失败或没有返回任务列表时，也会清空任务选项并结束加载，避免弹窗一直转圈（如项目还没上传到管理平台时）。
- updateTaskConfigById 新增“取消排队”后删除当前 taskSubmitConfig（提交配置文件）的逻辑，解决后台只更新状态、未删除提交配置文件的问题。
```

The examples illustrate the level of explanation, not a rule to copy project-specific behavior into other commits.

## Issue IDs and User Revisions

Preserve issue IDs explicitly supplied in the current task or clearly established by the staged changes. When the repository or user uses headers such as `feat#713648903: 中文摘要` or `fix#713648903: 中文摘要`, follow that convention instead of forcing a scope into the header. Otherwise use the normal `type(scope):` format and include a confirmed issue reference where appropriate. Never infer an issue number from an unrelated historical commit.

When revising a draft, retain accepted wording and structure and apply the user's corrections to the affected bullets. Recheck the staged diff if the factual basis may have changed. Do not silently restore details the user removed or repeat the same change in a new bullet.

## Output Format

Always output separate fenced `text` blocks for the suggested branch and commit message.

Use this structure:

Suggested branch:

```text
category/concise-english-slug
```

Commit message:

```text
type(scope): 中文摘要

- 中文正文第一行，说明做了什么。
- 中文正文第二行，说明为什么这么做或影响是什么。

Background:
- 中文背景说明，仅在较大或上下文复杂的修改中包含。
```

Rules:

- Derive both outputs from staged changes only; do not incorporate unstaged or untracked work.
- Use a lowercase branch category and an English kebab-case slug without spaces, underscores, issue numbers, or personal names unless the user or repository convention requires them.
- Keep the branch name concise while retaining the affected capability and intent; avoid mechanically copying every touched path.
- Suggest a new branch name even when the current branch is `main`, `master`, `develop`, detached, or already a topic branch. If the current topic branch already accurately represents the staged intent, it may be returned as the suggestion.
- Use English for Conventional Commit structure and labels, including `feat`, `fix`, optional `scope`, and `Background:`.
- Write the summary, body bullet text, and background bullet text in Chinese unless the codebase terminology is normally English.
- Keep the header concise, normally no more than 72 characters.
- Use imperative or result-oriented Chinese in the header, for example `fix(api): 修复文件上传校验失败`.
- The body must be present and explain the meaningful behavior, implementation, or review impact.
- Do not add a `Body:` label by default; the unlabeled bullet section after the header is the commit body.
- Format every body line as a bullet starting with `- `. If the body has multiple points, use one bullet per line.
- When `Background:` is included, format each background line as a bullet starting with `- `.
- Do not mention files mechanically unless the file names are important to understand the change.
- Do not include unstaged changes, untracked files, or speculative future work.
- If the user asks for multiple options, provide 2-3 branch-and-message pairs and mark the recommended pair.

## Quality Checks

Before finalizing:

- Verify the branch category matches the commit type or an established repository convention.
- Verify the branch slug is concise, English, lowercase kebab-case, and faithful to the staged intent.
- Verify the header type matches the actual staged intent.
- Verify scope is present for larger or clearly localized changes, unless the confirmed issue-ID header convention replaces it.
- Verify detail scales with diff size: small fixes use one short sentence per bullet without stiff “原先……；现……” repetition, and test bullets summarize 2–3 core scenarios rather than listing every assertion.
- Verify each bullet keeps only 1–2 locating identifiers, omits UI props/local state setters/unchanged behaviors/conversation trade-offs, and distinguishes concurrency from batch size when quantities change.
- Verify confirmed issue IDs and accepted user revisions are preserved.
- Verify `Background:` appears when the staged change is broad, risky, or non-obvious.
- Verify no private secrets or sensitive values from the diff are copied into the message.
