---
name: root-cause-first
description: >-
  Enforce root-cause-first debugging for all bugfixes. Requires reproducing,
  isolating via controlled variables, and confirming root cause with evidence
  before writing any fix. Use when debugging, fixing bugs, investigating errors,
  or when the user reports unexpected behavior.
---

# Root-Cause-First Bugfix Protocol

**Iron Rule: No fix without confirmed root cause. No guessing. No trial-and-error.**

## Phase 1: Reproduce

1. Get a reliable repro — exact steps, logs, screenshots
2. Confirm you can trigger the bug yourself (or see evidence)
3. If the bug is intermittent, find conditions that raise the hit rate

## Phase 2: Isolate via Controlled Variables

Create a **minimal reproduction** that differs from the working case by exactly one variable.

```
Working case  ──→  Broken case
     ↓                 ↓
  Compare: what is the ONE difference?
```

**Critical rule**: When two environments share the same dependency (SDK, engine, framework) but only one exhibits the bug, the shared dependency is NOT the sole cause. The difference between the two environments IS the clue — pursue it.

Isolation techniques (use in order):
1. **Subtract**: Strip the broken case to minimal code. Still broken? The bug is in what remains.
2. **Transplant**: Move minimal code into a clean environment. Still broken? The bug travels with the code. Works fine? The bug is in the environment.
3. **Binary search**: When many variables (plugins, configs, layers), bisect — disable half, test, narrow.

At each step, **log and compare** — don't eyeball. Capture metrics, timestamps, state transitions.

## Phase 3: Confirm Root Cause

Root cause is confirmed ONLY when ALL of these hold:
- [ ] You can explain the **causal chain** from trigger to symptom
- [ ] Removing the cause eliminates the symptom
- [ ] Reintroducing the cause restores the symptom
- [ ] The explanation is consistent with ALL observations (including why other environments don't exhibit it)

If your hypothesis doesn't explain all observations, it's incomplete — keep digging.

## Phase 4: Fix

1. Fix targets the root cause, not the symptom
2. Verify fix doesn't introduce regressions
3. Remove all diagnostic code (logs, test widgets, temporary flags)

## Anti-Patterns

| Anti-Pattern | Correct Approach |
|---|---|
| "Maybe it's X, let me try a workaround" | Prove it's X first with evidence |
| Adding padding/debounce to mask visual glitches | Find why the glitch happens |
| Seeing a related upstream bug and assuming it's the cause | Verify your environment actually hits that code path |
| Guessing which plugin/dependency is at fault | Binary-search disable to isolate |
| 5 rounds of "try this fix" without new evidence | Stop. Add logs. Get data. Then act |
