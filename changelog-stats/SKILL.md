---
name: changelog-stats
description: Summarize git history between two refs - commits per type (Conventional Commits), top contributors, most-changed files - to prepare release notes or a sprint review. Use when the user asks what changed, for release stats, or for a summary of recent work.
compatibility: Requires git and Python 3.9+.
---

# Changelog stats

Do not read `git log` output line by line. Run the bundled script and work from its summary:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/git_stats.py" <from-ref> <to-ref>
python3 "${CLAUDE_SKILL_DIR}/scripts/git_stats.py" v1.4.0 HEAD --json
```

(Outside Claude Code, run `scripts/git_stats.py` relative to this skill's folder.)

The script prints:
- commit count by Conventional Commit type (`feat`, `fix`, ... and `other` for non-conforming messages)
- breaking changes (`!` after the type or a `BREAKING CHANGE:` footer)
- authors by commit count
- the 10 most frequently changed files

Then:
1. Report the numbers in a short table.
2. List breaking changes first, word for word from the commit subjects.
3. If more than 30% of commits are `other`, mention that the history does not follow Conventional Commits, so type counts are approximate.
