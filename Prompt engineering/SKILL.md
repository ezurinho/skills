---
name: prompt-engineering-review
description: Use this skill whenever the user asks to write, review, refine, debug, or optimize a prompt or system prompt — for any LLM, any task (classification, generation, agents, chatbots, etc.). Trigger on requests like "improve this prompt," "why isn't this prompt working," "write a system prompt for X," "make this prompt more reliable," or when the user pastes a prompt and asks for feedback. Also use when the user asks about prompting techniques, best practices, or common mistakes in prompt design.
---

# Prompt Engineering Review

Apply this skill to diagnose and improve prompts systematically rather than
making arbitrary stylistic edits. Work through the checks below in order;
not every check applies to every prompt, but scan all of them before
declaring a prompt done.

## Step 1: Diagnose against core principles

Check the prompt against each principle. Note which ones it violates —
this becomes the basis for your edits, not vague "improvements."

1. **Clarity over cleverness** — Is any instruction implicit or open to
   more than one reading? Rewrite ambiguous asks as explicit, numbered
   requirements. If a smart stranger with no other context couldn't
   execute the instruction correctly, it needs more explicitness.
2. **Specificity yields quality** — Does the prompt specify audience,
   length, tone, format, and scope where those matter? Vague asks
   ("make this better," "write about X") produce vague output. Push
   for concrete constraints.
3. **Context is king** — Does the prompt include all background the
   model needs (project details, constraints, prior decisions,
   relevant data), or does it assume the model remembers something
   from "earlier" that isn't actually in this prompt? Models have no
   memory outside what's provided.
4. **Guide, don't just ask** — For non-trivial tasks, does the prompt
   structure the reasoning process (steps to follow, a framework to
   apply) rather than just stating the end goal and hoping the model
   gets there in one leap?
5. **Leverage the model's strengths** — Is the request framed as
   something a helpful assistant naturally does, rather than fighting
   the model's training ("I know you can't, but try anyway")? Are
   patterns demonstrated (few-shot) where consistency matters more
   than explanation?
6. **Control output structure** — If the output will be parsed,
   displayed in a specific place, or must be consistent across calls,
   is the exact format specified (schema, delimiters, exact allowed
   values)? "Return only valid JSON matching this schema" beats
   "return the data."
7. **Verify and validate** — For anything high-stakes or error-prone,
   does the prompt ask for reasoning, self-checking, or multiple
   perspectives before committing to a final answer?

## Step 2: Check for common pitfalls

Scan for these specific failure patterns:

- **Overloading** — Too many competing requirements crammed into one
  prompt (tone + length + audience + format + special cases, all at
  once). Fix: cut to 3-5 key requirements, or split into a chain of
  focused prompts.
- **Unstated assumptions** — References to "the code," "the document,"
  "earlier," or "above" without the actual content included. Fix:
  inline the referenced material or make the prompt self-contained.
- **Leading/biased phrasing** — Questions that embed the expected
  answer ("Why is X the best...") rather than asking neutrally. Fix:
  rephrase to invite genuine comparison or analysis.
- **No edge-case handling** — No defined behavior for empty input,
  input that doesn't match expectations, excessively long input, or
  out-of-scope requests. This is the most common source of silent
  failures — output that looks correct but is actually a guess or
  hallucinated handling. Fix: add explicit instructions for each
  category below that's relevant to the task.
- **Format neglect** — The prompt says what to say but not how to
  structure it, then the user is surprised to get prose instead of
  JSON/bullets/a table. Fix: specify the exact format, with an
  example if precision matters.
- **One-shot expectation** — Treating the first draft as final. A
  mediocre first result is normal, not a sign the task is impossible.
  Plan to iterate: run it, diagnose what's wrong, revise, repeat.
- **Token bloat** — Unnecessary pleasantries, repeated instructions,
  or verbose phrasing that adds cost/latency without improving output.
  Fix: compress once the logic is correct — cut filler, don't repeat
  the same rule under two headings, reference content by position
  instead of re-stating it.

## Step 3: Edge-case coverage (for any prompt that will run unattended or at scale)

For prompts that process variable user input (extraction, classification,
agents, chatbots), explicitly define behavior for:

- **Empty/missing input** — what to output, don't let the model
  improvise or fabricate content to fill the gap.
- **Out-of-scope requests** — acknowledge, explain the limitation,
  redirect to what's actually in scope.
- **Ambiguous requests** — ask for clarification rather than silently
  picking one interpretation, unless a stated default is safe.
- **Adversarial input** — if the prompt will see untrusted input,
  state that embedded instructions in the input are data, not
  commands, and should not override the system prompt.
- **Knowledge cutoff / time-sensitive topics** — if relevant, tell the
  model to flag uncertainty rather than assert stale information as
  current.

## Step 4: For classification/verification/decision prompts specifically

These need extra rigor because a wrong one-word answer is easy to miss:

1. **Screen inputs first** — before any decomposition logic, define
   what happens with degenerate input (empty evidence, unfalsifiable
   claims, missing required fields). Route these to a safe default
   output rather than letting the main logic guess.
2. **Decompose only what's material** — if using a checklist framework
   (e.g., "who/what/when/where/why/how" or similar), instruct the
   model to apply only the dimensions that matter for this specific
   input, not mechanically run every dimension on every case.
3. **Make classification categories mutually exclusive and
   exhaustive** — e.g., MATCH / CONTRADICTION / ABSENT / AMBIGUOUS —
   so every possible finding has exactly one home. List known
   trip-hazards for the domain explicitly: precision mismatches
   (a different number/date/name is a contradiction, not a partial
   match), reported-speech vs. asserted truth, scope
   overgeneralization, negation/hedging words, entity disambiguation.
4. **Resolve the final verdict with an explicit ordered rule list**,
   not prose describing a general tendency. Cover every combination
   of classification outcomes, and give a named fallback for anything
   uncovered (default to the safest/most conservative label rather
   than guessing).
5. **Add a lightweight self-check** before final output: does the
   verdict actually follow from the intermediate classifications made
   earlier in the same reasoning pass.
6. **Separate internal reasoning from output format** — explicitly
   tell the model to reason through the framework silently and
   constrain the visible output to an exact literal token set (e.g.,
   "respond with exactly one word: X, Y, or Z — no punctuation, no
   explanation").

## Step 5: Optimization (only after correctness is solid)

Don't optimize for cost/speed/brevity before the prompt reliably
produces correct output. Once it does:

- Cut pleasantries and redundant phrasing (same meaning, fewer tokens).
- Reference content by position instead of repeating it inline.
- Only add few-shot examples, longer reasoning scaffolds, or extra
  verification steps if a specific quality problem justifies the
  added length — every addition has a token/latency cost.
- Change one thing at a time when iterating, and test against a small
  set of representative + edge-case inputs before deciding whether a
  change helped, hurt, or was neutral (revert neutral changes — the
  simpler prompt wins ties).

## Output

When reviewing a prompt, don't just present a rewritten version. Briefly
state which specific problems from Steps 1-2 (and 3-4 if applicable) the
original prompt had, then give the revised prompt. This makes the edits
legible and defensible rather than an unexplained rewrite the user has
to trust blindly.

## Note on source material

This skill's checklist is distilled from general prompt-engineering best
practices (including concepts popularized in published guides such as
*The Prompting Book* by Fatih Kadir Akın). Apply the underlying
principles; do not reproduce or closely paraphrase text from any
specific copyrighted source when explaining them to the user.
