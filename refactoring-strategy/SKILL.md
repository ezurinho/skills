---
name: refactoring-strategy
description: Invoke when improving the structure of existing code safely, especially in legacy or untested systems
---

# Refactoring Strategy

## When to Use

- A module is hard to change and the next feature lives in it
- A bug has just been fixed and you want to prevent a repeat by improving structure
- Preparing a legacy area for a large change (extraction, replacement)
- Removing duplication that has started to drift
- Replacing a third-party library or a subsystem incrementally

## When NOT to Use

- You just want to rewrite something because you don't like it (not a business reason)
- The code is scheduled for deletion this quarter
- You don't have tests and can't safely add any (stop and add characterisation tests first)
- Mid-way through an unrelated feature (never mix refactors and behaviour changes in one commit)

## Core Principles

1. **Refactoring never changes behaviour.** If behaviour changes, it's a feature or a bug fix, not a refactor.
2. **Tests are the safety net.** No tests → no refactor. Add characterisation tests first.
3. **Small steps, always green.** Every step commits cleanly; the build is never broken.
4. **Separate refactors from features** in time and in commits. Reviewers can tell them apart.
5. **The strangler fig beats the big rewrite.** Replace piece by piece behind a stable interface.

## Step-by-Step Execution

1. **Pin behaviour with characterisation tests** — feed current inputs through the code and snapshot the outputs. These tests lock in *current* behaviour, bugs and all.
2. **Identify the smell** — long method, large class, feature envy, duplicated code, shotgun surgery.
3. **Pick the named refactoring** from Fowler's catalogue (Extract Method, Replace Conditional with Polymorphism, etc.).
4. **Apply it in tiny steps**, running tests after each step.
5. **Commit each green step** with a message like `refactor: extract CalculateDiscount`.
6. **For large rewrites, use branch-by-abstraction** — introduce a seam, implement the new path behind a flag, migrate callers, delete the old path.
7. **For service/module replacement, use the strangler fig** — intercept at the edge, route gradually, retire the legacy.

## Anti-Patterns

**Bad — big-bang rewrite:**
```
"This module is a mess, I'll rewrite it over the next 3 weeks."
Result: 6 weeks, merge hell, subtle regressions, rollback.
```

**Good — strangler fig:** add a facade, implement one method at a time in the new implementation, switch per-method behind a flag, delete the old when all methods migrated.

**Bad — mixing refactor with feature:**
```
commit: "add discount codes and clean up PricingService"
// Reviewer cannot distinguish behaviour changes from restructuring.
```

**Good — two PRs:** one pure refactor (zero behaviour change), then one feature PR that uses the cleaner structure.

**Bad — refactoring without tests.** You're not refactoring, you're rewriting and hoping.
**Good — characterisation test first, even an ugly snapshot test, then refactor.**

## Examples

**Extract Method (TypeScript):**
```ts
// Before
function printInvoice(inv: Invoice) {
  console.log(`Invoice ${inv.id}`);
  let total = 0;
  for (const line of inv.lines) total += line.qty * line.price;
  console.log(`Total: ${total}`);
}

// After — one step at a time, green after each
function printInvoice(inv: Invoice) {
  console.log(`Invoice ${inv.id}`);
  console.log(`Total: ${calculateTotal(inv)}`);
}
function calculateTotal(inv: Invoice): number {
  return inv.lines.reduce((sum, l) => sum + l.qty * l.price, 0);
}
```

**Branch by abstraction (replacing a payment gateway):**
```ts
// Step 1 — introduce interface both old and new implement
interface PaymentGateway { charge(amount: Money): Promise<ChargeResult>; }
class StripeGateway implements PaymentGateway { /* existing */ }
class AdyenGateway implements PaymentGateway { /* new */ }

// Step 2 — feature flag routes a percentage
const gateway: PaymentGateway = flag("use-adyen") ? new AdyenGateway() : new StripeGateway();

// Step 3 — ramp the flag 1% → 10% → 100%, watching metrics
// Step 4 — delete StripeGateway and the flag
```

**Characterisation test for untested legacy code:**
```ts
// We don't know what this function "should" do — we lock in what it *does*.
it("characterises computePrice for golden inputs", () => {
  expect(computePrice({ sku: "A", qty: 3, customer: "vip" })).toBe(270);
  expect(computePrice({ sku: "B", qty: 1, customer: "new" })).toBe(100);
  // 20 more cases covering branches
});
```

## Architecture Guidance

Use refactoring to drive the code *towards* a target architecture (see `clean-architecture`), not away from one at random. Each refactor should shorten the distance between today's code and the target. Keep a "refactor journal" in the repo listing known smells so the team refactors opportunistically when passing through an area (the Boy Scout Rule).

## Performance Considerations

Refactors are usually performance-neutral. If a refactor regresses performance, measure (see `performance-optimization`) before assuming it's the refactor's fault — often an unrelated regression coincided. Keep a benchmark suite for hot paths so you can catch real regressions early.


## ⚠️ Always Research Latest Information

Before applying this skill, verify current information online: framework versions, library APIs, AI model capabilities, prices, regulations, security advisories. Training data is stale. Use WebFetch, WebSearch, `npm view <package>`, or `pip show <package>` to confirm. This skill is a guide — the internet is the source of truth for anything that changes. (See Rule 17 in `~/.claude/rules/`.)

## References

- Related skills: `testing-strategy`, `tdd-workflow`, `clean-architecture`
- *Refactoring* (2nd ed) — Martin Fowler
- *Working Effectively with Legacy Code* — Michael Feathers
- Martin Fowler — "StranglerFigApplication" and "BranchByAbstraction" articles
