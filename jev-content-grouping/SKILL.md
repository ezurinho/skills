---
name: jev-content-grouping
description: Use when assigning analytics content groups to pages, classifying pages by URL and title into a taxonomy such as news, reviews, guides, tools, landing, legal or other, or replacing a growing table of URL regular expressions that keeps drifting out of date. Load this before adding another regex to a content-group lookup table, and before building a content-performance report that needs a reliable group column.
metadata:
  group: analytics
  wave: 1
  requires: [jev-core, jev-python-batch, jev-eval]
---

# Grouping pages into content types

A content-performance report needs every page tagged with a group before
it can be useful: which pages are guides, which are reviews, which are
utility pages that should never appear in a performance table at all. The
obvious first build is a table of URL regular expressions, and it works
for a while. Then the site adds a new section, a CMS migration changes
the path structure, or an editor starts publishing guides under a
category that used to be reviews-only, and the table silently
misclassifies pages instead of failing loudly. Nobody notices until a
report's numbers look wrong, and by then the table has drifted for weeks.

This recipe replaces the growing table with 2 things: a short table of
rules for the pages a URL pattern genuinely settles, and Jev for
everything else. See [recipe.md](recipe.md) for the full state schema,
question set, thresholds and composition logic, and
[examples/classify_pages.py](examples/classify_pages.py) for a runnable
version built on `jev-python-batch`.

## Rules first, Jev second

A rule that matches wins outright. `path` under `/legal/`, or matching
one of a handful of other fixed patterns, never reaches the model: there
is no reason to spend a request on a page a URL pattern already answers
with certainty. Everything a rule does not catch is packed into batched
requests and classified by Jev's `group` and `is_utility` questions.

This is not "rules, with Jev as a fallback for the pages that break the
regex." It is the reverse emphasis: keep the rule table short and stop
adding to it. A path segment that reliably means one group across the
whole site earns a rule. A single page that a rule table keeps growing to
patch does not; let Jev classify it from its title and metadata instead.

## Changing the taxonomy

The default 7 groups live in `fixtures/questions.json`'s `group`
criteria. Add, remove or rename an option there, keep every option's
one-line description and contrasting example, and re-run `jev-eval`
against `fixtures/fixtures.jsonl` before shipping the change: a new or
reworded option can shift how the model reads a neighbouring option too,
which is exactly what the confusion table in the eval report is for.
Write new fixtures for any new option; 3 is the floor, more is better.

## The review bucket

A `group` answer below its 0.75 threshold is never written as the
model's best guess. It is written as `unclassified`, with a review flag
set, and left for a person to look at. A wrong group is worse than an
honest "we don't know": it looks exactly like a correct group in every
downstream report until someone happens to notice the numbers are off,
while `unclassified` is visibly incomplete from the first glance at the
data.

## Do not

- Let the model overrule a deterministic rule. A path under `/legal/`
  is `legal` because the rule table says so, not because Jev happened to
  agree; the composition order in `examples/classify_pages.py` never
  sends a rule-matched page to the model at all, so there is nothing for
  Jev to overrule even by accident.
- Back-fill a whole site's history before checking 30 fixtures pass at
  0.95. Classifying 50,000 historical pages against a question set that
  has not cleared the ship gate spends real money finding out, page by
  page, what a labelled fixture set would have told you for a few cents.
- Reuse a threshold tuned for `group` on `is_utility`, or the reverse.
  They are 2 independent questions with 2 independent thresholds in
  `fixtures/policy.json`.
- Skip straight to a `subgroup` question because the top-level taxonomy
  feels too coarse. See recipe.md's "Optional second round" section:
  most sites do not need it, and it doubles the fixture set to maintain.

## Related skills

- `jev-core` for the primitives and the state-shaping rules this
  question set follows.
- `jev-python-batch` for `pack`, `indexed_questions` and `unpack`, the
  functions `examples/classify_pages.py` builds on rather than
  reimplementing.
- `jev-eval` for the fixture contract, the accuracy report, and the 0.95
  ship gate this recipe's `fixtures/` clears.
