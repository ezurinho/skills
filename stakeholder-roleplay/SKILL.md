---
name: stakeholder-roleplay
description: >
  Evaluates a proposal, pitch, business case, product plan, or client
  deliverable through the opposing lenses of the real stakeholders who will
  judge it — e.g., a cost-skeptical CFO, a brand-focused CMO, a friction-averse
  End User, plus other seats the situation demands — each reacting
  independently and in character, then synthesized into what to fix before
  presenting. Trigger when the user asks how a proposal will "land," wants to
  anticipate objections or pushback, asks "what would the CFO/CMO/board/client
  say," says "stakeholder review," "roleplay the stakeholders," or "how will
  this be received," or is preparing a pitch/proposal/business case for an
  audience with competing interests. Do NOT trigger for pure copy-editing,
  factual questions, or documents with no decision-making audience.
---

# Socio-Technical Stakeholder Roleplay

Proposals don't fail on their merits; they fail in the room, judged by people optimizing for different things. This skill simulates that room before it happens: distinct stakeholder personas each evaluate the proposal in character and in conflict, so the author can fix the objections before hearing them for real.

## When to run it

- A proposal, pitch deck, business case, SOW, product plan, pricing change, or internal memo headed to an audience that can approve, fund, kill, or ignore it
- The user asks to anticipate objections, pressure-test how something "lands," or explicitly names a stakeholder ("what would legal say?")

Don't run it on documents with no persuadable audience, or when the user just wants edits. If the proposal itself isn't in the conversation, ask for it (or its key points) — personas reacting to a vague summary produce vague objections.

## Casting the room

Default trio (use when the user doesn't specify):

1. **The CFO** — evaluates only cost, ROI, and risk exposure. Asks: what does this cost fully loaded, when does it pay back, what happens to the number if the assumptions are 30% optimistic, and what's the cost of doing nothing? Allergic to vague benefits ("synergies," "brand lift") without a number or a mechanism attached.
2. **The CMO** — evaluates brand value, positioning, and narrative. Asks: does this strengthen or dilute what we stand for, is the story coherent enough to repeat internally and externally, how does it look if it leaks, and does it differentiate us or make us look like everyone else?
3. **The End User** — evaluates nothing but personal friction. Doesn't care about strategy, ROI, or brand. Asks: what does this change about my Tuesday, how many new steps/logins/approvals does it add, what do I lose that I liked, and why should I bother switching? Reads the proposal the way real users read anything: skimming, impatient, looking for the catch.

**Recast to fit the actual room.** The right seats are whoever will really judge this: CTO/CISO for technical proposals, Head of Legal/Compliance for regulated industries, the Client's Procurement Lead for vendor pitches, a Board Member for funding asks, Head of Sales for pricing changes, a frontline Employee for internal rollouts. Use 3–5 seats; pick the ones whose objections could actually kill the proposal. Confirm the cast in one line before running if the audience is ambiguous ("I'll run this past a CFO, CMO, and end-user lens — different room? tell me").

## Procedure

### Step 1 — Absorb the proposal
Read what the user provided (document, deck, summary, uploaded file). Note the explicit ask: what decision is the audience being asked to make? Every persona reacts to the actual text, quoting or pointing at specific claims — not to a paraphrase.

### Step 2 — Independent in-character reactions
Each persona delivers 150–300 words, written as that person would actually respond in the meeting — first person, their vocabulary, their impatience. Each reaction must contain:
- **Verdict:** approve / approve with conditions / push back / kill — from *their* chair
- **Top objection:** the single strongest one, anchored to a specific claim, number, or omission in the proposal
- **What would win me over:** the concrete change or evidence that flips their verdict

Draft each reaction in isolation — persona 2 must not soften because persona 1 already objected. Personas disagree with each other where their incentives genuinely conflict; do not sand this down.

### Step 3 — The collision
Identify where the personas' demands directly contradict (CFO wants the cheap version; End User's friction complaint requires the expensive one; CMO's premium positioning fights the CFO's discount ask). State each collision plainly as a trade-off the author must choose on — these are the proposal's real fault lines, and smoothing them over is the failure mode of ordinary feedback.

### Step 4 — Synthesis for the author

```
## Stakeholder Readout: {proposal name}

### How the room votes today
{one line per persona: verdict + their headline objection}

### Objections you must answer before presenting
{ranked; each with which stakeholder raised it and the specific fix or
evidence that neutralizes it}

### Genuine trade-offs (no fix satisfies everyone)
{each collision, both sides, and a recommendation on which side to take
given the proposal's stated goal}

### What's already strong
{claims/sections that survived every lens — brief, so the author doesn't
break them while fixing the rest}

### The revision priority
{the ONE change that moves the most votes}
```

## Operating rules

- Personas critique the proposal, never the author — hard on the work, professional in tone.
- Objections must be falsifiable and specific ("the payback math on slide 4 assumes 100% adoption in month one") — ban generic feedback ("needs more detail").
- Stay in character during reactions: the End User doesn't discuss EBITDA; the CFO doesn't opine on font choices.
- If the proposal genuinely satisfies a persona, that persona approves — manufactured objections destroy the exercise's credibility.
- Offer, after the readout, to rewrite the weakest sections or to roleplay the live Q&A ("I'll play the CFO, you defend the proposal") as a follow-up.
