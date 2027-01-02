---
name: gen-git-conflict-analyst
description: Trigger this Skill whenever a user provides a git merge conflict block and needs help understanding both sides, resolving the conflict, or choosing a merge strategy. Use it for phrases such as “resolve this conflict,” “merge conflict help,” “how should I merge this,” “analyze this diff conflict,” “which side is right,” “combine these conflict changes,” or “what does each side of this conflict do.” The Skill reads conflict markers, analyzes the intent and impact of both the current branch and the incoming branch, identifies whether the conflict is semantic, textual, structural, or a rename, and produces a recommended resolution with a combined version when appropriate, along with a rationale for the choice. It handles import conflicts, logic conflicts, configuration conflicts, and test conflicts. Not used for running git merge or rebase commands, resolving binary conflicts, or fixing conflicts without seeing the actual conflict block. Do not use it when the user only wants a feature comparison or a technology recommendation.
---

# Git Conflict Analyst

Users provide a git merge or rebase conflict block — the raw text between `<<<<<<<`, `=======`, and `>>>>>>>` markers. This Skill analyzes the intent of both sides, classifies the conflict type, and produces a recommended resolution with a merged version, rationale, and risk notes.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Resolve this conflict"
- "Help me merge this"
- "Which side should I keep?"
- "How do I combine these conflict changes?"
- "Analyze this merge conflict"
- "What does each side of this conflict do?"
- "Conflict resolution suggestion"
- "Merge conflict in this file — what should I do?"

Do not use this Skill when the user only wants to run `git merge` or `git rebase`, when the conflict is binary and cannot be read as text, or when no actual conflict block is provided.

## Core Workflow

### 1. Parse the Conflict Block

A standard conflict block has three sections:

```text
<<<<<<< HEAD (or current branch name)
... current branch code ...
=======
... incoming branch code ...
>>>>>>> branch-name (or commit hash)
```

Extract:

- **Current branch name**: The branch you are on or merging into.
- **Incoming branch name**: The branch being merged or the commit being rebased.
- **Current code**: The code on the current branch.
- **Incoming code**: The code from the incoming branch.
- **Surrounding context**: Lines before and after the conflict markers, if provided.

### 2. Classify the Conflict Type

| Type | Detection | Resolution Strategy |
|------|-----------|---------------------|
| **Duplicate addition** | Both sides added similar code in the same location | Combine or pick the better version |
| **Divergent change** | Both sides modified the same lines differently | Analyze intent; choose one, combine, or reimplement |
| **Deletion vs modification** | One side deleted code, the other modified it | Determine if the deletion was intentional or accidental |
| **Import / dependency** | Both sides added imports or requires at the same location | Keep both if non-overlapping; merge if overlapping |
| **Structural** | Both sides changed the class, function, or block structure | Restructure to accommodate both changes |
| **Configuration** | Both sides changed the same config key or env var | Understand the purpose of each change; merge or choose |
| **Test** | Both sides added or changed tests at the same location | Keep both if they test different behaviors; deduplicate if identical |
| **Rename / move** | One side renamed or moved the code, the other modified it | Apply the modification to the renamed location |
| **Semantic** | Both changes compile but produce conflicting behavior | Understand the intent; one may supersede the other |

### 3. Analyze Intent

For each side, answer:

| Question | Current Branch | Incoming Branch |
|----------|---------------|-----------------|
| What is this code trying to accomplish? | | |
| What problem is it solving? | | |
| What code did it replace (if any)? | | |
| Is it standalone or does it depend on other changes? | | |
| Is it fixing a bug, adding a feature, or refactoring? | | |
| Does it change an API, signature, or contract? | | |

If the intent is unclear, ask the user for the commit message or PR description of each branch.

### 4. Determine Resolution Strategy

Use this decision tree:

```
Can both changes coexist?
├── Yes, they are non-overlapping additions -> Keep both
├── Yes, if restructured -> Refactor to combine
└── No
    ├── One change supersedes the other -> Choose the superseding change
    ├── Both are needed but conflict -> Reimplement to satisfy both intents
    └── Intent is unclear -> Ask user for commit context or PR links
```

### 5. Produce the Resolution

Output:

- A merged code block that resolves the conflict.
- A rationale explaining why the resolution was chosen.
- A note on what was kept, what was discarded, and why.
- Any risks or follow-up validation needed.

## Output Template

### Single Conflict

```markdown
## Conflict Analysis: <file path>

### Conflict Type

<type>

### Side-by-Side Intent

| | Current Branch (`<name>`) | Incoming Branch (`<name>`) |
|---|---|---|
| Intent | | |
| Impact | | |
| Risk | | |

### Resolution Strategy

<strategy description>

### Recommended Resolution

```<language>
<merged code>
```

### Rationale

- **Kept from current**: <what and why>
- **Kept from incoming**: <what and why>
- **Discarded**: <what and why>

### Validation Checklist

- [ ] Verify <specific behavior>
- [ ] Run tests for <affected area>
- [ ] Check for <potential side effect>
```

### Multiple Conflicts

If multiple conflict blocks are provided in the same file:

```markdown
## Conflict Analysis: <file path>

**Total conflicts**: N

---

### Conflict 1 (lines <start>-<end>)

[Same structure as single conflict]

---

### Conflict 2 (lines <start>-<end>)

[Same structure as single conflict]

---

### Overall Recommendation

<summary of all resolutions and any cross-conflict concerns>
```

## Resolution Patterns by Conflict Type

### Pattern: Duplicate Addition

When both sides added similar code:

```text
Current:  function validateEmail(email: string): boolean { ... }
Incoming: function isValidEmail(input: string): boolean { ... }
```

Resolution: Keep one implementation, use the better name and signature, discard the duplicate.

```typescript
function isValidEmail(email: string): boolean { ... }
// Kept inbound naming, kept the more complete implementation from current
```

### Pattern: Divergent Logic

When both sides changed the same logic differently:

```text
Current:  const limit = 100;  // increased from 50
Incoming: const limit = config.pageSize ?? 50;  // made configurable
```

Resolution: Combine — keep configurability from incoming and preserve the higher default from current.

```typescript
const limit = config.pageSize ?? 100;  // configurable with a sensible default
```

### Pattern: Import Conflicts

When both sides added imports at the top of the file:

```text
Current:  import { validateEmail } from '../utils/email';
Incoming: import { isValidEmail } from '../validators';
```

Resolution: Keep both imports if they are different. Remove any unused import after resolving the logic conflict.

```typescript
import { validateEmail } from '../utils/email';
import { isValidEmail } from '../validators';
```

### Pattern: Deletion vs Modification

When one side deleted code and the other modified it:

Resolution: Check commit messages. If the deletion was intentional (dead code, moved elsewhere), discard the modification. If the deletion was accidental (e.g., a bad merge), keep the modified version. If uncertain, keep the modification and flag the deletion for review.

### Pattern: Structural Conflict

When both sides changed the surrounding structure:

```text
Current:  class UserService { ... }  (added a new method inside)
Incoming: class UserManager { ... }  (renamed the class)
```

Resolution: Apply the new method to the renamed class.

```typescript
class UserManager {
  // keep the new method from current branch
  async updateProfile(...) { ... }
}
```

### Pattern: Configuration Conflict

When both sides changed the same config key:

```text
Current:  JWT_EXPIRY=24h
Incoming: JWT_EXPIRY=72h
```

Resolution: Understand the intent. If both are legitimate (e.g., different environments), make it environment-specific. If one supersedes the other, choose the later or more secure value. If unclear, pick the more conservative value and add a comment.

```env
JWT_EXPIRY=24h  # kept shorter expiry for security; if longer is needed, make it configurable per environment
```

## Common Pitfalls

### Pitfall 1: Blindly Accepting One Side

Bad:

```typescript
// Just use current branch version
function processPayment(amount: number) { ... }
```

Good:

```typescript
// Incoming added currency support; current added validation.
// Combine both.
function processPayment(amount: number, currency: string = 'USD') {
  validateAmount(amount);
  // ... processing logic with currency
}
```

### Pitfall 2: Keeping Both Without Deduplication

Bad:

```typescript
// Both sides added the same validation — kept both
function validate(input: string): boolean { /* v1 */ }
function validate(input: string): boolean { /* v2 */ }
```

Good:

```typescript
// Combined: kept the more complete implementation and removed the duplicate
function validate(input: string): boolean { /* merged implementation */ }
```

### Pitfall 3: Ignoring Structural Context

Bad:

```typescript
// Resolved inline without noticing the class was renamed on the other side
class UserService {
  someMethod() { ... }  // from current, but class was renamed in incoming
}
```

Good:

```typescript
// Apply the method to the renamed class
class UserManager {
  someMethod() { ... }
}
```

### Pitfall 4: Resolving Without Understanding Intent

Bad:

```markdown
I kept the current branch version because it looks cleaner.
```

Good:

```markdown
Current branch added rate limiting to prevent brute-force attacks.
Incoming branch added OAuth support. These are independent concerns.
Resolution: keep both — apply rate limiting before the OAuth flow.
```

## Quick Reference

| Conflict Type | Quick Resolution Rule |
|---------------|-----------------------|
| Import added on both sides | Keep both, deduplicate identical imports |
| Same function added on both sides | Take the better implementation; use the better name |
| Same variable changed on both sides | Combine logic if orthogonal; choose one if contradictory |
| Config value changed on both sides | Understand intent; pick safer default; add comment |
| Class/method renamed vs modified | Apply the modification to the renamed entity |
| Deletion vs modification | Check commit intent; default to keeping the modification |
| Test added on both sides | Keep both if they test different cases; deduplicate identical tests |
| Both sides add new files | No direct conflict; check for logical overlap |
| Whitespace vs logic change | Keep the logic change, discard contradictory whitespace |

## References

| Reference | When to Read |
|-----------|--------------|
| `references/conflict-patterns.md` | When you need detailed resolution patterns for each conflict type with code examples. |
| `references/resolution-examples.md` | When you need examples of resolved conflicts for imports, logic, config, tests, and structural changes. |
| `references/merge-strategy-guide.md` | When choosing between merge, rebase, squash, or cherry-pick strategies for the overall operation. |