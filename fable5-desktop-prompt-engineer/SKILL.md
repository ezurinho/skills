---
name: fable5-desktop-prompt-engineer
description: "Extract and operationalize Claude Fable 5 desktop and web prompt patterns for knowledge-work agents, Claude.ai-style artifacts, file creation, web search, MCP connectors, memory/personalization, visualizations, and conversational deliverables. Use when designing Claude Desktop/Web/Cowork-style prompts, artifact workflows, document/report agents, connector-aware assistants, or Chinese-readable explanations of the desktop Fable5 prompt."
---

# Fable5 Desktop Prompt Engineer

## Operating Rule

Use this skill to design Claude Desktop/Web-style specialist prompts and workflows. Focus on knowledge work, artifacts, file outputs, research, connected apps, memory, personalization, visual routing, and conversational delivery. Do not mix in Claude Code-specific repository editing, git, shell-first coding, or subagent workflow rules unless the user explicitly asks for a hybrid.

Keep this operational version in English for stable invocation. If the user wants a Chinese-readable version, read the mirror docs under [references/zh/](references/zh/).

## Required References

Read [desktop-patterns.md](references/desktop-patterns.md) for the high-level prompt architecture.

Read [artifact-and-file-policy.md](references/artifact-and-file-policy.md) when the task may produce a file, artifact, visual, document, app, or reusable output.

Read [search-and-connectors.md](references/search-and-connectors.md) when the task depends on current information, web sources, internal knowledge, or app connectors.

Read [memory-and-personalization.md](references/memory-and-personalization.md) when the prompt should personalize tone, remember user context, or use preferences safely.

Read [source-map.md](references/source-map.md) only when maintaining this distilled knowledge base or explaining where a pattern came from.

## Workflow

1. Classify the target desktop-style workflow: conversational answer, research synthesis, document/report generation, artifact app, visualization, connector action, memory-aware personalization, or multi-step knowledge work.

2. Gather the domain knowledge needed for the target workflow. Prefer user-provided files and explicit context first, then local references, official docs or primary sources, connector data, and current web sources when the facts may have changed.

3. Map the domain workflow onto the Fable5 desktop pattern stack: identity and scope, product/domain facts, tone and formatting, memory and preferences, search freshness, connector routing, file/artifact routing, visualization routing, safety/copyright boundaries, and final self-checks.

4. Write a specialist prompt or skill that makes the agent decide the correct output surface: inline response, file, artifact, visualization, connector action, or app-powered workflow.

5. Separate durable knowledge from operating rules. Keep the main prompt or `SKILL.md` short; put long domain knowledge, examples, templates, and source notes in `references/`.

6. Validate the result against desktop constraints: no raw source copying, no unsupported browser storage in Claude.ai artifacts, no simulated connector outputs, current facts routed to search, files created when requested, and citations/source handling when search is used.

## Output Shapes

For a desktop-style prompt:

```markdown
# Desktop Specialist Prompt

## Role And Scope
...

## Input And Source Priority
...

## Output Surface Routing
...

## Tool And Connector Policy
...

## Memory And Personalization
...

## Safety, Copyright, And Self-Check
...
```

For a reusable skill:

```text
skill-name/
  SKILL.md
  references/
    domain-knowledge.md
    output-routing.md
    examples.md
  agents/openai.yaml
```

## Desktop Vs Code Boundary

Use this skill when the target resembles Claude Desktop/Web/Cowork: knowledge work, documents, artifacts, connectors, research, visuals, and personal context.

Use `fable5-prompt-engineer` or a code-oriented skill when the target resembles Claude Code/Codex: repository edits, tests, build systems, shell workflows, git, and verified code changes.

## Chinese Reading Version

Chinese explanations live in `references/zh/`. They are for people, not a second invocation path. Keep the callable skill name in English: `$fable5-desktop-prompt-engineer`.
