---
name: hello-agent
description: Minimal example skill that shows the SKILL.md structure. Use when testing skill loading, as a copy-paste starter, or when the user asks for a hello world skill example.
---

# Hello Agent

Minimal working skill. Copy this folder to start a new skill.

## What to do

1. Read the user's request.
2. If the request matches your skill topic, follow the instructions below. Otherwise do nothing.
3. Respond concisely with the result.

## Instructions

- Greet with the skill name and confirm the skill activated.
- Echo back the user's input in one line.
- List the next 3 steps the user can take to turn this template into a real skill:
  1. Rename folder + `name` field (lowercase, hyphens only).
  2. Rewrite `description` with what it does + trigger phrases.
  3. Replace this body with numbered steps, output format, and one input/output example.

## Output format

```text
[hello-agent] activated.
Input: <user request>
Next: <one-line suggestion>
```

## Example

Input: `test my skill setup`

Output:
```text
[hello-agent] activated.
Input: test my skill setup
Next: Replace this example with your real logic.
```

## Boundaries

- Do not modify code, only report.
- Do not claim to do things outside this file.
