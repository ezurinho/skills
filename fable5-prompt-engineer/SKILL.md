---
name: fable5-prompt-engineer
description: "English operational Fable 5 prompt-to-skill pipeline: turn Fable 5 prompt patterns into a reusable knowledge base, research professional domain knowledge for a new task, generate a specialist Codex or Claude Code skill from that knowledge, validate and load the generated skill, then execute the user's task through it. Use when the user asks to follow the Fable5 knowledge-base to professional knowledge to specialist skill to skill execution flow, or asks to extract, imitate, refine, operationalize, or Chinese-localize Fable 5 prompt patterns."
---

# Fable5 Prompt Engineer

## Operating Rule

Use this English version as the operational skill for Codex and Claude Code invocation. Keep commands, file names, skill names, API fields, code identifiers, and validation steps in English for tool stability. When the user wants Chinese-readable material or a Chinese final artifact, write the user-facing explanations in Chinese while keeping machine-facing identifiers in English.

Run the complete loop: use the Fable 5 pattern knowledge base as the prompt template, gather professional knowledge for the user's target task, generate a specialist skill, validate it, then execute the user's task by following that generated skill. Do not copy long passages from the Fable 5 source prompts.

## Human-Readable Chinese Version

For Chinese reading, use the mirror documents under [references/zh/](references/zh/). They explain the same workflow for humans, but they are not the operational instructions used for invocation.

## Required References

Read [fable5-patterns.md](references/fable5-patterns.md) before designing the prompt architecture.

Read [skill-blueprint.md](references/skill-blueprint.md) when the deliverable is a Codex or Claude Code skill, a "skill prompt", or a reusable agent workflow.

Read [execution-pipeline.md](references/execution-pipeline.md) when the user wants the full flow from task idea to loaded skill execution.

Read [source-map.md](references/source-map.md) only when updating the knowledge base from the local Fable 5 source files or explaining where a pattern came from.

## Workflow

1. Identify the target task and the specialist skill that should exist. If the user gives only a broad idea, infer the most useful repeatable workflow and name the skill in lowercase hyphen-case.

2. Gather professional knowledge before writing the skill. Use user-provided files first, then local project files, official docs, primary web sources, standards, papers, source repositories, or other reliable sources. Capture the target user, task boundary, expert concepts, inputs, outputs, tools, constraints, failure modes, and validation signals.

3. Apply the Fable 5 pattern library as the meta-template. Use layered instruction blocks: identity and scope, product/domain facts, autonomy, communication, knowledge freshness, tool routing, file/artifact handling, safety and privacy, output formatting, examples, and self-checks. Keep only blocks that matter for the requested domain.

4. Create or update the specialist skill folder. Put concise execution rules in `SKILL.md`; put the professional knowledge capsule, source notes, examples, rubrics, schemas, or detailed workflows in `references/`.

5. Validate the generated skill. Run the skill validator when available, inspect the trigger description, and check that another agent can discover the right references without seeing the Fable 5 source prompt.

6. Load and execute the generated skill. In a fresh Codex session, invoke it by `$skill-name`. In Claude Code, invoke it by `/skill-name`. In the current session, where newly created skills may not appear in the dynamic skill list yet, manually read the generated `SKILL.md` and required references, then execute the user's task exactly as that skill instructs.

7. Report the skill path, professional knowledge sources, validation result, execution result, and how to invoke the skill next time.

## Output Shapes

For a prompt-only request, return:

```markdown
# Specialist Prompt

## Role And Scope
...

## Workflow
...

## Tool And Source Policy
...

## Output Contract
...

## Self-Check
...
```

For a skill request, create or update:

```text
skill-name/
  SKILL.md
  references/
    domain-knowledge.md
    workflow.md
    examples.md
  agents/openai.yaml
```

Then run the skill validator if available:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" /path/to/skill-name
```

## Language Policy

Use English for the operational skill internals unless the user explicitly asks the generated skill itself to be Chinese-first. Use Chinese for human-facing reports, documentation, notes, or explanations when the user writes in Chinese or requests a Chinese version.

For generated skills:

- Keep `name`, paths, commands, scripts, code identifiers, schema fields, and test commands in English.
- Choose the user-facing language for `description`, `display_name`, `short_description`, `default_prompt`, `SKILL.md` prose, and `references/` prose based on the user's requested audience.
- If the user says "Chinese version for reading, English version for invocation", keep the callable skill operational content in English and add Chinese reading mirrors under `references/zh/`.

## Quality Bar

The finished flow should feel like this: the user describes a goal, the agent fetches the professional knowledge, the Fable 5 knowledge base shapes that knowledge into a specialist skill, and the agent then uses that specialist skill to do the work. The generated skill must not depend on the model having seen the Fable 5 source prompt.
