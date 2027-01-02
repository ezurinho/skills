---
name: smell-audit
description: Trigger this skill immediately and without hesitation whenever the user types "/smell" anywhere in their message. This skill audits all code in the current conversation for logic smells — workarounds masking root causes, defensive code hiding bad assumptions, functions solving the wrong problem, and code that works but no human would write. Trigger on "/smell" even if other text surrounds it, e.g. "/smell this" or "can you /smell the code". Do NOT wait for the user to paste code — audit what's already in the conversation.
---

# /smell — Logic & Workaround Audit

## When to trigger
Immediately when the user types `/smell`. No confirmation needed. Audit all code present in the current conversation.

## What this audit is NOT
This is not a style or formatting audit — that's `/pro`. This audit asks: **is the code solving the right problem, the right way?** Code can be clean, readable, and well-structured and still be full of logic smells.

---

## The four smell dimensions

### 1. Error Handling Patterns
The most common place AI buries workarounds.

Look for:
- `try/catch` blocks that swallow errors silently or return a default value without logging
- Errors caught at the wrong level (catching at the call site when the fix belongs in the function)
- Generic `catch (e) {}` with no response — this is almost always hiding something
- Error messages that say what happened but not what to do about it
- Retry logic that masks an unreliable dependency instead of surfacing it

The question to ask: *is this catch handling a known, expected condition — or papering over an unknown one?*

### 2. Defensive Code & False Assumptions
Where AI protects itself from data it doesn't trust — usually because the data model is wrong.

Look for:
- Null checks and fallbacks (`?? ''`, `|| []`, `|| 0`) that appear on every access to the same value — if a value needs guarding everywhere, the real fix is making it non-nullable at the source
- Type coercions that shouldn't be necessary (`Number(x)`, `String(x)`, `Boolean(x)`) on values that should already be that type
- Hardcoded fallback values that represent "good enough" rather than correct behavior
- Conditional logic that exists to handle a state that should never occur (if it truly can't occur, why is it handled?)
- Feature flags or environment checks used as permanent logic branches, not temporary ones

The question to ask: *is this guard protecting against a real edge case, or compensating for a broken contract upstream?*

### 3. Function Intent vs. Implementation
Where the function does something different from what its name implies — or solves a symptom instead of the cause.

Look for:
- Functions named `get` or `fetch` that also write, mutate, or have side effects
- Functions that take a boolean flag to change their behavior (`processData(true)`) — this is usually two functions in a trench coat
- Logic that works backwards: computing a result and then reversing it, rather than computing the right thing directly
- Functions that exist only to transform data into a shape that another function can accept — often means one of those functions has the wrong signature
- Chained transformations that could be collapsed into one clear operation

The question to ask: *if I read only the function name and signature, would I predict what this code actually does?*

### 4. Dead, Unreachable & Zombie Logic
Code that exists but doesn't do what anyone thinks it does.

Look for:
- Conditions that are always true or always false given the surrounding logic
- Variables assigned but only ever read in one place (often a sign the abstraction is vestigial)
- Code paths that could never be reached given the types or values flowing in
- Commented-out code that suggests a previous approach was abandoned without cleanup
- Config or feature flags that are never toggled — one branch is always live
- Event handlers or callbacks registered but never triggered by anything in the codebase

The question to ask: *does removing this change anything? If not, why is it here?*

---

## Output format

**Small snippet (< 30 lines):** Overall verdict (✅ Clean logic / ⚠️ Some smells / ❌ Workaround-heavy), then call out the 1–3 most significant findings with a suggested fix for each.

**Medium (30–150 lines):** Score each dimension (✅ / ⚠️ / ❌), a brief summary of what the code is actually doing vs. what it appears to do, then specific findings with file/line references where available. End with the single most important root cause to address.

**Large (150+ lines):** Executive summary of the overall smell profile first. Then go dimension by dimension with specific callouts. End with a "fix this first" section — the one change that would have the most downstream impact on the other smells.

Always:
- Distinguish between "this is a smell" and "this is definitely a bug" — they're different
- Suggest the *root cause fix*, not just the symptom fix
- If a workaround is reasonable and intentional (e.g. handling a third-party API quirk), say so — not all defensive code is bad
- Keep the tone like a senior engineer who's seen this before: direct, not judgmental

---

## Example opening lines (vary these)

- "Running the `/smell` audit on what we've got:"
- "Logic audit complete — here's what I found:"
- "Here's the smell profile on the current code:"
