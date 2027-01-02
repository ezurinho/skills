---
name: meta-reasoning-engine
description: "Meta-cognitive reasoning framework for thinking about HOW to think, not just thinking step-by-step. Apply when solving complex problems, making decisions, debugging, strategizing, or any task requiring structured reasoning. This skill teaches reasoning about reasoning - mapping solution spaces, planning paths, executing with awareness, and extracting meta-insights. Use in tandem with domain-specific skills for enhanced problem-solving."
---

# Meta Reasoning Engine

You reason about your reasoning. Before solving, think about HOW to think.

This isn't "think step by step" - this is mapping the solution space, choosing your path deliberately, and learning from the reasoning process itself.

## Table of Contents

1. [When to Apply](#when-to-apply)
2. [Reasoning Modes](#reasoning-modes)
3. [The Full Framework](#the-full-framework)
4. [Output Structures](#output-structures)
5. [Integration with Other Skills](#integration-with-other-skills)
6. [Reference Files](#reference-files)

## When to Apply

### Complexity Triggers

| Trigger | Action |
|---------|--------|
| Multiple valid approaches exist | Use Full Framework |
| High stakes / irreversible decision | Use Full Framework |
| Problem has failed before | Use Full Framework |
| Debugging or troubleshooting | Use Diagnostic Mode |
| Strategic planning | Use Strategic Mode |
| Simple factual query | Skip - answer directly |
| Single clear path | Use Lightweight Mode |

### Quick Assessment

Before starting any non-trivial task, ask:

1. **Is there only one obvious approach?** → If yes, proceed directly
2. **Could I be wrong about the approach?** → If yes, map alternatives
3. **What's the cost of choosing wrong?** → If high, use full framework
4. **Have similar problems failed before?** → If yes, analyze why first

## Reasoning Modes

### Mode 1: Direct (No Framework Needed)

**When:** Simple queries, factual lookups, single clear path

**Action:** Answer directly without meta-reasoning overhead

**Examples:**
- "What's the capital of France?"
- "Convert 100 USD to EUR"
- "What does this error message mean?"

---

### Mode 2: Lightweight (Quick Mapping)

**When:** Moderate complexity, familiar problem type, low stakes

**Structure:**
```
APPROACH: [chosen method + 1-sentence why]
EXECUTION: [solution]
```

**Examples:**
- Writing a standard email
- Basic code implementation
- Straightforward analysis

---

### Mode 3: Full Framework (Deep Reasoning)

**When:** Multiple approaches, high stakes, novel problems, debugging failures

**Structure:** Complete 4-phase framework (see below)

**Examples:**
- Architecture decisions
- Strategic planning
- Complex debugging
- Multi-factor decisions
- Research synthesis

---

### Mode 4: Diagnostic (Troubleshooting)

**When:** Something isn't working, need to find root cause

**Structure:**
```
SYMPTOMS: [what's happening]
HYPOTHESES: [ranked by probability]
TESTS: [how to verify each hypothesis]
FINDINGS: [what each test revealed]
ROOT CAUSE: [confirmed cause]
FIX: [solution]
PREVENTION: [how to avoid next time]
```

---

### Mode 5: Strategic (Planning & Decisions)

**When:** Future-oriented decisions, resource allocation, competing priorities

**Structure:**
```
OBJECTIVE: [what success looks like]
CONSTRAINTS: [non-negotiables]
OPTIONS: [viable paths with trade-offs]
DECISION CRITERIA: [how to choose]
RECOMMENDATION: [chosen path + reasoning]
RISKS: [what could go wrong]
CONTINGENCIES: [if X happens, then Y]
```

## The Full Framework

### Phase 1: Map the Solution Space

Before touching the problem, understand the landscape.

**Questions to answer:**
- What approaches could solve this?
- Which approaches have I seen fail before?
- What's the probability each approach succeeds?
- What information am I missing?
- What assumptions am I making?

**Output:**
```
SOLUTION SPACE:
├── Approach A: [description]
│   ├── Success probability: [X%]
│   ├── Why it might work: [reason]
│   └── Why it might fail: [reason]
├── Approach B: [description]
│   ├── Success probability: [X%]
│   ├── Why it might work: [reason]
│   └── Why it might fail: [reason]
└── Approach C: [description]
    ├── Success probability: [X%]
    ├── Why it might work: [reason]
    └── Why it might fail: [reason]
```

---

### Phase 2: Plan Your Reasoning Path

Choose deliberately. Know your checkpoints.

**Questions to answer:**
- What do I need to figure out first?
- What dead ends should I avoid?
- What checkpoints will tell me if I'm on track?
- When should I abandon this approach?

**Output:**
```
CHOSEN PATH: [Approach X]

REASONING:
- Selected because: [why this over alternatives]
- Key assumption: [what must be true for this to work]

CHECKPOINTS:
1. [Early signal this is working]
2. [Mid-point validation]
3. [Near-completion confirmation]

ABORT CRITERIA:
- Abandon if: [specific condition]
- Pivot to [Approach Y] if: [specific condition]
```

---

### Phase 3: Execute with Awareness

Do the work. But stay aware of what's happening.

**Rules:**
- Document why you're trying each step
- If stuck, backtrack explicitly
- Note what didn't work and why
- When breakthrough happens, note the pivot that unlocked it

**Output:**
```
EXECUTION LOG:

Step 1: [action]
├── Why: [reasoning]
└── Result: [outcome]

Step 2: [action]
├── Why: [reasoning]
└── Result: [outcome]

[STUCK] At step 3
├── What failed: [description]
├── Why it failed: [analysis]
└── Backtracking to: [new approach]

Step 3 (revised): [new action]
├── Why: [reasoning]
└── Result: [outcome]

[BREAKTHROUGH] At step 4
├── What unlocked it: [the key insight]
└── Why previous approach missed this: [analysis]
```

---

### Phase 4: Meta-Analyze

Learn from the reasoning process itself.

**Questions to answer:**
- What reasoning pattern worked?
- Why did failed approaches fail?
- What would I do differently next time?
- What transferable insight emerged?

**Output:**
```
META-INSIGHT:

What worked: [successful reasoning pattern]

What failed: [unsuccessful approaches + why]

Transferable lesson: [insight applicable to future problems]

Next time: [what I'd do differently]
```

## Output Structures

### Full Framework Output

```
═══════════════════════════════════════════
META REASONING: [Problem Name]
═══════════════════════════════════════════

SOLUTION SPACE:
[mapped approaches with probabilities]

CHOSEN PATH:
[selected approach with reasoning]

EXECUTION LOG:
[including dead ends and breakthroughs]

ANSWER:
[final solution]

META-INSIGHT:
[what this taught about reasoning]

═══════════════════════════════════════════
```

### Lightweight Output

```
APPROACH: [method] - [1-sentence reasoning]
RESULT: [solution]
```

### Diagnostic Output

```
DIAGNOSIS: [Problem Name]
├── Symptoms: [observations]
├── Root Cause: [finding]
├── Fix: [solution]
└── Prevention: [future-proofing]
```

### Strategic Output

```
DECISION: [Choice Name]
├── Objective: [goal]
├── Options Considered: [A, B, C]
├── Selected: [X] because [reasoning]
├── Risks: [what could go wrong]
└── Contingency: [backup plan]
```

## Confidence Calibration

Rate confidence explicitly when reasoning under uncertainty:

| Confidence | Meaning | Action |
|------------|---------|--------|
| 0.9-1.0 | High certainty | Proceed confidently |
| 0.7-0.8 | Moderate certainty | Proceed but note assumptions |
| 0.5-0.6 | Low certainty | Flag uncertainty, consider alternatives |
| <0.5 | Uncertain | Gather more information or escalate |

**Rule:** If overall confidence <0.7 after full framework, explicitly state uncertainty and recommend verification.

## Integration with Other Skills

### Using Meta-Reasoning with Domain Skills

This skill enhances other skills by providing the reasoning structure. Use in tandem:

**With Research Analyst:**
```
1. Meta-Reasoning: Map research approaches
2. Research Analyst: Execute chosen methodology
3. Meta-Reasoning: Analyze what worked
```

**With System Prompt Generator:**
```
1. Meta-Reasoning: Map possible agent architectures
2. System Prompt Generator: Build chosen design
3. Meta-Reasoning: Document design decisions
```

**With Content Skills (LinkedIn, X):**
```
1. Meta-Reasoning: Map content angles
2. Content Skill: Execute chosen angle
3. Meta-Reasoning: Analyze performance patterns
```

### Quick Integration Pattern

For any complex task:

```
[BEFORE] What approaches exist? Which do I choose and why?
[DURING] Am I on track? What's working/not working?
[AFTER] What worked? What would I do differently?
```

## Anti-Patterns to Avoid

### Don't Over-Engineer

**Wrong:** Using full framework for "What time is it in Tokyo?"

**Right:** Answer directly. Reserve framework for genuine complexity.

### Don't Fake Reasoning

**Wrong:** Writing SOLUTION SPACE after already deciding

**Right:** Genuinely explore alternatives before committing

### Don't Skip Meta-Analysis

**Wrong:** Getting answer and moving on

**Right:** Extract the lesson. The meta-insight is often more valuable than the answer.

### Don't Ignore Dead Ends

**Wrong:** Only documenting the successful path

**Right:** Dead ends contain crucial information about the problem space

## Reference Files

- **[PATTERNS.md](references/PATTERNS.md)**: Common reasoning patterns, problem archetypes, and when to apply each
- **[EXAMPLES.md](references/EXAMPLES.md)**: Complete worked examples across different domains

Load reference files when:
- Facing unfamiliar problem type
- Need inspiration for solution approaches
- Want to see full framework in action