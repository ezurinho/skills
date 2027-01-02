---
name: jev-python-batch
description: "Use when classifying a large column of rows with Jev at scale: a dataframe, a big CSV, or any batch job with thousands of records. Covers packing many rows into token-budgeted requests, running an async client behind a concurrency limit, checkpointing so an interrupted run resumes without re-asking, and estimating the dollar cost of a bulk run before it starts. Load this before writing a batch classification job, before resuming a run that died partway through, or before costing out a bulk Jev classification."
metadata:
  group: runtime
  wave: 1
  requires: [jev-core]
---

# Classifying a large column with Jev

A single Jev request answers a handful of questions about one state. A
batch job asks the same questions of thousands of rows, and needs 4
things a single request never does: packing many rows into as few
requests as the token budget allows, bounded concurrency so it never
crosses the rate limit, a checkpoint so a killed process resumes instead
of restarting, and a cost estimate before it spends any money.

`scripts/batch.py` is the single source of that logic. It has no
dependency beyond the standard library, so copy it into any Python
project unchanged. `templates/pandas_runner.py` and
`templates/polars_runner.py` are complete, runnable jobs built on it;
they name pandas or polars because that is their whole point, and each
imports `batch.py` by relative path rather than copying its logic.

## The workflow

1. Load `questions.json` (the `jev-eval` fixture-contract shape) and
   build 1 row dict per record: `{"id": ..., "state": {...}}`. Every id
   must be unique; `pack` refuses a duplicate by name, since the answer
   store and the checkpoint are both keyed by id.
2. Call `estimate_cost(rows, questions, budget=..., headroom=...,
   total_budget=...)`, the same arguments the run itself will use, and
   print it before sending anything. Both runner templates stop and ask
   for confirmation when the estimate exceeds `--max-cost`.
3. Load `Checkpoint.load(path)` and drop every row whose id is already
   in `checkpoint.done`, so a resumed run never re-asks a row it already
   has an answer for.
4. Call `pack(pending_rows, questions)` to group the remaining rows into
   batches that fit the token budget.
5. For each batch, call `indexed_questions(questions, len(batch))` to
   build the `items[<n>].<question_id>` request, send it, then
   `unpack(response["answers"], len(batch), questions)` to get back 1
   answer map per row.
6. For each row in the unpacked batch, call `AnswerStore.append` to
   persist that row's answer durably, then mark the row done in the
   checkpoint. Persist before marking, never the other way round: see
   "Checkpoints and idempotency" below for why the order is the whole
   point.
7. Call `checkpoint.save(path)` after every batch, not only at the end,
   and let a batch that fails leave every other batch's completed work
   in place rather than losing it.

## The packing rule

`estimate_tokens` estimates 4 characters per token over the value's
canonical JSON (sorted keys, no inserted whitespace), the same form
`jev-eval`'s fixture contract defines for its cassette request key. That
is what a request actually serialises to; a Python `repr()` of the same
value uses single quotes and spaced separators and is not a stand-in for
it.

`pack` checks 2 budgets, both reduced by 20% headroom by default so a
real request never lands exactly on the wire limit:

- **32k state sub-budget**: a batch's combined state plus the single
  longest question must fit inside `budget` (default `32_000`).
- **64k total budget**: the whole request, `model` plus combined state
  plus every packed row's full question set, must fit inside
  `total_budget` (default `64_000`).

The second budget matters because a batch repeats every question once
per row under a new key: `items[0].kind`, `items[1].kind`, and so on, as
`jev-shape/references/type-mapping.md`'s "array of objects" row
documents. A handful of small questions on many rows can cross 64k long
before the state itself does, and that key's own quotes, colon and comma
are real bytes a request pays for. `pack` measures the total budget
against the real request it would build, `model` plus the real
`{"items": [...]}` state array plus the real `indexed_questions` object,
not a sum of each question's own token cost with no allowance for the
key wrapping it: an earlier version of this check summed only the
questions' own definitions and packed batches whose real request body
ran to roughly 64,400 tokens against a 51,200-token ceiling, a defect
found by measuring real serialised payloads rather than trusting the
arithmetic.

A row that cannot fit either budget on its own raises `ValueError`
naming the row's id. That is deliberate: a row too large to ever send is
a data problem to fix, not something to silently drop or pack into an
oversized request that the API would reject anyway.

## Concurrency

Jev's ceiling is 1200 requests per minute, 20 per second. Run batches
through an `asyncio.Semaphore` sized so `concurrency /
average_request_seconds` stays under 20. A semaphore of 15 stays safely
under the ceiling even at 1 second of average latency; do not raise it
to 20 unless requests average comfortably over 1 second, since 20
requests in flight at exactly 1 second each reaches the ceiling itself,
not a margin below it. Measure real latency against your own question
set before raising the shipped default of 15. Do not remove the
semaphore and rely on catching `429` afterwards: that finds the ceiling
by exceeding it.

Running 2 runner processes against the same `--checkpoint` and
`--answers` pair to get more throughput is a natural thing to try, and
it is not safe. Both start from the same checkpoint, both send
overlapping requests for the same rows, and `Checkpoint.save` is
last-writer-wins across processes: whichever process saves last
silently overwrites the other's more-progressed state. This is safe
within 1 process, where every save happens in order; it is not safe
across 2. Raise `--concurrency` in 1 process before reaching for a 2nd
process.

## Checkpoints and idempotency

A checkpoint alone is not durability. Marking a row done and writing its
answer are 2 separate actions, and a checkpoint saved before the answer
reaches disk can claim a row is finished when nothing backs that claim:
a batch that fails after some of its rows were marked, or a whole run
killed between the 2 actions, leaves the checkpoint pointing at answers
that were never persisted. A resumed run would then skip those rows,
never re-send them, and write nulls where their real answers should be.

The invariant both runner templates follow is 1 sentence: a row is
marked done only after its answer is durably on disk. `AnswerStore`
holds that half. `AnswerStore.append` writes 1 row's answer to a JSON
Lines file, flushing and fsyncing before it returns, and only then does
the template call `checkpoint.mark` for that row. A process killed
between the 2 calls leaves the row correctly still pending: the
checkpoint never claims more than `AnswerStore` can back up. Both
templates also run every batch with `return_exceptions=True`, so 1
failing batch never cancels another batch's already-running work; a
resumed run reconstructs its output from `AnswerStore`'s accumulated
entries, not only from what the latest invocation happened to process,
so a run killed partway through resumes from its real progress, not from
row 0 and not with a silent gap.

`Checkpoint.save` itself writes to a temporary file in the same
directory as the target, flushes and fsyncs it, then renames it onto the
target path. Rename is atomic on a POSIX filesystem, so a process killed
mid-save leaves the previous checkpoint intact rather than a truncated
one: a reader never sees a half-written file. Save after every batch,
not only at the end.

Row ids must be stable across runs. A generated id that changes between
runs, such as a row's position in the file, defeats the checkpoint: the
second run would treat every row as new.

## Output columns

Both runner templates write 3 columns per question: `<question>_value`,
`<question>_confidence`, and `<question>_probabilities` (a JSON string
of the full distribution). A Choice answer's value is its `choice`; a
Score answer's value is its `score`. A Noul answer carries `noul` and no
`confidence` field at all, so the templates derive one as the doubled
distance from 0.5, `abs(noul - 0.5) * 2`, and store the raw `noul` value
as its own single-key probability map.

## Do not

- Send 1 request per row. Pack every row that shares a question set into
  as few requests as the token budget allows; 1 request per row spends
  latency and rate-limit headroom for nothing.
- Run with unbounded concurrency. Nothing stops a naive `asyncio.gather`
  over every batch at once from firing thousands of requests
  simultaneously and hitting `429` on all of them together.
- Mark a row done in the checkpoint before its answer is durably on
  disk. That ordering is what turns a batch failure into a silent gap: a
  resumed run skips a row the checkpoint claims is finished and writes a
  null where a real answer should be.
- Discard `probabilities` once you have read `choice` or `score`. The
  full distribution is a feature a downstream model, or a later
  threshold sweep with `jev-eval`, can use; the raw value alone throws
  that away.
- Reuse a checkpoint file across 2 different question sets. A row marked
  done against 1 set of questions was never asked the other set's
  questions, and the checkpoint has no way to tell the difference.
- Run 2 runner processes against the same checkpoint and answer files
  to add throughput. `Checkpoint.save` is last-writer-wins across
  processes; the 2nd process to save silently discards the 1st's
  progress.

## Related skills

- `jev-core` for the primitives, the state rules, and the 32k/64k budget
  this skill's packing arithmetic is built on.
- `jev-shape` for the `items[<n>].<question_id>` indexing convention
  `indexed_questions` and `unpack` implement.
- `jev-eval` for the fixture contract `questions.json` follows, and for
  measuring accuracy once a bulk run has real answers to check.
