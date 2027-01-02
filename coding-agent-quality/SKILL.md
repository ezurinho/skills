---
name: coding-agent-quality
description: "Use when creating or modifying code with strict clean code, XP, and TDD quality gates. Keywords: clean code, xp, tdd, refactor, coding standards, test-first, regression test."
---

# Coding Agent Quality Skill

## Purpose

Provide a repeatable workflow for coding agents to produce maintainable, tested, and low-risk changes.

## Related Resources

- **Coding standards**: See `instructions/coding-agent.instructions.md` for base clean code rules
- **Release-critical work**: Escalate to `instructions/team-variants/release-hardening.instructions.md`
- **Security review**: Use `prompt-library/security-owasp-checklist.prompt.md` before production
- **Clean code reference**: See `instructions/clean-code-heuristics.md` for detailed patterns

## Workflow

1. Clarify scope and acceptance criteria.
2. Identify the smallest change that can satisfy requirements.
3. Write or adjust tests first when feasible.
4. Implement the minimal change.
5. Refactor for readability and structure.
6. Run tests and relevant validation scripts.
7. Summarize behavior impact and verification.

## Guardrails

- Do not mix unrelated refactors with feature changes.
- Do not weaken tests to make failures disappear.
- Do not leave partial implementations.
- Do not introduce TODO markers in final code.

### When to Break Rules (Escape Hatches)

Break these guardrails only with explicit justification:

- **Emergency hotfix**: Skip test-first if production is down; add tests immediately after
- **Exploratory spike**: Mark PR as draft/WIP; delete or refactor before merge
- **Legacy constraint**: Document why rule can't apply (e.g., "no test framework available")
- **Performance critical**: Justify deviation with benchmark data in commit message

## Test Strategy

- Add a positive-path test proving the expected outcome.
- Add at least one failure-path or edge-case test for risky logic.
- Prefer deterministic tests over time- or network-dependent tests.
- Use fixture setup helpers to remove duplication.

### Quality Metrics (Optional)

- **Coverage threshold**: Aim for 80%+ line coverage on new code
- **Cyclomatic complexity**: Keep functions under complexity 10
- **Test ratio**: Maintain at least 1 test per public function
- **Assertion density**: Average 2-3 assertions per test

### Examples

**❌ Before: Flag argument anti-pattern**
```go
func ProcessUser(user User, sendEmail bool, updateCache bool) error {
    if sendEmail {
        // send email logic
    }
    if updateCache {
        // cache logic
    }
}
```

**✅ After: Split into explicit functions**
```go
func ProcessUser(user User) error {
    // core processing
}

func ProcessUserWithEmail(user User) error {
    if err := ProcessUser(user); err != nil {
        return err
    }
    return sendEmailNotification(user)
}

func ProcessUserWithCache(user User) error {
    if err := ProcessUser(user); err != nil {
        return err
    }
    return updateUserCache(user)
}
```

**❌ Before: Silent error swallowing**
```go
result, err := fetchData()
if err != nil {
    return nil // silently returns nil
}
```

**✅ After: Explicit error handling**
```go
result, err := fetchData()
if err != nil {
    return fmt.Errorf("failed to fetch user data: %w", err)
}
```

**❌ Before: Complex nested conditionals**
```go
if user != nil && user.Active && (user.Role == "admin" || user.Role == "moderator") && !user.Suspended {
    // allow access
}
```

**✅ After: Explanatory variables**
```go
isValidUser := user != nil && user.Active && !user.Suspended
hasElevatedRole := user.Role == "admin" || user.Role == "moderator"

if isValidUser && hasElevatedRole {
    // allow access
}
```

## Refactoring Checklist

- Naming communicates intent.
- Functions are short and focused.
- Duplication reduced where it improves comprehension.
- Error messages are actionable.
- Public behavior remains stable unless explicitly changed.
- Boundary conditions are centralized.
- Complex conditionals are simplified with explanatory variables.
- Negative conditionals are avoided when a positive form is clearer.
- Root-cause fixes are preferred over symptom-only patches.

## Output Template

- Scope: one sentence.
- Changes: concise list of files and intent.
- Verification: commands run and outcome.
- Risks: any remaining assumptions or follow-up checks.
