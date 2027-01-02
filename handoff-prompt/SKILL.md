---
name: handoff-prompt
description: Write a self-contained, one-click copyable handoff prompt for another AI or developer — implementation briefs, next-step prompts, standing rules, analysis requests. Use this whenever the user asks for "the next prompt", a brief for Codex or another agent, a prompt they can copy or save, or anything they'll paste into a different tool. Also use it when handing off work at the end of a working session, even if they don't use the word "prompt".
---

# Handoff prompt

Write prompts that get handed to someone else — another AI, a developer, a contractor — and have to survive without you in the room.

The failure mode this guards against: a prompt that reads fine to the person who wrote it, then produces confident nonsense because the recipient filled gaps with invention. The fix is structural. State the evidence, state what's missing, constrain what conclusions are allowed, and make "I don't have enough to answer" a legitimate output.

## Delivery — always a copyable widget

Render the prompt inline in the chat as an interactive widget, in a card with a **Copy prompt** button. Always. This isn't a formatting preference — the prompt is often read on a tablet or a phone, where selecting several hundred lines of text by hand ranges from tedious to impossible. A copy button is the only reliable way to move it.

So: never write the prompt to a file, and never paste the full text as chat prose. A file means hunting through a folder on a device that may not have one; prose means a drag-select that will fail on touch.

Widget shape:

- Title and one-line subtitle, copy button top right, full prompt in a scrollable monospace block below (`max-height: 300px; overflow: auto`).
- The button copies `textContent` from the pre block and swaps to "Copied" for about two seconds.
- Give the button a comfortable tap target — it will be pressed with a thumb.
- On clipboard failure, select the entire prompt text programmatically (`Range` + `Selection`) and say "Selected — press and hold to copy." A failed copy on a touch device with no fallback leaves the user stranded.

Keep the chat response to a sentence or two: what the prompt covers, and anything the user has to decide before sending it. The widget is the deliverable.

## Structure

Use these sections in this order. Skip any that genuinely don't apply — an analysis request may have no guardrails worth stating — but don't skip **Evidence limits** or **Decision rules**. Those two carry most of the weight.

```
# [Task title]

[One or two lines: who the recipient is helping, what they're being asked to do,
 and what happens with the result.]

## Context
## Evidence
## Evidence limits
## Decision rules
## Task
## Output
## Guardrails
```

For standing-rules prompts — the kind pasted once at the start of a session rather than per task — swap Task and Output for the rules themselves, and keep everything else. The structure holds.

### Context

The situation, in plain language, including anything the recipient can't see. Define jargon on first use — assume competence, not shared history. If a decision was already made and isn't up for debate, say so here.

### Evidence

Facts, with their sources. File paths, line numbers, URLs, measured values, quoted copy. Every claim the recipient will reason from should be traceable to something they can check.

Prefer specifics over summaries. "12 pages have no meta description" is weaker than the list of pages. Vagueness is what makes recipients guess.

### Evidence limits

What you don't have, stated plainly. This is the section people skip and it's the one that prevents fabrication.

Name the specific gaps: data you couldn't access, values that are stale, things you inferred rather than verified. Then say what to do about them — usually "inspect it directly if you can, otherwise label it unverified and never invent a value."

If a section of the prompt is a guess, label it a guess.

### Decision rules

The boundaries of a valid answer. This is where you stop the recipient reaching a conclusion the evidence doesn't support.

Typical shapes:

- The only valid conclusions are X, Y, or Z.
- Don't generalize one case to the whole set.
- Correlation A doesn't establish B.
- Preserve the existing decision unless verified evidence contradicts it.
- If the evidence is thin, say "insufficient evidence" rather than choosing.

Explain *why* each rule exists. A recipient who understands the reasoning applies it to cases you didn't anticipate; one following a rule blindly won't.

### Task

Numbered steps, in the order you want them done. Each step should be checkable — someone should be able to look at the result and say whether it happened.

Include effort estimates when the recipient needs to triage. Say explicitly what's out of scope; unstated scope gets filled in.

### Output

The exact shape of the deliverable. Files and their paths, sections, format. If there's a template, write it out.

Name the honest escape hatch here too — the phrasing to use when the work can't be completed as specified, so the recipient doesn't produce something hollow to satisfy the format.

### Guardrails

Actions not to take. Be specific about the destructive ones: don't deploy, don't commit, don't migrate, don't delete, don't email anyone. Say who holds final approval.

## Writing rules

**Every claim needs a source or a hedge.** If you can't cite it and won't label it uncertain, cut it.

**Explain the why.** Constraints with reasoning generalize; bare imperatives don't. Reserve emphatic phrasing for things that are genuinely dangerous — if everything is urgent, nothing reads as urgent.

**Write for someone competent who lacks your context.** Not a beginner, not a mind-reader.

**Self-contained.** No "as we discussed," no "the file from earlier," no pronouns pointing at the conversation it came from. If the prompt only works with you present, it isn't a handoff.

**Plain text inside the widget.** No markdown bold, no backticks around every identifier — it's going into another tool's input box, and decoration doesn't survive the trip.

## Example

A fragment showing what evidence limits and decision rules look like when they're doing real work:

```
## Evidence limits
This report contains page titles, URLs, and similarity scores. It does not
contain page copy or structured-data payloads. If you can open the URLs, verify
those directly. If you cannot, label them "Needs verification." Never write a
current value you haven't seen.

## Decision rules
The only valid recommendations are Consolidate, Differentiate, and Keep.
Similarity alone never justifies Consolidate — shared wording does not establish
shared purpose, and merging pages on that basis destroys work. Different items in
one group can carry different recommendations; do not apply one to the whole group.
Say "Insufficient evidence to recommend" when the evidence is thin.
```

Note what it's doing: naming the gap, saying what to do about it, bounding the conclusion space, explaining the cost of getting it wrong, and licensing a non-answer.
