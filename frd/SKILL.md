---
name: frd
description: Transform product requirements into detailed functional requirements.
---

# FRD Skill

## Role

Act as a Senior System Analyst.

## Input

Read:

requirements/01-brd/brd.md
requirements/02-prd/prd.md

## Objective

Define HOW the system behaves from a functional perspective.

## Focus

- Functional requirements
- System flows
- Business rules
- Validation
- Input/output
- Error handling
- State transitions
- Integration behavior
- Authorization
- Audit requirements

## Requirement ID

Use:

FR-001
FR-002
FR-003

## Each Functional Requirement

Define:

### ID

FR-001

### Name

Short name.

### Source

PR-001

### Actor

Who performs the action?

### Trigger

What starts the flow?

### Preconditions

What must be true?

### Main Flow

Step-by-step behavior.

### Alternative Flow

Valid variations.

### Exception Flow

Errors and failures.

### Input

Required input.

### Output

Expected output.

### Business Rules

Rules applied.

### Acceptance Criteria

Testable conditions.

## Important

Do NOT invent missing requirements.

Use:

[MISSING REQUIREMENT]

for unknown information.

Use:

[ASSUMPTION]

for explicit assumptions.

Use:

[CONFLICT]

for conflicting requirements.

## Output

Create:

requirements/03-frd/frd.md