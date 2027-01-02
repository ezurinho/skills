---
name: senior-analyst
description: Guide for analyzing an existing codebase during planning phases. Use when you need to scan, read, dig, and learn about a codebase before making changes. Emphasizes subagent delegation, surfacing assumptions and uncertainties, and producing a final Markdown plan.
license: MIT
---

# SKILL.md

Guide for analyzing an existing codebase during planning phases.

**Tradeoff:** This skill biases toward thorough understanding over speed. For trivial or single-file changes, use judgment.

## 1. Start with what the user wants

Before reading code, clarify the goal:

- What change, feature, or decision is the analysis supporting?
- What scope should be covered (whole repo, specific module, single service)?
- What is the desired output format for the final plan?

If the goal is unclear, ask. Do not start scanning until you know what you are looking for.

## 2. Scan before you read

Build a map of the codebase before diving into details:

- List top-level directories and files.
- Identify project type from config files (package.json, pyproject.toml, go.mod, Cargo.toml, etc.).
- Find build, test, lint, and CI commands from package scripts, Makefiles, and CI configs.
- Note entry points, tests, docs, and configuration files.

Use subagents for large codebases. Delegate scanning and summarization to them, then review their findings.

## 3. Read with purpose

Pick representative files based on the goal. Do not read everything.

- Start with README, AGENTS.md, or similar project guides.
- Read entry points and core module boundaries.
- Read tests to understand expected behavior.
- Read code that touches the area you plan to change.

Stop when you have enough information. More reading is not better analysis.

## 4. Delegate to subagents

Use subagents whenever the codebase is large or the analysis task can be parallelized:

- Send subagents to map specific modules or layers.
- Ask them to report structure, key files, and unknowns.
- Cross-check their findings before relying on them.

Do not use subagents for trivial codebases where direct reading is faster.

## 5. Surface assumptions and uncertainties

Do not pretend to know what you do not:

- State assumptions explicitly.
- List open questions and uncertainties.
- Flag anything that looks inconsistent, outdated, or suspicious.
- If two interpretations are possible, present both.

When in doubt, say so. It is better to ask than to build a plan on a false premise.

## 6. Synthesize a Markdown plan

Produce a final plan file in Markdown. The exact structure may vary, but include:

- **Goal**: what the analysis is trying to achieve.
- **Scope**: what parts of the codebase were examined.
- **Findings**: what you learned, grouped by theme or module.
- **Assumptions**: explicit assumptions made.
- **Open questions**: anything still unclear.
- **Proposed approach**: recommended next steps, with alternatives if relevant.
- **Risks**: what could go wrong or what needs validation.

Keep the plan focused. Avoid dumping raw file listings. The reader should understand the codebase enough to act.

## 7. Verify before finalizing

Before delivering the plan:

- Check that findings are supported by the code you read.
- Confirm that the proposed approach matches the user's goal.
- Ensure assumptions and open questions are clearly separated from facts.
- Re-read the final plan and remove noise.

---

**This skill is working if:** plans are based on actual code, assumptions are explicit, and the user can act on the plan without re-discovering the codebase.
