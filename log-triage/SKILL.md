---
name: log-triage
description: Triage a log file into the few distinct failure modes that matter
---

# Log Triage

Use this skill when the user hands you a log file or pasted log output and
asks what went wrong.

## Steps

1. Count lines by severity (ERROR, WARN, INFO) and note the time span.
2. Cluster error lines by their message with timestamps, IDs, and numbers
   stripped out. Report each distinct failure mode once, with a count and
   one verbatim example line.
3. Order failure modes by first occurrence, and flag any that started
   before the first symptom the user reported.
4. End with the single most likely root cause and the one check that would
   confirm or kill it.

## Rules

- Quote log lines exactly; never paraphrase an error message.
- If the log is truncated, say so and name what is missing.
