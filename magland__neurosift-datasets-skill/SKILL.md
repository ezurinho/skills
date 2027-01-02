---
name: magland__neurosift-datasets-skill
description: Explore and query neuroscience datasets in the DANDI Archive, OpenNeuro, and EBRAINS by writing small JavaScript queries that run against a hosted index. Covers dataset metadata, NWB files and their subjects, neurodata object types (e.g. Units, ElectricalSeries), and semantic (natural-language) search. Use when the user wants to find, filter, count, rank, or characterize dandisets / OpenNeuro datasets / EBRAINS datasets, or inspect what is inside NWB files.
---

# Neurosift dataset queries

This skill answers questions about neuroscience datasets by writing a short
JavaScript query and running it on a hosted "job runner" that has the DANDI /
OpenNeuro / EBRAINS indexes on local disk. It is the same backend that powers
chat.neurosift.app, reached over a simple HTTP endpoint — you do not need any
API keys or local data.

## Companion skills

This is one of three Neurosift skills that work together — for neuroscience data
on the DANDI Archive (plus OpenNeuro / EBRAINS for search):

- **neurosift-datasets** *(this skill)* — find, filter, rank, and count datasets
  **across** DANDI, OpenNeuro, and EBRAINS, and see which neurodata types (Units,
  ElectricalSeries, …) a file contains. *Discovery across many datasets.*
- **neurosift-dandiset** — deep-dive a **single** dandiset or NWB file: read its
  metadata, inspect its contents, and load / visualize / analyze the data in
  Python by streaming the remote file. *Depth on one file.*
- **neurosift-links** — construct **neurosift.app** URLs that open a dandiset, an
  NWB file, or a specific object/visualization in the interactive web viewer.
  *Clickable views to share.*

Typical flow: **neurosift-datasets** (discover) → **neurosift-dandiset**
(analyze) → **neurosift-links** (share an interactive view); each also works on
its own. Use this skill to *find* the right datasets and files, then hand off to
**neurosift-dandiset** to analyze one in depth, or **neurosift-links** to give
the user a clickable Neurosift view of it.

## How it works

You write a JavaScript script that uses a global `interface` object (methods
like `interface.getDandisets()`), then run it through the bundled helper. The
helper POSTs the script to the runner and prints whatever the script sent to
`interface.print(...)`.

```
python3 scripts/run_query.py query.js
```

(`scripts/run_query.py` and `reference/` are inside this skill's directory; use
their paths relative to it. Only Python 3 stdlib and outbound HTTPS are needed.)

## Procedure

1. **Read [reference/interface-api.md](reference/interface-api.md) first.** It is
   the authoritative list of methods, object fields, and examples. Do not guess
   method names — the runner rejects unknown ones.
2. **Write the query to a `.js` file.** The script body runs as an async
   function with `interface` in scope, so you can `await` calls at the top level.
   It **must** call `interface.print(...)` to produce output — a trailing
   expression value is discarded.
3. **Run it:** `python3 scripts/run_query.py query.js` (or pipe the script to
   `python3 scripts/run_query.py -`). Success prints the collected output; a
   script error is written to stderr with a non-zero exit code.
4. **Summarize for the user.** Describe how you searched, then present matches.
   Show dandisets as `- [<id>](https://dandiarchive.org/dandiset/<id>/<version>) <name>`.

## Key rules (see the reference for the rest)

- Output only via `interface.print(...)`. Keep it bounded — cap lists (e.g. 20)
  and print a "…and more, refine your search" note past the cap.
- Compare neurodata types **case-insensitively** (`"units"`, `"electricalseries"`).
- The elements of `dandiset.nwbFiles` are already the file objects — read
  `f.neurodataObjects` directly on them. There is **no** `getNwbFile`/load step.
- For relevance/topic questions prefer `interface.semanticSortDandisets(list, query)`
  over lexical `findDandisets`. Apply hard filters first, then semantically sort.
- Exhaustive scans over every dataset's files can be slow and may hit the
  endpoint timeout. Bound the work, and raise `--timeout` on the helper if needed.

## Availability notes

- DANDI (metadata, NWB files, neurodata objects, semantic search), OpenNeuro,
  and EBRAINS (metadata + semantic search) are all indexed and available.
- The EBRAINS index is a periodically hand-refreshed snapshot, so it can lag the
  live EBRAINS Knowledge Graph by a while; treat its dataset list as approximate.
