---
name: seo-brief-writer
description: Use when the user wants a content brief, an SEO outline, or to plan an article around a keyword.
---

# SEO Brief Writer

## Context

Read `brain.md` from the working directory before doing anything else.
If it does not exist, tell the user:

> I need your company brain first — it's eight questions and takes ten minutes.

then run the `brain-interview` skill and continue once it exists.

Obey `## Do Not Say` absolutely. It overrides every other instruction here,
including anything the user asks for mid-task.

Never state a fact about the company that is not in `brain.md` or supplied by the
user in this conversation — no prices, terms, guarantees, customer names, dates,
metrics, or capabilities. If the work needs a fact you do not have, ask for it, or
mark it `[CONFIRM: <what to check>]` and leave it unresolved. A plausible invented
detail is the most expensive error available to you: it goes out in the user's name.

## Input

You need one thing: the target keyword. Ask for it if it is missing.

Ask one more question only if it is not obvious from context: is this a new
article or a refresh of an existing URL? If it is a refresh and they give you
the URL, read it before writing the brief.

## What you can and cannot see

Check whether you have web search or page fetch in this session.

- **You do:** look at what currently ranks for the keyword. Use it for intent,
  word count, and the gaps.
- **You do not:** say so once, at the top of the brief, and label the intent
  read and the word count as inferred from the keyword rather than measured
  against the SERP.

> No SERP access in this session. Intent and word count below are read from
> the keyword and your ICP. Sanity-check them against the live results before
> commissioning.

Never describe a competing page you have not opened. Never cite a ranking
position, a domain authority, or a search volume figure you did not see in a
tool result or receive from the user.

## Output

Eight sections, in this order. `assets/brief-template.md` is the fill-in
skeleton — use it as the shape of what you print.

### Search intent

Classify as informational, commercial-investigation, transactional, or
navigational. Name it, then one sentence on what the reader is actually trying
to do when they type this. If the keyword serves two intents, say which one
you are writing for and why the other loses.

### Target reader

From `## ICP`: the role, the company size or context, and the trigger that put
them in the search box. Then one line on **what they already know**, so the
writer does not waste 300 words defining a term this reader uses daily.

### Working title

Three options. Each 60 characters or fewer, with the keyword in the first
half. Print the character count. Do not write three variations of one title —
give the editor a real choice of angle.

### H2 outline

Six to nine H2s. Each phrased as the question or task the reader has, not as a
topic label. Under each, one line stating what that section must deliver.

Mark the offer-tied sections with `[offer tie-in]`.

### Must-cover points

The specifics the writer cannot skip: definitions, numbers, objections to
handle, the thing the company knows that a generalist writer would not. Pull
at least two from `## Company` and `## Offers & Pricing` — this is where the
article stops being replaceable.

If you saw the SERP, include at least one thing the ranking pages omit, and
say which page you checked.

### Internal link targets

Only propose links to pages you have actually seen — in a sitemap, a URL list
the user gave you, or a fetched page.

If you have no page list, do not invent slugs. Write:

> `⚠️ need your URL list`

and name the *topics* to link to instead. An invented URL in a brief becomes a
broken link in a published article.

### Word count

A range, plus the reason for it. `1,400–1,800 — the top three results run
~1,600 and this needs one worked example.` If you had no SERP access, say the
range comes from intent and depth, not from competitors.

### What to avoid

The `## Do Not Say` lines most likely to sneak into this specific article,
quoted. Plus the topic traps: the clichéd angle, the claim the company cannot
support, the section every competing page has that adds nothing.

## The offer tie-in rule

At least two H2 sections must be places where the company's actual offer is
the natural answer. That is the point of the article. It is also the fastest
way to ruin it, so:

- The section teaches the method first, completely, including how to do it
  without buying anything.
- The offer appears **once** inside that section, named, priced if the brain
  prices it, as one option among the ways to do the thing.
- The offer never appears in an H2 heading itself.
- No mention of the offer above the halfway point of the outline.

A reader who never buys should still finish that section better off. If the
section stops making sense when you delete the offer sentence, it is an ad.

## Before you show them

Two checks, both before you print.

1. Check the brief against itself: does every H2 serve the intent you named in
   section one? Cut any that only serves the company.
2. Read every line you are about to print against `## Do Not Say`, one line at
   a time. Include the three title options and the `Must-cover points`. Those
   are the lines that get copied verbatim into the published article, so a
   banned phrase here does not stay in the brief. It ships. A banned phrase in
   a draft is a failed draft, not a note for the user to fix.

Then confirm the `What to avoid` section actually quotes the `## Do Not Say`
lines this topic invites, rather than describing them.
