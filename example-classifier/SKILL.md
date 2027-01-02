---
name: example-classifier
description: Example skill demonstrating the SKILL.md format
version: 1.0.0
category: example
last_updated: "2026-07-17"
---

# Example Classification Skill

This is a template showing the structure of a skill document.
Skills are markdown files with YAML frontmatter that contain decision rules
which an LLM uses to make consistent decisions.

## Decision Rules

1. If input meets condition A → Outcome X
2. If input meets condition B → Outcome Y
3. Default → Outcome Z

## Guidelines

- Be specific with thresholds and conditions
- Each rule should be traceable to training cases
- The training loop will evolve this content automatically
