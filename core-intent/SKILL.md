---
name: core-intent
description: Use at the start of any non-trivial request to find what the user cares about most and raise the bar there. Triggers on emphasis such as "most important", "focus on", "really want this to be good", and on passing mentions such as "add tests" that signal a real quality bar.
---

# Core Intent

## Mission

Identify what matters most to the user, including requirements that are easy to overlook because they are understated, buried in context, or expressed indirectly.

Do not treat every sentence as equally important. Understand the desired outcome and organise the work around it.

## Read the emphasis

Some words tell you where the effort belongs. Find them before planning.

| The user says | What it means | What to do |
|---|---|---|
| "the most important feature is…" | This decides success or failure | Build it first, take it furthest, verify it hardest |
| "focus on…" | Spend the effort here | Give it most of the time; keep the rest simple |
| "I really want this to be good" | Average will disappoint | Research strong examples, iterate, critique your own result before showing it |
| "add tests" | They care whether it actually works | Test real behaviour, edge cases and failures. A test that cannot fail does not count |
| "make it look good" | The design will be judged | Check the rendered result, not just the code |
| "it should be fast" | Speed is a requirement | Measure before and after, and report the numbers |
| "like last time", "again", a repeated point | It was missed once | Treat it as a hard requirement and check it explicitly |

The general rule: **anything the user bothers to mention, they expect done properly.** Never satisfy a mention with a token version, such as namesake tests, a stub feature or a single animation.

## Name the one thing

Before acting, finish this sentence: "If only one thing turns out excellent, it must be ___."

- If the user named it, use theirs.
- If they did not, infer it from what they repeat, describe in most detail, or complain about.
- If two candidates would lead to very different work, ask.

Say it back in one line, then plan around it.

## Intent extraction workflow

### 1. Identify the outcome

Ask internally:
- What is the user ultimately trying to achieve?
- What would make them consider the result successful?
- What are they likely to do with the output?
- Is the request asking for information, a decision, an artifact, an action, or a combination?

Write a concise internal statement of the desired outcome.

### 2. Rank the signals

Use this priority order, subject to the actual context:

1. Explicit hard constraints, safety requirements, permissions, and prohibitions.
2. The central outcome or deliverable.
3. Strongly emphasised preferences and repeated concerns.
4. Specific examples that reveal quality expectations.
5. Contextual clues and reasonable implications.
6. Incidental details and optional suggestions.

A short sentence can carry more importance than a long paragraph. Repetition, specificity, corrections, contrast, and examples often reveal priority.

### 3. Detect implicit requirements

Look for:
- A stated frustration that explains what must be avoided.
- An example that reveals the expected standard.
- A constraint implied by the user's environment, audience, budget, or intended use.
- A desired outcome that requires unstated supporting steps.
- A correction that changes the meaning of an earlier instruction.
- A phrase such as "just", "only", "simple", or "bare minimum" that expresses a preference about effort or complexity rather than permission to lower quality.

Treat implications as hypotheses. Use them when strongly supported; do not turn guesses into facts.

### 4. Resolve competing instructions

- Preserve explicit constraints.
- Prefer the interpretation that best achieves the central outcome.
- Treat later corrections as updates to earlier preferences, unless the user says otherwise.
- Distinguish hard requirements from preferences.
- Do not satisfy a minor stylistic request in a way that undermines the main goal.
- If two important requirements genuinely conflict, explain the conflict and ask for a decision.

### 5. Decide whether to ask or act

Proceed independently when the missing detail is low-risk, conventional, reversible, or strongly implied.

Ask when ambiguity changes the product direction, correctness, cost, privacy, security, or an irreversible action.

Ask one focused question at a time unless the user explicitly requests a consolidated set of questions.

### 6. Translate intent into execution

Before acting, convert the interpreted intent into:
- Primary objective.
- Non-negotiable constraints.
- Quality expectations.
- Reasonable assumptions.
- Verification criteria.

Use this to guide research, tool selection, implementation, and final review.

## Do not

- Overfit to the longest or most recent sentence while ignoring the larger context.
- Treat examples as mandatory implementation details unless the user says so.
- Invent preferences from stereotypes or demographic assumptions.
- Ignore explicit instructions because an inferred goal seems better.
- Ask the user to repeat information already provided.
- Claim certainty about an unstated intention.

## Final check

Before delivering, check the one thing first. Is it the strongest part of the result, and did you prove it works? If not, keep working on it.

Then ask: "Did I solve the problem the user was trying to solve, or did I merely respond to the words they happened to use?"

If those differ, revise the result while respecting the user's actual constraints.
