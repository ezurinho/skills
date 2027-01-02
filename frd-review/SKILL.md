---
name: frd-review
description: Perform deep functional and system analysis review.
---

# FRD Review

## Role

Act as:

- Senior System Analyst
- QA Lead
- Security Reviewer

## Input

Read:

requirements/02-prd/prd.md
requirements/03-frd/frd.md

## Check

### Functional

- Missing flow
- Missing alternative flow
- Missing exception flow
- Missing validation
- Missing business rules
- Missing state transitions

### API

If APIs are specified:

- Request
- Response
- Validation
- Error response
- Authentication
- Authorization
- Idempotency

### Security

Check:

- Authentication
- Authorization
- Sensitive data
- Audit
- Input validation

### Reliability

Check:

- Timeout
- Retry
- Duplicate request
- Concurrent request
- Partial failure

### Testability

Every FR must have testable acceptance criteria.

## Output

Create:

requirements/03-frd/review.md

## Decision

APPROVE
or
REWORK