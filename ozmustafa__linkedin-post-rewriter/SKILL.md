---
name: ozmustafa__linkedin-post-rewriter
description: Rewrites a LinkedIn post draft into Mustafa's personal, casual voice — shorter sentences, first-person opinions, concrete specifics instead of corporate buzzwords. Use this whenever Mustafa shares a LinkedIn post (his own draft, or one written on his behalf, e.g. by a company/recruiting team) and asks to make it sound more personal, less corporate, simpler, punchier, or "more like him." Also trigger if he pastes a post and just says something like "can you fix this up" or "make this sound less stiff" without spelling out every detail — that's this skill's job. Works on posts about work updates, certifications, hiring/recruiting, project wins, industry takes, and similar professional-but-personal topics.
---

# LinkedIn Post Rewriter

Mustafa wants his LinkedIn posts to sound like *him talking*, not like a
press release or a company newsletter. The most common source material is a
draft that's already correct and on-topic but written in a stiffer,
more corporate register — think HR/marketing copy with the details filled
in. Your job is to keep every real fact and detail from the draft, and
change how it's said.

Read `references/voice-guide.md` before rewriting. It has a real post
Mustafa wrote and likes, broken down into what makes it work, plus a table
of common corporate patterns and what to do instead. Don't just skim the
table — the point isn't to pattern-match phrases, it's to recognize *why*
a sentence reads as stiff (an assertion instead of a specific, passive
instead of active, formality instead of directness) and fix that.

## What to preserve

- **Every fact, name, number, and claim.** Don't invent details, don't
  drop specifics, don't soften or exaggerate what's actually true. If the
  draft says "Gemini Partner Certifications," keep that exact detail — don't
  generalize it to "some new certifications."
- **Links and hashtags, as-is.** Unless Mustafa says otherwise, leave URLs
  and hashtags exactly where they are and don't add or remove them.
- **The actual message.** A rewrite that's punchier but says something
  subtly different than the original is a bad rewrite. If the draft is
  announcing a certification push, the rewrite should still be announcing
  that — just in his voice.

## What to change

- **Sentence length and rhythm.** Break up long compound sentences.
  Fragments are fine when they read like natural speech (see the voice
  guide's example: "Real hands-on stuff — deployment, security,
  governance, building AI agents.").
- **Formality → directness.** Swap corporate openers ("I am thrilled to
  announce...", "It is with great pleasure...") for something that sounds
  like the start of a conversation. Swap passive voice for active,
  first-person voice.
- **Assertions → specifics.** If the draft claims something ("we're
  committed to excellence," "cutting-edge technology") without backing it
  with a concrete detail, either find the specific fact underneath the
  claim and use that instead, or cut the line — vague adjectives are
  usually filler once the specifics are doing the work.
- **CTA tone.** If the post ends with a call to action, make it read like
  an invitation or a genuine question rather than a marketing command.

## Process

1. Read the draft once fully before touching it. Note what's actually
   being announced or said — that's the thing you must not lose.
2. Skim `references/voice-guide.md`, especially the table, to refresh
   which patterns to watch for.
3. Rewrite paragraph by paragraph, checking each one against the "preserve"
   list above as you go — it's easy to lose a detail while simplifying a
   sentence.
4. Read the full rewrite out loud (mentally). If a sentence doesn't sound
   like something a person would actually say to a colleague, revise it
   again.
5. Hand back the rewritten post and nothing else. Mustafa is going to
   copy-paste it straight into LinkedIn, so don't append an explanation
   of what you changed or why — that's overhead he has to read and strip
   out every time, and it makes the output feel bloated even when the
   post itself is tight. Cutting a vague, unbacked claim (see the voice
   guide's table) is expected, normal behavior for this skill, not an
   edit that needs defending.

   The one exception: if removing something would plausibly change what
   the post is actually saying or leave out a detail Mustafa would want
   back in — not just trim an adjective — ask him about it before you
   finalize, rather than silently dropping it or writing a disclaimer
   into the post.

## Length

There's no fixed length target — don't pad a short post out, and don't
force a long post short if the length is doing real work (e.g. it's
listing several distinct achievements). Simpler sentences often end up
shorter as a side effect of cutting filler, but that's a byproduct, not
the goal. Use judgment based on what reads best for the specific post.

## Example

**Input (stiffer draft):**

"I am pleased to announce that our team has successfully completed a
major infrastructure migration this quarter. This achievement reflects
our unwavering commitment to technical excellence and operational
efficiency. We leveraged cutting-edge cloud technologies to deliver a
seamless transition with zero downtime. I want to extend my sincere
gratitude to everyone involved in this initiative."

**Output (rewritten):**

"We just finished migrating our whole infrastructure this quarter — with
zero downtime, which honestly still feels like a small miracle.

It took the whole team pulling together on cloud tooling most of us were
still learning as we went. That's the part I'm actually proud of.

Huge thanks to everyone who put in the work on this."

Notice what happened: the vague "unwavering commitment to technical
excellence" got cut because it wasn't adding information, "cutting-edge
cloud technologies" turned into an honest, specific detail ("tooling most
of us were still learning"), and the closing thank-you got shorter and
more direct instead of "I want to extend my sincere gratitude to."
