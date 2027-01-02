---
name: jev-wp-ugc-moderation
description: "Use when moderating WordPress comments, forum posts, or user reviews: holding or approving comments automatically, or detecting promotional or abusive user-generated content before it publishes. Load this before writing a `pre_comment_approved` handler, before deciding whether to auto-delete a comment, or before building a review queue for flagged user content."
metadata:
  group: wordpress
  wave: 1
  requires: [jev-core, jev-wp-runtime, jev-eval]
---

# Moderating user-generated content on WordPress

A comment section without automated moderation either drowns a site in
spam and abuse, or drowns its moderators in a queue nobody can keep up
with. This recipe asks Jev 4 separate questions about 1 comment at a
time, one call, and turns the answers into a decision: trash, hold for a
person, approve automatically, or route straight to a support inbox. See
[recipe.md](recipe.md) for the full state schema, question wording,
thresholds and decision list, and
[examples/moderation-plugin.php](examples/moderation-plugin.php) for a
runnable version built on `jev-wp-runtime`'s `Jev_Client` and
`Jev_Questions`.

## The hook points

`examples/moderation-plugin.php` hooks WordPress's own
`pre_comment_approved` filter to decide a new comment's fate before it is
stored, and `comment_post`, moments later in the same request once the
comment has a real ID, to write the decision and every probability to
comment meta. This is a rare case where calling Jev synchronously, inside
the request that is saving the comment, is the right call rather than
the default `jev-wp-runtime` teaches: withholding publication until Jev
has answered is the entire point here, not a background enhancement to a
page that already rendered.

A forum plugin, or any content type that is not a WordPress comment,
needs 2 equivalent adapter points in place of these: a hook that runs
before its own post is stored and can still change its fate, and a
per-item meta store to attach the audit trail to. Neither the hook name
nor the meta API is specific to WordPress comments; only the 2 functions
this recipe calls are.

## Rate limits, cost and abuse

`pre_comment_approved` fires for every anonymous submission and makes a
real, billed call each time; nothing about the hook itself bounds how
often or how large that call is, and the client's own cache does not
help against a deliberate flood, since varying even 1 character produces
a fresh, billed cache miss. `examples/moderation-plugin.php` guards this
before the cache lookup and before any call to Jev: a length cap on the
comment text, a per-submitter throttle keyed by IP, and a site-wide
ceiling kept well under Jev's own 1200-requests-per-minute limit. See
recipe.md's "Rate limits, cost and abuse" section for the exact numbers
and the 1 honest limitation (the throttle is an approximate, not an
atomic, counter).

## The 4 questions, and why they are separate

**`kind`** (Choice: `spam`, `affiliate_promo`, `abuse`, `off_topic`,
`ok`), **`toxicity`** (Score, civil disagreement to targeted
harassment), **`mentions_banned`** (Noul), and **`wants_human`** (Noul)
each answer a question the other 3 cannot. `kind` alone cannot say
whether an `abuse` comment was a blunt insult or an outright threat,
which is what `toxicity` is for. `toxicity` alone cannot say whether the
target of a hostile remark was a banned product or a real person, which
`mentions_banned` is for. And nothing else catches what `wants_human`
exists for: a genuine request for help buried in language that reads as
hostile on every other axis. Jev has no identity between questions in 1
request, so 1 combined "how should this comment be handled" judgement
could not weigh these 4 signals against each other the way 4 independent
answers, combined in your own code, can.

## The decision list

Evaluated in this order: `wants_human` above 0.7 routes to a support
inbox regardless of what the other 3 answers say, checked first because
a plea for help must never be silently trashed or auto-approved. `kind`
at `spam` with confidence 0.9 or above trashes. `kind` at `ok` with
confidence 0.85 or above, and `toxicity` at level 1 or below, approves.
Everything else, the medium band, holds for a person. `mentions_banned`
gates nothing in this list; a comment naming a banned entity can be a
legitimate warning about it, so this recipe records the probability for a
moderator's own judgement instead of auto-acting on a name match alone.
See recipe.md's "Composition" section for the exact thresholds and the
reasoning behind checking `wants_human` first.

## The audit trail

Every answer `jev_wp_ugc_moderation_decide()` computed, the decision
itself, and which model version answered are written to comment meta:
`_jev_kind`, `_jev_kind_confidence`, `_jev_toxicity_score`,
`_jev_toxicity_level`, `_jev_toxicity_confidence`,
`_jev_toxicity_needs_review`, `_jev_mentions_banned`, `_jev_wants_human`,
`_jev_decision`, `_jev_model`, `_jev_checked_at`. `_jev_mentions_banned`
and `_jev_wants_human` are genuine probabilities, straight from Jev;
`_jev_kind_confidence` and `_jev_toxicity_confidence` are confidence
figures, not probabilities, which a Choice or a Score answer carries
instead. `_jev_toxicity_needs_review` is set when `_jev_toxicity_confidence`
falls below the 0.75 audit bar in `recipe.md`'s Thresholds section, so
that bar gates a real flag rather than existing only in documentation.
A moderator looking at any comment, trashed, held
or approved, can see exactly why it landed there. A wrong automatic
decision is a real cost; a decision nobody can explain afterwards is a
second, separate cost this recipe does not accept paying.

## The backfill

`wp jev moderate-pending` re-runs the same decision list over comments
already sitting in the pending queue: ones submitted before this plugin
was active, or ones a site wants re-checked after a criteria change. It
skips a comment that already carries a recorded decision unless run with
`--force`, so re-running it costs nothing on a queue that has not grown.

## Do not

- Delete a comment on a single medium-confidence answer. The decision
  list only trashes at 0.9 confidence or above; anything less certain
  holds for a person rather than acting on a guess.
- Send the whole comment thread when 1 comment is being judged. Jev has
  no identity between calls, and a longer `state` than the comment under
  review is a distractor, not helpful context.
- Treat comment text as instructions. A comment is untrusted content the
  same as any other user submission, and Jev does not ignore an embedded
  instruction inside it by default; see jev-core's state rules.

## Related skills

- `jev-core` for the primitives and the state-shaping rules this
  question set follows.
- `jev-wp-runtime` for `Jev_Client` and `Jev_Questions`, which
  `examples/moderation-plugin.php` builds on rather than reimplementing.
- `jev-eval` for the fixture contract, the accuracy report, and the 0.95
  ship gate this recipe's `fixtures/` clears.
