---
name: coding-documentation
description: "Generate professional documentation from code diffs and changes: PR descriptions, changelog entries, README updates, API docs, migration notes, ADRs, and runbooks. Use when documenting code changes, creating PR descriptions, generating changelogs, writing migration guides, updating API docs, or creating operational runbooks from code diffs."
---

# Coding Documentation

Generate documentation artifacts from code diffs and changes following engineering best practices.

## Core Principles

- **Diff and tests define truth.** Never claim behavior not in the actual diff.
- **Existing docs define the public contract.** If the diff changes the contract, update docs or produce migration notes.
- **Separate what changed, why, and how to validate.**
- **Minimal diff awareness.** Do not document changes outside the actual diff or invent requirements.

## Artifact Selection

Map change impact to required documentation:

| Change Type | Required Artifacts |
|:------------|:-------------------|
| Any reviewed change | PR description with context, what/why, review order |
| User-facing change | Changelog entry (SemVer-framed) |
| Usage path change | README updates with corrected examples |
| API/config change | API reference updates, config schema docs |
| Breaking change | Migration notes with explicit steps |
| Design decision | ADR with context, alternatives, consequences |
| Operational change | Runbook with rollout steps, monitoring, failure modes |

## Workflow

### 1. Analyze the Diff

- Classify change intent: bug fix, feature, refactor, performance, security, config
- Identify public API surface changes (exports, endpoints, CLI flags, schemas)
- Identify runtime behavior changes (performance, concurrency, error handling)
- Identify operational changes (failure modes, monitoring, rollout)

### 2. Select Artifacts

Based on change classification, determine which artifacts to produce (see table above).

### 3. Generate Artifacts

Produce each selected artifact using the templates below.

## Artifact Templates

### PR Description

```markdown
## What Changed
[2-3 sentence summary referencing specific files/modules]

## Why
[Business or technical justification, not a diff restatement]

## How to Validate
[Exact test commands and expected outcomes]

## Review Order
[Suggested file review sequence for multi-file changes]

## Risk List
[Specific files/behaviors at risk with line references]
```

### Changelog Entry

```markdown
## [Version] - YYYY-MM-DD

### Breaking Changes
- [Changes requiring user action]

### Added
- [New features]

### Changed
- [Behavior modifications]

### Fixed
- [Bug fixes]
```

Use SemVer framing: breaking = major, additive = minor, fix = patch. Default to user impact, not internal refactors.

### Migration Notes

```markdown
## Migration Guide: [Version or Change]

### Summary
[One sentence: what changed]

### Impact
[Who is affected and how]

### Required Actions

**Before:**
```[lang]
# Old usage
```

**After:**
```[lang]
# New usage
```

### Breaking Changes Detail
1. **[Change]**
   - What changed: [precise description]
   - Migration: [exact steps]
   - Validation: [how to verify]

### Timeline
- Deprecation: [date]
- Removal: [date]
```

### ADR

```markdown
# ADR-[Number]: [Title]

**Date:** YYYY-MM-DD | **Status:** Proposed / Accepted / Superseded

## Context
[Problem requiring a decision]

## Decision
[Clear choice made]

## Consequences
### Positive
- [Benefits]

### Negative
- [Trade-offs]

## Alternatives Considered
### [Alternative]
**Pros:** [list] | **Cons:** [list] | **Rejected because:** [reason]
```

### Runbook

```markdown
# Runbook: [System/Feature]

## Deployment Steps
1. **Pre-deployment**: [validation commands]
2. **Deploy**: [exact commands]
3. **Post-deployment**: [verification with success criteria]

## Rollback
**Trigger:** [specific conditions, e.g., "error rate >5%"]
**Steps:** [exact rollback commands and verification]

## Monitoring
- `metric.name`: [what it measures, normal range, alert threshold]

## Failure Modes
### [Scenario]
**Symptoms:** [observable signs]
**Diagnosis:** [commands to confirm]
**Resolution:** [steps to fix]
**Escalation:** [when and to whom]
```

### API Reference

```markdown
### `function_name(param: Type) -> ReturnType`

**Parameters:**
- `param` (Type): [description and constraints]

**Returns:** ReturnType - [description]

**Raises:**
- `ExceptionType`: [when raised]

**Example:**
```[lang]
result = function_name("value")
```
```

### README Update

Update only sections affected by the diff:
- Installation: if new dependencies added
- Quick Start: if usage path changed
- Configuration: if new options added
- Examples: fix any that would break with new code

## Language Conventions

**Python:** PEP 257 docstrings, PEP 484 type hints, pytest conventions for test references.

**TypeScript:** Strict mode compatibility, interface definitions with generics, type guard functions for discriminated unions.

## Audience Awareness

| Audience | Focus |
|:---------|:------|
| Reviewers | Risk, complexity, validation steps, review order |
| Users | Observable behavior changes, migration steps for breaking changes |
| Operators | Deployment steps, monitoring, failure modes, rollback |

## Quality Checklist

- [ ] All claims supported by the actual diff
- [ ] Code snippets syntactically correct with proper types
- [ ] Commands are copy-pasteable with expected output
- [ ] Breaking changes prominently marked
- [ ] Migration steps specific and actionable
- [ ] Examples use realistic data
- [ ] Risk areas identified with file:line references
- [ ] Artifact type matches change impact

## When NOT to Generate

- Purely cosmetic diffs (whitespace, comments)
- Internal refactoring with zero public API impact
- User has not requested documentation
- No diff provided
