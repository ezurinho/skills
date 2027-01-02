---
name: reddit-pain-research
description: Conduct standalone customer-discovery research from Reddit evidence, cluster and score recurring pain points, and produce falsifiable monetization hypotheses. Use only when explicitly invoked with $reddit-pain-research for a new study or to resume from this skill's research_config.json or analysis.json artifacts.
---

# Reddit Pain Research

Use Codex's own reasoning, web research, and file tools. Do not require a
repository, Firecrawl, another model, a nested Codex invocation, or nonstandard
Python packages.

## Set run options

Interpret these optional controls from the user's request:

- `year`: publication year; default to the current UTC year.
- `posts_per_query`: maximum results to examine for each search query; default
  to 30.
- `clusters`: maximum pain-point clusters; default to 8.
- `output_dir`: artifact directory; default to `results/<short-topic-slug>`.
- `research_config`: an existing `research_config.json` from which to resume.
- `analysis`: an existing `analysis.json` from which to resume.

Treat the two resume inputs as mutually exclusive. Keep the original user query
as the scope boundary in every stage, including resumed runs. Read
[references/schemas.md](references/schemas.md) before creating or consuming an
artifact.

## Prepare the output directory

Before planning or writing any artifact, resolve `scripts/build_reports.py`
relative to this SKILL.md and run:

```sh
python3 scripts/build_reports.py --output-dir <output-dir> --prepare-output
```

If the directory does not exist, the helper creates it. If it already exists,
ask once whether to overwrite the existing research artifacts or use a new
slug. Do not ask separately for individual files.

- For overwrite approval, rerun with `--prepare-output --overwrite`. This
  removes only artifacts owned by this skill and preserves unrelated files.
- For a new slug, rerun `--prepare-output` with the newly selected directory.
- When resuming from an artifact already inside the output directory, do not
  prepare or clear that directory; preserve the resume input and update the
  run in place. An explicitly supplied resume path already counts as approval;
  do not ask for another confirmation.

Do not start web research until this single directory-level decision is
resolved.

## 1. Plan and review

Skip this stage when resuming.

1. Turn the request into one focused customer-discovery question.
2. Search the web to find active, relevant Reddit communities. Verify every
   subreddit; do not invent names.
3. Create varied plain-language searches that express problems, workarounds,
   failed outcomes, expense, delay, risk, or solution-seeking behavior.
4. Resolve `scripts/create_research_config.py` relative to this SKILL.md and
   create `research_config.json` programmatically. Pass each verified community
   with `--subreddit` and each planned search with `--search-query`; never write
   the JSON by hand.

   ```sh
   python3 scripts/create_research_config.py \
     --output-dir <output-dir> \
     --user-query <original-request> \
     --research-question <focused-question> \
     --year <year> \
     --posts-per-query <limit> \
     --clusters <maximum> \
     --subreddit <verified-name> \
     --search-query <planned-query>
   ```
5. Stop and present the review gate as a prominent action block. Use an
   absolute clickable link to the config and substantially this wording:

   ```markdown
   ## Action required: review the research plan

   1. Click [research_config.json](<absolute-path>) to open the plan.
   2. Review the question, year, subreddits, queries, result limit, and cluster
      limit. Make any necessary edits, or tell me what to change.
   3. Return here and explicitly approve the plan before I collect evidence.

   Reply **Approved** when the plan is ready.
   ```

   Do not bury this request beneath a run summary, and do not continue without
   explicit approval.
6. If the user edits the file directly, reread it and rerun the config creator
   with those values so the reviewed plan is regenerated programmatically. If
   the user requests changes in chat, rerun the creator with the revised
   values. Present the action block again after every revision.
7. After approval, reread the generated file and use it as the stage input.

## 2. Collect and analyze evidence

Skip this stage when resuming from `analysis.json`.

1. Search for Reddit posts and comments matching each planned query, subreddit,
   and year. Use Reddit pages when accessible; search-result excerpts are leads,
   not sufficient evidence unless they contain the whole claim used.
2. Examine up to `posts_per_query` unique results per query. Deduplicate by
   canonical Reddit thread URL and record source URLs.
3. Retain firsthand or strongly supported evidence of friction, repeated work,
   risk, expense, delay, failed outcomes, or deficient workarounds. Exclude
   jokes, promotions, generic opinions, and unsupported speculation.
4. Analyze each retained item using the pain-point schema. Separate the
   underlying job or problem from a requested feature. Do not invent persona,
   tools, frequency, consequences, or buying intent. Keep exact quotations to
   25 words or fewer.
5. Group semantically similar problems into no more than `clusters` coherent
   groups. Assign stable integer IDs and descriptive names.
6. Write `analysis.json`, then run the helper with `--score-analysis` to
   validate it and calculate deterministic opportunity scores in place.

If evidence is sparse, report that honestly and continue with fewer clusters;
never pad the dataset.

## 3. Form monetization hypotheses

For each supported cluster:

1. Distinguish symptoms from likely underlying problems and keep observations,
   interpretations, and assumptions separate.
2. Identify user, economic buyer, and beneficiary separately; leave uncertainty
   explicit.
3. Classify traceable evidence as repetition, commercial, or urgency. Count a
   Reddit thread only once per category, even when it contains many comments.
4. Do not infer willingness to pay from pain. Scores above 2 for budget evidence
   require explicit spending, procurement, switching, or attempted purchase.
5. Include substitutes, disconfirming evidence, and the cheapest behavioral
   test that can falsify demand. Set numeric success and failure thresholds in
   advance; prefer commitments, deposits, pilots, LOIs, or paid preorders over
   surveys.
6. Calculate evidence and viability scores with the formulas in the schema
   reference and write only `monetization_report.md`. Include the complete
   scorecard, causal assessments, and source-level evidence metadata required
   by the Markdown contract.

Describe outputs as hypotheses, never validated businesses.

## Score and verify analysis

Run the helper after creating `analysis.json`:

```sh
python3 scripts/build_reports.py --output-dir <output-dir> --score-analysis
```

The helper validates evidence and atomically updates opportunity scores in
`analysis.json`. Fix schema errors instead of bypassing validation. Finish with
links to the three stage artifacts that exist, evidence counts, skipped stages,
and material limitations.
