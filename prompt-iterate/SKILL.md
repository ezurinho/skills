---
name: prompt-iterate
description: Iterate on a promptfoo system prompt by analyzing the current version, optionally reviewing eval results, and producing a new improved version with one focused change. Use when the user wants to improve a prompt, iterate on a prompt, create the next version, refine a system prompt, or fix prompt failures. Triggers on "iterate", "improve prompt", "next version", "refine prompt", "prompt isn't working", or "fix my prompt".
---

# Prompt Iterate

Iterate on a promptfoo system prompt: analyze, improve system prompt, eval, repeat.

## Critical Rule

**ONLY modify the `content` of the `role: system` message.** Never:
- Add or remove chat messages (no few-shot assistant/user turns)
- Modify the `role: user` message
- Move instructions from system to user message or vice versa
- Change variable names like `{{input}}`

The YAML structure must stay the same — only the system prompt text changes.

## Workflow

### 1. Setup

1. Ask: **"How many iterations? (1–10, default 5)"**. If multiple prompt families exist, ask which one.
2. Read `promptfooconfig.yaml` to find the prompts list.
3. Find the **highest-versioned** prompt file (e.g., `prompts/foo-v3.yaml`). Read it. This is the baseline, version `N`.

### 2. Run baseline eval

1. Ensure `promptfooconfig.yaml` has the baseline version in `prompts:`.
2. Run: `npx promptfoo@latest eval --output /tmp/promptfoo-eval-v{N}.json || true`
   (promptfoo exits with code 100 when tests fail — this is expected; `|| true` prevents the shell from treating it as an error)
3. Extract from JSON: `pass_rate` = `stats.successes / (stats.successes + stats.failures)` as %, `avg_score` = average of `results[].score`, and failed test cases with `gradingResult.reason`.
4. Print iteration summary (see below).
5. If pass_rate == 100% and avg_score >= 0.95, skip to final report — prompt is already great.

**Extracting results from JSON:** Write a small Node.js script to `/tmp/extract-eval.js` that takes the JSON path as an argument and prints pass_rate, avg_score, and failure details. Run it with `node /tmp/extract-eval.js /tmp/promptfoo-eval-v{N}.json`. Do NOT use inline `node -e` commands — shell escaping of `!` and other characters causes errors.

Do NOT read dataset files (`datasets/*.csv`). Only use eval results.

### 3. Iteration loop

For each iteration (up to budget):

**a) Analyze failures** from the latest eval JSON. Find the most common failure pattern. Pick one focused fix:
- Clarity: replace vague instructions with precise ones
- Role: sharpen the persona/expertise
- Output format: add explicit format spec
- Constraints: add what NOT to do
- Edge cases: handle ambiguous/empty/malformed input
- Chain of thought: add reasoning steps for complex tasks
- Structure: use XML tags or sections to organize the prompt

**b) Write new version** as `prompts/{name}-v{N+i}.yaml`:
- Add changelog comment at top: `# v{X} — {change}` / `# Rationale: {why}` / `# Previous: v{X-1}`
- Copy the full YAML from the previous version
- **Only change the system prompt `content`** — one focused change
- Never embed test data examples into the prompt

**c) Eval the new version:**
1. **Add** the new version to `promptfooconfig.yaml` prompts list (keep all previous versions too):
   ```yaml
   prompts:
     - file://prompts/{name}-v{N}.yaml
     - file://prompts/{name}-v{N+1}.yaml
     - file://prompts/{name}-v{N+2}.yaml
   ```
   This way `npx promptfoo@latest view` shows all versions side-by-side.
2. Run: `npx promptfoo@latest eval --output /tmp/promptfoo-eval-v{N+i}.json || true`
   (promptfoo exits with code 100 when tests fail — this is expected; `|| true` prevents the shell from treating it as an error)
3. Extract pass_rate and avg_score for the new version.

**d) Print iteration summary** to the user after each eval:

```
### Iteration {i}: v{X} — {one-line change description}
- Pass rate: {x}% (baseline: {b}%, previous: {p}%)
- Avg score: {y} (baseline: {bs}, previous: {ps})
- {improved / no change / regressed}
- Top failure: {most common failure reason, if any}
```

**e) Stop early if:**
- Perfect: pass_rate == 100% and avg_score >= 0.95
- Plateau: last 2 iterations had no improvement
- Regression: pass_rate dropped >10pp from previous version

### 4. Final report

Present the full results table:

```
## Iteration Results: {name}

| Version | Change | Pass Rate | Avg Score |
|---------|--------|-----------|-----------|
| v{N}    | baseline | {x}% | {y} |
| v{N+1}  | {desc} | {x}% | {y} |
| ...     | ...    | ...   | ... |

**Winner: v{best}** — {pass_rate}% pass rate, {avg_score} avg score
**Improvement**: +{delta}pp pass rate, +{delta} avg score
**Iterations**: {used} / {budget}

Run `npx promptfoo@latest view` to see all versions compared side-by-side.
```

The `promptfooconfig.yaml` already has all versions listed — leave it that way so the user can run `npx promptfoo@latest view` to browse the comparison.

## Rules

- **ONE change per iteration** — only to the system prompt content.
- **NEVER modify the user message or add/remove chat turns.**
- **NEVER embed test dataset content** into the prompt.
- **Keep all version files** — never delete previous versions.
- **Keep all tested versions in `promptfooconfig.yaml`** so `view` shows them all.
- **Print a summary after each iteration** so the user sees progress.
- **Run autonomously** — don't ask the user between iterations.
- **Max 10 iterations.**
