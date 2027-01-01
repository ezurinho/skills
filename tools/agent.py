#!/usr/bin/env python3
"""Repo agent for the skills library: observe, decide, act and learn."""

import argparse
import ast
import datetime
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_skills  # noqa: E402
import skill_meta  # noqa: E402

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMORY_VERSION = 1
HISTORY_LIMIT = 200
RECENCY_WINDOW = 12
RECENCY_DECAY = 0.75
BLOCK_LIMIT = 2
BLOCK_COOLDOWN_SECONDS = 24 * 3600
MAX_COOLDOWN_SECONDS = 7 * 24 * 3600
CONFIDENCE_PRIOR = 4
CONTEXT_PRIOR = 4
STALE_BLOCK_SECONDS = 7 * 24 * 3600
STREAK_STALE_SECONDS = 7 * 24 * 3600
RECENT_LIMIT = 5
RECENT_TREND_LIMIT = 10
OUTCOME_GRACE_DAYS = 30
OUTCOME_HALF_LIFE_DAYS = 30
SCAN_CACHE_VERSION = 45
TEST_COMMAND = "python tools/test_tools.py"
TEST_CACHE_SECONDS = 24 * 3600
TEST_TIMEOUT = 300
VERSION_RE = re.compile(r"^##\s+(\d+\.\d+\.\d+)(?:\s+-\s+(\d{4}-\d{2}-\d{2}))?\s*$", re.M)
CHANGELOG_HEADING_RE = re.compile(r"^##\s+(\d+\.\d+\.\d+)(?:\s+-\s+(\S+))?\s*$", re.M)
README_COUNT_RE = re.compile(r"([\d,]+)\s+skills in total")
README_VERSION_RE = re.compile(r"(Current version:\s*)(\d+\.\d+\.\d+)")
REPORT_LINE_RE = re.compile(r"^agent: .+ · hit rate \d+% \(\d+/\d+\) · \d+ blocked\r?$", re.M)
DOC_COMMAND_RE = re.compile(r"python\s+tools/([A-Za-z0-9_.\-]+\.py)")
DOC_COMMAND_LINE_RE = re.compile(r"python\s+tools/([A-Za-z0-9_.\-]+\.py)([^\n`]*)")
FLAG_RE = re.compile(r"--[A-Za-z][A-Za-z0-9-]*")
DUPLICATE_REPORT_PATH = ".agent/duplicate-skills.md"
SKILL_ERRORS_REPORT_PATH = ".agent/skill-errors.md"
WARNING_REPORT_PATH = ".agent/skill-warnings.md"
SKILL_NAMES_REPORT_PATH = ".agent/skill-names.md"
TAG_REPORT_PATH = ".agent/skill-tags.md"
TAG_REPORT_LIMIT = 50
TAG_REPORT_MIN_TAGS = 10
TOOL_REPORT_PATH = ".agent/skill-tools.md"
TOOL_REPORT_LIMIT = 20
TOOL_REPORT_MIN_TOOLS = 10
SOURCE_REPORT_PATH = ".agent/skill-sources.md"
SOURCE_REPORT_LIMIT = 20
SOURCE_REPORT_MIN_VALUES = 10
DATE_REPORT_PATH = ".agent/skill-dates.md"
DATE_REPORT_LIMIT = 24
DATE_REPORT_MIN_MONTHS = 3
DATE_REPORT_MIN_YEARS = 2
SIZE_REPORT_PATH = ".agent/skill-sizes.md"
SIZE_REPORT_LIMIT = 20
SIZE_REPORT_MIN_BUCKETS = 2
COVERAGE_REPORT_PATH = ".agent/skill-coverage.md"
COVERAGE_REPORT_MIN_SKILLS = 100
COVERAGE_FIELDS = (
    ("name", "Name"),
    ("description", "Description"),
    ("risk", "Risk"),
    ("date", "Date added"),
    ("source", "Source"),
    ("author", "Author"),
    ("tags", "Tags"),
    ("tools", "Tools"),
)
DESCRIPTION_LENGTH_REPORT_PATH = ".agent/skill-description-lengths.md"
DESCRIPTION_LENGTH_REPORT_MIN_SKILLS = 200
DESCRIPTION_LENGTH_BUCKETS = (
    ("missing", "Missing"),
    ("under_30", "Under 30 chars"),
    ("30_79", "30-79 chars"),
    ("80_159", "80-159 chars"),
    ("160_plus", "160+ chars"),
)
SOURCE_RISKS_REPORT_PATH = ".agent/skill-source-risks.md"
SOURCE_RISKS_REPORT_MIN_SKILLS = 100
SOURCE_RISKS_REPORT_LIMIT = 20
WARNING_SKILLS_REPORT_PATH = ".agent/skill-warning-skills.md"
WARNING_SKILLS_REPORT_MIN_SKILLS = 100
WARNING_SKILLS_REPORT_LIMIT = 20
WARNING_SKILLS_BUCKETS = (
    ("0", "No warnings"),
    ("1", "1 warning"),
    ("2", "2 warnings"),
    ("3", "3 warnings"),
    ("4_plus", "4 or more warnings"),
)
TAG_RISKS_REPORT_PATH = ".agent/skill-tag-risks.md"
TAG_RISKS_REPORT_MIN_TAGS = 10
TAG_RISKS_REPORT_LIMIT = 20
AUTHOR_RISKS_REPORT_PATH = ".agent/skill-author-risks.md"
AUTHOR_RISKS_REPORT_MIN_AUTHORS = 10
AUTHOR_RISKS_REPORT_LIMIT = 20
WARNING_TAGS_REPORT_PATH = ".agent/skill-warning-tags.md"
WARNING_TAGS_REPORT_MIN_TAGS = 10
WARNING_TAGS_REPORT_LIMIT = 20
WARNING_TOOLS_REPORT_PATH = ".agent/skill-warning-tools.md"
WARNING_TOOLS_REPORT_MIN_TOOLS = 10
WARNING_TOOLS_REPORT_LIMIT = 20
WARNING_SOURCES_REPORT_PATH = ".agent/skill-warning-sources.md"
WARNING_SOURCES_REPORT_MIN_SOURCES = 10
WARNING_SOURCES_REPORT_LIMIT = 20
WARNING_AUTHORS_REPORT_PATH = ".agent/skill-warning-authors.md"
WARNING_AUTHORS_REPORT_MIN_AUTHORS = 10
WARNING_AUTHORS_REPORT_LIMIT = 20
TOOL_RISKS_REPORT_PATH = ".agent/skill-tool-risks.md"
TOOL_RISKS_REPORT_MIN_TOOLS = 10
TOOL_RISKS_REPORT_LIMIT = 20
DATE_RISKS_REPORT_PATH = ".agent/skill-date-risks.md"
DATE_RISKS_REPORT_MIN_MONTHS = 3
DATE_RISKS_REPORT_LIMIT = 20
WARNING_DATES_REPORT_PATH = ".agent/skill-warning-dates.md"
WARNING_DATES_REPORT_MIN_MONTHS = 3
WARNING_DATES_REPORT_LIMIT = 20
RISK_WARNINGS_REPORT_PATH = ".agent/skill-risk-warnings.md"
RISK_WARNINGS_REPORT_MIN_SKILLS = 100
WARNING_PAIRS_REPORT_PATH = ".agent/skill-warning-pairs.md"
WARNING_PAIRS_REPORT_MIN_SKILLS = 100
WARNING_PAIRS_REPORT_MIN_PAIRS = 3
WARNING_PAIRS_REPORT_LIMIT = 20
CLEAN_SOURCES_REPORT_PATH = ".agent/skill-clean-sources.md"
CLEAN_SOURCES_REPORT_MIN_SKILLS = 100
CLEAN_SOURCES_REPORT_LIMIT = 20
TAG_PAIRS_REPORT_PATH = ".agent/skill-tag-pairs.md"
TAG_PAIRS_REPORT_MIN_SKILLS = 100
TAG_PAIRS_REPORT_MIN_PAIRS = 3
TAG_PAIRS_REPORT_LIMIT = 20
CLEAN_TAGS_REPORT_PATH = ".agent/skill-clean-tags.md"
CLEAN_TAGS_REPORT_MIN_SKILLS = 100
CLEAN_TAGS_REPORT_MIN_TAGS = 10
CLEAN_TAGS_REPORT_LIMIT = 20
CLEAN_TOOLS_REPORT_PATH = ".agent/skill-clean-tools.md"
CLEAN_TOOLS_REPORT_MIN_SKILLS = 100
CLEAN_TOOLS_REPORT_MIN_TOOLS = 10
CLEAN_TOOLS_REPORT_LIMIT = 20
TOOL_PAIRS_REPORT_PATH = ".agent/skill-tool-pairs.md"
TOOL_PAIRS_REPORT_MIN_SKILLS = 100
TOOL_PAIRS_REPORT_MIN_PAIRS = 3
TOOL_PAIRS_REPORT_LIMIT = 20
CLEAN_AUTHORS_REPORT_PATH = ".agent/skill-clean-authors.md"
CLEAN_AUTHORS_REPORT_MIN_SKILLS = 100
CLEAN_AUTHORS_REPORT_MIN_AUTHORS = 10
CLEAN_AUTHORS_REPORT_LIMIT = 20
CLEAN_TOOL_PAIRS_REPORT_PATH = ".agent/skill-clean-tool-pairs.md"
CLEAN_TOOL_PAIRS_REPORT_MIN_SKILLS = 100
CLEAN_TOOL_PAIRS_REPORT_MIN_PAIRS = 3
CLEAN_TOOL_PAIRS_REPORT_LIMIT = 20
CLEAN_TAG_PAIRS_REPORT_PATH = ".agent/skill-clean-tag-pairs.md"
CLEAN_TAG_PAIRS_REPORT_MIN_SKILLS = 100
CLEAN_TAG_PAIRS_REPORT_MIN_PAIRS = 3
CLEAN_TAG_PAIRS_REPORT_LIMIT = 20
WARNING_TAG_PAIRS_REPORT_PATH = ".agent/skill-warning-tag-pairs.md"
WARNING_TAG_PAIRS_REPORT_MIN_SKILLS = 100
WARNING_TAG_PAIRS_REPORT_MIN_PAIRS = 3
WARNING_TAG_PAIRS_REPORT_LIMIT = 20
WARNING_TOOL_PAIRS_REPORT_PATH = ".agent/skill-warning-tool-pairs.md"
WARNING_TOOL_PAIRS_REPORT_MIN_SKILLS = 100
WARNING_TOOL_PAIRS_REPORT_MIN_PAIRS = 3
WARNING_TOOL_PAIRS_REPORT_LIMIT = 20
RISKY_WARNING_SKILLS_REPORT_PATH = ".agent/skill-risky-warning-skills.md"
RISKY_WARNING_SKILLS_REPORT_MIN_SKILLS = 100
RISKY_WARNING_SKILLS_REPORT_LIMIT = 20
RISKY_WARNING_SOURCES_REPORT_PATH = ".agent/skill-risky-warning-sources.md"
RISKY_WARNING_SOURCES_REPORT_MIN_SOURCES = 10
RISKY_WARNING_SOURCES_REPORT_LIMIT = 20
RISKY_WARNING_AUTHORS_REPORT_PATH = ".agent/skill-risky-warning-authors.md"
RISKY_WARNING_AUTHORS_REPORT_MIN_AUTHORS = 10
RISKY_WARNING_AUTHORS_REPORT_LIMIT = 20
RISKY_WARNING_DATES_REPORT_PATH = ".agent/skill-risky-warning-dates.md"
RISKY_WARNING_DATES_REPORT_MIN_MONTHS = 3
RISKY_WARNING_DATES_REPORT_LIMIT = 20
CLEAN_DATES_REPORT_PATH = ".agent/skill-clean-dates.md"
CLEAN_DATES_REPORT_MIN_SKILLS = 100
CLEAN_DATES_REPORT_MIN_MONTHS = 3
CLEAN_DATES_REPORT_LIMIT = 20
CLEAN_SIZES_REPORT_PATH = ".agent/skill-clean-sizes.md"
CLEAN_SIZES_REPORT_MIN_SKILLS = 100
CLEAN_SIZES_REPORT_MIN_BUCKETS = 2
CLEAN_SIZES_REPORT_LIMIT = 20
CLEAN_DESCRIPTION_LENGTHS_REPORT_PATH = ".agent/skill-clean-description-lengths.md"
CLEAN_DESCRIPTION_LENGTHS_REPORT_MIN_SKILLS = 100
CLEAN_DESCRIPTION_LENGTHS_REPORT_MIN_GROUPS = 2
CLEAN_DESCRIPTION_LENGTHS_REPORT_LIMIT = 20
SIZE_RISKS_REPORT_PATH = ".agent/skill-size-risks.md"
SIZE_RISKS_REPORT_MIN_SKILLS = 100
SIZE_RISKS_REPORT_MIN_GROUPS = 2
SIZE_RISKS_REPORT_LIMIT = 20
WARNING_SIZES_REPORT_PATH = ".agent/skill-warning-sizes.md"
WARNING_SIZES_REPORT_MIN_SKILLS = 100
WARNING_SIZES_REPORT_MIN_BUCKETS = 2
WARNING_SIZES_REPORT_LIMIT = 20
WARNING_DESCRIPTION_LENGTHS_REPORT_PATH = ".agent/skill-warning-description-lengths.md"
WARNING_DESCRIPTION_LENGTHS_REPORT_MIN_SKILLS = 100
WARNING_DESCRIPTION_LENGTHS_REPORT_MIN_GROUPS = 2
WARNING_DESCRIPTION_LENGTHS_REPORT_LIMIT = 20
RISK_REPORT_PATH = ".agent/skill-risks.md"
DESCRIPTION_REPORT_PATH = ".agent/skill-descriptions.md"
DESCRIPTION_MIN_CHARS = 30
OVERVIEW_REPORT_PATH = ".agent/overview.md"
OVERVIEW_MIN_REPORTS = 4
AGENT_INDEX_PATH = ".agent/README.md"
AGENT_INDEX_MIN_REPORTS = 2
AGENT_INDEX_FILES = (
    ("memory.json", "Learned outcomes, blocks and the last observation snapshot."),
    ("overview.md", "Short summary of the skills library and the agent reports."),
    ("duplicate-skills.md", "Review list of skill folders that share a cleaned name."),
    ("skill-errors.md", "Review list of skills with errors."),
    ("skill-warnings.md", "Warning counts by type."),
    ("skill-names.md", "Review list of folder names that are not lowercase kebab-case."),
    ("skill-tags.md", "Top skill tags and how many skills use them."),
    ("skill-clean-tags.md", "Clean skill counts by skill tag."),
    ("skill-tag-pairs.md", "Tag pairs that appear together in one skill."),
    ("skill-clean-tag-pairs.md", "Tag pairs that appear together in a clean skill."),
    ("skill-tools.md", "Top skill tools and how many skills use them."),
    ("skill-clean-tools.md", "Clean skill counts by skill tool."),
    ("skill-tool-pairs.md", "Tool pairs that appear together in one skill."),
    ("skill-clean-tool-pairs.md", "Tool pairs that appear together in a clean skill."),
    ("skill-sources.md", "Top skill sources and authors and how many skills use them."),
    ("skill-dates.md", "Skill dates by year and month and how many skills have no date."),
    ("skill-clean-dates.md", "Clean skill counts by skill date month."),
    ("skill-sizes.md", "SKILL.md file size groups and the largest skill files."),
    ("skill-clean-sizes.md", "Clean skill counts by SKILL.md size group."),
    ("skill-coverage.md", "Front matter field coverage and missing counts for every skill."),
    ("skill-risks.md", "Risk counts and review list of high and critical risk skills."),
    ("skill-descriptions.md", "Review list of skills that share the same description."),
    ("skill-description-lengths.md", "Description length groups and the shortest skill descriptions."),
    ("skill-clean-description-lengths.md", "Clean skill counts by description length group."),
    ("skill-source-risks.md", "High and critical risk counts by skill source."),
    ("skill-clean-sources.md", "Clean skill counts by skill source."),
    ("skill-clean-authors.md", "Clean skill counts by skill author."),
    ("skill-warning-skills.md", "Warning counts per skill and the skills with the most warnings."),
    ("skill-warning-tags.md", "Warning counts by skill tag and the tags with the most warning skills."),
    ("skill-warning-tools.md", "Warning counts by skill tool and the tools with the most warning skills."),
    ("skill-warning-sources.md", "Warning counts by skill source and the sources with the most warning skills."),
    ("skill-warning-authors.md", "Warning counts by skill author and the authors with the most warning skills."),
    ("skill-tag-risks.md", "High and critical risk counts by skill tag."),
    ("skill-author-risks.md", "High and critical risk counts by skill author."),
    ("skill-tool-risks.md", "High and critical risk counts by skill tool."),
    ("skill-date-risks.md", "High and critical risk counts by skill date month."),
    ("skill-size-risks.md", "High and critical risk counts by SKILL.md size group."),
    ("skill-warning-sizes.md", "Warning skill counts by SKILL.md size group."),
    ("skill-warning-description-lengths.md", "Warning skill counts by description length group."),
    ("skill-warning-dates.md", "Warning counts by skill date month."),
    ("skill-warning-pairs.md", "Warning pairs that appear together in one skill."),
    ("skill-warning-tag-pairs.md", "Tag pairs that appear together in a warning skill."),
    ("skill-warning-tool-pairs.md", "Tool pairs that appear together in a warning skill."),
    ("skill-risky-warning-skills.md", "High and critical risk skills with warnings, by warning count."),
    ("skill-risky-warning-sources.md", "High and critical risk skills with warnings, by skill source."),
    ("skill-risky-warning-authors.md", "High and critical risk skills with warnings, by skill author."),
    ("skill-risky-warning-dates.md", "High and critical risk skills with warnings, by skill date month."),
    ("skill-risk-warnings.md", "Warning counts by skill risk level."),
)
REPORT_FILES = tuple(name for name, _ in AGENT_INDEX_FILES if name != "memory.json")
NAME_STYLE_RE = re.compile(r"^-?[a-z0-9]+(?:-[a-z0-9]+)*$")
EXPLORE_MARGIN = 0.02
EXPLORE_UNCERTAIN_BONUS = 0.02
TREND_EXPLORE_BONUS = 0.01
TREND_DROP_SPAN = 0.25
KIND_EXPLORE_BONUS = 0.005
SCOPE_EXPLORE_BONUS = 0.005
PROBATION_MARGIN = 0.05
RISK_ORDER = ("critical", "high", "medium", "low", "missing", "invalid", "no front matter")
TOOL_DESCRIPTIONS = {
    "agent.py": "Run one repo agent cycle and show its memory.",
    "check_skills.py": "Check every `SKILL.md`, fix safe issues and print a report.",
    "find_skill.py": "Search skills with filters and missing fields, and count skills by risk and tag.",
    "list_by_tag.py": "List tags with counts, or list skills with a tag, with filters, missing field and sort.",
    "skill_meta.py": "Read front matter. Used by the other tools.",
    "test_tools.py": "Tests for all tools.",
}


def format_ts(when):
    """Return a datetime as an ISO 8601 UTC string."""
    if when.tzinfo is None:
        when = when.replace(tzinfo=datetime.timezone.utc)
    return (
        when.astimezone(datetime.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def utc_now():
    """Return the current UTC time as an ISO 8601 string."""
    return format_ts(datetime.datetime.now(datetime.timezone.utc))


def parse_ts(value):
    """Parse an ISO 8601 string into an aware UTC datetime, or None."""
    if not value:
        return None
    if isinstance(value, datetime.datetime):
        when = value
    else:
        try:
            when = datetime.datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
        except ValueError:
            return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=datetime.timezone.utc)
    return when.astimezone(datetime.timezone.utc)


def _now_dt(options=None):
    opts = _options(options)
    if opts.get("now"):
        when = parse_ts(opts["now"])
        if when is not None:
            return when
    return datetime.datetime.now(datetime.timezone.utc)


def _int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def new_memory():
    """Return an empty memory object."""
    return {"version": MEMORY_VERSION, "stats": {}, "contexts": {}, "blocked": [], "history": []}


def _options(options):
    return dict(options or {})


def repo_root(options=None):
    """Return the repo root from options or the default root."""
    opts = _options(options)
    return os.path.abspath(opts.get("root") or DEFAULT_ROOT)


def memory_path(options=None):
    """Return the memory file path for the repo root."""
    opts = _options(options)
    if opts.get("memory_path"):
        return os.path.abspath(opts["memory_path"])
    return os.path.join(repo_root(opts), ".agent", "memory.json")


def is_dry_run(options=None):
    opts = _options(options)
    return bool(opts.get("dryRun", opts.get("dry_run", False)))


def read_text(path):
    """Read a text file without changing its line endings."""
    with open(path, "r", encoding="utf-8", newline="") as handle:
        return handle.read()


def write_text(path, text):
    """Write a text file atomically, keeping the text as it is."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=folder or ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.replace(tmp, path)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def normalize_memory(data):
    """Return a memory object with every required key."""
    if not isinstance(data, dict):
        return new_memory()
    memory = {
        "version": MEMORY_VERSION,
        "stats": data.get("stats") if isinstance(data.get("stats"), dict) else {},
        "contexts": data.get("contexts") if isinstance(data.get("contexts"), dict) else {},
        "blocked": data.get("blocked") if isinstance(data.get("blocked"), list) else [],
        "history": data.get("history") if isinstance(data.get("history"), list) else [],
    }
    if isinstance(data.get("last_observation"), dict):
        memory["last_observation"] = data["last_observation"]
    return memory


def load_memory(path):
    """Load memory from a file, or return empty memory when missing."""
    if not path or not os.path.isfile(path):
        return new_memory()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return new_memory()
    return normalize_memory(data)


def save_memory(path, memory):
    """Save memory to a file with a temp file and replace."""
    write_text(path, json.dumps(memory, indent=2, ensure_ascii=False) + "\n")


def _scope_entries(history, kind, context=None):
    entries = []
    for entry in history or []:
        if not isinstance(entry, dict) or entry.get("kind") != kind:
            continue
        if context is not None and entry.get("context") != context:
            continue
        entries.append(entry)
    return entries


def _outcome_weight(entry, now_dt):
    """Return the time weight for one outcome: 1 inside the grace window."""
    if now_dt is None:
        return 1.0
    when = parse_ts(entry.get("ts"))
    if when is None:
        return 1.0
    age_days = (now_dt - when).total_seconds() / 86400.0
    if age_days <= OUTCOME_GRACE_DAYS:
        return 1.0
    return 0.5 ** ((age_days - OUTCOME_GRACE_DAYS) / OUTCOME_HALF_LIFE_DAYS)


def _outcome_value(entry):
    """Return the win credit for one outcome: 1 for a real win, 0.5 for a no-op win, 0 for a loss."""
    if not entry.get("ok"):
        return 0.0
    if entry.get("changed") is False:
        return 0.5
    return 1.0


def _outcome_evidence(entry, now_dt):
    """Return the time weight for confidence and exploration: no-op wins count half."""
    weight = _outcome_weight(entry, now_dt)
    if entry.get("ok") and entry.get("changed") is False:
        return weight * 0.5
    return weight


def _streak_stale(last, now_dt):
    """Return True when a failure streak has been idle longer than the streak window."""
    when = parse_ts(last)
    if when is None or now_dt is None:
        return False
    return (now_dt - when).total_seconds() > STREAK_STALE_SECONDS


def _active_streak(stats, now_dt):
    """Return the failure streak for one stats entry, or 0 when it expired."""
    if not isinstance(stats, dict):
        return 0
    streak = max(_int(stats.get("streak")), 0)
    if streak and _streak_stale(stats.get("last"), now_dt):
        return 0
    return streak


def _recency_rate(entries, now_dt=None):
    window = entries[-RECENCY_WINDOW:]
    weight = 1.0
    wins = 0.0
    total = 0.0
    for entry in reversed(window):
        effective = weight * _outcome_weight(entry, now_dt)
        total += effective
        wins += effective * _outcome_value(entry)
        weight *= RECENCY_DECAY
    return (wins + 1.0) / (total + 2.0)


def _laplace(wins, losses):
    wins = max(_int(wins), 0)
    losses = max(_int(losses), 0)
    return (wins + 1) / (wins + losses + 2)


def _kind_rate(kind, memory, now_dt=None):
    """Return the learned success rate for one action kind."""
    history = memory.get("history") or []
    entries = _scope_entries(history, kind)
    if entries:
        return _recency_rate(entries, now_dt)
    stats = (memory.get("stats") or {}).get(kind, {})
    if not isinstance(stats, dict):
        stats = {}
    return _laplace(stats.get("wins"), stats.get("losses"))


def rate(kind, memory, context=None, now=None):
    """Return the learned success rate for one action kind or scope.

    Newer outcomes count more (recency weighted). Outcomes older than
    OUTCOME_GRACE_DAYS fade with a half-life of OUTCOME_HALF_LIFE_DAYS, so
    an idle action drifts back to the neutral 0.5 rate. A scope with its own
    history blends that history with the kind rate by its time-weighted
    tries, so a scope with few or old tries leans on the kind rate and a
    scope with many recent tries follows its own results. With no history it
    uses the Laplace rate.
    """
    memory = memory or {}
    now_dt = parse_ts(now) if now else datetime.datetime.now(datetime.timezone.utc)
    kind_rate = _kind_rate(kind, memory, now_dt)
    if context is None:
        return kind_rate
    history = memory.get("history") or []
    ctx_entries = _scope_entries(history, kind, context)
    ctx_rate = None
    ctx_tries = 0.0
    if ctx_entries:
        ctx_rate = _recency_rate(ctx_entries, now_dt)
        ctx_tries = sum(
            _outcome_evidence(entry, now_dt) for entry in ctx_entries[-RECENCY_WINDOW:]
        )
    else:
        ctx_stats = ((memory.get("contexts") or {}).get(kind) or {}).get(context)
        if isinstance(ctx_stats, dict):
            cw = max(_int(ctx_stats.get("wins")), 0)
            cl = max(_int(ctx_stats.get("losses")), 0)
            if cw + cl > 0:
                ctx_rate = _laplace(cw, cl)
                ctx_tries = cw + cl
    if ctx_rate is None:
        return kind_rate
    weight = ctx_tries / (ctx_tries + CONTEXT_PRIOR)
    return weight * ctx_rate + (1.0 - weight) * kind_rate


def confidence(tries):
    """Return how much the stats can be trusted (0..1) from the try count."""
    tries = max(_int(tries), 0)
    return tries / (tries + CONFIDENCE_PRIOR)


def totals(memory):
    """Return total wins and tries across every action kind."""
    wins = 0
    tries = 0
    for stats in (memory or {}).get("stats", {}).values():
        if not isinstance(stats, dict):
            continue
        wins += max(_int(stats.get("wins")), 0)
        tries += max(_int(stats.get("tries")), 0)
    return wins, tries


def hit_rate(memory):
    """Return total wins divided by total tries, or 0 with no tries."""
    wins, tries = totals(memory)
    return wins / tries if tries else 0.0


def _recent_outcomes(history, kind, context=None, limit=RECENT_LIMIT):
    """Return the last outcomes for one scope as a short W/N/L string.

    W is a win that changed something, N is a win that changed nothing and
    L is a loss. Old entries without a changed flag count as wins that
    changed something.
    """
    entries = _scope_entries(history, kind, context)
    window = entries[-limit:]
    marks = []
    for entry in window:
        if not entry.get("ok"):
            marks.append("L")
        elif entry.get("changed", True):
            marks.append("W")
        else:
            marks.append("N")
    return "".join(marks)


def _scope_recent(history, kind, context=None, limit=RECENT_LIMIT):
    """Return wins, tries and rate for the last outcomes of one scope."""
    entries = [
        entry
        for entry in _scope_entries(history, kind, context)
        if isinstance(entry, dict) and "ok" in entry
    ]
    window = entries[-limit:]
    wins = sum(1 for entry in window if entry.get("ok"))
    tries = len(window)
    return {
        "wins": wins,
        "tries": tries,
        "rate": round(_laplace(wins, tries - wins), 4),
    }


def _explored_stats(history):
    """Return wins and tries for actions picked while a higher one was blocked."""
    wins = 0
    tries = 0
    for entry in history or []:
        if not isinstance(entry, dict) or not entry.get("explored"):
            continue
        tries += 1
        if entry.get("ok"):
            wins += 1
    return {
        "wins": wins,
        "tries": tries,
        "rate": round(_laplace(wins, tries - wins), 4),
    }


def _noop_wins(history, kind=None, context=None):
    """Return how many wins changed nothing, optionally for one kind or scope."""
    count = 0
    for entry in history or []:
        if not isinstance(entry, dict) or not entry.get("ok") or entry.get("changed") is not False:
            continue
        if kind is not None and entry.get("kind") != kind:
            continue
        if context is not None and entry.get("context") != context:
            continue
        count += 1
    return count


def _overall_recent(history, limit=RECENT_TREND_LIMIT):
    """Return wins and tries for the last outcomes across every action kind."""
    entries = [
        entry
        for entry in (history or [])
        if isinstance(entry, dict) and "ok" in entry
    ]
    window = entries[-limit:]
    wins = sum(1 for entry in window if entry.get("ok"))
    tries = len(window)
    return {
        "wins": wins,
        "tries": tries,
        "rate": round(_laplace(wins, tries - wins), 4),
    }


def _overall_recent_outcomes(history, limit=RECENT_TREND_LIMIT):
    """Return the last outcomes across every action kind as a short W/N/L string."""
    entries = [
        entry
        for entry in (history or [])
        if isinstance(entry, dict) and "ok" in entry
    ]
    marks = []
    for entry in entries[-limit:]:
        if not entry.get("ok"):
            marks.append("L")
        elif entry.get("changed", True):
            marks.append("W")
        else:
            marks.append("N")
    return "".join(marks)


def summarize(memory, now=None):
    """Return the memory summary used by status and reports."""
    memory = memory or {}
    wins, tries = totals(memory)
    now_dt = parse_ts(now) if now else datetime.datetime.now(datetime.timezone.utc)
    effective_tries = _effective_tries(memory, now_dt)
    explore_margin_base, explore_margin_uncertainty, explore_margin_trend = _explore_margin_parts(
        memory, now_dt
    )
    explore_margin = explore_margin_base + explore_margin_uncertainty + explore_margin_trend
    history = memory.get("history") or []
    avg_seconds = _overall_avg_seconds(memory, now_dt)
    recent_avg_seconds = _recent_avg_seconds(memory)
    overall_hit = hit_rate(memory)
    recent_summary = _overall_recent(history)
    recent_rate = recent_summary["rate"] if recent_summary["tries"] else None
    trend = round(recent_rate - overall_hit, 4) if recent_rate is not None else None
    last_entry = history[-1] if history else None
    last_ts = last_entry.get("ts") if isinstance(last_entry, dict) else None
    per_kind = {}
    stats_map = memory.get("stats") or {}
    for kind in sorted(stats_map):
        stats = stats_map[kind]
        if not isinstance(stats, dict):
            continue
        k_tries = max(_int(stats.get("tries")), 0)
        k_effective_tries = _effective_kind_tries(memory, kind, now_dt)
        avg_seconds = _scope_avg_seconds(memory, kind, None, now_dt)
        recent_kind = _scope_recent(history, kind)
        recent_avg_seconds = _scope_recent_avg_seconds(memory, kind, None)
        kind_rate = round(rate(kind, memory, now=now_dt), 4)
        kind_recent_rate = recent_kind["rate"] if recent_kind["tries"] else None
        kind_trend = (
            round(kind_recent_rate - kind_rate, 4)
            if isinstance(kind_recent_rate, (int, float))
            else None
        )
        per_kind[kind] = {
            "wins": max(_int(stats.get("wins")), 0),
            "losses": max(_int(stats.get("losses")), 0),
            "tries": k_tries,
            "last": stats.get("last", ""),
            "streak": _active_streak(stats, now_dt),
            "rate": kind_rate,
            "confidence": round(confidence(k_tries), 4),
            "recent_confidence": round(confidence(k_effective_tries), 4),
            "effective_tries": round(k_effective_tries, 3),
            "noop_wins": _noop_wins(history, kind),
            "recent": _recent_outcomes(history, kind),
            "recent_rate": kind_recent_rate,
            "recent_wins": recent_kind["wins"],
            "recent_tries": recent_kind["tries"],
            "trend": kind_trend,
            "avg_seconds": round(avg_seconds, 3) if avg_seconds is not None else None,
            "recent_avg_seconds": round(recent_avg_seconds, 3)
            if recent_avg_seconds is not None
            else None,
        }
    slowest_kind = None
    fastest_kind = None
    best_kind = None
    worst_kind = None
    best_recent_kind = None
    worst_recent_kind = None
    slowest_recent_kind = None
    fastest_recent_kind = None
    for kind, stats in per_kind.items():
        avg = stats.get("avg_seconds")
        if isinstance(avg, (int, float)):
            if (
                slowest_kind is None
                or avg > slowest_kind["avg_seconds"]
                or (avg == slowest_kind["avg_seconds"] and kind < slowest_kind["kind"])
            ):
                slowest_kind = {"kind": kind, "avg_seconds": avg}
            if (
                fastest_kind is None
                or avg < fastest_kind["avg_seconds"]
                or (avg == fastest_kind["avg_seconds"] and kind < fastest_kind["kind"])
            ):
                fastest_kind = {"kind": kind, "avg_seconds": avg}
        kind_rate = stats.get("rate")
        kind_tries = stats.get("tries") or 0
        if isinstance(kind_rate, (int, float)) and kind_tries > 0:
            if (
                best_kind is None
                or kind_rate > best_kind["rate"]
                or (kind_rate == best_kind["rate"] and kind_tries > best_kind["tries"])
                or (
                    kind_rate == best_kind["rate"]
                    and kind_tries == best_kind["tries"]
                    and kind < best_kind["kind"]
                )
            ):
                best_kind = {
                    "kind": kind,
                    "rate": kind_rate,
                    "wins": stats.get("wins", 0),
                    "tries": kind_tries,
                }
            if (
                worst_kind is None
                or kind_rate < worst_kind["rate"]
                or (kind_rate == worst_kind["rate"] and kind_tries > worst_kind["tries"])
                or (
                    kind_rate == worst_kind["rate"]
                    and kind_tries == worst_kind["tries"]
                    and kind < worst_kind["kind"]
                )
            ):
                worst_kind = {
                    "kind": kind,
                    "rate": kind_rate,
                    "wins": stats.get("wins", 0),
                    "tries": kind_tries,
                }
        recent_rate = stats.get("recent_rate")
        recent_tries = stats.get("recent_tries") or 0
        if isinstance(recent_rate, (int, float)) and recent_tries > 0:
            if (
                best_recent_kind is None
                or recent_rate > best_recent_kind["recent_rate"]
                or (
                    recent_rate == best_recent_kind["recent_rate"]
                    and recent_tries > best_recent_kind["recent_tries"]
                )
                or (
                    recent_rate == best_recent_kind["recent_rate"]
                    and recent_tries == best_recent_kind["recent_tries"]
                    and kind < best_recent_kind["kind"]
                )
            ):
                best_recent_kind = {
                    "kind": kind,
                    "recent_rate": recent_rate,
                    "recent_wins": stats.get("recent_wins", 0),
                    "recent_tries": recent_tries,
                }
            if (
                worst_recent_kind is None
                or recent_rate < worst_recent_kind["recent_rate"]
                or (
                    recent_rate == worst_recent_kind["recent_rate"]
                    and recent_tries > worst_recent_kind["recent_tries"]
                )
                or (
                    recent_rate == worst_recent_kind["recent_rate"]
                    and recent_tries == worst_recent_kind["recent_tries"]
                    and kind < worst_recent_kind["kind"]
                )
            ):
                worst_recent_kind = {
                    "kind": kind,
                    "recent_rate": recent_rate,
                    "recent_wins": stats.get("recent_wins", 0),
                    "recent_tries": recent_tries,
                }
        recent_avg = stats.get("recent_avg_seconds")
        if isinstance(recent_avg, (int, float)):
            if (
                slowest_recent_kind is None
                or recent_avg > slowest_recent_kind["recent_avg_seconds"]
                or (
                    recent_avg == slowest_recent_kind["recent_avg_seconds"]
                    and kind < slowest_recent_kind["kind"]
                )
            ):
                slowest_recent_kind = {"kind": kind, "recent_avg_seconds": recent_avg}
            if (
                fastest_recent_kind is None
                or recent_avg < fastest_recent_kind["recent_avg_seconds"]
                or (
                    recent_avg == fastest_recent_kind["recent_avg_seconds"]
                    and kind < fastest_recent_kind["kind"]
                )
            ):
                fastest_recent_kind = {"kind": kind, "recent_avg_seconds": recent_avg}
    best_trend_kind = None
    worst_trend_kind = None
    for kind, stats in per_kind.items():
        kind_trend = stats.get("trend")
        kind_tries = stats.get("tries") or 0
        if not isinstance(kind_trend, (int, float)) or kind_tries <= 0:
            continue
        entry = {
            "kind": kind,
            "trend": kind_trend,
            "rate": stats.get("rate"),
            "recent_rate": stats.get("recent_rate"),
            "wins": stats.get("wins", 0),
            "tries": kind_tries,
            "recent_wins": stats.get("recent_wins", 0),
            "recent_tries": stats.get("recent_tries", 0),
        }
        if (
            best_trend_kind is None
            or entry["trend"] > best_trend_kind["trend"]
            or (
                entry["trend"] == best_trend_kind["trend"]
                and entry["tries"] > best_trend_kind["tries"]
            )
            or (
                entry["trend"] == best_trend_kind["trend"]
                and entry["tries"] == best_trend_kind["tries"]
                and kind < best_trend_kind["kind"]
            )
        ):
            best_trend_kind = entry
        if (
            worst_trend_kind is None
            or entry["trend"] < worst_trend_kind["trend"]
            or (
                entry["trend"] == worst_trend_kind["trend"]
                and entry["tries"] > worst_trend_kind["tries"]
            )
            or (
                entry["trend"] == worst_trend_kind["trend"]
                and entry["tries"] == worst_trend_kind["tries"]
                and kind < worst_trend_kind["kind"]
            )
        ):
            worst_trend_kind = entry
    contexts = {}
    ctx_map = memory.get("contexts") or {}
    if isinstance(ctx_map, dict):
        for kind in sorted(ctx_map):
            scopes = ctx_map[kind]
            if not isinstance(scopes, dict):
                continue
            for context in sorted(scopes):
                stats = scopes[context]
                if not isinstance(stats, dict):
                    continue
                c_tries = max(_int(stats.get("tries")), 0)
                c_effective_tries = _explore_tries(memory, kind, context, now_dt)
                c_avg_seconds = _scope_avg_seconds(memory, kind, context, now_dt)
                recent_ctx = _scope_recent(history, kind, context)
                c_recent_avg_seconds = _scope_recent_avg_seconds(memory, kind, context)
                c_rate = round(rate(kind, memory, context, now=now_dt), 4)
                c_recent_rate = recent_ctx["rate"] if recent_ctx["tries"] else None
                c_trend = (
                    round(c_recent_rate - c_rate, 4)
                    if isinstance(c_recent_rate, (int, float))
                    else None
                )
                contexts.setdefault(kind, {})[context] = {
                    "wins": max(_int(stats.get("wins")), 0),
                    "losses": max(_int(stats.get("losses")), 0),
                    "tries": c_tries,
                    "last": stats.get("last", ""),
                    "streak": _active_streak(stats, now_dt),
                    "rate": c_rate,
                    "confidence": round(confidence(c_tries), 4),
                    "recent_confidence": round(confidence(c_effective_tries), 4),
                    "effective_tries": round(c_effective_tries, 3),
                    "noop_wins": _noop_wins(history, kind, context),
                    "recent": _recent_outcomes(history, kind, context),
                    "recent_rate": c_recent_rate,
                    "recent_wins": recent_ctx["wins"],
                    "recent_tries": recent_ctx["tries"],
                    "trend": c_trend,
                    "avg_seconds": round(c_avg_seconds, 3) if c_avg_seconds is not None else None,
                    "recent_avg_seconds": round(c_recent_avg_seconds, 3)
                    if c_recent_avg_seconds is not None
                    else None,
                }
    best_scope = None
    worst_scope = None
    for kind in sorted(contexts):
        for context in sorted(contexts[kind]):
            stats = contexts[kind][context]
            scope_tries = _int(stats.get("tries"))
            scope_rate = stats.get("rate")
            if scope_tries <= 0 or not isinstance(scope_rate, (int, float)):
                continue
            if (
                best_scope is None
                or scope_rate > best_scope["rate"]
                or (scope_rate == best_scope["rate"] and scope_tries > best_scope["tries"])
                or (
                    scope_rate == best_scope["rate"]
                    and scope_tries == best_scope["tries"]
                    and (kind, context) < (best_scope["kind"], best_scope["context"])
                )
            ):
                best_scope = {
                    "kind": kind,
                    "context": context,
                    "rate": scope_rate,
                    "wins": stats.get("wins", 0),
                    "tries": scope_tries,
                }
            if (
                worst_scope is None
                or scope_rate < worst_scope["rate"]
                or (scope_rate == worst_scope["rate"] and scope_tries > worst_scope["tries"])
                or (
                    scope_rate == worst_scope["rate"]
                    and scope_tries == worst_scope["tries"]
                    and (kind, context) < (worst_scope["kind"], worst_scope["context"])
                )
            ):
                worst_scope = {
                    "kind": kind,
                    "context": context,
                    "rate": scope_rate,
                    "wins": stats.get("wins", 0),
                    "tries": scope_tries,
                }
    best_recent_scope = None
    worst_recent_scope = None
    for kind in sorted(contexts):
        for context in sorted(contexts[kind]):
            stats = contexts[kind][context]
            recent_rate = stats.get("recent_rate")
            recent_tries = stats.get("recent_tries") or 0
            if not isinstance(recent_rate, (int, float)) or recent_tries <= 0:
                continue
            if (
                best_recent_scope is None
                or recent_rate > best_recent_scope["recent_rate"]
                or (
                    recent_rate == best_recent_scope["recent_rate"]
                    and recent_tries > best_recent_scope["recent_tries"]
                )
                or (
                    recent_rate == best_recent_scope["recent_rate"]
                    and recent_tries == best_recent_scope["recent_tries"]
                    and (
                        kind < best_recent_scope["kind"]
                        or (
                            kind == best_recent_scope["kind"]
                            and context < best_recent_scope["context"]
                        )
                    )
                )
            ):
                best_recent_scope = {
                    "kind": kind,
                    "context": context,
                    "recent_rate": recent_rate,
                    "recent_wins": stats.get("recent_wins", 0),
                    "recent_tries": recent_tries,
                }
            if (
                worst_recent_scope is None
                or recent_rate < worst_recent_scope["recent_rate"]
                or (
                    recent_rate == worst_recent_scope["recent_rate"]
                    and recent_tries > worst_recent_scope["recent_tries"]
                )
                or (
                    recent_rate == worst_recent_scope["recent_rate"]
                    and recent_tries == worst_recent_scope["recent_tries"]
                    and (
                        kind < worst_recent_scope["kind"]
                        or (
                            kind == worst_recent_scope["kind"]
                            and context < worst_recent_scope["context"]
                        )
                    )
                )
            ):
                worst_recent_scope = {
                    "kind": kind,
                    "context": context,
                    "recent_rate": recent_rate,
                    "recent_wins": stats.get("recent_wins", 0),
                    "recent_tries": recent_tries,
                }
    best_trend_scope = None
    worst_trend_scope = None
    for kind in sorted(contexts):
        for context in sorted(contexts[kind]):
            stats = contexts[kind][context]
            scope_trend = stats.get("trend")
            scope_tries = stats.get("tries") or 0
            if not isinstance(scope_trend, (int, float)) or scope_tries <= 0:
                continue
            entry = {
                "kind": kind,
                "context": context,
                "trend": scope_trend,
                "rate": stats.get("rate"),
                "recent_rate": stats.get("recent_rate"),
                "wins": stats.get("wins", 0),
                "tries": scope_tries,
                "recent_wins": stats.get("recent_wins", 0),
                "recent_tries": stats.get("recent_tries", 0),
            }
            if (
                best_trend_scope is None
                or entry["trend"] > best_trend_scope["trend"]
                or (
                    entry["trend"] == best_trend_scope["trend"]
                    and entry["tries"] > best_trend_scope["tries"]
                )
                or (
                    entry["trend"] == best_trend_scope["trend"]
                    and entry["tries"] == best_trend_scope["tries"]
                    and (kind, context) < (best_trend_scope["kind"], best_trend_scope["context"])
                )
            ):
                best_trend_scope = entry
            if (
                worst_trend_scope is None
                or entry["trend"] < worst_trend_scope["trend"]
                or (
                    entry["trend"] == worst_trend_scope["trend"]
                    and entry["tries"] > worst_trend_scope["tries"]
                )
                or (
                    entry["trend"] == worst_trend_scope["trend"]
                    and entry["tries"] == worst_trend_scope["tries"]
                    and (kind, context) < (worst_trend_scope["kind"], worst_trend_scope["context"])
                )
            ):
                worst_trend_scope = entry
    slowest_scope = None
    fastest_scope = None
    for kind in sorted(contexts):
        for context in sorted(contexts[kind]):
            avg = contexts[kind][context].get("avg_seconds")
            if not isinstance(avg, (int, float)):
                continue
            if (
                slowest_scope is None
                or avg > slowest_scope["avg_seconds"]
                or (
                    avg == slowest_scope["avg_seconds"]
                    and (kind, context) < (slowest_scope["kind"], slowest_scope["context"])
                )
            ):
                slowest_scope = {
                    "kind": kind,
                    "context": context,
                    "avg_seconds": avg,
                }
            if (
                fastest_scope is None
                or avg < fastest_scope["avg_seconds"]
                or (
                    avg == fastest_scope["avg_seconds"]
                    and (kind, context) < (fastest_scope["kind"], fastest_scope["context"])
                )
            ):
                fastest_scope = {
                    "kind": kind,
                    "context": context,
                    "avg_seconds": avg,
                }
    slowest_recent_scope = None
    fastest_recent_scope = None
    for kind in sorted(contexts):
        for context in sorted(contexts[kind]):
            recent_avg = contexts[kind][context].get("recent_avg_seconds")
            if not isinstance(recent_avg, (int, float)):
                continue
            if (
                slowest_recent_scope is None
                or recent_avg > slowest_recent_scope["recent_avg_seconds"]
                or (
                    recent_avg == slowest_recent_scope["recent_avg_seconds"]
                    and (kind, context)
                    < (slowest_recent_scope["kind"], slowest_recent_scope["context"])
                )
            ):
                slowest_recent_scope = {
                    "kind": kind,
                    "context": context,
                    "recent_avg_seconds": recent_avg,
                }
            if (
                fastest_recent_scope is None
                or recent_avg < fastest_recent_scope["recent_avg_seconds"]
                or (
                    recent_avg == fastest_recent_scope["recent_avg_seconds"]
                    and (kind, context)
                    < (fastest_recent_scope["kind"], fastest_recent_scope["context"])
                )
            ):
                fastest_recent_scope = {
                    "kind": kind,
                    "context": context,
                    "recent_avg_seconds": recent_avg,
                }
    blocked = []
    for item in memory.get("blocked", []):
        if not isinstance(item, dict):
            continue
        entry = dict(item)
        until = parse_ts(item.get("until"))
        if until is None:
            entry["active"] = True
            entry["cooldown_left"] = None
        else:
            active = now_dt < until
            entry["active"] = active
            entry["cooldown_left"] = int((until - now_dt).total_seconds()) if active else 0
        blocked.append(entry)
    return {
        "hit_rate": overall_hit,
        "confidence": round(confidence(tries), 4),
        "explore_confidence": round(confidence(effective_tries), 4),
        "explore_margin": round(explore_margin, 4),
        "explore_margin_base": round(explore_margin_base, 4),
        "explore_margin_uncertainty": round(explore_margin_uncertainty, 4),
        "explore_margin_trend": round(explore_margin_trend, 4),
        "effective_tries": round(effective_tries, 3),
        "wins": wins,
        "tries": tries,
        "last_ts": last_ts,
        "avg_seconds": round(avg_seconds, 3) if avg_seconds is not None else None,
        "recent_avg_seconds": round(recent_avg_seconds, 3) if recent_avg_seconds is not None else None,
        "per_kind": per_kind,
        "slowest_kind": slowest_kind,
        "fastest_kind": fastest_kind,
        "best_kind": best_kind,
        "worst_kind": worst_kind,
        "best_recent_kind": best_recent_kind,
        "worst_recent_kind": worst_recent_kind,
        "best_recent_scope": best_recent_scope,
        "worst_recent_scope": worst_recent_scope,
        "slowest_scope": slowest_scope,
        "fastest_scope": fastest_scope,
        "best_scope": best_scope,
        "worst_scope": worst_scope,
        "best_trend_kind": best_trend_kind,
        "worst_trend_kind": worst_trend_kind,
        "best_trend_scope": best_trend_scope,
        "worst_trend_scope": worst_trend_scope,
        "slowest_recent_scope": slowest_recent_scope,
        "fastest_recent_scope": fastest_recent_scope,
        "slowest_recent_kind": slowest_recent_kind,
        "fastest_recent_kind": fastest_recent_kind,
        "contexts": contexts,
        "explored": _explored_stats(history),
        "recent": recent_summary,
        "trend": trend,
        "recent_outcomes": _overall_recent_outcomes(history),
        "noop_wins": _noop_wins(history),
        "blocked": blocked,
        "last": last_entry,
        "last_observation": memory.get("last_observation"),
    }


def _block_cooldown_seconds(failures, base=BLOCK_COOLDOWN_SECONDS):
    """Return the block cooldown in seconds: base, then double per new failure."""
    failures = max(_int(failures), BLOCK_LIMIT)
    return min(base * (2 ** max(failures - BLOCK_LIMIT, 0)), MAX_COOLDOWN_SECONDS)


def _cooldown_text(seconds):
    """Return a short text like 22h or 2h 30m for a cooldown."""
    seconds = max(_int(seconds), 0)
    if seconds >= 3600:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}h" + (f" {minutes}m" if minutes else "")
    minutes = max(1, (seconds + 59) // 60) if seconds else 0
    return f"{minutes}m"


def _trend_text(trend):
    """Return a trend as a signed percent like +3%, -8% or 0%."""
    points = int(round(trend * 100))
    return f"{points:+d}%" if points else "0%"


def report_line(title, memory, now=None):
    """Return the shared one-line agent report with active blocked count."""
    wins, tries = totals(memory)
    percent = int(round(hit_rate(memory) * 100))
    now_dt = parse_ts(now) if now else datetime.datetime.now(datetime.timezone.utc)
    blocked = 0
    for item in (memory or {}).get("blocked", []):
        if not isinstance(item, dict):
            continue
        until = parse_ts(item.get("until"))
        if until is not None and now_dt >= until:
            continue
        blocked += 1
    return f"agent: {title} · hit rate {percent}% ({wins}/{tries}) · {blocked} blocked"


def changelog_info(root):
    """Return (version, date, error) for the newest CHANGELOG.md entry."""
    path = os.path.join(root, "CHANGELOG.md")
    if not os.path.isfile(path):
        return None, None, "CHANGELOG.md not found"
    try:
        text = read_text(path)
    except (OSError, UnicodeDecodeError) as exc:
        return None, None, "cannot read CHANGELOG.md: " + str(exc)
    match = VERSION_RE.search(text)
    if not match:
        return None, None, "no version heading in CHANGELOG.md"
    version = match.group(1)
    date = match.group(2)
    if not date:
        return version, None, "latest version has no date"
    if not check_skills.is_date(date):
        return version, date, "latest version date is not a valid date"
    return version, date, None


def readme_info(root):
    """Return the README skill count, version line and file state."""
    path = os.path.join(root, "README.md")
    if not os.path.isfile(path):
        return {"exists": False, "count": None, "version": None, "error": "README.md not found"}
    try:
        text = read_text(path)
    except (OSError, UnicodeDecodeError) as exc:
        return {"exists": False, "count": None, "version": None, "error": "cannot read README.md: " + str(exc)}
    count_match = README_COUNT_RE.search(text)
    count = int(count_match.group(1).replace(",", "")) if count_match else None
    version_match = README_VERSION_RE.search(text)
    version = version_match.group(2) if version_match else None
    return {"exists": True, "count": count, "version": version, "error": None}


def _version_key(version):
    return tuple(int(part) for part in version.split("."))


def changelog_history_info(root):
    """Check every CHANGELOG version heading: dates, duplicates and order."""
    path = os.path.join(root, "CHANGELOG.md")
    if not os.path.isfile(path):
        return {
            "ok": False,
            "entries": 0,
            "problems": ["CHANGELOG.md not found"],
            "out_of_order": [],
            "duplicates": [],
            "detail": "CHANGELOG.md not found",
        }
    try:
        text = read_text(path)
    except (OSError, UnicodeDecodeError) as exc:
        detail = "cannot read CHANGELOG.md: " + str(exc)
        return {
            "ok": False,
            "entries": 0,
            "problems": [detail],
            "out_of_order": [],
            "duplicates": [],
            "detail": detail,
        }
    headings = list(CHANGELOG_HEADING_RE.finditer(text))
    if not headings:
        detail = "no version heading in CHANGELOG.md"
        return {
            "ok": False,
            "entries": 0,
            "problems": [detail],
            "out_of_order": [],
            "duplicates": [],
            "detail": detail,
        }
    problems = []
    seen = set()
    duplicates = []
    versions = []
    for match in headings:
        version, date = match.group(1), match.group(2)
        versions.append(version)
        if version in seen:
            duplicates.append(version)
            problems.append(f"duplicate version {version}")
        seen.add(version)
        if not date:
            problems.append(f"{version} has no date")
        elif not check_skills.is_date(date):
            problems.append(f"{version} date is not valid: {date}")
    out_of_order = []
    for previous, current in zip(versions, versions[1:]):
        if _version_key(previous) <= _version_key(current):
            out_of_order.append(f"{previous} before {current}")
    if out_of_order:
        problems.append("versions are not newest first: " + ", ".join(out_of_order[:3]))
    if problems:
        detail = "; ".join(problems[:3])
        if len(problems) > 3:
            detail += f" (+{len(problems) - 3} more)"
    else:
        detail = f"{len(headings)} CHANGELOG entries have valid dates, are unique and newest first"
    return {
        "ok": not problems,
        "entries": len(headings),
        "problems": problems,
        "out_of_order": out_of_order,
        "duplicates": sorted(set(duplicates)),
        "detail": detail,
    }


def readme_agent_info(root):
    """Check that README.md has the Repo agent section from the spec."""
    path = os.path.join(root, "README.md")
    if not os.path.isfile(path):
        return {"ok": False, "missing": ["README.md"], "detail": "README.md not found"}
    try:
        text = read_text(path)
    except (OSError, UnicodeDecodeError) as exc:
        return {"ok": False, "missing": ["README.md"], "detail": "cannot read README.md: " + str(exc)}
    missing = []
    if "## Repo agent" not in text:
        missing.append("Repo agent section")
    for word in ("OBSERVE", "DECIDE", "ACT", "LEARN"):
        if word not in text:
            missing.append(word + " step")
    if ".agent/memory.json" not in text:
        missing.append("memory file path")
    for command in ("run", "status", "reset-memory"):
        if not re.search(r"python\s+tools/agent\.py\s+" + re.escape(command) + r"\b", text):
            missing.append("agent.py " + command + " command")
    if not REPORT_LINE_RE.search(text):
        missing.append("report line example")
    if missing:
        return {
            "ok": False,
            "missing": missing,
            "detail": "README Repo agent section is missing: " + ", ".join(missing),
        }
    return {
        "ok": True,
        "missing": [],
        "detail": "README Repo agent section has the loop, CLI, memory path and report line",
    }


def _md_cell(value):
    """Return text that is safe inside one markdown table cell."""
    return str(value).replace("|", "\\|")


def _short_text(value, limit=60):
    """Return one-line text cut to a short markdown table cell."""
    text = " ".join(str(value or "").split())
    if len(text) > limit:
        text = text[: limit - 3] + "..."
    if not text:
        text = "(no description)"
    return text


def _duplicate_detail(path):
    """Return (risk, short description) for one duplicate skill folder."""
    parsed = skill_meta.read_front_matter(path)
    if parsed is None:
        return "none", "(cannot read SKILL.md)"
    fields, _, fm_error = parsed
    if fm_error:
        return "none", "(" + fm_error + ")"
    risk = str(fields.get("risk") or "none").strip() or "none"
    return risk, _short_text(fields.get("description"))


def duplicate_report_text(groups, details=None):
    """Return the markdown text of the duplicate skill name report."""
    details = details or {}
    folders = sum(len(item.get("folders") or []) for item in groups)
    lines = [
        "# Duplicate skill names",
        "",
        "Folders that share the same name after lowercase and punctuation cleanup.",
        "Review them by hand. The repo agent only lists them and never deletes skills.",
        "",
        f"{len(groups)} groups, {folders} folders.",
        "",
        "| Name | Folder | Risk | Description |",
        "| --- | --- | --- | --- |",
    ]
    for item in groups:
        key = item.get("key", "")
        for name in item.get("folders") or []:
            detail = details.get(name) or {}
            risk = detail.get("risk", "none")
            description = detail.get("description", "")
            lines.append(f"| `{key}` | `{name}` | {_md_cell(risk)} | {_md_cell(description)} |")
    return "\n".join(lines) + "\n"


def duplicates_info(root, skills=None):
    """Return groups of skill folders whose cleaned name matches."""
    try:
        if skills is None:
            skills = skill_meta.list_skills(root)
    except OSError as exc:
        return {"groups": [], "folders": 0, "details": {}, "report_current": False, "error": str(exc)}
    by_name = {}
    paths = {}
    for folder, path in skills:
        paths[folder] = path
        key = re.sub(r"[^a-z0-9]+", "-", folder.lower()).strip("-")
        if not key:
            continue
        by_name.setdefault(key, []).append(folder)
    groups = []
    folders = 0
    for key in sorted(by_name):
        names = sorted(by_name[key])
        if len(names) > 1:
            groups.append({"key": key, "folders": names})
            folders += len(names)
    details = {}
    for group in groups:
        for name in group["folders"]:
            risk, description = _duplicate_detail(paths.get(name, ""))
            details[name] = {"risk": risk, "description": description}
    report_current = False
    path = os.path.join(root, DUPLICATE_REPORT_PATH)
    if groups and os.path.isfile(path):
        try:
            report_current = read_text(path) == duplicate_report_text(groups, details)
        except (OSError, UnicodeDecodeError):
            report_current = False
    return {
        "groups": groups,
        "folders": folders,
        "details": details,
        "report_current": report_current,
        "error": None,
    }


def _error_items_from_samples(samples):
    """Group (folder, message) error samples into sorted [folder, messages]."""
    grouped = {}
    for sample in samples or []:
        if not isinstance(sample, (list, tuple)) or len(sample) != 2:
            continue
        folder, message = sample
        grouped.setdefault(str(folder), []).append(str(message))
    return [[folder, grouped[folder]] for folder in sorted(grouped, key=lambda name: name.lower())]


def _collect_skill_errors(root):
    """Return [folder, messages] for every skill with errors right now."""

    def worker(item):
        folder, path = item
        parsed = skill_meta.read_front_matter(path)
        if parsed is None:
            errors = ["cannot read SKILL.md"] if os.path.isfile(path) else ["missing SKILL.md"]
        else:
            fields, multiline, fm_error = parsed
            errors, _ = check_skills.check_skill(folder, fields, multiline, fm_error)
        if not errors:
            return None
        return [folder, list(errors)]

    matches = skill_meta.map_skills(root, worker)
    items = [item for item in matches if item]
    items.sort(key=lambda item: item[0].lower())
    return items


def skill_errors_report_text(items):
    """Return the markdown text of the skill errors report."""
    skills = len(items)
    errors = sum(len(messages) for _, messages in items)
    counts = {}
    for _, messages in items:
        for message in messages:
            counts[message] = counts.get(message, 0) + 1
    lines = [
        "# Skill errors",
        "",
        "Skills with errors from tools/check_skills.py.",
        "Review them by hand. The repo agent only lists them and never edits skills here.",
        "",
        f"{skills:,} skills with errors, {errors:,} errors.",
        "",
        "## Counts by error",
        "",
        "| Error | Skills |",
        "| --- | --- |",
    ]
    for message in sorted(counts, key=lambda name: (-counts[name], name)):
        lines.append(f"| `{message}` | {counts[message]:,} |")
    lines.extend(["", "## Skills", "", "| Skill | Errors |", "| --- | --- |"])
    for folder, messages in items:
        names = ", ".join(f"`{message}`" for message in messages)
        lines.append(f"| `{folder}` | {names} |")
    return "\n".join(lines) + "\n"


def skill_errors_info(root, items=None):
    """Return the current skill error list and whether the report is up to date."""
    if items is None:
        try:
            items = _collect_skill_errors(root)
        except OSError as exc:
            return {
                "skills": 0,
                "errors": 0,
                "items": [],
                "report_current": False,
                "error": str(exc),
            }
    clean = []
    for item in items or []:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            continue
        messages = [str(message) for message in item[1] or []]
        if messages:
            clean.append([str(item[0]), messages])
    skills = len(clean)
    errors = sum(len(messages) for _, messages in clean)
    if not skills:
        return {"skills": 0, "errors": 0, "items": [], "report_current": True, "error": None}
    path = os.path.join(root, SKILL_ERRORS_REPORT_PATH)
    report_current = False
    if os.path.isfile(path):
        try:
            report_current = read_text(path) == skill_errors_report_text(clean)
        except (OSError, UnicodeDecodeError):
            report_current = False
    return {
        "skills": skills,
        "errors": errors,
        "items": clean,
        "report_current": report_current,
        "error": None,
    }


def warning_report_text(total, with_warnings, warnings, warning_kinds):
    """Return the markdown text of the skill warnings report."""
    lines = [
        "# Skill warnings",
        "",
        "Warning counts from tools/check_skills.py.",
        "",
        f"{_int(total):,} skills checked, {_int(with_warnings):,} with warnings, {_int(warnings):,} warnings.",
        "",
        "| Warning | Skills |",
        "| --- | --- |",
    ]
    counts = warning_kinds or {}
    for message in sorted(counts, key=lambda name: (-_int(counts[name]), str(name))):
        lines.append(f"| `{message}` | {_int(counts[message]):,} |")
    return "\n".join(lines) + "\n"


def warning_report_info(root, total, with_warnings, warnings, warning_kinds):
    """Return warning counts and whether the warnings report is up to date."""
    warnings = _int(warnings)
    with_warnings = _int(with_warnings)
    if warnings <= 0:
        return {"warnings": 0, "skills": 0, "report_current": True, "error": None}
    path = os.path.join(root, WARNING_REPORT_PATH)
    report_current = False
    if os.path.isfile(path):
        try:
            report_current = read_text(path) == warning_report_text(
                total, with_warnings, warnings, warning_kinds
            )
        except (OSError, UnicodeDecodeError):
            report_current = False
    return {
        "warnings": warnings,
        "skills": with_warnings,
        "report_current": report_current,
        "error": None,
    }


def skill_name_problems(folder):
    """Return the name style problems for one skill folder name."""
    problems = []
    if folder != folder.lower():
        problems.append("uppercase")
    if "_" in folder:
        problems.append("underscore")
    if " " in folder:
        problems.append("space")
    if "." in folder:
        problems.append("dot")
    if not problems and not NAME_STYLE_RE.match(folder):
        problems.append("other")
    return problems


def skill_names_report_text(items, total):
    """Return the markdown text of the skill folder names report."""
    problems = {}
    for _, labels in items:
        for label in labels:
            problems[label] = problems.get(label, 0) + 1
    lines = [
        "# Skill folder names",
        "",
        "Folders whose name is not lowercase kebab-case (a leading dash is allowed)",
        "and not already listed in the duplicate report.",
        "Review them by hand. The repo agent only lists them and never renames or deletes skills.",
        "",
        f"{len(items):,} folders need review, out of {_int(total):,} skills.",
        "",
        "| Problem | Folders |",
        "| --- | --- |",
    ]
    for label in sorted(problems, key=lambda name: (-problems[name], name)):
        lines.append(f"| `{label}` | {problems[label]:,} |")
    lines.extend(["", "## Folders", "", "| Folder | Problems |", "| --- | --- |"])
    for folder, labels in items:
        text = ", ".join(f"`{label}`" for label in labels)
        lines.append(f"| `{folder}` | {text} |")
    return "\n".join(lines) + "\n"


def skill_names_info(root, skills=None, skip_folders=None):
    """Return skill folders whose name is not lowercase kebab-case.

    Folders in skip_folders (the duplicate report groups) are left out so
    the same folder is not listed in two reports.
    """
    try:
        if skills is None:
            skills = skill_meta.list_skills(root)
    except OSError as exc:
        return {"items": [], "total": 0, "problems": {}, "report_current": False, "error": str(exc)}
    skip = set(skip_folders or [])
    total = len(skills)
    items = []
    problems = {}
    for folder, _ in skills:
        if folder in skip:
            continue
        labels = skill_name_problems(folder)
        if not labels:
            continue
        items.append([folder, labels])
        for label in labels:
            problems[label] = problems.get(label, 0) + 1
    items.sort(key=lambda item: item[0].lower())
    if not items:
        return {"items": [], "total": total, "problems": {}, "report_current": True, "error": None}
    path = os.path.join(root, SKILL_NAMES_REPORT_PATH)
    report_current = False
    if os.path.isfile(path):
        try:
            report_current = read_text(path) == skill_names_report_text(items, total)
        except (OSError, UnicodeDecodeError):
            report_current = False
    return {
        "items": items,
        "total": total,
        "problems": problems,
        "report_current": report_current,
        "error": None,
    }


def _agent_index_files(root):
    """Return the (name, description) pairs for the agent files that exist."""
    folder = os.path.join(root, ".agent")
    existing = []
    if os.path.isdir(folder):
        for name, description in AGENT_INDEX_FILES:
            if os.path.isfile(os.path.join(folder, name)):
                existing.append((name, description))
    return existing


def agent_readme_text(files):
    """Return the markdown text of the .agent/README.md index."""
    lines = [
        "# Agent files",
        "",
        "Files the repo agent (tools/agent.py) keeps in this folder. The agent runs with no LLM.",
        "",
    ]
    for name, description in files:
        lines.append(f"- `{name}`: {description}")
    lines.extend(
        [
            "",
            "Commands: `python tools/agent.py run`, `python tools/agent.py status` and",
            "`python tools/agent.py reset-memory`.",
        ]
    )
    return "\n".join(lines) + "\n"


def agent_readme_info(root):
    """Check that .agent/README.md lists the agent files once two reports exist."""
    files = _agent_index_files(root)
    reports = [name for name, _ in files if name != "memory.json"]
    if len(reports) < AGENT_INDEX_MIN_REPORTS:
        return {
            "ok": True,
            "current": False,
            "reports": len(reports),
            "files": [name for name, _ in files],
            "detail": "no agent index needed yet",
        }
    path = os.path.join(root, AGENT_INDEX_PATH)
    expected = agent_readme_text(files)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == expected
        except (OSError, UnicodeDecodeError):
            current = False
    if current:
        return {
            "ok": True,
            "current": True,
            "reports": len(reports),
            "files": [name for name, _ in files],
            "detail": f"agent index lists {len(files)} files",
        }
    return {
        "ok": False,
        "current": False,
        "reports": len(reports),
        "files": [name for name, _ in files],
        "detail": f"{len(files)} agent files; {AGENT_INDEX_PATH} is missing or old",
    }


def docs_reports_info(root):
    """Check that README.md and tools/README.md mention every report that exists."""
    folder = os.path.join(root, ".agent")
    existing = []
    if os.path.isdir(folder):
        for name in REPORT_FILES:
            if os.path.isfile(os.path.join(folder, name)):
                existing.append(name)
    if not existing:
        return {"ok": True, "reports": [], "missing": {}, "detail": "no agent reports to mention"}
    missing = {}
    for rel in ("README.md", os.path.join("tools", "README.md")):
        label = rel.replace(os.sep, "/")
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            missing[label] = list(existing)
            continue
        try:
            text = read_text(path)
        except (OSError, UnicodeDecodeError):
            missing[label] = list(existing)
            continue
        absent = [name for name in existing if name not in text]
        if absent:
            missing[label] = absent
    if missing:
        parts = [f"{label}: " + ", ".join(names) for label, names in missing.items()]
        return {
            "ok": False,
            "reports": existing,
            "missing": missing,
            "detail": "docs do not mention agent reports: " + "; ".join(parts),
        }
    return {
        "ok": True,
        "reports": existing,
        "missing": {},
        "detail": f"{len(existing)} agent reports are mentioned in README.md and tools/README.md",
    }


def _risk_totals(counts):
    """Return (total, high_or_critical, missing) from a risk counts map."""
    counts = counts or {}
    total = sum(_int(counts.get(key)) for key in RISK_ORDER)
    risky = _int(counts.get("high")) + _int(counts.get("critical"))
    missing = _int(counts.get("missing")) + _int(counts.get("no front matter"))
    return total, risky, missing


def risk_report_text(counts, items):
    """Return the markdown text of the skill risk report."""
    counts = counts or {}
    total, risky, missing = _risk_totals(counts)
    lines = [
        "# Skill risks",
        "",
        "Risk values from SKILL.md front matter.",
        "Review high and critical skills by hand. The repo agent only lists them and never edits skills.",
        "",
        f"{total:,} skills checked: {risky:,} high or critical, {missing:,} missing risk.",
        "",
        "| Risk | Skills |",
        "| --- | --- |",
    ]
    for key in RISK_ORDER:
        count = _int(counts.get(key))
        if count:
            lines.append(f"| `{key}` | {count:,} |")
    lines.append("")
    if items:
        lines.extend(
            [
                "## High and critical skills",
                "",
                "| Skill | Risk | Description |",
                "| --- | --- | --- |",
            ]
        )
        for folder, risk, description in items:
            lines.append(
                f"| `{folder}` | `{risk}` | {_md_cell(_short_text(description))} |"
            )
    else:
        lines.append("No high or critical skills.")
    return "\n".join(lines) + "\n"


def risk_report_info(root, scan):
    """Check the skill risk report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "counts": {},
            "high_critical": 0,
            "missing": 0,
            "invalid": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    counts = scan.get("risk_counts") or {}
    items = scan.get("risk_items") or []
    _, risky, missing = _risk_totals(counts)
    invalid = _int(counts.get("invalid"))
    base = {
        "counts": {key: _int(counts.get(key)) for key in RISK_ORDER},
        "high_critical": risky,
        "missing": missing,
        "invalid": invalid,
        "error": None,
    }
    if risky == 0 and missing == 0:
        return dict(
            base,
            ok=True,
            report_current=False,
            detail="no risky or missing risk skills to report",
        )
    path = os.path.join(root, RISK_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == risk_report_text(counts, items)
        except (OSError, UnicodeDecodeError):
            current = False
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{risky:,} high or critical skills, {missing:,} missing risk listed in {RISK_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        report_current=False,
        detail=f"{risky:,} high or critical skills, {missing:,} missing risk; {RISK_REPORT_PATH} is missing or old",
    )


def _description_groups(scan):
    """Return the duplicate description groups worth reporting."""
    groups = []
    for group in (scan or {}).get("duplicate_descriptions") or []:
        if not isinstance(group, dict):
            continue
        description = group.get("description")
        if not isinstance(description, str) or len(description) < DESCRIPTION_MIN_CHARS:
            continue
        items = []
        for item in group.get("items") or []:
            if isinstance(item, (list, tuple)) and len(item) == 2:
                items.append((str(item[0]), str(item[1])))
        if len(items) > 1:
            groups.append({"description": description, "items": items})
    return groups


def description_report_text(groups):
    """Return the markdown text of the duplicate skill description report."""
    skills = sum(len(group.get("items") or []) for group in groups)
    lines = [
        "# Duplicate skill descriptions",
        "",
        f"Skills that share the same description text (at least {DESCRIPTION_MIN_CHARS} characters).",
        "Review them by hand. The repo agent only lists them and never deletes skills.",
        "",
        f"{len(groups)} groups, {skills} skills.",
        "",
        "| Description | Skill | Risk |",
        "| --- | --- | --- |",
    ]
    for group in groups:
        description = _md_cell(_short_text(group.get("description"), 60))
        for folder, risk in group.get("items") or []:
            lines.append(f"| {description} | `{folder}` | {_md_cell(risk)} |")
    return "\n".join(lines) + "\n"


def description_report_info(root, scan):
    """Check the duplicate skill description report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "groups": 0,
            "skills": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    groups = _description_groups(scan)
    skills = sum(len(group["items"]) for group in groups)
    base = {"groups": len(groups), "skills": skills, "report_current": False, "error": None}
    if not groups:
        return dict(base, ok=True, detail="no duplicate skill descriptions to report")
    path = os.path.join(root, DESCRIPTION_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == description_report_text(groups)
        except (OSError, UnicodeDecodeError):
            current = False
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{len(groups):,} description groups ({skills:,} skills) listed in {DESCRIPTION_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{len(groups):,} description groups ({skills:,} skills); {DESCRIPTION_REPORT_PATH} is missing or old",
    )


def _list_report_data(scan, count_key, tagged_key, untagged_key, limit):
    counts = {}
    for item, count in ((scan or {}).get(count_key) or {}).items():
        value = _int(count)
        if value > 0:
            counts[str(item)] = value
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return {
        "total": _int((scan or {}).get("total")),
        "tagged": _int((scan or {}).get(tagged_key)),
        "untagged": _int((scan or {}).get(untagged_key)),
        "distinct": len(counts),
        "uses": sum(counts.values()),
        "limit": limit,
        "items": [[item, count] for item, count in ranked[:limit]],
    }


def _list_report_text(data, title, noun, column):
    data = data or {}
    lines = [
        f"# {title}",
        "",
        f"{column}s from SKILL.md front matter.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('tagged')):,} with {noun}, "
        f"{_int(data.get('untagged')):,} without {noun}. "
        f"{_int(data.get('distinct')):,} different {noun} in {_int(data.get('uses')):,} uses.",
        "",
        f"Top {_int(data.get('limit'))} {noun} by skill count.",
        "",
        f"| {column} | Skills |",
        "| --- | --- |",
    ]
    for item, count in data.get("items") or []:
        safe = _md_cell(item).replace("`", "'")
        lines.append(f"| `{safe}` | {_int(count):,} |")
    return "\n".join(lines) + "\n"


def _list_report_info(root, scan, path, data, min_count, noun, title, column):
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "count": 0,
            "skills": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    base = {
        "count": data["distinct"],
        "skills": data["tagged"],
        "report_current": False,
        "error": None,
    }
    if data["distinct"] < min_count:
        return dict(base, ok=True, detail=f"no {column.lower()} report needed yet")
    report_path = os.path.join(root, path)
    current = False
    if os.path.isfile(report_path):
        try:
            current = read_text(report_path) == _list_report_text(data, title, noun, column)
        except (OSError, UnicodeDecodeError):
            current = False
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{data['distinct']:,} {noun} in {data['tagged']:,} skills listed in {path}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{data['distinct']:,} {noun} in {data['tagged']:,} skills; {path} is missing or old",
    )


def tag_report_data(scan):
    """Return the data shown in the skill tag report."""
    return _list_report_data(scan, "tag_counts", "tagged_skills", "untagged_skills", TAG_REPORT_LIMIT)


def tag_report_text(data):
    """Return the markdown text of the skill tag report."""
    return _list_report_text(data, "Skill tags", "tags", "Tag")


def tag_report_info(root, scan):
    """Check the skill tag report against the current scan."""
    data = tag_report_data(scan)
    info = _list_report_info(
        root, scan, TAG_REPORT_PATH, data, TAG_REPORT_MIN_TAGS, "tags", "Skill tags", "Tag"
    )
    return {
        "ok": info["ok"],
        "tags": info["count"],
        "skills": info["skills"],
        "report_current": info["report_current"],
        "error": info["error"],
        "detail": info["detail"],
    }


def tool_report_data(scan):
    """Return the data shown in the skill tool report."""
    return _list_report_data(scan, "tool_counts", "tooled_skills", "untooled_skills", TOOL_REPORT_LIMIT)


def tool_report_text(data):
    """Return the markdown text of the skill tool report."""
    return _list_report_text(data, "Skill tools", "tools", "Tool")


def tool_report_info(root, scan):
    """Check the skill tool report against the current scan."""
    data = tool_report_data(scan)
    info = _list_report_info(
        root, scan, TOOL_REPORT_PATH, data, TOOL_REPORT_MIN_TOOLS, "tools", "Skill tools", "Tool"
    )
    return {
        "ok": info["ok"],
        "tools": info["count"],
        "skills": info["skills"],
        "report_current": info["report_current"],
        "error": info["error"],
        "detail": info["detail"],
    }


def _ranked_counts(raw, limit):
    counts = {}
    for item, count in (raw or {}).items():
        value = _int(count)
        if value > 0:
            counts[str(item)] = value
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return len(counts), [[item, count] for item, count in ranked[:limit]]


def source_report_data(scan):
    """Return the data shown in the skill source report."""
    source_count, sources = _ranked_counts((scan or {}).get("source_counts"), SOURCE_REPORT_LIMIT)
    author_count, authors = _ranked_counts((scan or {}).get("author_counts"), SOURCE_REPORT_LIMIT)
    return {
        "total": _int((scan or {}).get("total")),
        "sourced": _int((scan or {}).get("sourced_skills")),
        "unsourced": _int((scan or {}).get("unsourced_skills")),
        "authored": _int((scan or {}).get("authored_skills")),
        "unauthored": _int((scan or {}).get("unauthored_skills")),
        "source_count": source_count,
        "author_count": author_count,
        "limit": SOURCE_REPORT_LIMIT,
        "sources": sources,
        "authors": authors,
    }


def _source_rows(lines, title, column, items):
    lines.extend(["", title, "", f"| {column} | Skills |", "| --- | --- |"])
    for item, count in items:
        safe = _md_cell(_short_text(item, 80)).replace("`", "'")
        lines.append(f"| `{safe}` | {_int(count):,} |")


def source_report_text(data):
    """Return the markdown text of the skill source report."""
    data = data or {}
    lines = [
        "# Skill sources",
        "",
        "Source and author from SKILL.md front matter.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('sourced')):,} with a source, "
        f"{_int(data.get('unsourced')):,} without a source. "
        f"{_int(data.get('source_count')):,} different sources.",
        f"{_int(data.get('total')):,} skills: {_int(data.get('authored')):,} with an author, "
        f"{_int(data.get('unauthored')):,} without an author. "
        f"{_int(data.get('author_count')):,} different authors.",
    ]
    _source_rows(
        lines,
        f"Top {_int(data.get('limit'))} sources by skill count.",
        "Source",
        data.get("sources") or [],
    )
    _source_rows(
        lines,
        f"Top {_int(data.get('limit'))} authors by skill count.",
        "Author",
        data.get("authors") or [],
    )
    return "\n".join(lines) + "\n"


def source_report_info(root, scan):
    """Check the skill source report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "sources": 0,
            "authors": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = source_report_data(scan)
    base = {
        "sources": data["source_count"],
        "authors": data["author_count"],
        "report_current": False,
        "error": None,
    }
    if max(data["source_count"], data["author_count"]) < SOURCE_REPORT_MIN_VALUES:
        return dict(base, ok=True, detail="no source report needed yet")
    path = os.path.join(root, SOURCE_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == source_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{data['source_count']:,} sources, {data['author_count']:,} authors "
            f"listed in {SOURCE_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{data['source_count']:,} sources, {data['author_count']:,} authors; "
        f"{SOURCE_REPORT_PATH} is missing or old",
    )


def _date_counts(raw):
    counts = {}
    for key, value in (raw or {}).items():
        count = _int(value)
        if count > 0:
            counts[str(key)] = count
    return counts


def date_report_data(scan):
    """Return the data shown in the skill date report."""
    scan = scan or {}
    months = _date_counts(scan.get("date_counts"))
    years = _date_counts(scan.get("year_counts"))
    total = _int(scan.get("total"))
    dated = _int(scan.get("dated_skills"))
    return {
        "total": total,
        "dated": dated,
        "undated": max(total - dated, 0),
        "missing": _int(scan.get("date_missing_skills")),
        "invalid": _int(scan.get("date_invalid_skills")),
        "no_front_matter": _int(scan.get("date_no_front_matter")),
        "month_count": len(months),
        "year_count": len(years),
        "months": [[key, months[key]] for key in sorted(months, reverse=True)[:DATE_REPORT_LIMIT]],
        "years": [[key, years[key]] for key in sorted(years, reverse=True)[:DATE_REPORT_LIMIT]],
    }


def _date_report_needed(data):
    return (
        data["month_count"] >= DATE_REPORT_MIN_MONTHS
        or data["year_count"] >= DATE_REPORT_MIN_YEARS
    )


def date_report_text(data):
    """Return the markdown text of the skill date report."""
    data = data or {}
    lines = [
        "# Skill dates",
        "",
        "date_added from SKILL.md front matter.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('dated')):,} with a valid date, "
        f"{_int(data.get('undated')):,} without a valid date.",
        f"{_int(data.get('year_count')):,} different years and "
        f"{_int(data.get('month_count')):,} different months.",
        "",
        "| Date state | Skills |",
        "| --- | --- |",
        f"| `valid` | {_int(data.get('dated')):,} |",
        f"| `missing` | {_int(data.get('missing')):,} |",
        f"| `invalid` | {_int(data.get('invalid')):,} |",
        f"| `no front matter` | {_int(data.get('no_front_matter')):,} |",
        "",
        "## By year",
        "",
        "| Year | Skills |",
        "| --- | --- |",
    ]
    for year, count in data.get("years") or []:
        lines.append(f"| `{year}` | {_int(count):,} |")
    lines.extend(["", "## By month", "", "| Month | Skills |", "| --- | --- |"])
    for month, count in data.get("months") or []:
        lines.append(f"| `{month}` | {_int(count):,} |")
    return "\n".join(lines) + "\n"


def date_report_info(root, scan):
    """Check the skill date report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "dated": 0,
            "months": 0,
            "years": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = date_report_data(scan)
    base = {
        "dated": data["dated"],
        "months": data["month_count"],
        "years": data["year_count"],
        "report_current": False,
        "error": None,
    }
    if not _date_report_needed(data):
        return dict(base, ok=True, detail="no date report needed yet")
    path = os.path.join(root, DATE_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == date_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = (
        f"{data['dated']:,} dated skills ({data['year_count']} years, "
        f"{data['month_count']} months)"
    )
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {DATE_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {DATE_REPORT_PATH} is missing or old",
    )


def _size_report_counts(raw):
    raw = raw or {}
    counts = {}
    for label, _ in check_skills.SIZE_BUCKETS:
        value = _int(raw.get(label))
        if value > 0:
            counts[label] = value
    return counts


def size_report_data(scan):
    """Return the data shown in the skill size report."""
    scan = scan or {}
    counts = _size_report_counts(scan.get("size_counts"))
    largest = []
    for item in scan.get("largest_skills") or []:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            largest.append([str(item[0]), _int(item[1])])
    total = _int(scan.get("total"))
    sized = _int(scan.get("sized_skills"))
    return {
        "total": total,
        "sized": sized,
        "unsized": max(total - sized, 0),
        "total_bytes": _int(scan.get("total_bytes")),
        "bucket_count": len(counts),
        "counts": [[label, counts[label]] for label, _ in check_skills.SIZE_BUCKETS if label in counts],
        "largest": largest[:SIZE_REPORT_LIMIT],
    }


def _size_report_needed(data):
    return data["bucket_count"] >= SIZE_REPORT_MIN_BUCKETS


def size_report_text(data):
    """Return the markdown text of the skill size report."""
    data = data or {}
    lines = [
        "# Skill sizes",
        "",
        "SKILL.md file sizes.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('sized')):,} readable files, "
        f"{_int(data.get('bucket_count')):,} size groups, "
        f"{_int(data.get('total_bytes')):,} bytes total.",
        "",
        "| Size | Skills |",
        "| --- | --- |",
    ]
    for label, count in data.get("counts") or []:
        lines.append(f"| `{label}` | {_int(count):,} |")
    lines.extend(["", "## Largest skills", "", "| Skill | Bytes |", "| --- | --- |"])
    for folder, size in data.get("largest") or []:
        safe = _md_cell(folder).replace("`", "'")
        lines.append(f"| `{safe}` | {_int(size):,} |")
    return "\n".join(lines) + "\n"


def size_report_info(root, scan):
    """Check the skill size report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "sized": 0,
            "buckets": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = size_report_data(scan)
    base = {
        "sized": data["sized"],
        "buckets": data["bucket_count"],
        "report_current": False,
        "error": None,
    }
    if not _size_report_needed(data):
        return dict(base, ok=True, detail="no size report needed yet")
    path = os.path.join(root, SIZE_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == size_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['sized']:,} skills in {data['bucket_count']} size groups"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {SIZE_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {SIZE_REPORT_PATH} is missing or old",
    )


def coverage_report_data(scan):
    """Return the data shown in the skill coverage report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    risk_counts = scan.get("risk_counts") or {}
    risk_valid = sum(_int(risk_counts.get(key)) for key in check_skills.RISKS)
    values = {
        "name": _int(scan.get("named_skills")),
        "description": _int(scan.get("described_skills")),
        "risk": risk_valid,
        "date": _int(scan.get("dated_skills")),
        "source": _int(scan.get("sourced_skills")),
        "author": _int(scan.get("authored_skills")),
        "tags": _int(scan.get("tagged_skills")),
        "tools": _int(scan.get("tooled_skills")),
    }
    rows = []
    for key, label in COVERAGE_FIELDS:
        with_field = max(values[key], 0)
        missing = max(total - with_field, 0)
        percent = round(with_field * 100.0 / total, 1) if total else 0.0
        rows.append([label, with_field, missing, percent])
    return {"total": total, "field_count": len(rows), "rows": rows}


def _coverage_report_needed(data):
    return data["total"] >= COVERAGE_REPORT_MIN_SKILLS


def coverage_report_text(data):
    """Return the markdown text of the skill coverage report."""
    data = data or {}
    lines = [
        "# Skill coverage",
        "",
        "Front matter field coverage for every skill.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('field_count'))} fields checked.",
        "",
        "| Field | With field | Missing | Coverage |",
        "| --- | --- | --- | --- |",
    ]
    for label, with_field, missing, percent in data.get("rows") or []:
        lines.append(f"| {label} | {_int(with_field):,} | {_int(missing):,} | {percent:.1f}% |")
    return "\n".join(lines) + "\n"


def coverage_report_info(root, scan):
    """Check the skill coverage report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "fields": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = coverage_report_data(scan)
    base = {
        "total": data["total"],
        "fields": data["field_count"],
        "report_current": False,
        "error": None,
    }
    if not _coverage_report_needed(data):
        return dict(base, ok=True, detail="no coverage report needed yet")
    path = os.path.join(root, COVERAGE_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == coverage_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['total']:,} skills and {data['field_count']} fields"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {COVERAGE_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {COVERAGE_REPORT_PATH} is missing or old",
    )


def description_length_report_data(scan):
    """Return the data shown in the skill description length report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    described = _int(scan.get("described_skills"))
    missing = max(total - described, 0)
    counts = scan.get("description_length_counts") or {}
    rows = []
    for key, label in DESCRIPTION_LENGTH_BUCKETS:
        value = missing if key == "missing" else _int(counts.get(key))
        rows.append([label, max(value, 0)])
    shortest = []
    for entry in scan.get("shortest_descriptions") or []:
        if isinstance(entry, (list, tuple)) and len(entry) == 3:
            shortest.append([str(entry[0]), _int(entry[1]), str(entry[2])])
    return {
        "total": total,
        "described": described,
        "missing": missing,
        "rows": rows,
        "shortest": shortest,
    }


def _description_length_report_needed(data):
    return data["total"] >= DESCRIPTION_LENGTH_REPORT_MIN_SKILLS


def description_length_report_text(data):
    """Return the markdown text of the skill description length report."""
    data = data or {}
    lines = [
        "# Skill description lengths",
        "",
        "Description length groups for every skill.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('described')):,} with a description, "
        f"{_int(data.get('missing')):,} missing.",
        "",
        "| Length | Skills |",
        "| --- | --- |",
    ]
    for label, count in data.get("rows") or []:
        lines.append(f"| {label} | {_int(count):,} |")
    lines.extend(
        [
            "",
            "## Shortest descriptions",
            "",
            "| Skill | Chars | Description |",
            "| --- | --- | --- |",
        ]
    )
    shortest = data.get("shortest") or []
    if shortest:
        for folder, length, text in shortest:
            lines.append(f"| `{folder}` | {_int(length):,} | {_md_cell(text)} |")
    else:
        lines.append("| none | 0 | - |")
    return "\n".join(lines) + "\n"


def description_length_report_info(root, scan):
    """Check the skill description length report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "described": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = description_length_report_data(scan)
    base = {
        "total": data["total"],
        "described": data["described"],
        "report_current": False,
        "error": None,
    }
    if not _description_length_report_needed(data):
        return dict(base, ok=True, detail="no description length report needed yet")
    path = os.path.join(root, DESCRIPTION_LENGTH_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == description_length_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['total']:,} skills, {data['described']:,} with a description"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {DESCRIPTION_LENGTH_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {DESCRIPTION_LENGTH_REPORT_PATH} is missing or old",
    )


def source_risks_report_data(scan):
    """Return the data shown in the skill source risk report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    sourced = _int(scan.get("sourced_skills"))
    risk_counts = scan.get("risk_counts") or {}
    risky = _int(risk_counts.get("high")) + _int(risk_counts.get("critical"))
    risky_counts = scan.get("source_risky_counts") or {}
    source_counts = scan.get("source_counts") or {}
    rows = []
    for source, count in risky_counts.items():
        risky_count = max(_int(count), 0)
        if risky_count <= 0:
            continue
        total_count = max(_int(source_counts.get(source)), 0)
        share = round(risky_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(source), risky_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    source_total = len(rows)
    rows = rows[:SOURCE_RISKS_REPORT_LIMIT]
    return {
        "total": total,
        "sourced": sourced,
        "risky": risky,
        "sources": source_total,
        "rows": rows,
    }


def _source_risks_report_needed(data):
    return data["total"] >= SOURCE_RISKS_REPORT_MIN_SKILLS and data["risky"] > 0


def source_risks_report_text(data):
    """Return the markdown text of the skill source risk report."""
    data = data or {}
    lines = [
        "# Skill source risks",
        "",
        "High and critical risk skills by source.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('sourced')):,} with a source, "
        f"{_int(data.get('risky')):,} high or critical skills, "
        f"{_int(data.get('sources')):,} sources with high or critical skills.",
        "",
        f"Top {SOURCE_RISKS_REPORT_LIMIT} sources by high or critical count.",
        "",
        "| Source | High or critical | Total skills | Risk share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for source, risky, total, share in rows:
            lines.append(
                f"| `{_md_cell(source)}` | {_int(risky):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def source_risks_report_info(root, scan):
    """Check the skill source risk report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "risky": 0,
            "sources": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = source_risks_report_data(scan)
    base = {
        "risky": data["risky"],
        "sources": data["sources"],
        "report_current": False,
        "error": None,
    }
    if not _source_risks_report_needed(data):
        return dict(base, ok=True, detail="no source risk report needed yet")
    path = os.path.join(root, SOURCE_RISKS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == source_risks_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['risky']:,} high or critical skills in {data['sources']:,} sources"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {SOURCE_RISKS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {SOURCE_RISKS_REPORT_PATH} is missing or old",
    )


def warning_skills_report_data(scan):
    """Return the data shown in the skill warning counts report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    with_warnings = _int(scan.get("with_warnings"))
    warnings = _int(scan.get("warnings"))
    buckets = scan.get("warning_skill_buckets") or {}
    rows = [[label, _int(buckets.get(key))] for key, label in WARNING_SKILLS_BUCKETS]
    items = []
    for entry in scan.get("most_warning_skills") or []:
        if isinstance(entry, (list, tuple)) and len(entry) == 3:
            items.append([str(entry[0]), _int(entry[1]), str(entry[2])])
    return {
        "total": total,
        "with_warnings": with_warnings,
        "warnings": warnings,
        "rows": rows,
        "items": items[:WARNING_SKILLS_REPORT_LIMIT],
    }


def _warning_skills_report_needed(data):
    return data["total"] >= WARNING_SKILLS_REPORT_MIN_SKILLS and data["with_warnings"] > 0


def warning_skills_report_text(data):
    """Return the markdown text of the skill warning counts report."""
    data = data or {}
    lines = [
        "# Skill warning counts",
        "",
        "Warning counts per skill and the skills with the most warnings.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('warnings')):,} warnings total.",
        "",
        "| Warnings | Skills |",
        "| --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for label, count in rows:
            lines.append(f"| {_md_cell(label)} | {_int(count):,} |")
    else:
        lines.append("| none | 0 |")
    lines.extend(
        [
            "",
            "## Skills with the most warnings",
            "",
            f"Top {WARNING_SKILLS_REPORT_LIMIT} skills by warning count.",
            "",
            "| Skill | Warnings | Warning types |",
            "| --- | --- | --- |",
        ]
    )
    items = data.get("items") or []
    if items:
        for folder, count, text in items:
            lines.append(f"| `{_md_cell(folder)}` | {_int(count):,} | {_md_cell(text)} |")
    else:
        lines.append("| none | 0 | - |")
    return "\n".join(lines) + "\n"


def warning_skills_report_info(root, scan):
    """Check the skill warning counts report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "with_warnings": 0,
            "warnings": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_skills_report_data(scan)
    base = {
        "with_warnings": data["with_warnings"],
        "warnings": data["warnings"],
        "report_current": False,
        "error": None,
    }
    if not _warning_skills_report_needed(data):
        return dict(base, ok=True, detail="no warning skills report needed yet")
    path = os.path.join(root, WARNING_SKILLS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_skills_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['with_warnings']:,} skills with warnings ({data['warnings']:,} warnings)"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_SKILLS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_SKILLS_REPORT_PATH} is missing or old",
    )


def warning_tags_report_data(scan):
    """Return the data shown in the skill warning tag report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    tagged = _int(scan.get("tagged_skills"))
    with_warnings = _int(scan.get("with_warnings"))
    warning_tagged = _int(scan.get("warning_tagged_skills"))
    warning_counts = scan.get("tag_warning_counts") or {}
    tag_counts = scan.get("tag_counts") or {}
    rows = []
    for tag, count in warning_counts.items():
        warning_count = max(_int(count), 0)
        if warning_count <= 0:
            continue
        total_count = max(_int(tag_counts.get(tag)), 0)
        share = round(warning_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(tag), warning_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    tag_total = len(rows)
    rows = rows[:WARNING_TAGS_REPORT_LIMIT]
    return {
        "total": total,
        "tagged": tagged,
        "with_warnings": with_warnings,
        "warning_tagged": warning_tagged,
        "tags": tag_total,
        "rows": rows,
    }


def _warning_tags_report_needed(data):
    return data["tags"] >= WARNING_TAGS_REPORT_MIN_TAGS


def warning_tags_report_text(data):
    """Return the markdown text of the skill warning tag report."""
    data = data or {}
    lines = [
        "# Skill warning tags",
        "",
        "Warning counts by skill tag.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('tagged')):,} with tags, "
        f"{_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('warning_tagged')):,} with tags, "
        f"{_int(data.get('tags')):,} tags with warnings.",
        "",
        f"Top {WARNING_TAGS_REPORT_LIMIT} tags by warning skill count.",
        "",
        "| Tag | Skills with warnings | Total skills | Warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for tag, warning_count, total, share in rows:
            lines.append(
                f"| `{_md_cell(tag)}` | {_int(warning_count):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def warning_tags_report_info(root, scan):
    """Check the skill warning tag report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "with_warnings": 0,
            "tagged": 0,
            "tags": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_tags_report_data(scan)
    base = {
        "with_warnings": data["with_warnings"],
        "tagged": data["warning_tagged"],
        "tags": data["tags"],
        "report_current": False,
        "error": None,
    }
    if not _warning_tags_report_needed(data):
        return dict(base, ok=True, detail="no warning tags report needed yet")
    path = os.path.join(root, WARNING_TAGS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_tags_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['warning_tagged']:,} skills with warnings and tags in {data['tags']:,} tags"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_TAGS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_TAGS_REPORT_PATH} is missing or old",
    )


def warning_tools_report_data(scan):
    """Return the data shown in the skill warning tool report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    tooled = _int(scan.get("tooled_skills"))
    with_warnings = _int(scan.get("with_warnings"))
    warning_tooled = _int(scan.get("warning_tooled_skills"))
    warning_counts = scan.get("tool_warning_counts") or {}
    tool_counts = scan.get("tool_counts") or {}
    rows = []
    for tool, count in warning_counts.items():
        warning_count = max(_int(count), 0)
        if warning_count <= 0:
            continue
        total_count = max(_int(tool_counts.get(tool)), 0)
        share = round(warning_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(tool), warning_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    tool_total = len(rows)
    rows = rows[:WARNING_TOOLS_REPORT_LIMIT]
    return {
        "total": total,
        "tooled": tooled,
        "with_warnings": with_warnings,
        "warning_tooled": warning_tooled,
        "tools": tool_total,
        "rows": rows,
    }


def _warning_tools_report_needed(data):
    return data["tools"] >= WARNING_TOOLS_REPORT_MIN_TOOLS


def warning_tools_report_text(data):
    """Return the markdown text of the skill warning tool report."""
    data = data or {}
    lines = [
        "# Skill warning tools",
        "",
        "Warning counts by skill tool.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('tooled')):,} with tools, "
        f"{_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('warning_tooled')):,} with tools, "
        f"{_int(data.get('tools')):,} tools with warnings.",
        "",
        f"Top {WARNING_TOOLS_REPORT_LIMIT} tools by warning skill count.",
        "",
        "| Tool | Skills with warnings | Total skills | Warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for tool, warning_count, total, share in rows:
            lines.append(
                f"| `{_md_cell(tool)}` | {_int(warning_count):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def warning_tools_report_info(root, scan):
    """Check the skill warning tool report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "with_warnings": 0,
            "tooled": 0,
            "tools": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_tools_report_data(scan)
    base = {
        "with_warnings": data["with_warnings"],
        "tooled": data["warning_tooled"],
        "tools": data["tools"],
        "report_current": False,
        "error": None,
    }
    if not _warning_tools_report_needed(data):
        return dict(base, ok=True, detail="no warning tools report needed yet")
    path = os.path.join(root, WARNING_TOOLS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_tools_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['warning_tooled']:,} skills with warnings and tools in {data['tools']:,} tools"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_TOOLS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_TOOLS_REPORT_PATH} is missing or old",
    )


def warning_sources_report_data(scan):
    """Return the data shown in the skill warning source report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    sourced = _int(scan.get("sourced_skills"))
    with_warnings = _int(scan.get("with_warnings"))
    warning_sourced = _int(scan.get("warning_sourced_skills"))
    warning_counts = scan.get("source_warning_counts") or {}
    source_counts = scan.get("source_counts") or {}
    rows = []
    for source, count in warning_counts.items():
        warning_count = max(_int(count), 0)
        if warning_count <= 0:
            continue
        total_count = max(_int(source_counts.get(source)), 0)
        share = round(warning_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(source), warning_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    source_total = len(rows)
    rows = rows[:WARNING_SOURCES_REPORT_LIMIT]
    return {
        "total": total,
        "sourced": sourced,
        "with_warnings": with_warnings,
        "warning_sourced": warning_sourced,
        "sources": source_total,
        "rows": rows,
    }


def _warning_sources_report_needed(data):
    return data["sources"] >= WARNING_SOURCES_REPORT_MIN_SOURCES


def warning_sources_report_text(data):
    """Return the markdown text of the skill warning source report."""
    data = data or {}
    lines = [
        "# Skill warning sources",
        "",
        "Warning counts by skill source.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('sourced')):,} with a source, "
        f"{_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('warning_sourced')):,} with a source, "
        f"{_int(data.get('sources')):,} sources with warnings.",
        "",
        f"Top {WARNING_SOURCES_REPORT_LIMIT} sources by warning skill count.",
        "",
        "| Source | Skills with warnings | Total skills | Warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for source, warning_count, total, share in rows:
            lines.append(
                f"| `{_md_cell(source)}` | {_int(warning_count):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def warning_sources_report_info(root, scan):
    """Check the skill warning source report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "with_warnings": 0,
            "sourced": 0,
            "sources": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_sources_report_data(scan)
    base = {
        "with_warnings": data["with_warnings"],
        "sourced": data["warning_sourced"],
        "sources": data["sources"],
        "report_current": False,
        "error": None,
    }
    if not _warning_sources_report_needed(data):
        return dict(base, ok=True, detail="no warning sources report needed yet")
    path = os.path.join(root, WARNING_SOURCES_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_sources_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['warning_sourced']:,} skills with warnings and sources in {data['sources']:,} sources"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_SOURCES_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_SOURCES_REPORT_PATH} is missing or old",
    )


def warning_authors_report_data(scan):
    """Return the data shown in the skill warning author report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    authored = _int(scan.get("authored_skills"))
    with_warnings = _int(scan.get("with_warnings"))
    warning_authored = _int(scan.get("warning_authored_skills"))
    warning_counts = scan.get("author_warning_counts") or {}
    author_counts = scan.get("author_counts") or {}
    rows = []
    for author, count in warning_counts.items():
        warning_count = max(_int(count), 0)
        if warning_count <= 0:
            continue
        total_count = max(_int(author_counts.get(author)), 0)
        share = round(warning_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(author), warning_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    author_total = len(rows)
    rows = rows[:WARNING_AUTHORS_REPORT_LIMIT]
    return {
        "total": total,
        "authored": authored,
        "with_warnings": with_warnings,
        "warning_authored": warning_authored,
        "authors": author_total,
        "rows": rows,
    }


def _warning_authors_report_needed(data):
    return data["authors"] >= WARNING_AUTHORS_REPORT_MIN_AUTHORS


def warning_authors_report_text(data):
    """Return the markdown text of the skill warning author report."""
    data = data or {}
    lines = [
        "# Skill warning authors",
        "",
        "Warning counts by skill author.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('authored')):,} with an author, "
        f"{_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('warning_authored')):,} with an author, "
        f"{_int(data.get('authors')):,} authors with warnings.",
        "",
        f"Top {WARNING_AUTHORS_REPORT_LIMIT} authors by warning skill count.",
        "",
        "| Author | Skills with warnings | Total skills | Warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for author, warning_count, total, share in rows:
            lines.append(
                f"| `{_md_cell(author)}` | {_int(warning_count):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def warning_authors_report_info(root, scan):
    """Check the skill warning author report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "with_warnings": 0,
            "authored": 0,
            "authors": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_authors_report_data(scan)
    base = {
        "with_warnings": data["with_warnings"],
        "authored": data["warning_authored"],
        "authors": data["authors"],
        "report_current": False,
        "error": None,
    }
    if not _warning_authors_report_needed(data):
        return dict(base, ok=True, detail="no warning authors report needed yet")
    path = os.path.join(root, WARNING_AUTHORS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_authors_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['warning_authored']:,} skills with warnings and authors in {data['authors']:,} authors"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_AUTHORS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_AUTHORS_REPORT_PATH} is missing or old",
    )


def tag_risks_report_data(scan):
    """Return the data shown in the skill tag risk report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    tagged = _int(scan.get("tagged_skills"))
    risk_counts = scan.get("risk_counts") or {}
    risky = _int(risk_counts.get("high")) + _int(risk_counts.get("critical"))
    risky_tagged = _int(scan.get("risky_tagged_skills"))
    risky_counts = scan.get("tag_risky_counts") or {}
    tag_counts = scan.get("tag_counts") or {}
    rows = []
    for tag, count in risky_counts.items():
        risky_count = max(_int(count), 0)
        if risky_count <= 0:
            continue
        total_count = max(_int(tag_counts.get(tag)), 0)
        share = round(risky_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(tag), risky_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    tag_total = len(rows)
    rows = rows[:TAG_RISKS_REPORT_LIMIT]
    return {
        "total": total,
        "tagged": tagged,
        "risky": risky,
        "risky_tagged": risky_tagged,
        "tags": tag_total,
        "rows": rows,
    }


def _tag_risks_report_needed(data):
    return data["tags"] >= TAG_RISKS_REPORT_MIN_TAGS


def tag_risks_report_text(data):
    """Return the markdown text of the skill tag risk report."""
    data = data or {}
    lines = [
        "# Skill tag risks",
        "",
        "High and critical risk skills by tag.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('tagged')):,} with tags, "
        f"{_int(data.get('risky')):,} high or critical skills, "
        f"{_int(data.get('risky_tagged')):,} with tags, "
        f"{_int(data.get('tags')):,} tags with high or critical skills.",
        "",
        f"Top {TAG_RISKS_REPORT_LIMIT} tags by high or critical count.",
        "",
        "| Tag | High or critical | Total skills | Risk share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for tag, risky, total, share in rows:
            lines.append(
                f"| `{_md_cell(tag)}` | {_int(risky):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def tag_risks_report_info(root, scan):
    """Check the skill tag risk report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "risky": 0,
            "tagged": 0,
            "tags": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = tag_risks_report_data(scan)
    base = {
        "risky": data["risky"],
        "tagged": data["risky_tagged"],
        "tags": data["tags"],
        "report_current": False,
        "error": None,
    }
    if not _tag_risks_report_needed(data):
        return dict(base, ok=True, detail="no tag risk report needed yet")
    path = os.path.join(root, TAG_RISKS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == tag_risks_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['risky_tagged']:,} high or critical skills with tags in {data['tags']:,} tags"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {TAG_RISKS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {TAG_RISKS_REPORT_PATH} is missing or old",
    )


def author_risks_report_data(scan):
    """Return the data shown in the skill author risk report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    authored = _int(scan.get("authored_skills"))
    risk_counts = scan.get("risk_counts") or {}
    risky = _int(risk_counts.get("high")) + _int(risk_counts.get("critical"))
    risky_authored = _int(scan.get("risky_authored_skills"))
    risky_counts = scan.get("author_risky_counts") or {}
    author_counts = scan.get("author_counts") or {}
    rows = []
    for author, count in risky_counts.items():
        risky_count = max(_int(count), 0)
        if risky_count <= 0:
            continue
        total_count = max(_int(author_counts.get(author)), 0)
        share = round(risky_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(author), risky_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    author_total = len(rows)
    rows = rows[:AUTHOR_RISKS_REPORT_LIMIT]
    return {
        "total": total,
        "authored": authored,
        "risky": risky,
        "risky_authored": risky_authored,
        "authors": author_total,
        "rows": rows,
    }


def _author_risks_report_needed(data):
    return data["authors"] >= AUTHOR_RISKS_REPORT_MIN_AUTHORS


def author_risks_report_text(data):
    """Return the markdown text of the skill author risk report."""
    data = data or {}
    lines = [
        "# Skill author risks",
        "",
        "High and critical risk skills by author.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('authored')):,} with an author, "
        f"{_int(data.get('risky')):,} high or critical skills, "
        f"{_int(data.get('risky_authored')):,} with an author, "
        f"{_int(data.get('authors')):,} authors with high or critical skills.",
        "",
        f"Top {AUTHOR_RISKS_REPORT_LIMIT} authors by high or critical count.",
        "",
        "| Author | High or critical | Total skills | Risk share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for author, risky, total, share in rows:
            lines.append(
                f"| `{_md_cell(author)}` | {_int(risky):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def author_risks_report_info(root, scan):
    """Check the skill author risk report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "risky": 0,
            "risky_authored": 0,
            "authors": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = author_risks_report_data(scan)
    base = {
        "risky": data["risky"],
        "risky_authored": data["risky_authored"],
        "authors": data["authors"],
        "report_current": False,
        "error": None,
    }
    if not _author_risks_report_needed(data):
        return dict(base, ok=True, detail="no author risk report needed yet")
    path = os.path.join(root, AUTHOR_RISKS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == author_risks_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['risky_authored']:,} high or critical skills with authors in {data['authors']:,} authors"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {AUTHOR_RISKS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {AUTHOR_RISKS_REPORT_PATH} is missing or old",
    )


def tool_risks_report_data(scan):
    """Return the data shown in the skill tool risk report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    tooled = _int(scan.get("tooled_skills"))
    risk_counts = scan.get("risk_counts") or {}
    risky = _int(risk_counts.get("high")) + _int(risk_counts.get("critical"))
    risky_tooled = _int(scan.get("risky_tooled_skills"))
    risky_counts = scan.get("tool_risky_counts") or {}
    tool_counts = scan.get("tool_counts") or {}
    rows = []
    for tool, count in risky_counts.items():
        risky_count = max(_int(count), 0)
        if risky_count <= 0:
            continue
        total_count = max(_int(tool_counts.get(tool)), 0)
        share = round(risky_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(tool), risky_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    tool_total = len(rows)
    rows = rows[:TOOL_RISKS_REPORT_LIMIT]
    return {
        "total": total,
        "tooled": tooled,
        "risky": risky,
        "risky_tooled": risky_tooled,
        "tools": tool_total,
        "rows": rows,
    }


def _tool_risks_report_needed(data):
    return data["tools"] >= TOOL_RISKS_REPORT_MIN_TOOLS


def tool_risks_report_text(data):
    """Return the markdown text of the skill tool risk report."""
    data = data or {}
    lines = [
        "# Skill tool risks",
        "",
        "High and critical risk skills by tool.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('tooled')):,} with tools, "
        f"{_int(data.get('risky')):,} high or critical skills, "
        f"{_int(data.get('risky_tooled')):,} with tools, "
        f"{_int(data.get('tools')):,} tools with high or critical skills.",
        "",
        f"Top {TOOL_RISKS_REPORT_LIMIT} tools by high or critical count.",
        "",
        "| Tool | High or critical | Total skills | Risk share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for tool, risky, total, share in rows:
            lines.append(
                f"| `{_md_cell(tool)}` | {_int(risky):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def tool_risks_report_info(root, scan):
    """Check the skill tool risk report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "risky": 0,
            "risky_tooled": 0,
            "tools": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = tool_risks_report_data(scan)
    base = {
        "risky": data["risky"],
        "risky_tooled": data["risky_tooled"],
        "tools": data["tools"],
        "report_current": False,
        "error": None,
    }
    if not _tool_risks_report_needed(data):
        return dict(base, ok=True, detail="no tool risk report needed yet")
    path = os.path.join(root, TOOL_RISKS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == tool_risks_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['risky_tooled']:,} high or critical skills with tools in {data['tools']:,} tools"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {TOOL_RISKS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {TOOL_RISKS_REPORT_PATH} is missing or old",
    )


def date_risks_report_data(scan):
    """Return the data shown in the skill date risk report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    dated = _int(scan.get("dated_skills"))
    risk_counts = scan.get("risk_counts") or {}
    risky = _int(risk_counts.get("high")) + _int(risk_counts.get("critical"))
    risky_dated = _int(scan.get("risky_dated_skills"))
    risky_counts = scan.get("date_risky_counts") or {}
    date_counts = scan.get("date_counts") or {}
    rows = []
    for month, count in risky_counts.items():
        risky_count = max(_int(count), 0)
        if risky_count <= 0:
            continue
        total_count = max(_int(date_counts.get(month)), 0)
        share = round(risky_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(month), risky_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0]))
    month_total = len(rows)
    rows = rows[:DATE_RISKS_REPORT_LIMIT]
    return {
        "total": total,
        "dated": dated,
        "risky": risky,
        "risky_dated": risky_dated,
        "months": month_total,
        "rows": rows,
    }


def _date_risks_report_needed(data):
    return data["months"] >= DATE_RISKS_REPORT_MIN_MONTHS


def date_risks_report_text(data):
    """Return the markdown text of the skill date risk report."""
    data = data or {}
    lines = [
        "# Skill date risks",
        "",
        "High and critical risk skills by date month.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('dated')):,} with dates, "
        f"{_int(data.get('risky')):,} high or critical skills, "
        f"{_int(data.get('risky_dated')):,} with dates, "
        f"{_int(data.get('months')):,} months with high or critical skills.",
        "",
        f"Top {DATE_RISKS_REPORT_LIMIT} months by high or critical count.",
        "",
        "| Month | High or critical | Total skills | Risk share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for month, risky, total, share in rows:
            lines.append(
                f"| `{_md_cell(month)}` | {_int(risky):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def date_risks_report_info(root, scan):
    """Check the skill date risk report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "risky": 0,
            "risky_dated": 0,
            "months": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = date_risks_report_data(scan)
    base = {
        "risky": data["risky"],
        "risky_dated": data["risky_dated"],
        "months": data["months"],
        "report_current": False,
        "error": None,
    }
    if not _date_risks_report_needed(data):
        return dict(base, ok=True, detail="no date risk report needed yet")
    path = os.path.join(root, DATE_RISKS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == date_risks_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['risky_dated']:,} high or critical skills with dates in {data['months']:,} months"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {DATE_RISKS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {DATE_RISKS_REPORT_PATH} is missing or old",
    )


def warning_dates_report_data(scan):
    """Return the data shown in the skill warning date report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    dated = _int(scan.get("dated_skills"))
    with_warnings = _int(scan.get("with_warnings"))
    warning_dated = _int(scan.get("warning_dated_skills"))
    warning_counts = scan.get("date_warning_counts") or {}
    date_counts = scan.get("date_counts") or {}
    rows = []
    for month, count in warning_counts.items():
        warning_count = max(_int(count), 0)
        if warning_count <= 0:
            continue
        total_count = max(_int(date_counts.get(month)), 0)
        share = round(warning_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(month), warning_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0]))
    month_total = len(rows)
    rows = rows[:WARNING_DATES_REPORT_LIMIT]
    return {
        "total": total,
        "dated": dated,
        "with_warnings": with_warnings,
        "warning_dated": warning_dated,
        "months": month_total,
        "rows": rows,
    }


def _warning_dates_report_needed(data):
    return data["months"] >= WARNING_DATES_REPORT_MIN_MONTHS


def warning_dates_report_text(data):
    """Return the markdown text of the skill warning date report."""
    data = data or {}
    lines = [
        "# Skill warning dates",
        "",
        "Warning counts by skill date month.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('dated')):,} with dates, "
        f"{_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('warning_dated')):,} with dates, "
        f"{_int(data.get('months')):,} months with warning skills.",
        "",
        f"Top {WARNING_DATES_REPORT_LIMIT} months by warning skill count.",
        "",
        "| Month | Skills with warnings | Total skills | Warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for month, warning_count, total, share in rows:
            lines.append(
                f"| `{_md_cell(month)}` | {_int(warning_count):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def warning_dates_report_info(root, scan):
    """Check the skill warning date report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "with_warnings": 0,
            "dated": 0,
            "months": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_dates_report_data(scan)
    base = {
        "with_warnings": data["with_warnings"],
        "dated": data["warning_dated"],
        "months": data["months"],
        "report_current": False,
        "error": None,
    }
    if not _warning_dates_report_needed(data):
        return dict(base, ok=True, detail="no warning dates report needed yet")
    path = os.path.join(root, WARNING_DATES_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_dates_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['warning_dated']:,} skills with warnings and dates in {data['months']:,} months"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_DATES_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_DATES_REPORT_PATH} is missing or old",
    )


def risk_warnings_report_data(scan):
    """Return the data shown in the skill risk warning report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    with_warnings = _int(scan.get("with_warnings"))
    risk_counts = scan.get("risk_counts") or {}
    warning_counts = scan.get("risk_warning_counts") or {}
    rows = []
    for risk in RISK_ORDER:
        total_count = max(_int(risk_counts.get(risk)), 0)
        warning_count = max(_int(warning_counts.get(risk)), 0)
        if total_count <= 0 and warning_count <= 0:
            continue
        share = round(warning_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([risk, warning_count, total_count, share])
    return {
        "total": total,
        "with_warnings": with_warnings,
        "risks": len(rows),
        "rows": rows,
    }


def _risk_warnings_report_needed(data):
    return data["total"] >= RISK_WARNINGS_REPORT_MIN_SKILLS and data["with_warnings"] > 0


def risk_warnings_report_text(data):
    """Return the markdown text of the skill risk warning report."""
    data = data or {}
    lines = [
        "# Skill risk warnings",
        "",
        "Warning counts by risk level.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('risks')):,} risk levels.",
        "",
        "| Risk | Skills with warnings | Total skills | Warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for risk, warning_count, total, share in rows:
            lines.append(
                f"| `{_md_cell(risk)}` | {_int(warning_count):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def risk_warnings_report_info(root, scan):
    """Check the skill risk warning report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "with_warnings": 0,
            "risks": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = risk_warnings_report_data(scan)
    base = {
        "total": data["total"],
        "with_warnings": data["with_warnings"],
        "risks": data["risks"],
        "report_current": False,
        "error": None,
    }
    if not _risk_warnings_report_needed(data):
        return dict(base, ok=True, detail="no risk warnings report needed yet")
    path = os.path.join(root, RISK_WARNINGS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == risk_warnings_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['with_warnings']:,} skills with warnings in {data['risks']:,} risk levels"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {RISK_WARNINGS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {RISK_WARNINGS_REPORT_PATH} is missing or old",
    )


def warning_pairs_report_data(scan):
    """Return the data shown in the skill warning pair report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    with_warnings = _int(scan.get("with_warnings"))
    pair_counts = scan.get("warning_pair_counts") or {}
    rows = []
    for pair, count in pair_counts.items():
        pair_count = max(_int(count), 0)
        if pair_count <= 0:
            continue
        share = round(pair_count * 100.0 / with_warnings, 1) if with_warnings else 0.0
        rows.append([str(pair), pair_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    pair_total = len(rows)
    rows = rows[:WARNING_PAIRS_REPORT_LIMIT]
    return {
        "total": total,
        "with_warnings": with_warnings,
        "pairs": pair_total,
        "rows": rows,
    }


def _warning_pairs_report_needed(data):
    return (
        data["total"] >= WARNING_PAIRS_REPORT_MIN_SKILLS
        and data["with_warnings"] > 0
        and data["pairs"] >= WARNING_PAIRS_REPORT_MIN_PAIRS
    )


def warning_pairs_report_text(data):
    """Return the markdown text of the skill warning pair report."""
    data = data or {}
    lines = [
        "# Skill warning pairs",
        "",
        "Warning pairs that appear together in one skill.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('pairs')):,} warning pairs.",
        "",
        f"Top {WARNING_PAIRS_REPORT_LIMIT} warning pairs by skill count.",
        "",
        "| Warning pair | Skills | Share of warning skills |",
        "| --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for pair, pair_count, share in rows:
            lines.append(
                f"| `{_md_cell(pair)}` | {_int(pair_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def warning_pairs_report_info(root, scan):
    """Check the skill warning pair report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "with_warnings": 0,
            "pairs": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_pairs_report_data(scan)
    base = {
        "total": data["total"],
        "with_warnings": data["with_warnings"],
        "pairs": data["pairs"],
        "report_current": False,
        "error": None,
    }
    if not _warning_pairs_report_needed(data):
        return dict(base, ok=True, detail="no warning pairs report needed yet")
    path = os.path.join(root, WARNING_PAIRS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_pairs_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['with_warnings']:,} skills with warnings, {data['pairs']:,} warning pairs"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_PAIRS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_PAIRS_REPORT_PATH} is missing or old",
    )


def clean_sources_report_data(scan):
    """Return the data shown in the skill clean source report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    clean = _int(scan.get("clean"))
    clean_sourced = _int(scan.get("clean_sourced_skills"))
    clean_counts = scan.get("source_clean_counts") or {}
    source_counts = scan.get("source_counts") or {}
    rows = []
    for source, count in clean_counts.items():
        clean_count = max(_int(count), 0)
        if clean_count <= 0:
            continue
        total_count = max(_int(source_counts.get(source)), 0)
        share = round(clean_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(source), clean_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    source_total = len(rows)
    rows = rows[:CLEAN_SOURCES_REPORT_LIMIT]
    return {
        "total": total,
        "clean": clean,
        "clean_sourced": clean_sourced,
        "sources": source_total,
        "rows": rows,
    }


def _clean_sources_report_needed(data):
    return data["total"] >= CLEAN_SOURCES_REPORT_MIN_SKILLS and data["clean_sourced"] > 0


def clean_sources_report_text(data):
    """Return the markdown text of the skill clean source report."""
    data = data or {}
    lines = [
        "# Skill clean sources",
        "",
        "Clean skills by source.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('clean')):,} clean, "
        f"{_int(data.get('clean_sourced')):,} clean with a source, "
        f"{_int(data.get('sources')):,} sources with clean skills.",
        "",
        f"Top {CLEAN_SOURCES_REPORT_LIMIT} sources by clean skill count.",
        "",
        "| Source | Clean | Total skills | Clean share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for source, clean_count, total_count, share in rows:
            lines.append(
                f"| `{_md_cell(source)}` | {_int(clean_count):,} | {_int(total_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def clean_sources_report_info(root, scan):
    """Check the skill clean source report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "clean": 0,
            "clean_sourced": 0,
            "sources": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = clean_sources_report_data(scan)
    base = {
        "total": data["total"],
        "clean": data["clean"],
        "clean_sourced": data["clean_sourced"],
        "sources": data["sources"],
        "report_current": False,
        "error": None,
    }
    if not _clean_sources_report_needed(data):
        return dict(base, ok=True, detail="no clean sources report needed yet")
    path = os.path.join(root, CLEAN_SOURCES_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == clean_sources_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['clean_sourced']:,} clean skills in {data['sources']:,} sources"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {CLEAN_SOURCES_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {CLEAN_SOURCES_REPORT_PATH} is missing or old",
    )


def tag_pairs_report_data(scan):
    """Return the data shown in the skill tag pair report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    tagged = _int(scan.get("tagged_skills"))
    pairs_total = _int(scan.get("tag_pair_total"))
    pair_counts = scan.get("tag_pair_counts") or {}
    rows = []
    for pair, count in pair_counts.items():
        pair_count = max(_int(count), 0)
        if pair_count <= 0:
            continue
        share = round(pair_count * 100.0 / tagged, 1) if tagged else 0.0
        rows.append([str(pair), pair_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    rows = rows[:TAG_PAIRS_REPORT_LIMIT]
    return {
        "total": total,
        "tagged": tagged,
        "pairs": pairs_total,
        "rows": rows,
    }


def _tag_pairs_report_needed(data):
    return (
        data["total"] >= TAG_PAIRS_REPORT_MIN_SKILLS
        and data["tagged"] > 0
        and data["pairs"] >= TAG_PAIRS_REPORT_MIN_PAIRS
    )


def tag_pairs_report_text(data):
    """Return the markdown text of the skill tag pair report."""
    data = data or {}
    lines = [
        "# Skill tag pairs",
        "",
        "Tag pairs that appear together in one skill.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('tagged')):,} with tags, "
        f"{_int(data.get('pairs')):,} tag pairs.",
        "",
        f"Top {TAG_PAIRS_REPORT_LIMIT} tag pairs by skill count.",
        "",
        "| Tag pair | Skills | Share of tagged skills |",
        "| --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for pair, pair_count, share in rows:
            lines.append(
                f"| `{_md_cell(pair)}` | {_int(pair_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def tag_pairs_report_info(root, scan):
    """Check the skill tag pair report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "tagged": 0,
            "pairs": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = tag_pairs_report_data(scan)
    base = {
        "total": data["total"],
        "tagged": data["tagged"],
        "pairs": data["pairs"],
        "report_current": False,
        "error": None,
    }
    if not _tag_pairs_report_needed(data):
        return dict(base, ok=True, detail="no tag pairs report needed yet")
    path = os.path.join(root, TAG_PAIRS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == tag_pairs_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['tagged']:,} skills with tags, {data['pairs']:,} tag pairs"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {TAG_PAIRS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {TAG_PAIRS_REPORT_PATH} is missing or old",
    )


def clean_tags_report_data(scan):
    """Return the data shown in the skill clean tag report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    clean = _int(scan.get("clean"))
    clean_tagged = _int(scan.get("clean_tagged_skills"))
    clean_counts = scan.get("tag_clean_counts") or {}
    tag_counts = scan.get("tag_counts") or {}
    rows = []
    for tag, count in clean_counts.items():
        clean_count = max(_int(count), 0)
        if clean_count <= 0:
            continue
        total_count = max(_int(tag_counts.get(tag)), 0)
        share = round(clean_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(tag), clean_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    tag_total = len(rows)
    rows = rows[:CLEAN_TAGS_REPORT_LIMIT]
    return {
        "total": total,
        "clean": clean,
        "clean_tagged": clean_tagged,
        "tags": tag_total,
        "rows": rows,
    }


def _clean_tags_report_needed(data):
    return (
        data["total"] >= CLEAN_TAGS_REPORT_MIN_SKILLS
        and data["clean_tagged"] > 0
        and data["tags"] >= CLEAN_TAGS_REPORT_MIN_TAGS
    )


def clean_tags_report_text(data):
    """Return the markdown text of the skill clean tag report."""
    data = data or {}
    lines = [
        "# Skill clean tags",
        "",
        "Clean skills by tag.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('clean')):,} clean, "
        f"{_int(data.get('clean_tagged')):,} clean with tags, "
        f"{_int(data.get('tags')):,} tags with clean skills.",
        "",
        f"Top {CLEAN_TAGS_REPORT_LIMIT} tags by clean skill count.",
        "",
        "| Tag | Clean | Total skills | Clean share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for tag, clean_count, total_count, share in rows:
            lines.append(
                f"| `{_md_cell(tag)}` | {_int(clean_count):,} | {_int(total_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def clean_tags_report_info(root, scan):
    """Check the skill clean tag report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "clean": 0,
            "clean_tagged": 0,
            "tags": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = clean_tags_report_data(scan)
    base = {
        "total": data["total"],
        "clean": data["clean"],
        "clean_tagged": data["clean_tagged"],
        "tags": data["tags"],
        "report_current": False,
        "error": None,
    }
    if not _clean_tags_report_needed(data):
        return dict(base, ok=True, detail="no clean tags report needed yet")
    path = os.path.join(root, CLEAN_TAGS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == clean_tags_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['clean_tagged']:,} clean skills in {data['tags']:,} tags"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {CLEAN_TAGS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {CLEAN_TAGS_REPORT_PATH} is missing or old",
    )


def clean_tools_report_data(scan):
    """Return the data shown in the skill clean tool report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    clean = _int(scan.get("clean"))
    clean_tooled = _int(scan.get("clean_tooled_skills"))
    clean_counts = scan.get("tool_clean_counts") or {}
    tool_counts = scan.get("tool_counts") or {}
    rows = []
    for tool, count in clean_counts.items():
        clean_count = max(_int(count), 0)
        if clean_count <= 0:
            continue
        total_count = max(_int(tool_counts.get(tool)), 0)
        share = round(clean_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(tool), clean_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    tool_total = len(rows)
    rows = rows[:CLEAN_TOOLS_REPORT_LIMIT]
    return {
        "total": total,
        "clean": clean,
        "clean_tooled": clean_tooled,
        "tools": tool_total,
        "rows": rows,
    }


def _clean_tools_report_needed(data):
    return (
        data["total"] >= CLEAN_TOOLS_REPORT_MIN_SKILLS
        and data["clean_tooled"] > 0
        and data["tools"] >= CLEAN_TOOLS_REPORT_MIN_TOOLS
    )


def clean_tools_report_text(data):
    """Return the markdown text of the skill clean tool report."""
    data = data or {}
    lines = [
        "# Skill clean tools",
        "",
        "Clean skills by tool.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('clean')):,} clean, "
        f"{_int(data.get('clean_tooled')):,} clean with tools, "
        f"{_int(data.get('tools')):,} tools with clean skills.",
        "",
        f"Top {CLEAN_TOOLS_REPORT_LIMIT} tools by clean skill count.",
        "",
        "| Tool | Clean | Total skills | Clean share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for tool, clean_count, total_count, share in rows:
            lines.append(
                f"| `{_md_cell(tool)}` | {_int(clean_count):,} | {_int(total_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def clean_tools_report_info(root, scan):
    """Check the skill clean tool report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "clean": 0,
            "clean_tooled": 0,
            "tools": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = clean_tools_report_data(scan)
    base = {
        "total": data["total"],
        "clean": data["clean"],
        "clean_tooled": data["clean_tooled"],
        "tools": data["tools"],
        "report_current": False,
        "error": None,
    }
    if not _clean_tools_report_needed(data):
        return dict(base, ok=True, detail="no clean tools report needed yet")
    path = os.path.join(root, CLEAN_TOOLS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == clean_tools_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['clean_tooled']:,} clean skills in {data['tools']:,} tools"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {CLEAN_TOOLS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {CLEAN_TOOLS_REPORT_PATH} is missing or old",
    )


def tool_pairs_report_data(scan):
    """Return the data shown in the skill tool pair report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    tooled = _int(scan.get("tooled_skills"))
    pairs_total = _int(scan.get("tool_pair_total"))
    pair_counts = scan.get("tool_pair_counts") or {}
    rows = []
    for pair, count in pair_counts.items():
        pair_count = max(_int(count), 0)
        if pair_count <= 0:
            continue
        share = round(pair_count * 100.0 / tooled, 1) if tooled else 0.0
        rows.append([str(pair), pair_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    rows = rows[:TOOL_PAIRS_REPORT_LIMIT]
    return {
        "total": total,
        "tooled": tooled,
        "pairs": pairs_total,
        "rows": rows,
    }


def _tool_pairs_report_needed(data):
    return (
        data["total"] >= TOOL_PAIRS_REPORT_MIN_SKILLS
        and data["tooled"] > 0
        and data["pairs"] >= TOOL_PAIRS_REPORT_MIN_PAIRS
    )


def tool_pairs_report_text(data):
    """Return the markdown text of the skill tool pair report."""
    data = data or {}
    lines = [
        "# Skill tool pairs",
        "",
        "Tool pairs that appear together in one skill.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('tooled')):,} with tools, "
        f"{_int(data.get('pairs')):,} tool pairs.",
        "",
        f"Top {TOOL_PAIRS_REPORT_LIMIT} tool pairs by skill count.",
        "",
        "| Tool pair | Skills | Share of tooled skills |",
        "| --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for pair, pair_count, share in rows:
            lines.append(
                f"| `{_md_cell(pair)}` | {_int(pair_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def tool_pairs_report_info(root, scan):
    """Check the skill tool pair report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "tooled": 0,
            "pairs": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = tool_pairs_report_data(scan)
    base = {
        "total": data["total"],
        "tooled": data["tooled"],
        "pairs": data["pairs"],
        "report_current": False,
        "error": None,
    }
    if not _tool_pairs_report_needed(data):
        return dict(base, ok=True, detail="no tool pairs report needed yet")
    path = os.path.join(root, TOOL_PAIRS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == tool_pairs_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['tooled']:,} skills with tools, {data['pairs']:,} tool pairs"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {TOOL_PAIRS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {TOOL_PAIRS_REPORT_PATH} is missing or old",
    )


def clean_authors_report_data(scan):
    """Return the data shown in the skill clean author report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    clean = _int(scan.get("clean"))
    clean_authored = _int(scan.get("clean_authored_skills"))
    clean_counts = scan.get("author_clean_counts") or {}
    author_counts = scan.get("author_counts") or {}
    rows = []
    for author, count in clean_counts.items():
        clean_count = max(_int(count), 0)
        if clean_count <= 0:
            continue
        total_count = max(_int(author_counts.get(author)), 0)
        share = round(clean_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(author), clean_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    author_total = len(rows)
    rows = rows[:CLEAN_AUTHORS_REPORT_LIMIT]
    return {
        "total": total,
        "clean": clean,
        "clean_authored": clean_authored,
        "authors": author_total,
        "rows": rows,
    }


def _clean_authors_report_needed(data):
    return (
        data["total"] >= CLEAN_AUTHORS_REPORT_MIN_SKILLS
        and data["clean_authored"] > 0
        and data["authors"] >= CLEAN_AUTHORS_REPORT_MIN_AUTHORS
    )


def clean_authors_report_text(data):
    """Return the markdown text of the skill clean author report."""
    data = data or {}
    lines = [
        "# Skill clean authors",
        "",
        "Clean skills by author.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('clean')):,} clean, "
        f"{_int(data.get('clean_authored')):,} clean with authors, "
        f"{_int(data.get('authors')):,} authors with clean skills.",
        "",
        f"Top {CLEAN_AUTHORS_REPORT_LIMIT} authors by clean skill count.",
        "",
        "| Author | Clean | Total skills | Clean share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for author, clean_count, total_count, share in rows:
            lines.append(
                f"| `{_md_cell(author)}` | {_int(clean_count):,} | {_int(total_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def clean_authors_report_info(root, scan):
    """Check the skill clean author report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "clean": 0,
            "clean_authored": 0,
            "authors": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = clean_authors_report_data(scan)
    base = {
        "total": data["total"],
        "clean": data["clean"],
        "clean_authored": data["clean_authored"],
        "authors": data["authors"],
        "report_current": False,
        "error": None,
    }
    if not _clean_authors_report_needed(data):
        return dict(base, ok=True, detail="no clean authors report needed yet")
    path = os.path.join(root, CLEAN_AUTHORS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == clean_authors_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['clean_authored']:,} clean skills in {data['authors']:,} authors"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {CLEAN_AUTHORS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {CLEAN_AUTHORS_REPORT_PATH} is missing or old",
    )


def clean_tool_pairs_report_data(scan):
    """Return the data shown in the skill clean tool pair report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    clean = _int(scan.get("clean"))
    clean_tooled = _int(scan.get("clean_tooled_skills"))
    pairs_total = _int(scan.get("tool_pair_clean_total"))
    pair_counts = scan.get("tool_pair_clean_counts") or {}
    rows = []
    for pair, count in pair_counts.items():
        pair_count = max(_int(count), 0)
        if pair_count <= 0:
            continue
        share = round(pair_count * 100.0 / clean_tooled, 1) if clean_tooled else 0.0
        rows.append([str(pair), pair_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    rows = rows[:CLEAN_TOOL_PAIRS_REPORT_LIMIT]
    return {
        "total": total,
        "clean": clean,
        "clean_tooled": clean_tooled,
        "pairs": pairs_total,
        "rows": rows,
    }


def _clean_tool_pairs_report_needed(data):
    return (
        data["total"] >= CLEAN_TOOL_PAIRS_REPORT_MIN_SKILLS
        and data["clean_tooled"] > 0
        and data["pairs"] >= CLEAN_TOOL_PAIRS_REPORT_MIN_PAIRS
    )


def clean_tool_pairs_report_text(data):
    """Return the markdown text of the skill clean tool pair report."""
    data = data or {}
    lines = [
        "# Skill clean tool pairs",
        "",
        "Tool pairs that appear together in a clean skill.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('clean')):,} clean, "
        f"{_int(data.get('clean_tooled')):,} clean with tools, "
        f"{_int(data.get('pairs')):,} clean tool pairs.",
        "",
        f"Top {CLEAN_TOOL_PAIRS_REPORT_LIMIT} tool pairs by clean skill count.",
        "",
        "| Tool pair | Clean skills | Share of clean tooled skills |",
        "| --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for pair, pair_count, share in rows:
            lines.append(
                f"| `{_md_cell(pair)}` | {_int(pair_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def clean_tool_pairs_report_info(root, scan):
    """Check the skill clean tool pair report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "clean": 0,
            "clean_tooled": 0,
            "pairs": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = clean_tool_pairs_report_data(scan)
    base = {
        "total": data["total"],
        "clean": data["clean"],
        "clean_tooled": data["clean_tooled"],
        "pairs": data["pairs"],
        "report_current": False,
        "error": None,
    }
    if not _clean_tool_pairs_report_needed(data):
        return dict(base, ok=True, detail="no clean tool pairs report needed yet")
    path = os.path.join(root, CLEAN_TOOL_PAIRS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == clean_tool_pairs_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['clean_tooled']:,} clean skills with tools, {data['pairs']:,} clean tool pairs"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {CLEAN_TOOL_PAIRS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {CLEAN_TOOL_PAIRS_REPORT_PATH} is missing or old",
    )


def clean_tag_pairs_report_data(scan):
    """Return the data shown in the skill clean tag pair report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    clean = _int(scan.get("clean"))
    clean_tagged = _int(scan.get("clean_tagged_skills"))
    pairs_total = _int(scan.get("tag_pair_clean_total"))
    pair_counts = scan.get("tag_pair_clean_counts") or {}
    rows = []
    for pair, count in pair_counts.items():
        pair_count = max(_int(count), 0)
        if pair_count <= 0:
            continue
        share = round(pair_count * 100.0 / clean_tagged, 1) if clean_tagged else 0.0
        rows.append([str(pair), pair_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    rows = rows[:CLEAN_TAG_PAIRS_REPORT_LIMIT]
    return {
        "total": total,
        "clean": clean,
        "clean_tagged": clean_tagged,
        "pairs": pairs_total,
        "rows": rows,
    }


def _clean_tag_pairs_report_needed(data):
    return (
        data["total"] >= CLEAN_TAG_PAIRS_REPORT_MIN_SKILLS
        and data["clean_tagged"] > 0
        and data["pairs"] >= CLEAN_TAG_PAIRS_REPORT_MIN_PAIRS
    )


def clean_tag_pairs_report_text(data):
    """Return the markdown text of the skill clean tag pair report."""
    data = data or {}
    lines = [
        "# Skill clean tag pairs",
        "",
        "Tag pairs that appear together in a clean skill.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('clean')):,} clean, "
        f"{_int(data.get('clean_tagged')):,} clean with tags, "
        f"{_int(data.get('pairs')):,} clean tag pairs.",
        "",
        f"Top {CLEAN_TAG_PAIRS_REPORT_LIMIT} tag pairs by clean skill count.",
        "",
        "| Tag pair | Clean skills | Share of clean tagged skills |",
        "| --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for pair, pair_count, share in rows:
            lines.append(
                f"| `{_md_cell(pair)}` | {_int(pair_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def clean_tag_pairs_report_info(root, scan):
    """Check the skill clean tag pair report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "clean": 0,
            "clean_tagged": 0,
            "pairs": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = clean_tag_pairs_report_data(scan)
    base = {
        "total": data["total"],
        "clean": data["clean"],
        "clean_tagged": data["clean_tagged"],
        "pairs": data["pairs"],
        "report_current": False,
        "error": None,
    }
    if not _clean_tag_pairs_report_needed(data):
        return dict(base, ok=True, detail="no clean tag pairs report needed yet")
    path = os.path.join(root, CLEAN_TAG_PAIRS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == clean_tag_pairs_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['clean_tagged']:,} clean skills with tags, {data['pairs']:,} clean tag pairs"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {CLEAN_TAG_PAIRS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {CLEAN_TAG_PAIRS_REPORT_PATH} is missing or old",
    )


def warning_tag_pairs_report_data(scan):
    """Return the data shown in the skill warning tag pair report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    with_warnings = _int(scan.get("with_warnings"))
    warning_tagged = _int(scan.get("warning_tagged_skills"))
    pairs_total = _int(scan.get("tag_pair_warning_total"))
    pair_counts = scan.get("tag_pair_warning_counts") or {}
    rows = []
    for pair, count in pair_counts.items():
        pair_count = max(_int(count), 0)
        if pair_count <= 0:
            continue
        share = round(pair_count * 100.0 / warning_tagged, 1) if warning_tagged else 0.0
        rows.append([str(pair), pair_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    rows = rows[:WARNING_TAG_PAIRS_REPORT_LIMIT]
    return {
        "total": total,
        "with_warnings": with_warnings,
        "warning_tagged": warning_tagged,
        "pairs": pairs_total,
        "rows": rows,
    }


def _warning_tag_pairs_report_needed(data):
    return (
        data["total"] >= WARNING_TAG_PAIRS_REPORT_MIN_SKILLS
        and data["warning_tagged"] > 0
        and data["pairs"] >= WARNING_TAG_PAIRS_REPORT_MIN_PAIRS
    )


def warning_tag_pairs_report_text(data):
    """Return the markdown text of the skill warning tag pair report."""
    data = data or {}
    lines = [
        "# Skill warning tag pairs",
        "",
        "Tag pairs that appear together in a warning skill.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('warning_tagged')):,} warning skills with tags, "
        f"{_int(data.get('pairs')):,} warning tag pairs.",
        "",
        f"Top {WARNING_TAG_PAIRS_REPORT_LIMIT} tag pairs by warning skill count.",
        "",
        "| Tag pair | Warning skills | Share of warning tagged skills |",
        "| --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for pair, pair_count, share in rows:
            lines.append(
                f"| `{_md_cell(pair)}` | {_int(pair_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def warning_tag_pairs_report_info(root, scan):
    """Check the skill warning tag pair report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "with_warnings": 0,
            "warning_tagged": 0,
            "pairs": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_tag_pairs_report_data(scan)
    base = {
        "total": data["total"],
        "with_warnings": data["with_warnings"],
        "warning_tagged": data["warning_tagged"],
        "pairs": data["pairs"],
        "report_current": False,
        "error": None,
    }
    if not _warning_tag_pairs_report_needed(data):
        return dict(base, ok=True, detail="no warning tag pairs report needed yet")
    path = os.path.join(root, WARNING_TAG_PAIRS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_tag_pairs_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['warning_tagged']:,} warning skills with tags, {data['pairs']:,} warning tag pairs"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_TAG_PAIRS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_TAG_PAIRS_REPORT_PATH} is missing or old",
    )


def warning_tool_pairs_report_data(scan):
    """Return the data shown in the skill warning tool pair report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    with_warnings = _int(scan.get("with_warnings"))
    warning_tooled = _int(scan.get("warning_tooled_skills"))
    pairs_total = _int(scan.get("tool_pair_warning_total"))
    pair_counts = scan.get("tool_pair_warning_counts") or {}
    rows = []
    for pair, count in pair_counts.items():
        pair_count = max(_int(count), 0)
        if pair_count <= 0:
            continue
        share = round(pair_count * 100.0 / warning_tooled, 1) if warning_tooled else 0.0
        rows.append([str(pair), pair_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    rows = rows[:WARNING_TOOL_PAIRS_REPORT_LIMIT]
    return {
        "total": total,
        "with_warnings": with_warnings,
        "warning_tooled": warning_tooled,
        "pairs": pairs_total,
        "rows": rows,
    }


def _warning_tool_pairs_report_needed(data):
    return (
        data["total"] >= WARNING_TOOL_PAIRS_REPORT_MIN_SKILLS
        and data["warning_tooled"] > 0
        and data["pairs"] >= WARNING_TOOL_PAIRS_REPORT_MIN_PAIRS
    )


def warning_tool_pairs_report_text(data):
    """Return the markdown text of the skill warning tool pair report."""
    data = data or {}
    lines = [
        "# Skill warning tool pairs",
        "",
        "Tool pairs that appear together in a warning skill.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('warning_tooled')):,} warning skills with tools, "
        f"{_int(data.get('pairs')):,} warning tool pairs.",
        "",
        f"Top {WARNING_TOOL_PAIRS_REPORT_LIMIT} tool pairs by warning skill count.",
        "",
        "| Tool pair | Warning skills | Share of warning tooled skills |",
        "| --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for pair, pair_count, share in rows:
            lines.append(
                f"| `{_md_cell(pair)}` | {_int(pair_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def warning_tool_pairs_report_info(root, scan):
    """Check the skill warning tool pair report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "with_warnings": 0,
            "warning_tooled": 0,
            "pairs": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_tool_pairs_report_data(scan)
    base = {
        "total": data["total"],
        "with_warnings": data["with_warnings"],
        "warning_tooled": data["warning_tooled"],
        "pairs": data["pairs"],
        "report_current": False,
        "error": None,
    }
    if not _warning_tool_pairs_report_needed(data):
        return dict(base, ok=True, detail="no warning tool pairs report needed yet")
    path = os.path.join(root, WARNING_TOOL_PAIRS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_tool_pairs_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['warning_tooled']:,} warning skills with tools, {data['pairs']:,} warning tool pairs"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_TOOL_PAIRS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_TOOL_PAIRS_REPORT_PATH} is missing or old",
    )


def risky_warning_skills_report_data(scan):
    """Return the data shown in the skill risk warning skills report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    counts = scan.get("risk_counts") or {}
    risky = _int(counts.get("high")) + _int(counts.get("critical"))
    risky_warning = _int(scan.get("risky_warning_total"))
    rows = []
    for entry in scan.get("risky_warning_skills") or []:
        if isinstance(entry, (list, tuple)) and len(entry) == 4:
            folder, risk, count, text = entry
            rows.append([str(folder), str(risk), max(_int(count), 0), str(text)])
    rows.sort(key=lambda item: (-item[2], item[0].lower()))
    rows = rows[:RISKY_WARNING_SKILLS_REPORT_LIMIT]
    return {
        "total": total,
        "risky": risky,
        "risky_warning": risky_warning,
        "rows": rows,
    }


def _risky_warning_skills_report_needed(data):
    return (
        data["total"] >= RISKY_WARNING_SKILLS_REPORT_MIN_SKILLS
        and data["risky_warning"] > 0
    )


def risky_warning_skills_report_text(data):
    """Return the markdown text of the skill risk warning skills report."""
    data = data or {}
    lines = [
        "# Skill risk warning skills",
        "",
        "High and critical risk skills with warnings, by warning count.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('risky')):,} high or critical, "
        f"{_int(data.get('risky_warning')):,} with warnings.",
        "",
        f"Top {RISKY_WARNING_SKILLS_REPORT_LIMIT} high or critical risk skills by warning count.",
        "",
        "| Skill | Risk | Warnings | Description |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for folder, risk, count, text in rows:
            lines.append(
                f"| `{_md_cell(folder)}` | {_md_cell(risk)} | {_int(count):,} | {_md_cell(text)} |"
            )
    else:
        lines.append("| none | - | 0 | - |")
    return "\n".join(lines) + "\n"


def risky_warning_skills_report_info(root, scan):
    """Check the skill risk warning skills report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "risky": 0,
            "risky_warning": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = risky_warning_skills_report_data(scan)
    base = {
        "total": data["total"],
        "risky": data["risky"],
        "risky_warning": data["risky_warning"],
        "report_current": False,
        "error": None,
    }
    if not _risky_warning_skills_report_needed(data):
        return dict(base, ok=True, detail="no risk warning skills report needed yet")
    path = os.path.join(root, RISKY_WARNING_SKILLS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == risky_warning_skills_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['risky_warning']:,} high or critical skills with warnings"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {RISKY_WARNING_SKILLS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {RISKY_WARNING_SKILLS_REPORT_PATH} is missing or old",
    )


def risky_warning_sources_report_data(scan):
    """Return the data shown in the skill risky warning source report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    sourced = _int(scan.get("sourced_skills"))
    risky_warning = _int(scan.get("risky_warning_total"))
    risky_warning_sourced = _int(scan.get("risky_warning_sourced_skills"))
    risky_counts = scan.get("source_risky_warning_counts") or {}
    source_counts = scan.get("source_counts") or {}
    rows = []
    for source, count in risky_counts.items():
        risky_count = max(_int(count), 0)
        if risky_count <= 0:
            continue
        total_count = max(_int(source_counts.get(source)), 0)
        share = round(risky_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(source), risky_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    source_total = len(rows)
    rows = rows[:RISKY_WARNING_SOURCES_REPORT_LIMIT]
    return {
        "total": total,
        "sourced": sourced,
        "risky_warning": risky_warning,
        "risky_warning_sourced": risky_warning_sourced,
        "sources": source_total,
        "rows": rows,
    }


def _risky_warning_sources_report_needed(data):
    return data["sources"] >= RISKY_WARNING_SOURCES_REPORT_MIN_SOURCES


def risky_warning_sources_report_text(data):
    """Return the markdown text of the skill risky warning source report."""
    data = data or {}
    lines = [
        "# Skill risky warning sources",
        "",
        "High and critical risk skills with warnings by skill source.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('sourced')):,} with a source, "
        f"{_int(data.get('risky_warning')):,} high or critical with warnings, "
        f"{_int(data.get('risky_warning_sourced')):,} with a source, "
        f"{_int(data.get('sources')):,} sources with high or critical warning skills.",
        "",
        f"Top {RISKY_WARNING_SOURCES_REPORT_LIMIT} sources by high or critical warning skill count.",
        "",
        "| Source | High or critical with warnings | Total skills | Risky warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for source, risky_count, total, share in rows:
            lines.append(
                f"| `{_md_cell(source)}` | {_int(risky_count):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def risky_warning_sources_report_info(root, scan):
    """Check the skill risky warning source report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "risky_warning": 0,
            "sourced": 0,
            "sources": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = risky_warning_sources_report_data(scan)
    base = {
        "risky_warning": data["risky_warning"],
        "sourced": data["risky_warning_sourced"],
        "sources": data["sources"],
        "report_current": False,
        "error": None,
    }
    if not _risky_warning_sources_report_needed(data):
        return dict(base, ok=True, detail="no risky warning sources report needed yet")
    path = os.path.join(root, RISKY_WARNING_SOURCES_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == risky_warning_sources_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = (
        f"{data['risky_warning_sourced']:,} high or critical skills with warnings and sources "
        f"in {data['sources']:,} sources"
    )
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {RISKY_WARNING_SOURCES_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {RISKY_WARNING_SOURCES_REPORT_PATH} is missing or old",
    )


def risky_warning_authors_report_data(scan):
    """Return the data shown in the skill risky warning author report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    authored = _int(scan.get("authored_skills"))
    risky_warning = _int(scan.get("risky_warning_total"))
    risky_warning_authored = _int(scan.get("risky_warning_authored_skills"))
    risky_counts = scan.get("author_risky_warning_counts") or {}
    author_counts = scan.get("author_counts") or {}
    rows = []
    for author, count in risky_counts.items():
        risky_count = max(_int(count), 0)
        if risky_count <= 0:
            continue
        total_count = max(_int(author_counts.get(author)), 0)
        share = round(risky_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(author), risky_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0].lower()))
    author_total = len(rows)
    rows = rows[:RISKY_WARNING_AUTHORS_REPORT_LIMIT]
    return {
        "total": total,
        "authored": authored,
        "risky_warning": risky_warning,
        "risky_warning_authored": risky_warning_authored,
        "authors": author_total,
        "rows": rows,
    }


def _risky_warning_authors_report_needed(data):
    return data["authors"] >= RISKY_WARNING_AUTHORS_REPORT_MIN_AUTHORS


def risky_warning_authors_report_text(data):
    """Return the markdown text of the skill risky warning author report."""
    data = data or {}
    lines = [
        "# Skill risky warning authors",
        "",
        "High and critical risk skills with warnings by skill author.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('authored')):,} with an author, "
        f"{_int(data.get('risky_warning')):,} high or critical with warnings, "
        f"{_int(data.get('risky_warning_authored')):,} with an author, "
        f"{_int(data.get('authors')):,} authors with high or critical warning skills.",
        "",
        f"Top {RISKY_WARNING_AUTHORS_REPORT_LIMIT} authors by high or critical warning skill count.",
        "",
        "| Author | High or critical with warnings | Total skills | Risky warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for author, risky_count, total, share in rows:
            lines.append(
                f"| `{_md_cell(author)}` | {_int(risky_count):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def risky_warning_authors_report_info(root, scan):
    """Check the skill risky warning author report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "risky_warning": 0,
            "authored": 0,
            "authors": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = risky_warning_authors_report_data(scan)
    base = {
        "risky_warning": data["risky_warning"],
        "authored": data["risky_warning_authored"],
        "authors": data["authors"],
        "report_current": False,
        "error": None,
    }
    if not _risky_warning_authors_report_needed(data):
        return dict(base, ok=True, detail="no risky warning authors report needed yet")
    path = os.path.join(root, RISKY_WARNING_AUTHORS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == risky_warning_authors_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = (
        f"{data['risky_warning_authored']:,} high or critical skills with warnings and authors "
        f"in {data['authors']:,} authors"
    )
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {RISKY_WARNING_AUTHORS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {RISKY_WARNING_AUTHORS_REPORT_PATH} is missing or old",
    )


def risky_warning_dates_report_data(scan):
    """Return the data shown in the skill risky warning date report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    dated = _int(scan.get("dated_skills"))
    risky_warning = _int(scan.get("risky_warning_total"))
    risky_warning_dated = _int(scan.get("risky_warning_dated_skills"))
    risky_counts = scan.get("date_risky_warning_counts") or {}
    date_counts = scan.get("date_counts") or {}
    rows = []
    for month, count in risky_counts.items():
        risky_count = max(_int(count), 0)
        if risky_count <= 0:
            continue
        total_count = max(_int(date_counts.get(month)), 0)
        share = round(risky_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(month), risky_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0]))
    month_total = len(rows)
    rows = rows[:RISKY_WARNING_DATES_REPORT_LIMIT]
    return {
        "total": total,
        "dated": dated,
        "risky_warning": risky_warning,
        "risky_warning_dated": risky_warning_dated,
        "months": month_total,
        "rows": rows,
    }


def _risky_warning_dates_report_needed(data):
    return data["months"] >= RISKY_WARNING_DATES_REPORT_MIN_MONTHS


def risky_warning_dates_report_text(data):
    """Return the markdown text of the skill risky warning date report."""
    data = data or {}
    lines = [
        "# Skill risky warning dates",
        "",
        "High and critical risk skills with warnings by skill date month.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('dated')):,} with dates, "
        f"{_int(data.get('risky_warning')):,} high or critical with warnings, "
        f"{_int(data.get('risky_warning_dated')):,} with dates, "
        f"{_int(data.get('months')):,} months with high or critical warning skills.",
        "",
        f"Top {RISKY_WARNING_DATES_REPORT_LIMIT} months by high or critical warning skill count.",
        "",
        "| Month | High or critical with warnings | Total skills | Risky warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for month, risky_count, total, share in rows:
            lines.append(
                f"| `{_md_cell(month)}` | {_int(risky_count):,} | {_int(total):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def risky_warning_dates_report_info(root, scan):
    """Check the skill risky warning date report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "risky_warning": 0,
            "dated": 0,
            "months": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = risky_warning_dates_report_data(scan)
    base = {
        "risky_warning": data["risky_warning"],
        "dated": data["risky_warning_dated"],
        "months": data["months"],
        "report_current": False,
        "error": None,
    }
    if not _risky_warning_dates_report_needed(data):
        return dict(base, ok=True, detail="no risky warning dates report needed yet")
    path = os.path.join(root, RISKY_WARNING_DATES_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == risky_warning_dates_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = (
        f"{data['risky_warning_dated']:,} high or critical skills with warnings and dates "
        f"in {data['months']:,} months"
    )
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {RISKY_WARNING_DATES_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {RISKY_WARNING_DATES_REPORT_PATH} is missing or old",
    )


def clean_dates_report_data(scan):
    """Return the data shown in the skill clean date report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    clean = _int(scan.get("clean"))
    clean_dated = _int(scan.get("clean_dated_skills"))
    clean_counts = scan.get("date_clean_counts") or {}
    date_counts = scan.get("date_counts") or {}
    rows = []
    for month, count in clean_counts.items():
        clean_count = max(_int(count), 0)
        if clean_count <= 0:
            continue
        total_count = max(_int(date_counts.get(month)), 0)
        share = round(clean_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([str(month), clean_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    month_total = len(rows)
    rows = rows[:CLEAN_DATES_REPORT_LIMIT]
    return {
        "total": total,
        "clean": clean,
        "clean_dated": clean_dated,
        "months": month_total,
        "rows": rows,
    }


def _clean_dates_report_needed(data):
    return (
        data["total"] >= CLEAN_DATES_REPORT_MIN_SKILLS
        and data["clean_dated"] > 0
        and data["months"] >= CLEAN_DATES_REPORT_MIN_MONTHS
    )


def clean_dates_report_text(data):
    """Return the markdown text of the skill clean date report."""
    data = data or {}
    lines = [
        "# Skill clean dates",
        "",
        "Clean skills by date month.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('clean')):,} clean, "
        f"{_int(data.get('clean_dated')):,} clean with dates, "
        f"{_int(data.get('months')):,} months with clean skills.",
        "",
        f"Top {CLEAN_DATES_REPORT_LIMIT} months by clean skill count.",
        "",
        "| Month | Clean | Total skills | Clean share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for month, clean_count, total_count, share in rows:
            lines.append(
                f"| `{_md_cell(month)}` | {_int(clean_count):,} | {_int(total_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def clean_dates_report_info(root, scan):
    """Check the skill clean date report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "clean": 0,
            "clean_dated": 0,
            "months": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = clean_dates_report_data(scan)
    base = {
        "total": data["total"],
        "clean": data["clean"],
        "clean_dated": data["clean_dated"],
        "months": data["months"],
        "report_current": False,
        "error": None,
    }
    if not _clean_dates_report_needed(data):
        return dict(base, ok=True, detail="no clean dates report needed yet")
    path = os.path.join(root, CLEAN_DATES_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == clean_dates_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['clean_dated']:,} clean skills in {data['months']:,} months"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {CLEAN_DATES_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {CLEAN_DATES_REPORT_PATH} is missing or old",
    )


def clean_sizes_report_data(scan):
    """Return the data shown in the skill clean size report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    clean = _int(scan.get("clean"))
    clean_sized = _int(scan.get("clean_sized_skills"))
    total_counts = _size_report_counts(scan.get("size_counts"))
    clean_counts = scan.get("size_clean_counts") or {}
    rows = []
    for label, _ in check_skills.SIZE_BUCKETS:
        total_count = _int(total_counts.get(label))
        if total_count <= 0:
            continue
        clean_count = max(_int(clean_counts.get(label)), 0)
        share = round(clean_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([label, clean_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    bucket_total = len(rows)
    rows = rows[:CLEAN_SIZES_REPORT_LIMIT]
    return {
        "total": total,
        "clean": clean,
        "clean_sized": clean_sized,
        "buckets": bucket_total,
        "rows": rows,
    }


def _clean_sizes_report_needed(data):
    return (
        data["total"] >= CLEAN_SIZES_REPORT_MIN_SKILLS
        and data["clean_sized"] > 0
        and data["buckets"] >= CLEAN_SIZES_REPORT_MIN_BUCKETS
    )


def clean_sizes_report_text(data):
    """Return the markdown text of the skill clean size report."""
    data = data or {}
    lines = [
        "# Skill clean sizes",
        "",
        "Clean skills by SKILL.md size group.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('clean')):,} clean, "
        f"{_int(data.get('clean_sized')):,} clean readable files, "
        f"{_int(data.get('buckets')):,} size groups.",
        "",
        f"Top {CLEAN_SIZES_REPORT_LIMIT} size groups by clean skill count.",
        "",
        "| Size | Clean | Total skills | Clean share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for label, clean_count, total_count, share in rows:
            lines.append(
                f"| `{_md_cell(label)}` | {_int(clean_count):,} | {_int(total_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def clean_sizes_report_info(root, scan):
    """Check the skill clean size report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "clean": 0,
            "clean_sized": 0,
            "buckets": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = clean_sizes_report_data(scan)
    base = {
        "total": data["total"],
        "clean": data["clean"],
        "clean_sized": data["clean_sized"],
        "buckets": data["buckets"],
        "report_current": False,
        "error": None,
    }
    if not _clean_sizes_report_needed(data):
        return dict(base, ok=True, detail="no clean sizes report needed yet")
    path = os.path.join(root, CLEAN_SIZES_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == clean_sizes_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['clean_sized']:,} clean readable files in {data['buckets']:,} size groups"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {CLEAN_SIZES_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {CLEAN_SIZES_REPORT_PATH} is missing or old",
    )


def clean_description_lengths_report_data(scan):
    """Return the data shown in the skill clean description length report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    clean = _int(scan.get("clean"))
    clean_described = _int(scan.get("clean_described_skills"))
    total_counts = scan.get("description_length_counts") or {}
    clean_counts = scan.get("description_length_clean_counts") or {}
    rows = []
    for key, label in DESCRIPTION_LENGTH_BUCKETS:
        if key == "missing":
            continue
        total_count = _int(total_counts.get(key))
        if total_count <= 0:
            continue
        clean_count = max(_int(clean_counts.get(key)), 0)
        share = round(clean_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([label, clean_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    group_total = len(rows)
    rows = rows[:CLEAN_DESCRIPTION_LENGTHS_REPORT_LIMIT]
    return {
        "total": total,
        "clean": clean,
        "clean_described": clean_described,
        "groups": group_total,
        "rows": rows,
    }


def _clean_description_lengths_report_needed(data):
    return (
        data["total"] >= CLEAN_DESCRIPTION_LENGTHS_REPORT_MIN_SKILLS
        and data["clean_described"] > 0
        and data["groups"] >= CLEAN_DESCRIPTION_LENGTHS_REPORT_MIN_GROUPS
    )


def clean_description_lengths_report_text(data):
    """Return the markdown text of the skill clean description length report."""
    data = data or {}
    lines = [
        "# Skill clean description lengths",
        "",
        "Clean skills by description length group.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('clean')):,} clean, "
        f"{_int(data.get('clean_described')):,} clean with descriptions, "
        f"{_int(data.get('groups')):,} description length groups.",
        "",
        f"Top {CLEAN_DESCRIPTION_LENGTHS_REPORT_LIMIT} description length groups by clean skill count.",
        "",
        "| Length | Clean | Total skills | Clean share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for label, clean_count, total_count, share in rows:
            lines.append(
                f"| {label} | {_int(clean_count):,} | {_int(total_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def clean_description_lengths_report_info(root, scan):
    """Check the skill clean description length report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "clean": 0,
            "clean_described": 0,
            "groups": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = clean_description_lengths_report_data(scan)
    base = {
        "total": data["total"],
        "clean": data["clean"],
        "clean_described": data["clean_described"],
        "groups": data["groups"],
        "report_current": False,
        "error": None,
    }
    if not _clean_description_lengths_report_needed(data):
        return dict(base, ok=True, detail="no clean description lengths report needed yet")
    path = os.path.join(root, CLEAN_DESCRIPTION_LENGTHS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == clean_description_lengths_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = (
        f"{data['clean_described']:,} clean skills with descriptions "
        f"in {data['groups']:,} length groups"
    )
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {CLEAN_DESCRIPTION_LENGTHS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {CLEAN_DESCRIPTION_LENGTHS_REPORT_PATH} is missing or old",
    )


def size_risks_report_data(scan):
    """Return the data shown in the skill size risk report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    sized = _int(scan.get("sized_skills"))
    risky = _int(scan.get("risky_sized_skills"))
    risky_counts = scan.get("size_risky_counts") or {}
    total_counts = _size_report_counts(scan.get("size_counts"))
    rows = []
    for label, _ in check_skills.SIZE_BUCKETS:
        risky_count = max(_int(risky_counts.get(label)), 0)
        if risky_count <= 0:
            continue
        total_count = max(_int(total_counts.get(label)), 0)
        share = round(risky_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([label, risky_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], -item[2], item[0]))
    group_total = len(rows)
    rows = rows[:SIZE_RISKS_REPORT_LIMIT]
    return {
        "total": total,
        "sized": sized,
        "risky": risky,
        "groups": group_total,
        "rows": rows,
    }


def _size_risks_report_needed(data):
    return (
        data["total"] >= SIZE_RISKS_REPORT_MIN_SKILLS
        and data["risky"] > 0
        and data["groups"] >= SIZE_RISKS_REPORT_MIN_GROUPS
    )


def size_risks_report_text(data):
    """Return the markdown text of the skill size risk report."""
    data = data or {}
    lines = [
        "# Skill size risks",
        "",
        "High and critical risk skills by SKILL.md size group.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('sized')):,} readable files, "
        f"{_int(data.get('risky')):,} high or critical skills, "
        f"{_int(data.get('groups')):,} size groups with high or critical skills.",
        "",
        f"Top {SIZE_RISKS_REPORT_LIMIT} size groups by high or critical count.",
        "",
        "| Size | High or critical | Total skills | Risk share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for label, risky_count, total_count, share in rows:
            lines.append(
                f"| `{_md_cell(label)}` | {_int(risky_count):,} | {_int(total_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def size_risks_report_info(root, scan):
    """Check the skill size risk report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "sized": 0,
            "risky": 0,
            "groups": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = size_risks_report_data(scan)
    base = {
        "total": data["total"],
        "sized": data["sized"],
        "risky": data["risky"],
        "groups": data["groups"],
        "report_current": False,
        "error": None,
    }
    if not _size_risks_report_needed(data):
        return dict(base, ok=True, detail="no size risk report needed yet")
    path = os.path.join(root, SIZE_RISKS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == size_risks_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['risky']:,} high or critical readable files in {data['groups']:,} size groups"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {SIZE_RISKS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {SIZE_RISKS_REPORT_PATH} is missing or old",
    )


def warning_sizes_report_data(scan):
    """Return the data shown in the skill warning size report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    with_warnings = _int(scan.get("with_warnings"))
    warning_sized = _int(scan.get("warning_sized_skills"))
    total_counts = _size_report_counts(scan.get("size_counts"))
    warning_counts = scan.get("size_warning_counts") or {}
    rows = []
    for label, _ in check_skills.SIZE_BUCKETS:
        total_count = _int(total_counts.get(label))
        if total_count <= 0:
            continue
        warning_count = max(_int(warning_counts.get(label)), 0)
        share = round(warning_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([label, warning_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    bucket_total = len(rows)
    rows = rows[:WARNING_SIZES_REPORT_LIMIT]
    return {
        "total": total,
        "with_warnings": with_warnings,
        "warning_sized": warning_sized,
        "buckets": bucket_total,
        "rows": rows,
    }


def _warning_sizes_report_needed(data):
    return (
        data["total"] >= WARNING_SIZES_REPORT_MIN_SKILLS
        and data["warning_sized"] > 0
        and data["buckets"] >= WARNING_SIZES_REPORT_MIN_BUCKETS
    )


def warning_sizes_report_text(data):
    """Return the markdown text of the skill warning size report."""
    data = data or {}
    lines = [
        "# Skill warning sizes",
        "",
        "Warning skills by SKILL.md size group.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('warning_sized')):,} warning readable files, "
        f"{_int(data.get('buckets')):,} size groups.",
        "",
        f"Top {WARNING_SIZES_REPORT_LIMIT} size groups by warning skill count.",
        "",
        "| Size | With warnings | Total skills | Warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for label, warning_count, total_count, share in rows:
            lines.append(
                f"| `{_md_cell(label)}` | {_int(warning_count):,} | {_int(total_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def warning_sizes_report_info(root, scan):
    """Check the skill warning size report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "with_warnings": 0,
            "warning_sized": 0,
            "buckets": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_sizes_report_data(scan)
    base = {
        "total": data["total"],
        "with_warnings": data["with_warnings"],
        "warning_sized": data["warning_sized"],
        "buckets": data["buckets"],
        "report_current": False,
        "error": None,
    }
    if not _warning_sizes_report_needed(data):
        return dict(base, ok=True, detail="no warning sizes report needed yet")
    path = os.path.join(root, WARNING_SIZES_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_sizes_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = f"{data['warning_sized']:,} warning readable files in {data['buckets']:,} size groups"
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_SIZES_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_SIZES_REPORT_PATH} is missing or old",
    )


def warning_description_lengths_report_data(scan):
    """Return the data shown in the skill warning description length report."""
    scan = scan or {}
    total = _int(scan.get("total"))
    with_warnings = _int(scan.get("with_warnings"))
    warning_described = _int(scan.get("warning_described_skills"))
    total_counts = scan.get("description_length_counts") or {}
    warning_counts = scan.get("description_length_warning_counts") or {}
    rows = []
    for key, label in DESCRIPTION_LENGTH_BUCKETS:
        if key == "missing":
            continue
        total_count = _int(total_counts.get(key))
        if total_count <= 0:
            continue
        warning_count = max(_int(warning_counts.get(key)), 0)
        share = round(warning_count * 100.0 / total_count, 1) if total_count else 0.0
        rows.append([label, warning_count, total_count, share])
    rows.sort(key=lambda item: (-item[1], item[0]))
    group_total = len(rows)
    rows = rows[:WARNING_DESCRIPTION_LENGTHS_REPORT_LIMIT]
    return {
        "total": total,
        "with_warnings": with_warnings,
        "warning_described": warning_described,
        "groups": group_total,
        "rows": rows,
    }


def _warning_description_lengths_report_needed(data):
    return (
        data["total"] >= WARNING_DESCRIPTION_LENGTHS_REPORT_MIN_SKILLS
        and data["warning_described"] > 0
        and data["groups"] >= WARNING_DESCRIPTION_LENGTHS_REPORT_MIN_GROUPS
    )


def warning_description_lengths_report_text(data):
    """Return the markdown text of the skill warning description length report."""
    data = data or {}
    lines = [
        "# Skill warning description lengths",
        "",
        "Warning skills by description length group.",
        "The repo agent only lists them and never edits skills.",
        "",
        f"{_int(data.get('total')):,} skills: {_int(data.get('with_warnings')):,} with warnings, "
        f"{_int(data.get('warning_described')):,} warning skills with descriptions, "
        f"{_int(data.get('groups')):,} description length groups.",
        "",
        f"Top {WARNING_DESCRIPTION_LENGTHS_REPORT_LIMIT} description length groups by warning skill count.",
        "",
        "| Length | With warnings | Total skills | Warning share |",
        "| --- | --- | --- | --- |",
    ]
    rows = data.get("rows") or []
    if rows:
        for label, warning_count, total_count, share in rows:
            lines.append(
                f"| {_md_cell(label)} | {_int(warning_count):,} | {_int(total_count):,} | {share:.1f}% |"
            )
    else:
        lines.append("| none | 0 | 0 | 0.0% |")
    return "\n".join(lines) + "\n"


def warning_description_lengths_report_info(root, scan):
    """Check the skill warning description length report against the current scan."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "total": 0,
            "with_warnings": 0,
            "warning_described": 0,
            "groups": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    data = warning_description_lengths_report_data(scan)
    base = {
        "total": data["total"],
        "with_warnings": data["with_warnings"],
        "warning_described": data["warning_described"],
        "groups": data["groups"],
        "report_current": False,
        "error": None,
    }
    if not _warning_description_lengths_report_needed(data):
        return dict(base, ok=True, detail="no warning description lengths report needed yet")
    path = os.path.join(root, WARNING_DESCRIPTION_LENGTHS_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == warning_description_lengths_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    summary = (
        f"{data['warning_described']:,} warning skills with descriptions "
        f"in {data['groups']:,} length groups"
    )
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{summary} listed in {WARNING_DESCRIPTION_LENGTHS_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{summary}; {WARNING_DESCRIPTION_LENGTHS_REPORT_PATH} is missing or old",
    )


def overview_data(root, scan, dups, names_info):
    """Return the data shown in the overview report."""
    scan = scan or {}
    counts = scan.get("risk_counts") or {}
    groups = _description_groups(scan)
    folder = os.path.join(root, ".agent")
    reports = [
        name
        for name in REPORT_FILES
        if name != "overview.md" and os.path.isfile(os.path.join(folder, name))
    ]
    return {
        "total": _int(scan.get("total")),
        "clean": _int(scan.get("clean")),
        "with_errors": _int(scan.get("with_errors")),
        "with_warnings": _int(scan.get("with_warnings")),
        "errors": _int(scan.get("errors")),
        "warnings": _int(scan.get("warnings")),
        "error_kinds": {str(k): _int(v) for k, v in (scan.get("error_kinds") or {}).items()},
        "risk_counts": {key: _int(counts.get(key)) for key in RISK_ORDER},
        "dup_groups": len((dups or {}).get("groups") or []),
        "dup_folders": _int((dups or {}).get("folders")),
        "desc_groups": len(groups),
        "desc_skills": sum(len(group["items"]) for group in groups),
        "name_folders": len((names_info or {}).get("items") or []),
        "reports": reports,
    }


def overview_report_text(data):
    """Return the markdown text of the skills overview report."""
    data = data or {}
    lines = [
        "# Skills overview",
        "",
        "Short summary of the skills library from the repo agent.",
        "",
        f"- Skills: {_int(data.get('total')):,}",
        f"- Clean: {_int(data.get('clean')):,}",
        f"- With errors: {_int(data.get('with_errors')):,} ({_int(data.get('errors')):,} errors)",
        f"- With warnings: {_int(data.get('with_warnings')):,} ({_int(data.get('warnings')):,} warnings)",
        f"- Duplicate names: {_int(data.get('dup_groups')):,} groups ({_int(data.get('dup_folders')):,} folders)",
        f"- Duplicate descriptions: {_int(data.get('desc_groups')):,} groups ({_int(data.get('desc_skills')):,} skills)",
        f"- Folder names to review: {_int(data.get('name_folders')):,}",
        "",
        "## Risks",
        "",
        "| Risk | Skills |",
        "| --- | --- |",
    ]
    counts = data.get("risk_counts") or {}
    rows = 0
    for key in RISK_ORDER:
        count = _int(counts.get(key))
        if count:
            lines.append(f"| `{key}` | {count:,} |")
            rows += 1
    if not rows:
        lines.append("| none | 0 |")
    lines.extend(["", "## Errors by type", "", "| Error | Skills |", "| --- | --- |"])
    error_kinds = data.get("error_kinds") or {}
    if error_kinds:
        for message, count in sorted(error_kinds.items(), key=lambda item: (-_int(item[1]), item[0])):
            lines.append(f"| `{_md_cell(message)}` | {_int(count):,} |")
    else:
        lines.append("| none | 0 |")
    lines.extend(["", "## Reports", ""])
    reports = data.get("reports") or []
    if reports:
        descriptions = dict(AGENT_INDEX_FILES)
        for name in reports:
            description = descriptions.get(name)
            if description:
                lines.append(f"- `{name}`: {description}")
            else:
                lines.append(f"- `{name}`")
    else:
        lines.append("No agent reports yet.")
    return "\n".join(lines) + "\n"


def overview_report_info(root, scan, dups, names_info):
    """Check the overview report against the current scan and reports."""
    if not isinstance(scan, dict):
        return {
            "ok": False,
            "reports": 0,
            "report_current": False,
            "error": "skills scan failed",
            "detail": "skills scan failed",
        }
    if (dups or {}).get("error"):
        return {
            "ok": False,
            "reports": 0,
            "report_current": False,
            "error": dups["error"],
            "detail": "cannot list skill folders: " + str(dups["error"]),
        }
    if (names_info or {}).get("error"):
        return {
            "ok": False,
            "reports": 0,
            "report_current": False,
            "error": names_info["error"],
            "detail": "cannot list skill folders: " + str(names_info["error"]),
        }
    data = overview_data(root, scan, dups, names_info)
    count = len(data["reports"])
    base = {"reports": count, "report_current": False, "error": None}
    if count < OVERVIEW_MIN_REPORTS:
        return dict(base, ok=True, detail="no overview needed yet")
    path = os.path.join(root, OVERVIEW_REPORT_PATH)
    current = False
    if os.path.isfile(path):
        try:
            current = read_text(path) == overview_report_text(data)
        except (OSError, UnicodeDecodeError):
            current = False
    if current:
        return dict(
            base,
            ok=True,
            report_current=True,
            detail=f"{data['total']:,} skills and {count} reports listed in {OVERVIEW_REPORT_PATH}",
        )
    return dict(
        base,
        ok=False,
        detail=f"{data['total']:,} skills and {count} reports; {OVERVIEW_REPORT_PATH} is missing or old",
    )


def tool_files(root):
    """Return (tools folder or None, list of tool script names)."""
    tools_dir = os.path.join(root, "tools")
    if not os.path.isdir(tools_dir):
        return None, []
    names = []
    for name in sorted(os.listdir(tools_dir)):
        if not name.endswith(".py") or name == "__init__.py":
            continue
        if os.path.isfile(os.path.join(tools_dir, name)):
            names.append(name)
    return tools_dir, names


def tools_readme_info(root):
    """Check that every tool script is named in tools/README.md."""
    tools_dir, names = tool_files(root)
    if tools_dir is None:
        return {"files": [], "missing": [], "ok": False, "detail": "tools folder not found"}
    path = os.path.join(tools_dir, "README.md")
    if not os.path.isfile(path):
        return {"files": names, "missing": names, "ok": False, "detail": "tools/README.md not found"}
    try:
        text = read_text(path)
    except (OSError, UnicodeDecodeError) as exc:
        return {"files": names, "missing": names, "ok": False, "detail": "cannot read tools/README.md: " + str(exc)}
    missing = [name for name in names if name not in text]
    if missing:
        return {
            "files": names,
            "missing": missing,
            "ok": False,
            "detail": "missing from tools/README.md: " + ", ".join(missing),
        }
    return {"files": names, "missing": [], "ok": True, "detail": f"all {len(names)} tools listed"}


def imports_info(root):
    """Check that the tools import only the standard library and each other."""
    tools_dir, names = tool_files(root)
    if tools_dir is None:
        return {"ok": True, "third_party": [], "detail": "no tools folder"}
    local = {name[:-3] for name in names}
    stdlib = getattr(sys, "stdlib_module_names", set())
    third = set()
    errors = []
    for name in names:
        path = os.path.join(tools_dir, name)
        try:
            with open(path, "r", encoding="utf-8") as handle:
                tree = ast.parse(handle.read(), filename=name)
        except (OSError, UnicodeDecodeError, SyntaxError) as exc:
            errors.append(f"{name}: {exc}")
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if top not in stdlib and top not in local:
                        third.add(top)
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    continue
                top = (node.module or "").split(".")[0]
                if top and top not in stdlib and top not in local:
                    third.add(top)
    third_list = sorted(third)
    if errors:
        return {"ok": False, "third_party": third_list, "detail": "; ".join(errors[:3])}
    if third_list:
        return {
            "ok": False,
            "third_party": third_list,
            "detail": "third-party imports: " + ", ".join(third_list),
        }
    return {
        "ok": True,
        "third_party": [],
        "detail": f"{len(names)} tools use only the Python standard library",
    }


def docs_commands_info(root):
    """Check that python tools commands in the docs point to real tools."""
    _, names = tool_files(root)
    known = set(names)
    referenced = set()
    missing = set()
    scanned = 0
    for rel in ("README.md", os.path.join("tools", "README.md")):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        try:
            text = read_text(path)
        except (OSError, UnicodeDecodeError):
            continue
        scanned += 1
        for match in DOC_COMMAND_RE.finditer(text):
            name = match.group(1)
            referenced.add(name)
            if name not in known:
                missing.add(name)
    if missing:
        return {
            "ok": False,
            "referenced": sorted(referenced),
            "missing": sorted(missing),
            "detail": "docs mention missing tools: " + ", ".join(sorted(missing)),
        }
    if not referenced:
        return {
            "ok": True,
            "referenced": [],
            "missing": [],
            "detail": f"no python tools commands in {scanned} doc files",
        }
    return {
        "ok": True,
        "referenced": sorted(referenced),
        "missing": [],
        "detail": f"{len(referenced)} documented tools all exist",
    }


def _tool_flags(root, name, cache):
    """Return the flags a tool script defines, with --help included."""
    if name in cache:
        return cache[name]
    path = os.path.join(root, "tools", name)
    flags = {"--help"}
    try:
        text = read_text(path)
    except (OSError, UnicodeDecodeError):
        text = ""
    flags.update(FLAG_RE.findall(text))
    cache[name] = flags
    return flags


def docs_flags_info(root):
    """Check that every flag in docs commands exists in its tool."""
    _, names = tool_files(root)
    known_tools = set(names)
    cache = {}
    scanned = 0
    checked = 0
    missing = {}
    for rel in ("README.md", os.path.join("tools", "README.md")):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        try:
            text = read_text(path)
        except (OSError, UnicodeDecodeError):
            continue
        scanned += 1
        for match in DOC_COMMAND_LINE_RE.finditer(text):
            tool = match.group(1)
            if tool not in known_tools:
                continue
            flags = FLAG_RE.findall(match.group(2))
            if not flags:
                continue
            known = _tool_flags(root, tool, cache)
            for flag in flags:
                checked += 1
                if flag in known:
                    continue
                close = difflib.get_close_matches(flag, sorted(known), n=1, cutoff=0.75)
                replacement = close[0] if close else None
                key = (tool, flag)
                if key not in missing:
                    missing[key] = {"tool": tool, "flag": flag, "replacement": replacement}
    missing_list = [missing[key] for key in sorted(missing)]
    fixable = [item for item in missing_list if item["replacement"]]
    if missing_list:
        names_text = ", ".join(f"{item['tool']} {item['flag']}" for item in missing_list[:4])
        if len(missing_list) > 4:
            names_text += f" (+{len(missing_list) - 4} more)"
        detail = "docs use flags tools do not have: " + names_text
        if fixable:
            detail += f"; {len(fixable)} can be fixed"
    elif checked:
        detail = f"{checked} flags in {scanned} doc files all exist"
    else:
        detail = f"no tool flags in {scanned} doc files"
    return {
        "ok": not missing_list,
        "checked": checked,
        "scanned": scanned,
        "missing_flags": missing_list,
        "fixable_flags": fixable,
        "detail": detail,
    }


def ci_info(root):
    """Return workflow files and the last CI state when known."""
    folder = os.path.join(root, ".github", "workflows")
    workflows = []
    if os.path.isdir(folder):
        workflows = sorted(
            name
            for name in os.listdir(folder)
            if name.endswith((".yml", ".yaml")) and os.path.isfile(os.path.join(folder, name))
        )
    if not workflows:
        return {"workflows": [], "status": "unknown"}
    status = "unknown"
    if shutil.which("gh"):
        try:
            kwargs = {
                "cwd": root,
                "capture_output": True,
                "text": True,
                "encoding": "utf-8",
                "errors": "replace",
                "timeout": 10,
            }
            if os.name == "nt":
                kwargs["creationflags"] = 0x08000000
            proc = subprocess.run(
                ["gh", "run", "list", "--limit", "1", "--json", "status,conclusion,workflowName"],
                **kwargs,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                runs = json.loads(proc.stdout)
                if isinstance(runs, list) and runs:
                    run = runs[0]
                    status = run.get("conclusion") or run.get("status") or "unknown"
        except (OSError, ValueError, subprocess.TimeoutExpired):
            status = "unknown"
    return {"workflows": workflows, "status": status}


def _empty_tests():
    return {"total": 0, "passed": 0, "failed": 0, "skipped": 0, "command": TEST_COMMAND}


def _test_cache_path(root):
    return os.path.join(root, ".agent", "test-results.json")


def _test_fingerprint(root):
    """Hash tool script names, sizes and times so a code change reruns tests."""
    tools_dir = os.path.join(root, "tools")
    rows = []
    if os.path.isdir(tools_dir):
        try:
            names = sorted(os.listdir(tools_dir))
        except OSError:
            names = []
        for name in names:
            if not name.endswith(".py"):
                continue
            try:
                info = os.stat(os.path.join(tools_dir, name))
            except OSError:
                continue
            rows.append(f"{name}|{info.st_size}|{info.st_mtime_ns}")
    return hashlib.sha1("\n".join(rows).encode("utf-8")).hexdigest()


def _load_test_cache(root):
    path = _test_cache_path(root)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    if data.get("fingerprint") != _test_fingerprint(root):
        return None
    tests = data.get("tests")
    stamp = data.get("timestamp")
    if not isinstance(tests, dict) or not stamp:
        return None
    try:
        when = datetime.datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
    except ValueError:
        return None
    age = (datetime.datetime.now(datetime.timezone.utc) - when).total_seconds()
    if age < 0 or age > TEST_CACHE_SECONDS:
        return None
    clean_tests = {
        "total": _int(tests.get("total")),
        "passed": _int(tests.get("passed")),
        "failed": _int(tests.get("failed")),
        "skipped": _int(tests.get("skipped")),
        "command": str(tests.get("command", TEST_COMMAND)),
    }
    return {
        "tests": clean_tests,
        "ok": bool(data.get("ok", False)),
        "detail": str(data.get("detail", "cached result")),
        "cached": True,
        "ran": False,
    }


def _save_test_cache(root, tests, ok, detail):
    path = _test_cache_path(root)
    payload = {
        "timestamp": utc_now(),
        "fingerprint": _test_fingerprint(root),
        "tests": tests,
        "ok": bool(ok),
        "detail": detail,
    }
    try:
        write_text(path, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _run_tests(root, timeout=TEST_TIMEOUT):
    script = os.path.join(root, "tools", "test_tools.py")
    if not os.path.isfile(script):
        return {
            "tests": _empty_tests(),
            "ok": False,
            "detail": "tools/test_tools.py not found",
            "cached": False,
            "ran": False,
        }
    kwargs = {
        "cwd": root,
        "capture_output": True,
        "text": True,
        "encoding": "utf-8",
        "errors": "replace",
        "timeout": timeout,
    }
    if os.name == "nt":
        kwargs["creationflags"] = 0x08000000
    try:
        proc = subprocess.run([sys.executable, script], **kwargs)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {
            "tests": _empty_tests(),
            "ok": False,
            "detail": f"test runner failed: {exc}",
            "cached": False,
            "ran": False,
        }
    output = (proc.stdout or "") + "\n" + (proc.stderr or "")
    match = re.search(r"Ran (\d+) tests?", output)
    total = int(match.group(1)) if match else 0
    skipped = 0
    skip_match = re.search(r"skipped=(\d+)", output)
    if skip_match:
        skipped = int(skip_match.group(1))
    failed = 0
    fail_match = re.search(r"failures=(\d+)", output)
    if fail_match:
        failed += int(fail_match.group(1))
    error_match = re.search(r"errors=(\d+)", output)
    if error_match:
        failed += int(error_match.group(1))
    passed = max(total - failed - skipped, 0)
    tests = {
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "command": TEST_COMMAND,
    }
    ok = proc.returncode == 0 and total > 0 and failed == 0
    if ok:
        detail = f"ran {total} tests, all passed"
    elif total == 0:
        detail = f"test runner exited with code {proc.returncode}"
    else:
        detail = f"ran {total} tests, {failed} failed, {skipped} skipped"
    return {"tests": tests, "ok": ok, "detail": detail, "cached": False, "ran": True}


def _skill_fingerprint(root):
    """Hash skill folder names and SKILL.md stats so a scan cache can expire."""
    rows = []
    try:
        with os.scandir(root) as entries:
            for entry in entries:
                if entry.name.startswith(".") or entry.name in skill_meta.SKIP_DIRS:
                    continue
                try:
                    if not entry.is_dir():
                        continue
                    try:
                        skill_stat = os.stat(os.path.join(entry.path, "SKILL.md"))
                        size, mtime = skill_stat.st_size, skill_stat.st_mtime_ns
                    except OSError:
                        size, mtime = -1, 0
                    rows.append(f"{entry.name}|{size}|{mtime}")
                except OSError:
                    continue
    except OSError:
        return None
    rows.sort()
    return hashlib.sha1("\n".join(rows).encode("utf-8")).hexdigest()


def _scan_cache_path(root):
    return os.path.join(root, ".agent", "scan-cache.json")


def _load_scan_cache(path, fingerprint):
    if not path or not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return None
    if (
        not isinstance(data, dict)
        or data.get("version") != SCAN_CACHE_VERSION
        or data.get("fingerprint") != fingerprint
    ):
        return None
    scan = data.get("scan")
    if not isinstance(scan, dict):
        return None
    clean = {}
    for key in (
        "total",
        "clean",
        "with_errors",
        "with_warnings",
        "errors",
        "warnings",
        "fixed",
        "fixes",
        "errors_after",
        "risk_word_skills",
    ):
        clean[key] = _int(scan.get(key))
    clean["error_kinds"] = {str(k): _int(v) for k, v in (scan.get("error_kinds") or {}).items()}
    clean["warning_kinds"] = {str(k): _int(v) for k, v in (scan.get("warning_kinds") or {}).items()}
    clean["fix_kinds"] = {str(k): _int(v) for k, v in (scan.get("fix_kinds") or {}).items()}
    clean["risk_word_kinds"] = {str(k): _int(v) for k, v in (scan.get("risk_word_kinds") or {}).items()}
    clean["risk_counts"] = {str(k): _int(v) for k, v in (scan.get("risk_counts") or {}).items()}
    clean["risk_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("risk_warning_counts") or {}).items()
    }
    risk_items = []
    for entry in scan.get("risk_items") or []:
        if isinstance(entry, (list, tuple)) and len(entry) == 3:
            risk_items.append([str(entry[0]), str(entry[1]), str(entry[2])])
    clean["risk_items"] = risk_items
    descriptions = []
    for group in scan.get("duplicate_descriptions") or []:
        if not isinstance(group, dict) or not isinstance(group.get("description"), str):
            continue
        items = []
        for item in group.get("items") or []:
            if isinstance(item, (list, tuple)) and len(item) == 2:
                items.append([str(item[0]), str(item[1])])
        if items:
            descriptions.append({"description": group["description"], "items": items})
    clean["duplicate_descriptions"] = descriptions
    clean["tag_counts"] = {str(k): _int(v) for k, v in (scan.get("tag_counts") or {}).items()}
    clean["tag_risky_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tag_risky_counts") or {}).items()
    }
    clean["tag_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tag_warning_counts") or {}).items()
    }
    clean["tag_clean_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tag_clean_counts") or {}).items()
    }
    clean["tag_pair_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tag_pair_counts") or {}).items()
    }
    clean["tag_pair_total"] = _int(scan.get("tag_pair_total"))
    clean["tag_pair_clean_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tag_pair_clean_counts") or {}).items()
    }
    clean["tag_pair_clean_total"] = _int(scan.get("tag_pair_clean_total"))
    clean["tag_pair_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tag_pair_warning_counts") or {}).items()
    }
    clean["tag_pair_warning_total"] = _int(scan.get("tag_pair_warning_total"))
    clean["tagged_skills"] = _int(scan.get("tagged_skills"))
    clean["risky_tagged_skills"] = _int(scan.get("risky_tagged_skills"))
    clean["warning_tagged_skills"] = _int(scan.get("warning_tagged_skills"))
    clean["clean_tagged_skills"] = _int(scan.get("clean_tagged_skills"))
    clean["untagged_skills"] = _int(scan.get("untagged_skills"))
    clean["tool_counts"] = {str(k): _int(v) for k, v in (scan.get("tool_counts") or {}).items()}
    clean["tool_risky_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tool_risky_counts") or {}).items()
    }
    clean["tool_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tool_warning_counts") or {}).items()
    }
    clean["tool_clean_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tool_clean_counts") or {}).items()
    }
    clean["tool_pair_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tool_pair_counts") or {}).items()
    }
    clean["tool_pair_total"] = _int(scan.get("tool_pair_total"))
    clean["tool_pair_clean_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tool_pair_clean_counts") or {}).items()
    }
    clean["tool_pair_clean_total"] = _int(scan.get("tool_pair_clean_total"))
    clean["tool_pair_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("tool_pair_warning_counts") or {}).items()
    }
    clean["tool_pair_warning_total"] = _int(scan.get("tool_pair_warning_total"))
    clean["tooled_skills"] = _int(scan.get("tooled_skills"))
    clean["risky_tooled_skills"] = _int(scan.get("risky_tooled_skills"))
    clean["warning_tooled_skills"] = _int(scan.get("warning_tooled_skills"))
    clean["clean_tooled_skills"] = _int(scan.get("clean_tooled_skills"))
    clean["untooled_skills"] = _int(scan.get("untooled_skills"))
    clean["empty_body_skills"] = [
        str(folder) for folder in (scan.get("empty_body_skills") or []) if isinstance(folder, str)
    ]
    clean["source_counts"] = {str(k): _int(v) for k, v in (scan.get("source_counts") or {}).items()}
    clean["source_risky_counts"] = {
        str(k): _int(v) for k, v in (scan.get("source_risky_counts") or {}).items()
    }
    clean["source_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("source_warning_counts") or {}).items()
    }
    clean["source_risky_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("source_risky_warning_counts") or {}).items()
    }
    clean["source_clean_counts"] = {
        str(k): _int(v) for k, v in (scan.get("source_clean_counts") or {}).items()
    }
    clean["sourced_skills"] = _int(scan.get("sourced_skills"))
    clean["warning_sourced_skills"] = _int(scan.get("warning_sourced_skills"))
    clean["risky_warning_sourced_skills"] = _int(scan.get("risky_warning_sourced_skills"))
    clean["clean_sourced_skills"] = _int(scan.get("clean_sourced_skills"))
    clean["unsourced_skills"] = _int(scan.get("unsourced_skills"))
    clean["author_counts"] = {str(k): _int(v) for k, v in (scan.get("author_counts") or {}).items()}
    clean["author_risky_counts"] = {
        str(k): _int(v) for k, v in (scan.get("author_risky_counts") or {}).items()
    }
    clean["author_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("author_warning_counts") or {}).items()
    }
    clean["author_risky_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("author_risky_warning_counts") or {}).items()
    }
    clean["author_clean_counts"] = {
        str(k): _int(v) for k, v in (scan.get("author_clean_counts") or {}).items()
    }
    clean["authored_skills"] = _int(scan.get("authored_skills"))
    clean["risky_authored_skills"] = _int(scan.get("risky_authored_skills"))
    clean["warning_authored_skills"] = _int(scan.get("warning_authored_skills"))
    clean["risky_warning_authored_skills"] = _int(scan.get("risky_warning_authored_skills"))
    clean["clean_authored_skills"] = _int(scan.get("clean_authored_skills"))
    clean["unauthored_skills"] = _int(scan.get("unauthored_skills"))
    clean["date_counts"] = {str(k): _int(v) for k, v in (scan.get("date_counts") or {}).items()}
    clean["date_risky_counts"] = {
        str(k): _int(v) for k, v in (scan.get("date_risky_counts") or {}).items()
    }
    clean["date_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("date_warning_counts") or {}).items()
    }
    clean["date_clean_counts"] = {
        str(k): _int(v) for k, v in (scan.get("date_clean_counts") or {}).items()
    }
    clean["date_risky_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("date_risky_warning_counts") or {}).items()
    }
    clean["year_counts"] = {str(k): _int(v) for k, v in (scan.get("year_counts") or {}).items()}
    clean["dated_skills"] = _int(scan.get("dated_skills"))
    clean["risky_dated_skills"] = _int(scan.get("risky_dated_skills"))
    clean["warning_dated_skills"] = _int(scan.get("warning_dated_skills"))
    clean["risky_warning_dated_skills"] = _int(scan.get("risky_warning_dated_skills"))
    clean["clean_dated_skills"] = _int(scan.get("clean_dated_skills"))
    clean["undated_skills"] = _int(scan.get("undated_skills"))
    clean["date_missing_skills"] = _int(scan.get("date_missing_skills"))
    clean["date_invalid_skills"] = _int(scan.get("date_invalid_skills"))
    clean["date_no_front_matter"] = _int(scan.get("date_no_front_matter"))
    clean["size_counts"] = {str(k): _int(v) for k, v in (scan.get("size_counts") or {}).items()}
    clean["size_clean_counts"] = {
        str(k): _int(v) for k, v in (scan.get("size_clean_counts") or {}).items()
    }
    clean["size_risky_counts"] = {
        str(k): _int(v) for k, v in (scan.get("size_risky_counts") or {}).items()
    }
    clean["size_warning_counts"] = {
        str(k): _int(v) for k, v in (scan.get("size_warning_counts") or {}).items()
    }
    clean["sized_skills"] = _int(scan.get("sized_skills"))
    clean["clean_sized_skills"] = _int(scan.get("clean_sized_skills"))
    clean["risky_sized_skills"] = _int(scan.get("risky_sized_skills"))
    clean["warning_sized_skills"] = _int(scan.get("warning_sized_skills"))
    clean["total_bytes"] = _int(scan.get("total_bytes"))
    clean["named_skills"] = _int(scan.get("named_skills"))
    clean["described_skills"] = _int(scan.get("described_skills"))
    clean["description_length_counts"] = {
        str(k): _int(v) for k, v in (scan.get("description_length_counts") or {}).items()
    }
    clean["description_length_clean_counts"] = {
        str(k): _int(v)
        for k, v in (scan.get("description_length_clean_counts") or {}).items()
    }
    clean["description_length_warning_counts"] = {
        str(k): _int(v)
        for k, v in (scan.get("description_length_warning_counts") or {}).items()
    }
    clean["clean_described_skills"] = _int(scan.get("clean_described_skills"))
    clean["warning_described_skills"] = _int(scan.get("warning_described_skills"))
    shortest_descriptions = []
    for entry in scan.get("shortest_descriptions") or []:
        if isinstance(entry, (list, tuple)) and len(entry) == 3:
            shortest_descriptions.append([str(entry[0]), _int(entry[1]), str(entry[2])])
    clean["shortest_descriptions"] = shortest_descriptions
    clean["warning_skill_buckets"] = {
        str(k): _int(v) for k, v in (scan.get("warning_skill_buckets") or {}).items()
    }
    clean["warning_pair_counts"] = {
        str(k): _int(v) for k, v in (scan.get("warning_pair_counts") or {}).items()
    }
    warning_skills = []
    for entry in scan.get("most_warning_skills") or []:
        if isinstance(entry, (list, tuple)) and len(entry) == 3:
            warning_skills.append([str(entry[0]), _int(entry[1]), str(entry[2])])
    clean["most_warning_skills"] = warning_skills
    risky_warning_skills = []
    for entry in scan.get("risky_warning_skills") or []:
        if isinstance(entry, (list, tuple)) and len(entry) == 4:
            risky_warning_skills.append([str(entry[0]), str(entry[1]), _int(entry[2]), str(entry[3])])
    clean["risky_warning_skills"] = risky_warning_skills
    clean["risky_warning_total"] = _int(scan.get("risky_warning_total"))
    largest_skills = []
    for entry in scan.get("largest_skills") or []:
        if isinstance(entry, (list, tuple)) and len(entry) == 2:
            largest_skills.append([str(entry[0]), _int(entry[1])])
    clean["largest_skills"] = largest_skills
    error_items = []
    for entry in scan.get("error_items") or []:
        if isinstance(entry, (list, tuple)) and len(entry) == 2 and isinstance(entry[1], (list, tuple)):
            error_items.append([str(entry[0]), [str(message) for message in entry[1]]])
    clean["error_items"] = error_items
    try:
        clean["seconds"] = float(scan.get("seconds", 0.0))
    except (TypeError, ValueError):
        clean["seconds"] = 0.0
    clean["cached"] = True
    return clean


def _save_scan_cache(path, fingerprint, scan):
    payload = {
        "version": SCAN_CACHE_VERSION,
        "fingerprint": fingerprint,
        "timestamp": utc_now(),
        "scan": {key: value for key, value in scan.items() if key != "cached"},
    }
    try:
        write_text(path, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _scan_skills(root, opts):
    """Scan every skill once and return both the current state and fix plan."""
    dry_run = is_dry_run(opts)
    cache_path = _scan_cache_path(root)
    fingerprint = None
    fingerprint_seconds = 0.0
    if not opts.get("refresh_scan") and os.path.isfile(cache_path):
        started = time.perf_counter()
        fingerprint = _skill_fingerprint(root)
        fingerprint_seconds = round(time.perf_counter() - started, 3)
        cached = _load_scan_cache(cache_path, fingerprint)
        if cached is not None:
            cached["fingerprint_seconds"] = fingerprint_seconds
            return cached
    result = check_skills.check_root(root, fix=True, dry_run=True)
    scan = {
        "total": _int(result.get("total")),
        "clean": _int(result.get("clean_before", result.get("clean"))),
        "with_errors": _int(result.get("with_errors_before", result.get("with_errors"))),
        "with_warnings": _int(result.get("with_warnings_before", result.get("with_warnings"))),
        "errors": _int(result.get("errors_before", result.get("errors"))),
        "warnings": _int(result.get("warnings_before", result.get("warnings"))),
        "error_kinds": {
            str(k): _int(v)
            for k, v in (result.get("error_kinds_before") or result.get("error_kinds") or {}).items()
        },
        "warning_kinds": {
            str(k): _int(v) for k, v in (result.get("warning_kinds_before") or result.get("warning_kinds") or {}).items()
        },
        "fixed": _int(result.get("fixed")),
        "fixes": _int(result.get("fixes")),
        "fix_kinds": {str(k): _int(v) for k, v in (result.get("fix_kinds") or {}).items()},
        "errors_after": _int(result.get("errors")),
        "risk_word_skills": _int(result.get("risk_word_skills")),
        "risk_word_kinds": {str(k): _int(v) for k, v in (result.get("risk_word_kinds") or {}).items()},
        "risk_counts": {str(k): _int(v) for k, v in (result.get("risk_counts") or {}).items()},
        "risk_warning_counts": {
            str(k): _int(v) for k, v in (result.get("risk_warning_counts") or {}).items()
        },
        "risk_items": [
            [str(folder), str(risk), str(description)[:120]]
            for folder, risk, description in (result.get("risk_items") or [])
        ],
        "duplicate_descriptions": [
            {
                "description": str(group.get("description") or ""),
                "items": [
                    [str(folder), str(risk)]
                    for folder, risk in (group.get("items") or [])
                ],
            }
            for group in (result.get("duplicate_descriptions") or [])
            if isinstance(group, dict) and group.get("description")
        ],
        "tag_counts": {str(k): _int(v) for k, v in (result.get("tag_counts") or {}).items()},
        "tag_risky_counts": {
            str(k): _int(v) for k, v in (result.get("tag_risky_counts") or {}).items()
        },
        "tag_warning_counts": {
            str(k): _int(v) for k, v in (result.get("tag_warning_counts") or {}).items()
        },
        "tag_clean_counts": {
            str(k): _int(v) for k, v in (result.get("tag_clean_counts") or {}).items()
        },
        "tag_pair_counts": {
            str(k): _int(v) for k, v in (result.get("tag_pair_counts") or {}).items()
        },
        "tag_pair_total": _int(result.get("tag_pair_total")),
        "tag_pair_clean_counts": {
            str(k): _int(v) for k, v in (result.get("tag_pair_clean_counts") or {}).items()
        },
        "tag_pair_clean_total": _int(result.get("tag_pair_clean_total")),
        "tag_pair_warning_counts": {
            str(k): _int(v) for k, v in (result.get("tag_pair_warning_counts") or {}).items()
        },
        "tag_pair_warning_total": _int(result.get("tag_pair_warning_total")),
        "tagged_skills": _int(result.get("tagged_skills")),
        "risky_tagged_skills": _int(result.get("risky_tagged_skills")),
        "warning_tagged_skills": _int(result.get("warning_tagged_skills")),
        "clean_tagged_skills": _int(result.get("clean_tagged_skills")),
        "untagged_skills": _int(result.get("untagged_skills")),
        "tool_counts": {str(k): _int(v) for k, v in (result.get("tool_counts") or {}).items()},
        "tool_risky_counts": {
            str(k): _int(v) for k, v in (result.get("tool_risky_counts") or {}).items()
        },
        "tool_warning_counts": {
            str(k): _int(v) for k, v in (result.get("tool_warning_counts") or {}).items()
        },
        "tool_clean_counts": {
            str(k): _int(v) for k, v in (result.get("tool_clean_counts") or {}).items()
        },
        "tool_pair_counts": {
            str(k): _int(v) for k, v in (result.get("tool_pair_counts") or {}).items()
        },
        "tool_pair_total": _int(result.get("tool_pair_total")),
        "tool_pair_clean_counts": {
            str(k): _int(v) for k, v in (result.get("tool_pair_clean_counts") or {}).items()
        },
        "tool_pair_clean_total": _int(result.get("tool_pair_clean_total")),
        "tool_pair_warning_counts": {
            str(k): _int(v) for k, v in (result.get("tool_pair_warning_counts") or {}).items()
        },
        "tool_pair_warning_total": _int(result.get("tool_pair_warning_total")),
        "tooled_skills": _int(result.get("tooled_skills")),
        "risky_tooled_skills": _int(result.get("risky_tooled_skills")),
        "warning_tooled_skills": _int(result.get("warning_tooled_skills")),
        "clean_tooled_skills": _int(result.get("clean_tooled_skills")),
        "untooled_skills": _int(result.get("untooled_skills")),
        "empty_body_skills": [str(folder) for folder in (result.get("empty_body_skills") or [])],
        "source_counts": {str(k): _int(v) for k, v in (result.get("source_counts") or {}).items()},
        "source_risky_counts": {
            str(k): _int(v) for k, v in (result.get("source_risky_counts") or {}).items()
        },
        "source_warning_counts": {
            str(k): _int(v) for k, v in (result.get("source_warning_counts") or {}).items()
        },
        "source_risky_warning_counts": {
            str(k): _int(v) for k, v in (result.get("source_risky_warning_counts") or {}).items()
        },
        "source_clean_counts": {
            str(k): _int(v) for k, v in (result.get("source_clean_counts") or {}).items()
        },
        "sourced_skills": _int(result.get("sourced_skills")),
        "warning_sourced_skills": _int(result.get("warning_sourced_skills")),
        "risky_warning_sourced_skills": _int(result.get("risky_warning_sourced_skills")),
        "clean_sourced_skills": _int(result.get("clean_sourced_skills")),
        "unsourced_skills": _int(result.get("unsourced_skills")),
        "author_counts": {str(k): _int(v) for k, v in (result.get("author_counts") or {}).items()},
        "author_risky_counts": {
            str(k): _int(v) for k, v in (result.get("author_risky_counts") or {}).items()
        },
        "author_warning_counts": {
            str(k): _int(v) for k, v in (result.get("author_warning_counts") or {}).items()
        },
        "author_risky_warning_counts": {
            str(k): _int(v) for k, v in (result.get("author_risky_warning_counts") or {}).items()
        },
        "author_clean_counts": {
            str(k): _int(v) for k, v in (result.get("author_clean_counts") or {}).items()
        },
        "authored_skills": _int(result.get("authored_skills")),
        "risky_authored_skills": _int(result.get("risky_authored_skills")),
        "warning_authored_skills": _int(result.get("warning_authored_skills")),
        "risky_warning_authored_skills": _int(result.get("risky_warning_authored_skills")),
        "clean_authored_skills": _int(result.get("clean_authored_skills")),
        "unauthored_skills": _int(result.get("unauthored_skills")),
        "date_counts": {str(k): _int(v) for k, v in (result.get("date_counts") or {}).items()},
        "date_risky_counts": {
            str(k): _int(v) for k, v in (result.get("date_risky_counts") or {}).items()
        },
        "date_warning_counts": {
            str(k): _int(v) for k, v in (result.get("date_warning_counts") or {}).items()
        },
        "date_clean_counts": {
            str(k): _int(v) for k, v in (result.get("date_clean_counts") or {}).items()
        },
        "date_risky_warning_counts": {
            str(k): _int(v) for k, v in (result.get("date_risky_warning_counts") or {}).items()
        },
        "year_counts": {str(k): _int(v) for k, v in (result.get("year_counts") or {}).items()},
        "dated_skills": _int(result.get("dated_skills")),
        "risky_dated_skills": _int(result.get("risky_dated_skills")),
        "warning_dated_skills": _int(result.get("warning_dated_skills")),
        "risky_warning_dated_skills": _int(result.get("risky_warning_dated_skills")),
        "clean_dated_skills": _int(result.get("clean_dated_skills")),
        "undated_skills": _int(result.get("undated_skills")),
        "date_missing_skills": _int(result.get("date_missing_skills")),
        "date_invalid_skills": _int(result.get("date_invalid_skills")),
        "date_no_front_matter": _int(result.get("date_no_front_matter")),
        "size_counts": {str(k): _int(v) for k, v in (result.get("size_counts") or {}).items()},
        "size_clean_counts": {
            str(k): _int(v) for k, v in (result.get("size_clean_counts") or {}).items()
        },
        "size_risky_counts": {
            str(k): _int(v) for k, v in (result.get("size_risky_counts") or {}).items()
        },
        "size_warning_counts": {
            str(k): _int(v) for k, v in (result.get("size_warning_counts") or {}).items()
        },
        "sized_skills": _int(result.get("sized_skills")),
        "clean_sized_skills": _int(result.get("clean_sized_skills")),
        "risky_sized_skills": _int(result.get("risky_sized_skills")),
        "warning_sized_skills": _int(result.get("warning_sized_skills")),
        "total_bytes": _int(result.get("total_bytes")),
        "named_skills": _int(result.get("named_skills")),
        "described_skills": _int(result.get("described_skills")),
        "description_length_counts": {
            str(k): _int(v) for k, v in (result.get("description_length_counts") or {}).items()
        },
        "description_length_clean_counts": {
            str(k): _int(v)
            for k, v in (result.get("description_length_clean_counts") or {}).items()
        },
        "description_length_warning_counts": {
            str(k): _int(v)
            for k, v in (result.get("description_length_warning_counts") or {}).items()
        },
        "clean_described_skills": _int(result.get("clean_described_skills")),
        "warning_described_skills": _int(result.get("warning_described_skills")),
        "shortest_descriptions": [
            [str(folder), _int(length), str(text)]
            for folder, length, text in (result.get("shortest_descriptions") or [])
        ],
        "warning_skill_buckets": {
            str(k): _int(v) for k, v in (result.get("warning_skill_buckets") or {}).items()
        },
        "warning_pair_counts": {
            str(k): _int(v) for k, v in (result.get("warning_pair_counts") or {}).items()
        },
        "most_warning_skills": [
            [str(folder), _int(count), str(text)]
            for folder, count, text in (result.get("most_warning_skills") or [])
        ],
        "risky_warning_skills": [
            [str(folder), str(risk), _int(count), str(text)]
            for folder, risk, count, text in (result.get("risky_warning_skills") or [])
        ],
        "risky_warning_total": _int(result.get("risky_warning_total")),
        "largest_skills": [
            [str(folder), _int(size)]
            for folder, size in (result.get("largest_skills") or [])
        ],
        "error_items": _error_items_from_samples(result.get("before_error_samples") or []),
        "seconds": round(float(result.get("seconds", 0.0)), 3),
        "fingerprint_seconds": fingerprint_seconds,
        "cached": False,
    }
    if not dry_run:
        if fingerprint is None:
            started = time.perf_counter()
            fingerprint = _skill_fingerprint(root)
            fingerprint_seconds = round(time.perf_counter() - started, 3)
            scan["fingerprint_seconds"] = fingerprint_seconds
        _save_scan_cache(cache_path, fingerprint, scan)
    return scan


def _history_entry_ok(entry):
    """Return True when a history entry has valid fields."""
    if not isinstance(entry, dict) or not entry.get("kind") or "ok" not in entry:
        return False
    if not isinstance(entry.get("ok"), bool):
        return False
    if "ts" in entry and parse_ts(entry.get("ts")) is None:
        return False
    for key in ("score", "seconds"):
        if key in entry:
            value = entry.get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                return False
            if key == "seconds" and value < 0:
                return False
    for key in ("changed", "explored"):
        if key in entry and not isinstance(entry.get(key), bool):
            return False
    if "title" in entry and not isinstance(entry.get("title"), str):
        return False
    return True


def _last_observation_ok(value):
    """Return True when a last observation snapshot has valid core fields."""
    if not isinstance(value, dict):
        return False
    if parse_ts(value.get("timestamp")) is None:
        return False
    version = value.get("version")
    if not isinstance(version, str) or not version.strip():
        return False
    checks_ok = value.get("checks_ok")
    if isinstance(checks_ok, bool) or not isinstance(checks_ok, int) or checks_ok < 0:
        return False
    if "checks_failed" in value:
        failed = value.get("checks_failed")
        if not isinstance(failed, list) or any(not isinstance(name, str) for name in failed):
            return False
    if "checks_total" in value:
        total = value.get("checks_total")
        if isinstance(total, bool) or not isinstance(total, int) or total < 0:
            return False
        if checks_ok > total:
            return False
    return True


def _memory_issues(raw, now_dt=None):
    """Return a list of problems found in a raw memory object."""
    issues = []
    if not isinstance(raw, dict):
        return ["memory file is not an object"]
    stats = raw.get("stats")
    if not isinstance(stats, dict):
        issues.append("stats is not an object")
    else:
        for kind in sorted(stats):
            entry = stats[kind]
            if not isinstance(entry, dict):
                issues.append(f"stats.{kind} is not an object")
                continue
            wins = _int(entry.get("wins"), -1)
            losses = _int(entry.get("losses"), -1)
            tries = _int(entry.get("tries"), -1)
            if wins < 0 or losses < 0 or tries < 0:
                issues.append(f"stats.{kind} has a bad count")
                continue
            if tries != wins + losses:
                issues.append(f"stats.{kind} tries do not match wins + losses")
            streak = _int(entry.get("streak"), -1)
            if streak < 0:
                issues.append(f"stats.{kind} has no valid streak")
            elif streak > losses:
                issues.append(f"stats.{kind} streak is larger than losses")
            last_value = entry.get("last")
            if last_value not in (None, "") and parse_ts(last_value) is None:
                issues.append(f"stats.{kind} has a bad last date")
    contexts = raw.get("contexts", {})
    if not isinstance(contexts, dict):
        issues.append("contexts is not an object")
    else:
        for kind in sorted(contexts):
            scopes = contexts[kind]
            if not isinstance(scopes, dict):
                issues.append(f"contexts.{kind} is not an object")
                continue
            for context in sorted(scopes):
                entry = scopes[context]
                if not isinstance(entry, dict):
                    issues.append(f"contexts.{kind}.{context} is not an object")
                    continue
                wins = _int(entry.get("wins"), -1)
                losses = _int(entry.get("losses"), -1)
                tries = _int(entry.get("tries"), -1)
                if wins < 0 or losses < 0 or tries < 0:
                    issues.append(f"contexts.{kind}.{context} has a bad count")
                elif tries != wins + losses:
                    issues.append(f"contexts.{kind}.{context} tries do not match wins + losses")
                streak = _int(entry.get("streak"), -1)
                if streak < 0:
                    issues.append(f"contexts.{kind}.{context} has no valid streak")
                elif losses >= 0 and streak > losses:
                    issues.append(f"contexts.{kind}.{context} streak is larger than losses")
                last_value = entry.get("last")
                if last_value not in (None, "") and parse_ts(last_value) is None:
                    issues.append(f"contexts.{kind}.{context} has a bad last date")
    blocked = raw.get("blocked")
    if not isinstance(blocked, list):
        issues.append("blocked is not a list")
    else:
        seen = set()
        for item in blocked:
            if not isinstance(item, dict) or not item.get("kind"):
                issues.append("blocked entry is not valid")
                continue
            key = (str(item.get("kind")), str(item.get("context") or ""))
            label = f"{key[0]} [{key[1]}]"
            if key in seen:
                issues.append(f"duplicate blocked entry: {label}")
                continue
            seen.add(key)
            failures = _int(item.get("failures"), 0)
            if failures < BLOCK_LIMIT:
                issues.append(f"blocked {label} has fewer than {BLOCK_LIMIT} failures")
            until_value = item.get("until")
            until_dt = parse_ts(until_value)
            if until_value is None:
                issues.append(f"blocked {label} has no cooldown")
            elif until_dt is None:
                issues.append(f"blocked {label} has a bad cooldown date")
            elif now_dt is not None and (now_dt - until_dt).total_seconds() > STALE_BLOCK_SECONDS:
                issues.append(f"blocked {label} cooldown ended long ago")
            since_value = item.get("since")
            if since_value not in (None, "") and parse_ts(since_value) is None:
                issues.append(f"blocked {label} has a bad since date")
    history = raw.get("history")
    if not isinstance(history, list):
        issues.append("history is not a list")
    else:
        if len(history) > HISTORY_LIMIT:
            issues.append(f"history has {len(history)} entries (limit {HISTORY_LIMIT})")
        bad = 0
        for entry in history:
            if not _history_entry_ok(entry):
                bad += 1
        if bad:
            issues.append(f"history has {bad} bad entries")
    if "last_observation" in raw:
        observation = raw.get("last_observation")
        if not isinstance(observation, dict):
            issues.append("last_observation is not an object")
        elif not _last_observation_ok(observation):
            issues.append("last_observation has bad fields")
    return issues


def memory_health(path, now=None):
    """Check the memory file for shape, counts, cooldowns and stale blocks."""
    now_dt = parse_ts(now) if now else datetime.datetime.now(datetime.timezone.utc)
    empty = {
        "ok": True,
        "exists": False,
        "issues": [],
        "detail": "no memory file yet",
        "history": 0,
        "blocked": 0,
        "active_blocks": 0,
        "expired_blocks": 0,
        "stale_blocks": 0,
    }
    if not path or not os.path.isfile(path):
        return empty
    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, ValueError) as exc:
        return {
            "ok": False,
            "exists": True,
            "issues": ["memory file is not valid JSON"],
            "detail": "memory file is not valid JSON: " + str(exc),
            "history": 0,
            "blocked": 0,
            "active_blocks": 0,
            "expired_blocks": 0,
            "stale_blocks": 0,
        }
    issues = _memory_issues(raw, now_dt)
    history = len(raw.get("history", [])) if isinstance(raw, dict) and isinstance(raw.get("history"), list) else 0
    blocked_list = raw.get("blocked", []) if isinstance(raw, dict) and isinstance(raw.get("blocked"), list) else []
    blocked = len(blocked_list)
    active_blocks = 0
    expired_blocks = 0
    stale_blocks = 0
    for item in blocked_list:
        if not isinstance(item, dict):
            continue
        until_dt = parse_ts(item.get("until"))
        if until_dt is None or now_dt < until_dt:
            active_blocks += 1
        else:
            expired_blocks += 1
            if (now_dt - until_dt).total_seconds() > STALE_BLOCK_SECONDS:
                stale_blocks += 1
    if issues:
        detail = "; ".join(issues[:3])
        if len(issues) > 3:
            detail += f" (+{len(issues) - 3} more)"
    else:
        detail = f"memory is clean ({history} history entries, {blocked} blocked)"
    return {
        "ok": not issues,
        "exists": True,
        "issues": issues,
        "detail": detail,
        "history": history,
        "blocked": blocked,
        "active_blocks": active_blocks,
        "expired_blocks": expired_blocks,
        "stale_blocks": stale_blocks,
    }


def observe(options=None):
    """Read the real repo state: version, tests, checks, CI, errors and deps."""
    opts = _options(options)
    root = repo_root(opts)
    dry_run = is_dry_run(opts)
    now_dt = _now_dt(opts)
    started = time.perf_counter()
    checks = []
    metrics = {}

    version, changelog_date, changelog_error = changelog_info(root)
    version_text = version or "unknown"

    scan = None
    skills_failure = None
    try:
        scan = _scan_skills(root, opts)
    except Exception as exc:  # noqa: BLE001
        skills_failure = str(exc)

    fixable = {"skills": 0, "changes": 0, "kinds": {}, "errors_after": 0, "risk_words": {"skills": 0, "kinds": {}}}
    if scan is None:
        checks.append({"name": "skills_check", "ok": False, "detail": "check failed: " + (skills_failure or "unknown")})
        skills_metrics = {
            "total": 0,
            "clean": 0,
            "with_errors": 0,
            "with_warnings": 0,
            "errors": 0,
            "warnings": 0,
            "error_kinds": {},
            "warning_kinds": {},
            "missing_files": 0,
            "empty_bodies": 0,
        }
        error_kinds = {}
    else:
        skills_metrics = {
            key: _int(scan.get(key))
            for key in ("total", "clean", "with_errors", "with_warnings", "errors", "warnings")
        }
        error_kinds = dict(scan.get("error_kinds") or {})
        skills_metrics["error_kinds"] = dict(error_kinds)
        skills_metrics["warning_kinds"] = dict(scan.get("warning_kinds") or {})
        skills_metrics["missing_files"] = _int(error_kinds.get("missing SKILL.md")) + _int(
            error_kinds.get("cannot read SKILL.md")
        )
        skills_metrics["empty_bodies"] = len(scan.get("empty_body_skills") or [])
        fixable = {
            "skills": _int(scan.get("fixed")),
            "changes": _int(scan.get("fixes")),
            "kinds": dict(scan.get("fix_kinds") or {}),
            "errors_after": _int(scan.get("errors_after")),
            "risk_words": {
                "skills": _int(scan.get("risk_word_skills")),
                "kinds": dict(scan.get("risk_word_kinds") or {}),
            },
        }
        detail = (
            f"{skills_metrics['total']:,} skills: {skills_metrics['with_errors']:,} with errors, "
            f"{skills_metrics['with_warnings']:,} with warnings; {skills_metrics['errors']:,} errors, "
            f"{skills_metrics['warnings']:,} warnings"
        )
        if fixable["changes"]:
            detail += (
                f"; {fixable['skills']:,} skills can be fixed safely "
                f"({fixable['changes']:,} changes)"
            )
        if scan.get("cached"):
            detail += " (cached scan)"
        checks.append({"name": "skills_check", "ok": skills_metrics["errors"] == 0, "detail": detail})

    missing_files = _int(skills_metrics.get("missing_files"))
    if scan is None:
        checks.append(
            {
                "name": "skill_files",
                "ok": False,
                "detail": "skills scan failed: " + (skills_failure or "unknown"),
            }
        )
    elif missing_files:
        checks.append(
            {
                "name": "skill_files",
                "ok": False,
                "detail": f"{missing_files:,} skill folders have a missing or unreadable SKILL.md",
            }
        )
    else:
        checks.append(
            {"name": "skill_files", "ok": True, "detail": "every skill folder has a readable SKILL.md"}
        )

    empty_bodies = list(scan.get("empty_body_skills") or []) if isinstance(scan, dict) else None
    if scan is None:
        checks.append(
            {
                "name": "skill_bodies",
                "ok": False,
                "detail": "skills scan failed: " + (skills_failure or "unknown"),
            }
        )
    elif empty_bodies:
        sample = ", ".join(empty_bodies[:3])
        if len(empty_bodies) > 3:
            sample += f" (+{len(empty_bodies) - 3} more)"
        checks.append(
            {
                "name": "skill_bodies",
                "ok": False,
                "detail": f"{len(empty_bodies):,} skill folders have an empty SKILL.md body: {sample}",
            }
        )
    else:
        checks.append(
            {
                "name": "skill_bodies",
                "ok": True,
                "detail": "every SKILL.md with front matter has body text",
            }
        )

    run_tests_option = opts.get("run_tests")
    refresh_tests = bool(opts.get("refresh_tests"))
    if run_tests_option is False:
        cached = _load_test_cache(root)
        if cached:
            test_state = cached
        else:
            test_state = {
                "tests": _empty_tests(),
                "ok": False,
                "detail": "tests not run",
                "cached": False,
                "ran": False,
            }
    else:
        cached = None if refresh_tests else _load_test_cache(root)
        if cached:
            test_state = cached
        else:
            test_state = _run_tests(root, timeout=int(opts.get("tests_timeout") or TEST_TIMEOUT))
            if test_state.get("ran") and not dry_run:
                _save_test_cache(root, test_state["tests"], test_state["ok"], test_state["detail"])
    checks.append({"name": "tests_runner", "ok": test_state["ok"], "detail": test_state["detail"]})

    readme = readme_info(root)
    actual_total = skills_metrics["total"]
    declared = readme["count"]
    if not readme["exists"]:
        checks.append({"name": "readme_count", "ok": False, "detail": readme["error"] or "README.md not found"})
        checks.append({"name": "readme_version", "ok": False, "detail": readme["error"] or "README.md not found"})
    else:
        if declared is None:
            count_ok = False
            count_detail = "no 'skills in total' line"
        else:
            count_ok = declared == actual_total
            count_detail = f"README says {declared:,}; library has {actual_total:,}"
        checks.append({"name": "readme_count", "ok": count_ok, "detail": count_detail})
        readme_version = readme["version"]
        if version is None:
            version_ok = False
            version_detail = "no version in CHANGELOG.md"
        elif readme_version is None:
            version_ok = False
            version_detail = "no 'Current version' line in README.md"
        elif readme_version == version:
            version_ok = True
            version_detail = f"README version {readme_version} matches CHANGELOG"
        else:
            version_ok = False
            version_detail = f"README version {readme_version} does not match CHANGELOG {version}"
        checks.append({"name": "readme_version", "ok": version_ok, "detail": version_detail})

    if changelog_error:
        checks.append({"name": "changelog", "ok": False, "detail": changelog_error})
    else:
        checks.append(
            {"name": "changelog", "ok": True, "detail": f"latest version {version} ({changelog_date})"}
        )
    history_info = changelog_history_info(root)
    checks.append({"name": "changelog_history", "ok": history_info["ok"], "detail": history_info["detail"]})
    agent_docs = readme_agent_info(root)
    checks.append({"name": "readme_agent", "ok": agent_docs["ok"], "detail": agent_docs["detail"]})

    tools = tools_readme_info(root)
    checks.append({"name": "tools_readme", "ok": tools["ok"], "detail": tools["detail"]})
    imports = imports_info(root)
    checks.append({"name": "stdlib_only", "ok": imports["ok"], "detail": imports["detail"]})
    docs = docs_commands_info(root)
    checks.append({"name": "docs_commands", "ok": docs["ok"], "detail": docs["detail"]})
    flags = docs_flags_info(root)
    checks.append({"name": "docs_flags", "ok": flags["ok"], "detail": flags["detail"]})
    skill_folders = None
    skill_folders_error = None
    try:
        skill_folders = skill_meta.list_skills(root)
    except OSError as exc:
        skill_folders_error = str(exc)
    if skill_folders_error:
        dups = {
            "groups": [],
            "folders": 0,
            "details": {},
            "report_current": False,
            "error": skill_folders_error,
        }
        names_info = {
            "items": [],
            "total": 0,
            "problems": {},
            "report_current": False,
            "error": skill_folders_error,
        }
    else:
        dups = duplicates_info(root, skills=skill_folders)
        duplicate_folders = {
            folder for group in dups["groups"] for folder in group.get("folders") or []
        }
        names_info = skill_names_info(root, skills=skill_folders, skip_folders=duplicate_folders)
    if dups["error"]:
        checks.append(
            {"name": "duplicate_skills", "ok": False, "detail": "cannot list skills: " + dups["error"]}
        )
    elif dups["groups"]:
        detail = (
            f"{len(dups['groups'])} name groups share one cleaned name ({dups['folders']} folders)"
        )
        if dups["report_current"]:
            detail += f"; {DUPLICATE_REPORT_PATH} is up to date"
        else:
            detail += f"; {DUPLICATE_REPORT_PATH} is missing or old"
        checks.append({"name": "duplicate_skills", "ok": False, "detail": detail})
    else:
        checks.append(
            {"name": "duplicate_skills", "ok": True, "detail": "every skill folder has a unique cleaned name"}
        )
    if scan is None:
        error_report = {
            "skills": 0,
            "errors": 0,
            "items": [],
            "report_current": False,
            "error": "skills scan failed",
        }
    else:
        error_report = skill_errors_info(root, items=scan.get("error_items") or [])
    if error_report.get("error"):
        checks.append(
            {
                "name": "skill_errors_report",
                "ok": False,
                "detail": "cannot list skill errors: " + error_report["error"],
            }
        )
    elif not error_report["skills"]:
        checks.append(
            {"name": "skill_errors_report", "ok": True, "detail": "no skill errors to report"}
        )
    elif error_report["report_current"]:
        checks.append(
            {
                "name": "skill_errors_report",
                "ok": True,
                "detail": f"{error_report['skills']:,} error skills listed in {SKILL_ERRORS_REPORT_PATH}",
            }
        )
    else:
        checks.append(
            {
                "name": "skill_errors_report",
                "ok": False,
                "detail": f"{error_report['skills']:,} error skills ({error_report['errors']:,} errors); "
                f"{SKILL_ERRORS_REPORT_PATH} is missing or old",
            }
        )
    if scan is None:
        warnings_report = {
            "warnings": 0,
            "skills": 0,
            "report_current": False,
            "error": "skills scan failed",
        }
    else:
        warnings_report = warning_report_info(
            root,
            skills_metrics["total"],
            skills_metrics["with_warnings"],
            skills_metrics["warnings"],
            skills_metrics.get("warning_kinds") or {},
        )
    if warnings_report.get("error"):
        checks.append(
            {
                "name": "skill_warnings_report",
                "ok": False,
                "detail": "cannot list skill warnings: " + warnings_report["error"],
            }
        )
    elif not warnings_report["warnings"]:
        checks.append(
            {"name": "skill_warnings_report", "ok": True, "detail": "no skill warnings to report"}
        )
    elif warnings_report["report_current"]:
        checks.append(
            {
                "name": "skill_warnings_report",
                "ok": True,
                "detail": f"{warnings_report['warnings']:,} warnings in {warnings_report['skills']:,} skills "
                f"listed in {WARNING_REPORT_PATH}",
            }
        )
    else:
        checks.append(
            {
                "name": "skill_warnings_report",
                "ok": False,
                "detail": f"{warnings_report['warnings']:,} warnings in {warnings_report['skills']:,} skills; "
                f"{WARNING_REPORT_PATH} is missing or old",
            }
        )
    if names_info.get("error"):
        checks.append(
            {
                "name": "skill_names_report",
                "ok": False,
                "detail": "cannot list skill folders: " + names_info["error"],
            }
        )
    elif not names_info["items"]:
        checks.append(
            {
                "name": "skill_names_report",
                "ok": True,
                "detail": "every skill folder name is lowercase kebab-case",
            }
        )
    elif names_info["report_current"]:
        checks.append(
            {
                "name": "skill_names_report",
                "ok": True,
                "detail": f"{len(names_info['items']):,} folder names need review; "
                f"listed in {SKILL_NAMES_REPORT_PATH}",
            }
        )
    else:
        checks.append(
            {
                "name": "skill_names_report",
                "ok": False,
                "detail": f"{len(names_info['items']):,} folder names are not lowercase kebab-case; "
                f"{SKILL_NAMES_REPORT_PATH} is missing or old",
            }
        )
    risk_report = risk_report_info(root, scan)
    checks.append({"name": "risk_report", "ok": risk_report["ok"], "detail": risk_report["detail"]})
    description_report = description_report_info(root, scan)
    checks.append(
        {
            "name": "description_report",
            "ok": description_report["ok"],
            "detail": description_report["detail"],
        }
    )
    overview_report = overview_report_info(root, scan, dups, names_info)
    checks.append(
        {
            "name": "overview_report",
            "ok": overview_report["ok"],
            "detail": overview_report["detail"],
        }
    )
    tag_report = tag_report_info(root, scan)
    checks.append(
        {
            "name": "skill_tags_report",
            "ok": tag_report["ok"],
            "detail": tag_report["detail"],
        }
    )
    tool_report = tool_report_info(root, scan)
    checks.append(
        {
            "name": "skill_tools_report",
            "ok": tool_report["ok"],
            "detail": tool_report["detail"],
        }
    )
    source_report = source_report_info(root, scan)
    checks.append(
        {
            "name": "skill_sources_report",
            "ok": source_report["ok"],
            "detail": source_report["detail"],
        }
    )
    date_report = date_report_info(root, scan)
    checks.append(
        {
            "name": "skill_dates_report",
            "ok": date_report["ok"],
            "detail": date_report["detail"],
        }
    )
    size_report = size_report_info(root, scan)
    checks.append(
        {
            "name": "skill_sizes_report",
            "ok": size_report["ok"],
            "detail": size_report["detail"],
        }
    )
    coverage_report = coverage_report_info(root, scan)
    checks.append(
        {
            "name": "skill_coverage_report",
            "ok": coverage_report["ok"],
            "detail": coverage_report["detail"],
        }
    )
    description_length_report = description_length_report_info(root, scan)
    checks.append(
        {
            "name": "skill_description_lengths_report",
            "ok": description_length_report["ok"],
            "detail": description_length_report["detail"],
        }
    )
    source_risks_report = source_risks_report_info(root, scan)
    checks.append(
        {
            "name": "skill_source_risks_report",
            "ok": source_risks_report["ok"],
            "detail": source_risks_report["detail"],
        }
    )
    warning_skills_report = warning_skills_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_skills_report",
            "ok": warning_skills_report["ok"],
            "detail": warning_skills_report["detail"],
        }
    )
    warning_tags_report = warning_tags_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_tags_report",
            "ok": warning_tags_report["ok"],
            "detail": warning_tags_report["detail"],
        }
    )
    warning_tools_report = warning_tools_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_tools_report",
            "ok": warning_tools_report["ok"],
            "detail": warning_tools_report["detail"],
        }
    )
    warning_sources_report = warning_sources_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_sources_report",
            "ok": warning_sources_report["ok"],
            "detail": warning_sources_report["detail"],
        }
    )
    warning_authors_report = warning_authors_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_authors_report",
            "ok": warning_authors_report["ok"],
            "detail": warning_authors_report["detail"],
        }
    )
    tag_risks_report = tag_risks_report_info(root, scan)
    checks.append(
        {
            "name": "skill_tag_risks_report",
            "ok": tag_risks_report["ok"],
            "detail": tag_risks_report["detail"],
        }
    )
    author_risks_report = author_risks_report_info(root, scan)
    checks.append(
        {
            "name": "skill_author_risks_report",
            "ok": author_risks_report["ok"],
            "detail": author_risks_report["detail"],
        }
    )
    tool_risks_report = tool_risks_report_info(root, scan)
    checks.append(
        {
            "name": "skill_tool_risks_report",
            "ok": tool_risks_report["ok"],
            "detail": tool_risks_report["detail"],
        }
    )
    date_risks_report = date_risks_report_info(root, scan)
    checks.append(
        {
            "name": "skill_date_risks_report",
            "ok": date_risks_report["ok"],
            "detail": date_risks_report["detail"],
        }
    )
    warning_dates_report = warning_dates_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_dates_report",
            "ok": warning_dates_report["ok"],
            "detail": warning_dates_report["detail"],
        }
    )
    risk_warnings_report = risk_warnings_report_info(root, scan)
    checks.append(
        {
            "name": "skill_risk_warnings_report",
            "ok": risk_warnings_report["ok"],
            "detail": risk_warnings_report["detail"],
        }
    )
    warning_pairs_report = warning_pairs_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_pairs_report",
            "ok": warning_pairs_report["ok"],
            "detail": warning_pairs_report["detail"],
        }
    )
    clean_sources_report = clean_sources_report_info(root, scan)
    checks.append(
        {
            "name": "skill_clean_sources_report",
            "ok": clean_sources_report["ok"],
            "detail": clean_sources_report["detail"],
        }
    )
    tag_pairs_report = tag_pairs_report_info(root, scan)
    checks.append(
        {
            "name": "skill_tag_pairs_report",
            "ok": tag_pairs_report["ok"],
            "detail": tag_pairs_report["detail"],
        }
    )
    clean_tags_report = clean_tags_report_info(root, scan)
    checks.append(
        {
            "name": "skill_clean_tags_report",
            "ok": clean_tags_report["ok"],
            "detail": clean_tags_report["detail"],
        }
    )
    clean_tools_report = clean_tools_report_info(root, scan)
    checks.append(
        {
            "name": "skill_clean_tools_report",
            "ok": clean_tools_report["ok"],
            "detail": clean_tools_report["detail"],
        }
    )
    tool_pairs_report = tool_pairs_report_info(root, scan)
    checks.append(
        {
            "name": "skill_tool_pairs_report",
            "ok": tool_pairs_report["ok"],
            "detail": tool_pairs_report["detail"],
        }
    )
    clean_authors_report = clean_authors_report_info(root, scan)
    checks.append(
        {
            "name": "skill_clean_authors_report",
            "ok": clean_authors_report["ok"],
            "detail": clean_authors_report["detail"],
        }
    )
    clean_tool_pairs_report = clean_tool_pairs_report_info(root, scan)
    checks.append(
        {
            "name": "skill_clean_tool_pairs_report",
            "ok": clean_tool_pairs_report["ok"],
            "detail": clean_tool_pairs_report["detail"],
        }
    )
    clean_tag_pairs_report = clean_tag_pairs_report_info(root, scan)
    checks.append(
        {
            "name": "skill_clean_tag_pairs_report",
            "ok": clean_tag_pairs_report["ok"],
            "detail": clean_tag_pairs_report["detail"],
        }
    )
    warning_tag_pairs_report = warning_tag_pairs_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_tag_pairs_report",
            "ok": warning_tag_pairs_report["ok"],
            "detail": warning_tag_pairs_report["detail"],
        }
    )
    warning_tool_pairs_report = warning_tool_pairs_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_tool_pairs_report",
            "ok": warning_tool_pairs_report["ok"],
            "detail": warning_tool_pairs_report["detail"],
        }
    )
    risky_warning_skills_report = risky_warning_skills_report_info(root, scan)
    checks.append(
        {
            "name": "skill_risky_warning_skills_report",
            "ok": risky_warning_skills_report["ok"],
            "detail": risky_warning_skills_report["detail"],
        }
    )
    risky_warning_sources_report = risky_warning_sources_report_info(root, scan)
    checks.append(
        {
            "name": "skill_risky_warning_sources_report",
            "ok": risky_warning_sources_report["ok"],
            "detail": risky_warning_sources_report["detail"],
        }
    )
    risky_warning_authors_report = risky_warning_authors_report_info(root, scan)
    checks.append(
        {
            "name": "skill_risky_warning_authors_report",
            "ok": risky_warning_authors_report["ok"],
            "detail": risky_warning_authors_report["detail"],
        }
    )
    risky_warning_dates_report = risky_warning_dates_report_info(root, scan)
    checks.append(
        {
            "name": "skill_risky_warning_dates_report",
            "ok": risky_warning_dates_report["ok"],
            "detail": risky_warning_dates_report["detail"],
        }
    )
    clean_dates_report = clean_dates_report_info(root, scan)
    checks.append(
        {
            "name": "skill_clean_dates_report",
            "ok": clean_dates_report["ok"],
            "detail": clean_dates_report["detail"],
        }
    )
    clean_sizes_report = clean_sizes_report_info(root, scan)
    checks.append(
        {
            "name": "skill_clean_sizes_report",
            "ok": clean_sizes_report["ok"],
            "detail": clean_sizes_report["detail"],
        }
    )
    clean_description_lengths_report = clean_description_lengths_report_info(root, scan)
    checks.append(
        {
            "name": "skill_clean_description_lengths_report",
            "ok": clean_description_lengths_report["ok"],
            "detail": clean_description_lengths_report["detail"],
        }
    )
    size_risks_report = size_risks_report_info(root, scan)
    checks.append(
        {
            "name": "skill_size_risks_report",
            "ok": size_risks_report["ok"],
            "detail": size_risks_report["detail"],
        }
    )
    warning_sizes_report = warning_sizes_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_sizes_report",
            "ok": warning_sizes_report["ok"],
            "detail": warning_sizes_report["detail"],
        }
    )
    warning_description_lengths_report = warning_description_lengths_report_info(root, scan)
    checks.append(
        {
            "name": "skill_warning_description_lengths_report",
            "ok": warning_description_lengths_report["ok"],
            "detail": warning_description_lengths_report["detail"],
        }
    )
    index_info = agent_readme_info(root)
    checks.append({"name": "agent_readme", "ok": index_info["ok"], "detail": index_info["detail"]})
    docs_reports = docs_reports_info(root)
    checks.append({"name": "docs_reports", "ok": docs_reports["ok"], "detail": docs_reports["detail"]})
    health = memory_health(memory_path(opts), now=now_dt)
    checks.append({"name": "memory_health", "ok": health["ok"], "detail": health["detail"]})
    ci = ci_info(root)

    error_strings = []
    if scan is not None:
        for message, count in sorted(error_kinds.items(), key=lambda item: (-item[1], item[0])):
            error_strings.append(f"skills: {message} ({count:,})")
    elif skills_failure:
        error_strings.append("skills: check failed: " + skills_failure)
    for check in checks:
        if check["name"] == "skills_check":
            continue
        if not check["ok"]:
            error_strings.append(f"{check['name']}: {check['detail']}")
    error_strings = error_strings[:10]

    deps = {
        "missing": len(imports["third_party"]),
        "outdated": 0,
        "pinned": 0,
        "manifest": None,
    }
    metrics["skills"] = skills_metrics
    metrics["fixable"] = fixable
    metrics["readme"] = {"exists": readme["exists"], "declared": declared, "actual": actual_total}
    metrics["version"] = {
        "changelog": version,
        "readme": readme["version"] if readme["exists"] else None,
    }
    metrics["changelog"] = {
        "version": version,
        "date": changelog_date,
        "error": changelog_error,
        "entries": history_info["entries"],
        "out_of_order": history_info["out_of_order"],
        "duplicates": history_info["duplicates"],
    }
    metrics["readme_agent"] = {"ok": agent_docs["ok"], "missing": agent_docs["missing"]}
    metrics["tools"] = {"files": tools["files"], "missing": tools["missing"]}
    metrics["docs"] = {
        "referenced": docs["referenced"],
        "missing": docs["missing"],
        "missing_flags": flags["missing_flags"],
        "fixable_flags": flags["fixable_flags"],
    }
    metrics["duplicates"] = {
        "groups": dups["groups"],
        "folders": dups["folders"],
        "report_current": dups["report_current"],
    }
    metrics["skill_errors"] = {
        "skills": error_report["skills"],
        "errors": error_report["errors"],
        "report_current": error_report["report_current"],
    }
    metrics["warning_report"] = {
        "warnings": warnings_report["warnings"],
        "skills": warnings_report["skills"],
        "report_current": warnings_report["report_current"],
    }
    metrics["skill_names"] = {
        "folders": len(names_info["items"]),
        "total": names_info["total"],
        "report_current": names_info["report_current"],
        "problems": names_info["problems"],
    }
    metrics["agent_readme"] = {"ok": index_info["ok"], "reports": index_info["reports"]}
    metrics["docs_reports"] = {
        "ok": docs_reports["ok"],
        "reports": docs_reports["reports"],
        "missing": docs_reports["missing"],
    }
    metrics["risk_report"] = {
        "high_critical": risk_report["high_critical"],
        "missing": risk_report["missing"],
        "invalid": risk_report["invalid"],
        "report_current": risk_report["report_current"],
        "counts": risk_report["counts"],
    }
    metrics["description_report"] = {
        "groups": description_report["groups"],
        "skills": description_report["skills"],
        "report_current": description_report["report_current"],
    }
    metrics["overview_report"] = {
        "reports": overview_report["reports"],
        "report_current": overview_report["report_current"],
    }
    metrics["tag_report"] = {
        "tags": tag_report["tags"],
        "skills": tag_report["skills"],
        "report_current": tag_report["report_current"],
    }
    metrics["tool_report"] = {
        "tools": tool_report["tools"],
        "skills": tool_report["skills"],
        "report_current": tool_report["report_current"],
    }
    metrics["source_report"] = {
        "sources": source_report["sources"],
        "authors": source_report["authors"],
        "report_current": source_report["report_current"],
    }
    metrics["date_report"] = {
        "dated": date_report["dated"],
        "months": date_report["months"],
        "years": date_report["years"],
        "report_current": date_report["report_current"],
    }
    metrics["size_report"] = {
        "sized": size_report["sized"],
        "buckets": size_report["buckets"],
        "report_current": size_report["report_current"],
    }
    metrics["coverage_report"] = {
        "total": coverage_report["total"],
        "fields": coverage_report["fields"],
        "report_current": coverage_report["report_current"],
    }
    metrics["description_length_report"] = {
        "total": description_length_report["total"],
        "described": description_length_report["described"],
        "report_current": description_length_report["report_current"],
    }
    metrics["source_risks_report"] = {
        "risky": source_risks_report["risky"],
        "sources": source_risks_report["sources"],
        "report_current": source_risks_report["report_current"],
    }
    metrics["warning_skills_report"] = {
        "with_warnings": warning_skills_report["with_warnings"],
        "warnings": warning_skills_report["warnings"],
        "report_current": warning_skills_report["report_current"],
    }
    metrics["warning_tags_report"] = {
        "with_warnings": warning_tags_report["with_warnings"],
        "tagged": warning_tags_report["tagged"],
        "tags": warning_tags_report["tags"],
        "report_current": warning_tags_report["report_current"],
    }
    metrics["warning_tools_report"] = {
        "with_warnings": warning_tools_report["with_warnings"],
        "tooled": warning_tools_report["tooled"],
        "tools": warning_tools_report["tools"],
        "report_current": warning_tools_report["report_current"],
    }
    metrics["warning_sources_report"] = {
        "with_warnings": warning_sources_report["with_warnings"],
        "sourced": warning_sources_report["sourced"],
        "sources": warning_sources_report["sources"],
        "report_current": warning_sources_report["report_current"],
    }
    metrics["warning_authors_report"] = {
        "with_warnings": warning_authors_report["with_warnings"],
        "authored": warning_authors_report["authored"],
        "authors": warning_authors_report["authors"],
        "report_current": warning_authors_report["report_current"],
    }
    metrics["tag_risks_report"] = {
        "risky": tag_risks_report["risky"],
        "tagged": tag_risks_report["tagged"],
        "tags": tag_risks_report["tags"],
        "report_current": tag_risks_report["report_current"],
    }
    metrics["author_risks_report"] = {
        "risky": author_risks_report["risky"],
        "risky_authored": author_risks_report["risky_authored"],
        "authors": author_risks_report["authors"],
        "report_current": author_risks_report["report_current"],
    }
    metrics["tool_risks_report"] = {
        "risky": tool_risks_report["risky"],
        "risky_tooled": tool_risks_report["risky_tooled"],
        "tools": tool_risks_report["tools"],
        "report_current": tool_risks_report["report_current"],
    }
    metrics["date_risks_report"] = {
        "risky": date_risks_report["risky"],
        "risky_dated": date_risks_report["risky_dated"],
        "months": date_risks_report["months"],
        "report_current": date_risks_report["report_current"],
    }
    metrics["warning_dates_report"] = {
        "with_warnings": warning_dates_report["with_warnings"],
        "dated": warning_dates_report["dated"],
        "months": warning_dates_report["months"],
        "report_current": warning_dates_report["report_current"],
    }
    metrics["risk_warnings_report"] = {
        "total": risk_warnings_report["total"],
        "with_warnings": risk_warnings_report["with_warnings"],
        "risks": risk_warnings_report["risks"],
        "report_current": risk_warnings_report["report_current"],
    }
    metrics["warning_pairs_report"] = {
        "total": warning_pairs_report["total"],
        "with_warnings": warning_pairs_report["with_warnings"],
        "pairs": warning_pairs_report["pairs"],
        "report_current": warning_pairs_report["report_current"],
    }
    metrics["clean_sources_report"] = {
        "total": clean_sources_report["total"],
        "clean": clean_sources_report["clean"],
        "clean_sourced": clean_sources_report["clean_sourced"],
        "sources": clean_sources_report["sources"],
        "report_current": clean_sources_report["report_current"],
    }
    metrics["tag_pairs_report"] = {
        "total": tag_pairs_report["total"],
        "tagged": tag_pairs_report["tagged"],
        "pairs": tag_pairs_report["pairs"],
        "report_current": tag_pairs_report["report_current"],
    }
    metrics["clean_tags_report"] = {
        "total": clean_tags_report["total"],
        "clean": clean_tags_report["clean"],
        "clean_tagged": clean_tags_report["clean_tagged"],
        "tags": clean_tags_report["tags"],
        "report_current": clean_tags_report["report_current"],
    }
    metrics["clean_tools_report"] = {
        "total": clean_tools_report["total"],
        "clean": clean_tools_report["clean"],
        "clean_tooled": clean_tools_report["clean_tooled"],
        "tools": clean_tools_report["tools"],
        "report_current": clean_tools_report["report_current"],
    }
    metrics["tool_pairs_report"] = {
        "total": tool_pairs_report["total"],
        "tooled": tool_pairs_report["tooled"],
        "pairs": tool_pairs_report["pairs"],
        "report_current": tool_pairs_report["report_current"],
    }
    metrics["clean_authors_report"] = {
        "total": clean_authors_report["total"],
        "clean": clean_authors_report["clean"],
        "clean_authored": clean_authors_report["clean_authored"],
        "authors": clean_authors_report["authors"],
        "report_current": clean_authors_report["report_current"],
    }
    metrics["clean_tool_pairs_report"] = {
        "total": clean_tool_pairs_report["total"],
        "clean": clean_tool_pairs_report["clean"],
        "clean_tooled": clean_tool_pairs_report["clean_tooled"],
        "pairs": clean_tool_pairs_report["pairs"],
        "report_current": clean_tool_pairs_report["report_current"],
    }
    metrics["clean_tag_pairs_report"] = {
        "total": clean_tag_pairs_report["total"],
        "clean": clean_tag_pairs_report["clean"],
        "clean_tagged": clean_tag_pairs_report["clean_tagged"],
        "pairs": clean_tag_pairs_report["pairs"],
        "report_current": clean_tag_pairs_report["report_current"],
    }
    metrics["warning_tag_pairs_report"] = {
        "total": warning_tag_pairs_report["total"],
        "with_warnings": warning_tag_pairs_report["with_warnings"],
        "warning_tagged": warning_tag_pairs_report["warning_tagged"],
        "pairs": warning_tag_pairs_report["pairs"],
        "report_current": warning_tag_pairs_report["report_current"],
    }
    metrics["warning_tool_pairs_report"] = {
        "total": warning_tool_pairs_report["total"],
        "with_warnings": warning_tool_pairs_report["with_warnings"],
        "warning_tooled": warning_tool_pairs_report["warning_tooled"],
        "pairs": warning_tool_pairs_report["pairs"],
        "report_current": warning_tool_pairs_report["report_current"],
    }
    metrics["risky_warning_skills_report"] = {
        "total": risky_warning_skills_report["total"],
        "risky": risky_warning_skills_report["risky"],
        "risky_warning": risky_warning_skills_report["risky_warning"],
        "report_current": risky_warning_skills_report["report_current"],
    }
    metrics["risky_warning_sources_report"] = {
        "risky_warning": risky_warning_sources_report["risky_warning"],
        "sourced": risky_warning_sources_report["sourced"],
        "sources": risky_warning_sources_report["sources"],
        "report_current": risky_warning_sources_report["report_current"],
    }
    metrics["risky_warning_authors_report"] = {
        "risky_warning": risky_warning_authors_report["risky_warning"],
        "authored": risky_warning_authors_report["authored"],
        "authors": risky_warning_authors_report["authors"],
        "report_current": risky_warning_authors_report["report_current"],
    }
    metrics["risky_warning_dates_report"] = {
        "risky_warning": risky_warning_dates_report["risky_warning"],
        "dated": risky_warning_dates_report["dated"],
        "months": risky_warning_dates_report["months"],
        "report_current": risky_warning_dates_report["report_current"],
    }
    metrics["clean_dates_report"] = {
        "total": clean_dates_report["total"],
        "clean": clean_dates_report["clean"],
        "clean_dated": clean_dates_report["clean_dated"],
        "months": clean_dates_report["months"],
        "report_current": clean_dates_report["report_current"],
    }
    metrics["clean_sizes_report"] = {
        "total": clean_sizes_report["total"],
        "clean": clean_sizes_report["clean"],
        "clean_sized": clean_sizes_report["clean_sized"],
        "buckets": clean_sizes_report["buckets"],
        "report_current": clean_sizes_report["report_current"],
    }
    metrics["clean_description_lengths_report"] = {
        "total": clean_description_lengths_report["total"],
        "clean": clean_description_lengths_report["clean"],
        "clean_described": clean_description_lengths_report["clean_described"],
        "groups": clean_description_lengths_report["groups"],
        "report_current": clean_description_lengths_report["report_current"],
    }
    metrics["size_risks_report"] = {
        "total": size_risks_report["total"],
        "sized": size_risks_report["sized"],
        "risky": size_risks_report["risky"],
        "groups": size_risks_report["groups"],
        "report_current": size_risks_report["report_current"],
    }
    metrics["warning_sizes_report"] = {
        "total": warning_sizes_report["total"],
        "with_warnings": warning_sizes_report["with_warnings"],
        "warning_sized": warning_sizes_report["warning_sized"],
        "buckets": warning_sizes_report["buckets"],
        "report_current": warning_sizes_report["report_current"],
    }
    metrics["warning_description_lengths_report"] = {
        "total": warning_description_lengths_report["total"],
        "with_warnings": warning_description_lengths_report["with_warnings"],
        "warning_described": warning_description_lengths_report["warning_described"],
        "groups": warning_description_lengths_report["groups"],
        "report_current": warning_description_lengths_report["report_current"],
    }
    metrics["tests"] = {
        "ok": bool(test_state["ok"]),
        "cached": bool(test_state.get("cached")),
        "ran": bool(test_state.get("ran")),
    }
    metrics["memory"] = {
        "exists": health["exists"],
        "clean": health["ok"],
        "issues": health["issues"],
        "history": health["history"],
        "blocked": health["blocked"],
        "active_blocks": health.get("active_blocks", 0),
        "expired_blocks": health.get("expired_blocks", 0),
        "stale_blocks": health.get("stale_blocks", 0),
    }
    metrics["timings"] = {
        "observe": round(time.perf_counter() - started, 3),
        "skills_scan": round(float(scan.get("seconds", 0.0)) if scan else 0.0, 3),
        "scan_cached": bool(scan and scan.get("cached")),
        "scan_cache_check": round(float(scan.get("fingerprint_seconds", 0.0)) if scan else 0.0, 3),
    }

    return {
        "version": version_text,
        "tests": test_state["tests"],
        "checks": checks,
        "ci": ci,
        "errors": error_strings,
        "deps": deps,
        "timestamp": utc_now(),
        "metrics": metrics,
    }


def make_candidate(kind, context, title, reason, expected, base, memory, now=None):
    """Build one ranked candidate with the learned success rate."""
    learned = rate(kind, memory, context, now=now)
    score = base * (0.25 + 0.75 * learned)
    return {
        "id": f"{kind}:{context}" if context else kind,
        "kind": kind,
        "context": context,
        "title": title,
        "reason": reason,
        "base": base,
        "score": score,
        "expected": expected,
    }


def decide(observation, memory=None, options=None):
    """Return ranked action candidates from the observation and memory."""
    if memory is None:
        memory = load_memory(memory_path(options))
    now_dt = _now_dt(options)
    candidates = []
    metrics = observation.get("metrics") or {}
    skills = metrics.get("skills") or {}
    fixable = metrics.get("fixable") or {}
    errors = _int(skills.get("errors"))
    total = _int(skills.get("total"))
    fix_skills = _int(fixable.get("skills"))
    changes = _int(fixable.get("changes"))
    if errors > 0 and fix_skills > 0 and changes > 0:
        kinds = fixable.get("kinds") or {}
        risk_fixes = _int(kinds.get(check_skills.FIX_RISK))
        error_fixes = max(changes - risk_fixes, 0)
        errors_after = fixable.get("errors_after")
        if errors_after is None:
            errors_after = max(errors - error_fixes, 0)
        kind_summary = ", ".join(
            f"{name}: {_int(count):,}"
            for name, count in sorted(kinds.items(), key=lambda item: (-_int(item[1]), item[0]))
        )
        reason = f"{errors:,} errors in {total:,} skills; {fix_skills:,} skills have safe fixes"
        if kind_summary:
            reason += f" ({kind_summary})"
        candidates.append(
            make_candidate(
                "fix_skills_safe",
                "skills",
                "Fix safe skill issues",
                reason,
                f"about {int(errors_after):,} errors left; {fix_skills:,} skills fixed ({changes:,} changes)",
                0.95,
                memory,
                now=now_dt,
            )
        )

    risk_words = fixable.get("risk_words") or {}
    risk_count = _int(risk_words.get("skills"))
    if risk_count > 0:
        rkinds = risk_words.get("kinds") or {}
        rsummary = ", ".join(
            f"{name}: {_int(count):,}"
            for name, count in sorted(rkinds.items(), key=lambda item: (-_int(item[1]), item[0]))
        )
        reason = f"{risk_count:,} skills use a risk word that is not valid"
        if rsummary:
            reason += f" ({rsummary})"
        reason += "; safe and none mean low"
        candidates.append(
            make_candidate(
                "fix_risk_words",
                "skills",
                "Fix risk words",
                reason,
                f"{risk_count:,} skills use risk low; errors drop by {risk_count:,}",
                0.9,
                memory,
                now=now_dt,
            )
        )

    docs = metrics.get("docs") or {}
    fixable_flags = docs.get("fixable_flags") or []
    if fixable_flags:
        pairs = ", ".join(
            f"{item.get('tool')} {item.get('flag')} -> {item.get('replacement')}"
            for item in fixable_flags[:3]
        )
        if len(fixable_flags) > 3:
            pairs += f" (+{len(fixable_flags) - 3} more)"
        candidates.append(
            make_candidate(
                "fix_docs_flags",
                "docs",
                "Fix docs flags",
                "docs use flags that tools do not have: " + pairs,
                "every documented flag exists in its tool",
                0.55,
                memory,
                now=now_dt,
            )
        )

    readme = metrics.get("readme") or {}
    declared = readme.get("declared")
    actual = readme.get("actual")
    if declared is not None and actual is not None and int(declared) != int(actual):
        candidates.append(
            make_candidate(
                "fix_readme_count",
                "README.md",
                "Fix README skill count",
                f"README says {int(declared):,} skills; library has {int(actual):,}",
                f"README says {int(actual):,} skills",
                0.8,
                memory,
                now=now_dt,
            )
        )

    version = metrics.get("version") or {}
    changelog_version = version.get("changelog")
    readme_version = version.get("readme")
    if changelog_version and readme_version != changelog_version:
        candidates.append(
            make_candidate(
                "bump_version_consistency",
                "README.md",
                "Sync README version",
                f"README shows {readme_version or 'no version'}; CHANGELOG is {changelog_version}",
                f"README shows {changelog_version}",
                0.75,
                memory,
                now=now_dt,
            )
        )

    changelog = metrics.get("changelog") or {}
    changelog_error = changelog.get("error")
    if changelog_error in ("latest version has no date", "latest version date is not a valid date"):
        candidates.append(
            make_candidate(
                "fix_changelog_date",
                "CHANGELOG.md",
                "Fix CHANGELOG date",
                f"CHANGELOG {changelog.get('version') or 'latest'}: {changelog_error}",
                "latest CHANGELOG version has a valid date",
                0.6,
                memory,
                now=now_dt,
            )
        )
    out_of_order = changelog.get("out_of_order") or []
    changelog_duplicates = changelog.get("duplicates") or []
    if out_of_order and not changelog_duplicates:
        candidates.append(
            make_candidate(
                "fix_changelog_order",
                "CHANGELOG.md",
                "Sort CHANGELOG versions",
                "CHANGELOG versions are not newest first: " + ", ".join(out_of_order[:3]),
                "CHANGELOG entries are newest first",
                0.5,
                memory,
                now=now_dt,
            )
        )

    dups = metrics.get("duplicates") or {}
    dup_groups = dups.get("groups") or []
    if dup_groups and not dups.get("report_current"):
        candidates.append(
            make_candidate(
                "write_duplicate_report",
                DUPLICATE_REPORT_PATH,
                "Write duplicate skill report",
                f"{len(dup_groups)} name groups have more than one folder ({_int(dups.get('folders'))} folders); "
                f"{DUPLICATE_REPORT_PATH} is missing or old",
                f"{DUPLICATE_REPORT_PATH} lists {len(dup_groups)} groups",
                0.45,
                memory,
                now=now_dt,
            )
        )

    skill_errors = metrics.get("skill_errors") or {}
    error_skills = _int(skill_errors.get("skills"))
    error_count = _int(skill_errors.get("errors"))
    if error_skills > 0 and not skill_errors.get("report_current") and fix_skills == 0 and risk_count == 0:
        candidates.append(
            make_candidate(
                "write_skill_errors_report",
                SKILL_ERRORS_REPORT_PATH,
                "Write skill errors report",
                f"{error_skills:,} skills have errors ({error_count:,} errors); "
                f"{SKILL_ERRORS_REPORT_PATH} is missing or old",
                f"{SKILL_ERRORS_REPORT_PATH} lists {error_skills:,} error skills",
                0.42,
                memory,
                now=now_dt,
            )
        )

    warning_report = metrics.get("warning_report") or {}
    warning_count = _int(warning_report.get("warnings"))
    if warning_count > 0 and not warning_report.get("report_current") and fix_skills == 0 and risk_count == 0:
        candidates.append(
            make_candidate(
                "write_warning_report",
                WARNING_REPORT_PATH,
                "Write warning report",
                f"{warning_count:,} skill warnings in {_int(warning_report.get('skills')):,} skills; "
                f"{WARNING_REPORT_PATH} is missing or old",
                f"{WARNING_REPORT_PATH} lists warning counts by type",
                0.4,
                memory,
                now=now_dt,
            )
        )

    skill_names = metrics.get("skill_names") or {}
    names_count = _int(skill_names.get("folders"))
    if names_count > 0 and not skill_names.get("report_current"):
        candidates.append(
            make_candidate(
                "write_skill_names_report",
                SKILL_NAMES_REPORT_PATH,
                "Write skill names report",
                f"{names_count:,} folder names are not lowercase kebab-case; "
                f"{SKILL_NAMES_REPORT_PATH} is missing or old",
                f"{SKILL_NAMES_REPORT_PATH} lists {names_count:,} folder names",
                0.38,
                memory,
                now=now_dt,
            )
        )

    risk_report = metrics.get("risk_report") or {}
    risky = _int(risk_report.get("high_critical"))
    missing_risk = _int(risk_report.get("missing"))
    if (
        (risky > 0 or missing_risk > 0)
        and not risk_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_risk_report",
                RISK_REPORT_PATH,
                "Write risk report",
                f"{risky:,} high or critical skills, {missing_risk:,} missing risk; "
                f"{RISK_REPORT_PATH} is missing or old",
                f"{RISK_REPORT_PATH} lists risk counts and high or critical skills",
                0.36,
                memory,
                now=now_dt,
            )
        )

    description_report = metrics.get("description_report") or {}
    desc_groups = _int(description_report.get("groups"))
    desc_skills = _int(description_report.get("skills"))
    if (
        desc_groups > 0
        and not description_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_description_report",
                DESCRIPTION_REPORT_PATH,
                "Write duplicate description report",
                f"{desc_groups:,} description groups ({desc_skills:,} skills); "
                f"{DESCRIPTION_REPORT_PATH} is missing or old",
                f"{DESCRIPTION_REPORT_PATH} lists {desc_groups:,} description groups",
                0.37,
                memory,
                now=now_dt,
            )
        )

    overview_report = metrics.get("overview_report") or {}
    overview_reports = _int(overview_report.get("reports"))
    if (
        overview_reports >= OVERVIEW_MIN_REPORTS
        and not overview_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_overview_report",
                OVERVIEW_REPORT_PATH,
                "Write overview report",
                f"{overview_reports} reports exist; {OVERVIEW_REPORT_PATH} is missing or old",
                f"{OVERVIEW_REPORT_PATH} shows the current library summary",
                0.34,
                memory,
                now=now_dt,
            )
        )

    tag_report = metrics.get("tag_report") or {}
    tag_count = _int(tag_report.get("tags"))
    tagged_skills = _int(tag_report.get("skills"))
    if (
        tag_count >= TAG_REPORT_MIN_TAGS
        and not tag_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_tag_report",
                TAG_REPORT_PATH,
                "Write tag report",
                f"{tag_count:,} tags in {tagged_skills:,} skills; "
                f"{TAG_REPORT_PATH} is missing or old",
                f"{TAG_REPORT_PATH} lists the top {TAG_REPORT_LIMIT} tags",
                0.33,
                memory,
                now=now_dt,
            )
        )

    tool_report = metrics.get("tool_report") or {}
    tool_count = _int(tool_report.get("tools"))
    tooled_skills = _int(tool_report.get("skills"))
    if (
        tool_count >= TOOL_REPORT_MIN_TOOLS
        and not tool_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_tool_report",
                TOOL_REPORT_PATH,
                "Write tool report",
                f"{tool_count:,} tools in {tooled_skills:,} skills; "
                f"{TOOL_REPORT_PATH} is missing or old",
                f"{TOOL_REPORT_PATH} lists the top {TOOL_REPORT_LIMIT} tools",
                0.32,
                memory,
                now=now_dt,
            )
        )

    source_report = metrics.get("source_report") or {}
    source_count = _int(source_report.get("sources"))
    author_count = _int(source_report.get("authors"))
    if (
        max(source_count, author_count) >= SOURCE_REPORT_MIN_VALUES
        and not source_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_source_report",
                SOURCE_REPORT_PATH,
                "Write source report",
                f"{source_count:,} sources, {author_count:,} authors; "
                f"{SOURCE_REPORT_PATH} is missing or old",
                f"{SOURCE_REPORT_PATH} lists the top {SOURCE_REPORT_LIMIT} sources and authors",
                0.31,
                memory,
                now=now_dt,
            )
        )

    date_report = metrics.get("date_report") or {}
    dated_skills = _int(date_report.get("dated"))
    month_count = _int(date_report.get("months"))
    year_count = _int(date_report.get("years"))
    if (
        (month_count >= DATE_REPORT_MIN_MONTHS or year_count >= DATE_REPORT_MIN_YEARS)
        and not date_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_date_report",
                DATE_REPORT_PATH,
                "Write date report",
                f"{dated_skills:,} dated skills in {year_count:,} years and {month_count:,} months; "
                f"{DATE_REPORT_PATH} is missing or old",
                f"{DATE_REPORT_PATH} lists skill dates by year and month",
                0.3,
                memory,
                now=now_dt,
            )
        )

    size_report = metrics.get("size_report") or {}
    sized_skills = _int(size_report.get("sized"))
    size_buckets = _int(size_report.get("buckets"))
    if (
        size_buckets >= SIZE_REPORT_MIN_BUCKETS
        and not size_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_size_report",
                SIZE_REPORT_PATH,
                "Write size report",
                f"{sized_skills:,} skills in {size_buckets:,} size groups; "
                f"{SIZE_REPORT_PATH} is missing or old",
                f"{SIZE_REPORT_PATH} lists skill size groups and the largest skill files",
                0.29,
                memory,
                now=now_dt,
            )
        )

    coverage_report = metrics.get("coverage_report") or {}
    coverage_total = _int(coverage_report.get("total"))
    coverage_fields = _int(coverage_report.get("fields"))
    if (
        coverage_total >= COVERAGE_REPORT_MIN_SKILLS
        and not coverage_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_coverage_report",
                COVERAGE_REPORT_PATH,
                "Write coverage report",
                f"{coverage_total:,} skills and {coverage_fields:,} fields; "
                f"{COVERAGE_REPORT_PATH} is missing or old",
                f"{COVERAGE_REPORT_PATH} lists front matter field coverage",
                0.28,
                memory,
                now=now_dt,
            )
        )

    description_length_report = metrics.get("description_length_report") or {}
    desc_length_total = _int(description_length_report.get("total"))
    desc_length_described = _int(description_length_report.get("described"))
    if (
        desc_length_total >= DESCRIPTION_LENGTH_REPORT_MIN_SKILLS
        and not description_length_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_description_length_report",
                DESCRIPTION_LENGTH_REPORT_PATH,
                "Write description length report",
                f"{desc_length_total:,} skills, {desc_length_described:,} with a description; "
                f"{DESCRIPTION_LENGTH_REPORT_PATH} is missing or old",
                f"{DESCRIPTION_LENGTH_REPORT_PATH} lists description length groups and the shortest descriptions",
                0.27,
                memory,
                now=now_dt,
            )
        )

    source_risks_report = metrics.get("source_risks_report") or {}
    source_risky = _int(source_risks_report.get("risky"))
    source_risky_sources = _int(source_risks_report.get("sources"))
    if (
        total >= SOURCE_RISKS_REPORT_MIN_SKILLS
        and source_risky > 0
        and not source_risks_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_source_risk_report",
                SOURCE_RISKS_REPORT_PATH,
                "Write source risk report",
                f"{source_risky:,} high or critical skills in {source_risky_sources:,} sources; "
                f"{SOURCE_RISKS_REPORT_PATH} is missing or old",
                f"{SOURCE_RISKS_REPORT_PATH} lists high and critical risk skills by source",
                0.26,
                memory,
                now=now_dt,
            )
        )

    warning_skills_report = metrics.get("warning_skills_report") or {}
    warning_with_warnings = _int(warning_skills_report.get("with_warnings"))
    warning_total = _int(warning_skills_report.get("warnings"))
    if (
        total >= WARNING_SKILLS_REPORT_MIN_SKILLS
        and warning_with_warnings > 0
        and not warning_skills_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_skills_report",
                WARNING_SKILLS_REPORT_PATH,
                "Write warning skills report",
                f"{warning_with_warnings:,} skills with warnings ({warning_total:,} warnings); "
                f"{WARNING_SKILLS_REPORT_PATH} is missing or old",
                f"{WARNING_SKILLS_REPORT_PATH} lists warning counts per skill and the skills with the most warnings",
                0.25,
                memory,
                now=now_dt,
            )
        )

    tag_risks_report = metrics.get("tag_risks_report") or {}
    tag_risky_tagged = _int(tag_risks_report.get("tagged"))
    tag_risky_tags = _int(tag_risks_report.get("tags"))
    if (
        tag_risky_tags >= TAG_RISKS_REPORT_MIN_TAGS
        and not tag_risks_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_tag_risk_report",
                TAG_RISKS_REPORT_PATH,
                "Write tag risk report",
                f"{tag_risky_tagged:,} high or critical skills with tags in {tag_risky_tags:,} tags; "
                f"{TAG_RISKS_REPORT_PATH} is missing or old",
                f"{TAG_RISKS_REPORT_PATH} lists high and critical risk skills by tag",
                0.24,
                memory,
                now=now_dt,
            )
        )

    author_risks_report = metrics.get("author_risks_report") or {}
    author_risky_authored = _int(author_risks_report.get("risky_authored"))
    author_risky_authors = _int(author_risks_report.get("authors"))
    if (
        author_risky_authors >= AUTHOR_RISKS_REPORT_MIN_AUTHORS
        and not author_risks_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_author_risk_report",
                AUTHOR_RISKS_REPORT_PATH,
                "Write author risk report",
                f"{author_risky_authored:,} high or critical skills with authors in "
                f"{author_risky_authors:,} authors; {AUTHOR_RISKS_REPORT_PATH} is missing or old",
                f"{AUTHOR_RISKS_REPORT_PATH} lists high and critical risk skills by author",
                0.23,
                memory,
                now=now_dt,
            )
        )

    warning_tags_report = metrics.get("warning_tags_report") or {}
    warning_tagged = _int(warning_tags_report.get("tagged"))
    warning_tag_tags = _int(warning_tags_report.get("tags"))
    if (
        warning_tag_tags >= WARNING_TAGS_REPORT_MIN_TAGS
        and not warning_tags_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_tags_report",
                WARNING_TAGS_REPORT_PATH,
                "Write warning tags report",
                f"{warning_tagged:,} skills with warnings and tags in {warning_tag_tags:,} tags; "
                f"{WARNING_TAGS_REPORT_PATH} is missing or old",
                f"{WARNING_TAGS_REPORT_PATH} lists warning counts by skill tag",
                0.22,
                memory,
                now=now_dt,
            )
        )

    warning_tools_report = metrics.get("warning_tools_report") or {}
    warning_tooled = _int(warning_tools_report.get("tooled"))
    warning_tool_tools = _int(warning_tools_report.get("tools"))
    if (
        warning_tool_tools >= WARNING_TOOLS_REPORT_MIN_TOOLS
        and not warning_tools_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_tools_report",
                WARNING_TOOLS_REPORT_PATH,
                "Write warning tools report",
                f"{warning_tooled:,} skills with warnings and tools in {warning_tool_tools:,} tools; "
                f"{WARNING_TOOLS_REPORT_PATH} is missing or old",
                f"{WARNING_TOOLS_REPORT_PATH} lists warning counts by skill tool",
                0.20,
                memory,
                now=now_dt,
            )
        )

    warning_sources_report = metrics.get("warning_sources_report") or {}
    warning_sourced = _int(warning_sources_report.get("sourced"))
    warning_source_sources = _int(warning_sources_report.get("sources"))
    if (
        warning_source_sources >= WARNING_SOURCES_REPORT_MIN_SOURCES
        and not warning_sources_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_sources_report",
                WARNING_SOURCES_REPORT_PATH,
                "Write warning sources report",
                f"{warning_sourced:,} skills with warnings and sources in "
                f"{warning_source_sources:,} sources; {WARNING_SOURCES_REPORT_PATH} is missing or old",
                f"{WARNING_SOURCES_REPORT_PATH} lists warning counts by skill source",
                0.19,
                memory,
                now=now_dt,
            )
        )

    warning_authors_report = metrics.get("warning_authors_report") or {}
    warning_authored = _int(warning_authors_report.get("authored"))
    warning_author_authors = _int(warning_authors_report.get("authors"))
    if (
        warning_author_authors >= WARNING_AUTHORS_REPORT_MIN_AUTHORS
        and not warning_authors_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_authors_report",
                WARNING_AUTHORS_REPORT_PATH,
                "Write warning authors report",
                f"{warning_authored:,} skills with warnings and authors in "
                f"{warning_author_authors:,} authors; {WARNING_AUTHORS_REPORT_PATH} is missing or old",
                f"{WARNING_AUTHORS_REPORT_PATH} lists warning counts by skill author",
                0.18,
                memory,
                now=now_dt,
            )
        )

    tool_risks_report = metrics.get("tool_risks_report") or {}
    tool_risky_tooled = _int(tool_risks_report.get("risky_tooled"))
    tool_risky_tools = _int(tool_risks_report.get("tools"))
    if (
        tool_risky_tools >= TOOL_RISKS_REPORT_MIN_TOOLS
        and not tool_risks_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_tool_risk_report",
                TOOL_RISKS_REPORT_PATH,
                "Write tool risk report",
                f"{tool_risky_tooled:,} high or critical skills with tools in "
                f"{tool_risky_tools:,} tools; {TOOL_RISKS_REPORT_PATH} is missing or old",
                f"{TOOL_RISKS_REPORT_PATH} lists high and critical risk skills by tool",
                0.21,
                memory,
                now=now_dt,
            )
        )

    date_risks_report = metrics.get("date_risks_report") or {}
    date_risky_dated = _int(date_risks_report.get("risky_dated"))
    date_risky_months = _int(date_risks_report.get("months"))
    if (
        date_risky_months >= DATE_RISKS_REPORT_MIN_MONTHS
        and not date_risks_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_date_risk_report",
                DATE_RISKS_REPORT_PATH,
                "Write date risk report",
                f"{date_risky_dated:,} high or critical skills with dates in "
                f"{date_risky_months:,} months; {DATE_RISKS_REPORT_PATH} is missing or old",
                f"{DATE_RISKS_REPORT_PATH} lists high and critical risk skills by date month",
                0.17,
                memory,
                now=now_dt,
            )
        )

    warning_dates_report = metrics.get("warning_dates_report") or {}
    warning_dated = _int(warning_dates_report.get("dated"))
    warning_dated_months = _int(warning_dates_report.get("months"))
    if (
        warning_dated_months >= WARNING_DATES_REPORT_MIN_MONTHS
        and not warning_dates_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_dates_report",
                WARNING_DATES_REPORT_PATH,
                "Write warning dates report",
                f"{warning_dated:,} skills with warnings and dates in "
                f"{warning_dated_months:,} months; {WARNING_DATES_REPORT_PATH} is missing or old",
                f"{WARNING_DATES_REPORT_PATH} lists warning counts by skill date month",
                0.16,
                memory,
                now=now_dt,
            )
        )

    risk_warnings_report = metrics.get("risk_warnings_report") or {}
    risk_warning_total = _int(risk_warnings_report.get("total"))
    risk_warning_skills = _int(risk_warnings_report.get("with_warnings"))
    risk_warning_levels = _int(risk_warnings_report.get("risks"))
    if (
        risk_warning_total >= RISK_WARNINGS_REPORT_MIN_SKILLS
        and risk_warning_skills > 0
        and not risk_warnings_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_risk_warnings_report",
                RISK_WARNINGS_REPORT_PATH,
                "Write risk warnings report",
                f"{risk_warning_skills:,} skills with warnings in "
                f"{risk_warning_levels:,} risk levels; {RISK_WARNINGS_REPORT_PATH} is missing or old",
                f"{RISK_WARNINGS_REPORT_PATH} lists warning counts by skill risk level",
                0.15,
                memory,
                now=now_dt,
            )
        )

    warning_pairs_report = metrics.get("warning_pairs_report") or {}
    warning_pair_total = _int(warning_pairs_report.get("total"))
    warning_pair_skills = _int(warning_pairs_report.get("with_warnings"))
    warning_pair_count = _int(warning_pairs_report.get("pairs"))
    if (
        warning_pair_total >= WARNING_PAIRS_REPORT_MIN_SKILLS
        and warning_pair_skills > 0
        and warning_pair_count >= WARNING_PAIRS_REPORT_MIN_PAIRS
        and not warning_pairs_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_pairs_report",
                WARNING_PAIRS_REPORT_PATH,
                "Write warning pairs report",
                f"{warning_pair_skills:,} skills with warnings, "
                f"{warning_pair_count:,} warning pairs; {WARNING_PAIRS_REPORT_PATH} is missing or old",
                f"{WARNING_PAIRS_REPORT_PATH} lists warning pairs by skill count",
                0.14,
                memory,
                now=now_dt,
            )
        )

    clean_sources_report = metrics.get("clean_sources_report") or {}
    clean_source_total = _int(clean_sources_report.get("total"))
    clean_source_clean = _int(clean_sources_report.get("clean_sourced"))
    clean_source_count = _int(clean_sources_report.get("sources"))
    if (
        clean_source_total >= CLEAN_SOURCES_REPORT_MIN_SKILLS
        and clean_source_clean > 0
        and not clean_sources_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_clean_sources_report",
                CLEAN_SOURCES_REPORT_PATH,
                "Write clean sources report",
                f"{clean_source_clean:,} clean skills in "
                f"{clean_source_count:,} sources; {CLEAN_SOURCES_REPORT_PATH} is missing or old",
                f"{CLEAN_SOURCES_REPORT_PATH} lists clean skills by source",
                0.13,
                memory,
                now=now_dt,
            )
        )

    tag_pairs_report = metrics.get("tag_pairs_report") or {}
    tag_pair_skill_total = _int(tag_pairs_report.get("total"))
    tag_pair_tagged = _int(tag_pairs_report.get("tagged"))
    tag_pair_count = _int(tag_pairs_report.get("pairs"))
    if (
        tag_pair_skill_total >= TAG_PAIRS_REPORT_MIN_SKILLS
        and tag_pair_tagged > 0
        and tag_pair_count >= TAG_PAIRS_REPORT_MIN_PAIRS
        and not tag_pairs_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_tag_pairs_report",
                TAG_PAIRS_REPORT_PATH,
                "Write tag pairs report",
                f"{tag_pair_tagged:,} skills with tags, "
                f"{tag_pair_count:,} tag pairs; {TAG_PAIRS_REPORT_PATH} is missing or old",
                f"{TAG_PAIRS_REPORT_PATH} lists tag pairs by skill count",
                0.12,
                memory,
                now=now_dt,
            )
        )

    tool_pairs_report = metrics.get("tool_pairs_report") or {}
    tool_pair_skill_total = _int(tool_pairs_report.get("total"))
    tool_pair_tooled = _int(tool_pairs_report.get("tooled"))
    tool_pair_count = _int(tool_pairs_report.get("pairs"))
    if (
        tool_pair_skill_total >= TOOL_PAIRS_REPORT_MIN_SKILLS
        and tool_pair_tooled > 0
        and tool_pair_count >= TOOL_PAIRS_REPORT_MIN_PAIRS
        and not tool_pairs_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_tool_pairs_report",
                TOOL_PAIRS_REPORT_PATH,
                "Write tool pairs report",
                f"{tool_pair_tooled:,} skills with tools, "
                f"{tool_pair_count:,} tool pairs; {TOOL_PAIRS_REPORT_PATH} is missing or old",
                f"{TOOL_PAIRS_REPORT_PATH} lists tool pairs by skill count",
                0.12,
                memory,
                now=now_dt,
            )
        )

    clean_tags_report = metrics.get("clean_tags_report") or {}
    clean_tag_total = _int(clean_tags_report.get("total"))
    clean_tag_clean = _int(clean_tags_report.get("clean_tagged"))
    clean_tag_count = _int(clean_tags_report.get("tags"))
    if (
        clean_tag_total >= CLEAN_TAGS_REPORT_MIN_SKILLS
        and clean_tag_clean > 0
        and clean_tag_count >= CLEAN_TAGS_REPORT_MIN_TAGS
        and not clean_tags_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_clean_tags_report",
                CLEAN_TAGS_REPORT_PATH,
                "Write clean tags report",
                f"{clean_tag_clean:,} clean skills in "
                f"{clean_tag_count:,} tags; {CLEAN_TAGS_REPORT_PATH} is missing or old",
                f"{CLEAN_TAGS_REPORT_PATH} lists clean skills by tag",
                0.11,
                memory,
                now=now_dt,
            )
        )

    clean_tools_report = metrics.get("clean_tools_report") or {}
    clean_tool_total = _int(clean_tools_report.get("total"))
    clean_tool_clean = _int(clean_tools_report.get("clean_tooled"))
    clean_tool_count = _int(clean_tools_report.get("tools"))
    if (
        clean_tool_total >= CLEAN_TOOLS_REPORT_MIN_SKILLS
        and clean_tool_clean > 0
        and clean_tool_count >= CLEAN_TOOLS_REPORT_MIN_TOOLS
        and not clean_tools_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_clean_tools_report",
                CLEAN_TOOLS_REPORT_PATH,
                "Write clean tools report",
                f"{clean_tool_clean:,} clean skills in "
                f"{clean_tool_count:,} tools; {CLEAN_TOOLS_REPORT_PATH} is missing or old",
                f"{CLEAN_TOOLS_REPORT_PATH} lists clean skills by tool",
                0.11,
                memory,
                now=now_dt,
            )
        )

    clean_authors_report = metrics.get("clean_authors_report") or {}
    clean_author_total = _int(clean_authors_report.get("total"))
    clean_author_clean = _int(clean_authors_report.get("clean_authored"))
    clean_author_count = _int(clean_authors_report.get("authors"))
    if (
        clean_author_total >= CLEAN_AUTHORS_REPORT_MIN_SKILLS
        and clean_author_clean > 0
        and clean_author_count >= CLEAN_AUTHORS_REPORT_MIN_AUTHORS
        and not clean_authors_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_clean_authors_report",
                CLEAN_AUTHORS_REPORT_PATH,
                "Write clean authors report",
                f"{clean_author_clean:,} clean skills in "
                f"{clean_author_count:,} authors; {CLEAN_AUTHORS_REPORT_PATH} is missing or old",
                f"{CLEAN_AUTHORS_REPORT_PATH} lists clean skills by author",
                0.11,
                memory,
                now=now_dt,
            )
        )

    clean_tool_pairs_report = metrics.get("clean_tool_pairs_report") or {}
    clean_pair_total = _int(clean_tool_pairs_report.get("total"))
    clean_pair_clean = _int(clean_tool_pairs_report.get("clean_tooled"))
    clean_pair_count = _int(clean_tool_pairs_report.get("pairs"))
    if (
        clean_pair_total >= CLEAN_TOOL_PAIRS_REPORT_MIN_SKILLS
        and clean_pair_clean > 0
        and clean_pair_count >= CLEAN_TOOL_PAIRS_REPORT_MIN_PAIRS
        and not clean_tool_pairs_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_clean_tool_pairs_report",
                CLEAN_TOOL_PAIRS_REPORT_PATH,
                "Write clean tool pairs report",
                f"{clean_pair_clean:,} clean skills with tools, "
                f"{clean_pair_count:,} clean tool pairs; {CLEAN_TOOL_PAIRS_REPORT_PATH} is missing or old",
                f"{CLEAN_TOOL_PAIRS_REPORT_PATH} lists tool pairs in clean skills",
                0.11,
                memory,
                now=now_dt,
            )
        )

    clean_tag_pairs_report = metrics.get("clean_tag_pairs_report") or {}
    clean_tag_pair_total = _int(clean_tag_pairs_report.get("total"))
    clean_tag_pair_clean = _int(clean_tag_pairs_report.get("clean_tagged"))
    clean_tag_pair_count = _int(clean_tag_pairs_report.get("pairs"))
    if (
        clean_tag_pair_total >= CLEAN_TAG_PAIRS_REPORT_MIN_SKILLS
        and clean_tag_pair_clean > 0
        and clean_tag_pair_count >= CLEAN_TAG_PAIRS_REPORT_MIN_PAIRS
        and not clean_tag_pairs_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_clean_tag_pairs_report",
                CLEAN_TAG_PAIRS_REPORT_PATH,
                "Write clean tag pairs report",
                f"{clean_tag_pair_clean:,} clean skills with tags, "
                f"{clean_tag_pair_count:,} clean tag pairs; {CLEAN_TAG_PAIRS_REPORT_PATH} is missing or old",
                f"{CLEAN_TAG_PAIRS_REPORT_PATH} lists tag pairs in clean skills",
                0.11,
                memory,
                now=now_dt,
            )
        )

    clean_dates_report = metrics.get("clean_dates_report") or {}
    clean_date_total = _int(clean_dates_report.get("total"))
    clean_date_clean = _int(clean_dates_report.get("clean_dated"))
    clean_date_months = _int(clean_dates_report.get("months"))
    if (
        clean_date_total >= CLEAN_DATES_REPORT_MIN_SKILLS
        and clean_date_clean > 0
        and clean_date_months >= CLEAN_DATES_REPORT_MIN_MONTHS
        and not clean_dates_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_clean_dates_report",
                CLEAN_DATES_REPORT_PATH,
                "Write clean dates report",
                f"{clean_date_clean:,} clean skills in "
                f"{clean_date_months:,} months; {CLEAN_DATES_REPORT_PATH} is missing or old",
                f"{CLEAN_DATES_REPORT_PATH} lists clean skills by date month",
                0.11,
                memory,
                now=now_dt,
            )
        )

    clean_sizes_report = metrics.get("clean_sizes_report") or {}
    clean_size_total = _int(clean_sizes_report.get("total"))
    clean_size_clean = _int(clean_sizes_report.get("clean_sized"))
    clean_size_buckets = _int(clean_sizes_report.get("buckets"))
    if (
        clean_size_total >= CLEAN_SIZES_REPORT_MIN_SKILLS
        and clean_size_clean > 0
        and clean_size_buckets >= CLEAN_SIZES_REPORT_MIN_BUCKETS
        and not clean_sizes_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_clean_sizes_report",
                CLEAN_SIZES_REPORT_PATH,
                "Write clean sizes report",
                f"{clean_size_clean:,} clean readable files in "
                f"{clean_size_buckets:,} size groups; {CLEAN_SIZES_REPORT_PATH} is missing or old",
                f"{CLEAN_SIZES_REPORT_PATH} lists clean skills by size group",
                0.11,
                memory,
                now=now_dt,
            )
        )

    clean_description_lengths_report = metrics.get("clean_description_lengths_report") or {}
    clean_desc_total = _int(clean_description_lengths_report.get("total"))
    clean_desc_clean = _int(clean_description_lengths_report.get("clean_described"))
    clean_desc_groups = _int(clean_description_lengths_report.get("groups"))
    if (
        clean_desc_total >= CLEAN_DESCRIPTION_LENGTHS_REPORT_MIN_SKILLS
        and clean_desc_clean > 0
        and clean_desc_groups >= CLEAN_DESCRIPTION_LENGTHS_REPORT_MIN_GROUPS
        and not clean_description_lengths_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_clean_description_lengths_report",
                CLEAN_DESCRIPTION_LENGTHS_REPORT_PATH,
                "Write clean description lengths report",
                f"{clean_desc_clean:,} clean skills with descriptions in "
                f"{clean_desc_groups:,} length groups; {CLEAN_DESCRIPTION_LENGTHS_REPORT_PATH} is missing or old",
                f"{CLEAN_DESCRIPTION_LENGTHS_REPORT_PATH} lists clean skills by description length group",
                0.11,
                memory,
                now=now_dt,
            )
        )

    size_risks_report = metrics.get("size_risks_report") or {}
    size_risk_total = _int(size_risks_report.get("total"))
    size_risk_risky = _int(size_risks_report.get("risky"))
    size_risk_groups = _int(size_risks_report.get("groups"))
    if (
        size_risk_total >= SIZE_RISKS_REPORT_MIN_SKILLS
        and size_risk_risky > 0
        and size_risk_groups >= SIZE_RISKS_REPORT_MIN_GROUPS
        and not size_risks_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_size_risk_report",
                SIZE_RISKS_REPORT_PATH,
                "Write size risk report",
                f"{size_risk_risky:,} high or critical readable files in "
                f"{size_risk_groups:,} size groups; {SIZE_RISKS_REPORT_PATH} is missing or old",
                f"{SIZE_RISKS_REPORT_PATH} lists high and critical risk skills by size group",
                0.10,
                memory,
                now=now_dt,
            )
        )

    warning_sizes_report = metrics.get("warning_sizes_report") or {}
    warning_size_total = _int(warning_sizes_report.get("total"))
    warning_size_sized = _int(warning_sizes_report.get("warning_sized"))
    warning_size_buckets = _int(warning_sizes_report.get("buckets"))
    if (
        warning_size_total >= WARNING_SIZES_REPORT_MIN_SKILLS
        and warning_size_sized > 0
        and warning_size_buckets >= WARNING_SIZES_REPORT_MIN_BUCKETS
        and not warning_sizes_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_sizes_report",
                WARNING_SIZES_REPORT_PATH,
                "Write warning sizes report",
                f"{warning_size_sized:,} warning readable files in "
                f"{warning_size_buckets:,} size groups; {WARNING_SIZES_REPORT_PATH} is missing or old",
                f"{WARNING_SIZES_REPORT_PATH} lists warning skills by size group",
                0.09,
                memory,
                now=now_dt,
            )
        )

    warning_description_lengths_report = metrics.get("warning_description_lengths_report") or {}
    warning_desc_total = _int(warning_description_lengths_report.get("total"))
    warning_desc_described = _int(warning_description_lengths_report.get("warning_described"))
    warning_desc_groups = _int(warning_description_lengths_report.get("groups"))
    if (
        warning_desc_total >= WARNING_DESCRIPTION_LENGTHS_REPORT_MIN_SKILLS
        and warning_desc_described > 0
        and warning_desc_groups >= WARNING_DESCRIPTION_LENGTHS_REPORT_MIN_GROUPS
        and not warning_description_lengths_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_description_lengths_report",
                WARNING_DESCRIPTION_LENGTHS_REPORT_PATH,
                "Write warning description lengths report",
                f"{warning_desc_described:,} warning skills with descriptions in "
                f"{warning_desc_groups:,} length groups; {WARNING_DESCRIPTION_LENGTHS_REPORT_PATH} is missing or old",
                f"{WARNING_DESCRIPTION_LENGTHS_REPORT_PATH} lists warning skills by description length group",
                0.08,
                memory,
                now=now_dt,
            )
        )

    warning_tag_pairs_report = metrics.get("warning_tag_pairs_report") or {}
    warning_tag_pair_total = _int(warning_tag_pairs_report.get("total"))
    warning_tag_pair_tagged = _int(warning_tag_pairs_report.get("warning_tagged"))
    warning_tag_pair_count = _int(warning_tag_pairs_report.get("pairs"))
    if (
        warning_tag_pair_total >= WARNING_TAG_PAIRS_REPORT_MIN_SKILLS
        and warning_tag_pair_tagged > 0
        and warning_tag_pair_count >= WARNING_TAG_PAIRS_REPORT_MIN_PAIRS
        and not warning_tag_pairs_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_tag_pairs_report",
                WARNING_TAG_PAIRS_REPORT_PATH,
                "Write warning tag pairs report",
                f"{warning_tag_pair_tagged:,} warning skills with tags, "
                f"{warning_tag_pair_count:,} warning tag pairs; {WARNING_TAG_PAIRS_REPORT_PATH} is missing or old",
                f"{WARNING_TAG_PAIRS_REPORT_PATH} lists tag pairs in warning skills",
                0.07,
                memory,
                now=now_dt,
            )
        )

    warning_tool_pairs_report = metrics.get("warning_tool_pairs_report") or {}
    warning_tool_pair_total = _int(warning_tool_pairs_report.get("total"))
    warning_tool_pair_tooled = _int(warning_tool_pairs_report.get("warning_tooled"))
    warning_tool_pair_count = _int(warning_tool_pairs_report.get("pairs"))
    if (
        warning_tool_pair_total >= WARNING_TOOL_PAIRS_REPORT_MIN_SKILLS
        and warning_tool_pair_tooled > 0
        and warning_tool_pair_count >= WARNING_TOOL_PAIRS_REPORT_MIN_PAIRS
        and not warning_tool_pairs_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_warning_tool_pairs_report",
                WARNING_TOOL_PAIRS_REPORT_PATH,
                "Write warning tool pairs report",
                f"{warning_tool_pair_tooled:,} warning skills with tools, "
                f"{warning_tool_pair_count:,} warning tool pairs; {WARNING_TOOL_PAIRS_REPORT_PATH} is missing or old",
                f"{WARNING_TOOL_PAIRS_REPORT_PATH} lists tool pairs in warning skills",
                0.06,
                memory,
                now=now_dt,
            )
        )

    risky_warning_skills_report = metrics.get("risky_warning_skills_report") or {}
    risky_warning_total = _int(risky_warning_skills_report.get("total"))
    risky_warning_count = _int(risky_warning_skills_report.get("risky_warning"))
    if (
        risky_warning_total >= RISKY_WARNING_SKILLS_REPORT_MIN_SKILLS
        and risky_warning_count > 0
        and not risky_warning_skills_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_risky_warning_skills_report",
                RISKY_WARNING_SKILLS_REPORT_PATH,
                "Write risk warning skills report",
                f"{risky_warning_count:,} high or critical skills with warnings; "
                f"{RISKY_WARNING_SKILLS_REPORT_PATH} is missing or old",
                f"{RISKY_WARNING_SKILLS_REPORT_PATH} lists high and critical risk skills by warning count",
                0.05,
                memory,
                now=now_dt,
            )
        )

    risky_warning_sources_report = metrics.get("risky_warning_sources_report") or {}
    risky_warning_source_count = _int(risky_warning_sources_report.get("sources"))
    if (
        risky_warning_source_count >= RISKY_WARNING_SOURCES_REPORT_MIN_SOURCES
        and not risky_warning_sources_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_risky_warning_sources_report",
                RISKY_WARNING_SOURCES_REPORT_PATH,
                "Write risky warning sources report",
                f"{risky_warning_source_count:,} sources with high or critical skills with warnings; "
                f"{RISKY_WARNING_SOURCES_REPORT_PATH} is missing or old",
                f"{RISKY_WARNING_SOURCES_REPORT_PATH} lists high or critical skills with warnings by skill source",
                0.05,
                memory,
                now=now_dt,
            )
        )

    risky_warning_authors_report = metrics.get("risky_warning_authors_report") or {}
    risky_warning_author_count = _int(risky_warning_authors_report.get("authors"))
    if (
        risky_warning_author_count >= RISKY_WARNING_AUTHORS_REPORT_MIN_AUTHORS
        and not risky_warning_authors_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_risky_warning_authors_report",
                RISKY_WARNING_AUTHORS_REPORT_PATH,
                "Write risky warning authors report",
                f"{risky_warning_author_count:,} authors with high or critical skills with warnings; "
                f"{RISKY_WARNING_AUTHORS_REPORT_PATH} is missing or old",
                f"{RISKY_WARNING_AUTHORS_REPORT_PATH} lists high or critical skills with warnings by skill author",
                0.05,
                memory,
                now=now_dt,
            )
        )

    risky_warning_dates_report = metrics.get("risky_warning_dates_report") or {}
    risky_warning_date_count = _int(risky_warning_dates_report.get("months"))
    if (
        risky_warning_date_count >= RISKY_WARNING_DATES_REPORT_MIN_MONTHS
        and not risky_warning_dates_report.get("report_current")
        and fix_skills == 0
        and risk_count == 0
    ):
        candidates.append(
            make_candidate(
                "write_risky_warning_dates_report",
                RISKY_WARNING_DATES_REPORT_PATH,
                "Write risky warning dates report",
                f"{risky_warning_date_count:,} months with high or critical skills with warnings; "
                f"{RISKY_WARNING_DATES_REPORT_PATH} is missing or old",
                f"{RISKY_WARNING_DATES_REPORT_PATH} lists high or critical skills with warnings by skill date month",
                0.05,
                memory,
                now=now_dt,
            )
        )

    index_metrics = metrics.get("agent_readme") or {}
    report_kinds = (
        "write_duplicate_report",
        "write_skill_errors_report",
        "write_warning_report",
        "write_skill_names_report",
        "write_tag_report",
        "write_tool_report",
        "write_source_report",
        "write_date_report",
        "write_size_report",
        "write_coverage_report",
        "write_description_length_report",
        "write_source_risk_report",
        "write_clean_sources_report",
        "write_tag_pairs_report",
        "write_tool_pairs_report",
        "write_clean_tags_report",
        "write_clean_tools_report",
        "write_clean_authors_report",
        "write_clean_tool_pairs_report",
        "write_clean_tag_pairs_report",
        "write_clean_dates_report",
        "write_clean_sizes_report",
        "write_clean_description_lengths_report",
        "write_size_risk_report",
        "write_warning_sizes_report",
        "write_warning_description_lengths_report",
        "write_warning_tag_pairs_report",
        "write_warning_tool_pairs_report",
        "write_risky_warning_skills_report",
        "write_risky_warning_sources_report",
        "write_risky_warning_authors_report",
        "write_risky_warning_dates_report",
        "write_warning_skills_report",
        "write_warning_tags_report",
        "write_warning_tools_report",
        "write_warning_sources_report",
        "write_warning_authors_report",
        "write_tag_risk_report",
        "write_author_risk_report",
        "write_tool_risk_report",
        "write_date_risk_report",
        "write_warning_dates_report",
        "write_risk_warnings_report",
        "write_warning_pairs_report",
        "write_risk_report",
        "write_description_report",
        "write_overview_report",
    )
    pending_reports = any(item.get("kind") in report_kinds for item in candidates)
    if (
        not index_metrics.get("ok", True)
        and _int(index_metrics.get("reports")) >= AGENT_INDEX_MIN_REPORTS
        and not pending_reports
    ):
        candidates.append(
            make_candidate(
                "write_agent_readme",
                AGENT_INDEX_PATH,
                "Write agent index",
                f"{_int(index_metrics.get('reports'))} agent reports exist; "
                f"{AGENT_INDEX_PATH} is missing or old",
                f"{AGENT_INDEX_PATH} lists every agent file",
                0.35,
                memory,
                now=now_dt,
            )
        )

    tools = metrics.get("tools") or {}
    missing = tools.get("missing") or []
    if missing:
        candidates.append(
            make_candidate(
                "fix_tools_readme",
                "tools/README.md",
                "Update tools README",
                "tools/README.md does not list: " + ", ".join(missing),
                "tools/README.md lists every tool",
                0.65,
                memory,
                now=now_dt,
            )
        )

    memory_metrics = metrics.get("memory") or {}
    issues = memory_metrics.get("issues") or []
    if memory_metrics.get("exists") and issues:
        candidates.append(
            make_candidate(
                "compact_memory",
                "memory",
                "Compact agent memory",
                f"{len(issues)} memory issue(s): " + "; ".join(issues[:2]),
                "memory passes the health check",
                0.4,
                memory,
                now=now_dt,
            )
        )

    candidates.sort(key=lambda item: (-item["score"], -item["base"], item["kind"]))
    return candidates


def _act_fix_skills(root, dry_run):
    result = check_skills.check_root(root, fix=True, dry_run=dry_run)
    fixed = int(result.get("fixed", 0))
    changes = int(result.get("fixes", 0))
    if fixed == 0:
        return {"ok": True, "changed": False, "detail": "no safe skill fixes to apply"}
    kinds = dict(result.get("fix_kinds") or {})
    summary = ", ".join(
        f"{name}: {count:,}"
        for name, count in sorted(kinds.items(), key=lambda item: (-item[1], item[0]))
    )
    verb = "would fix" if dry_run else "fixed"
    detail = (
        f"{verb} {fixed:,} skills ({changes:,} changes) in "
        f"{float(result.get('seconds', 0.0)):.1f}s; {int(result.get('errors', 0)):,} errors left"
    )
    if summary:
        detail += f" [{summary}]"
    return {"ok": True, "changed": True, "detail": detail}


def _act_readme_count(root, dry_run):
    path = os.path.join(root, "README.md")
    if not os.path.isfile(path):
        return {"ok": False, "changed": False, "detail": "README.md not found"}
    text = read_text(path)
    match = README_COUNT_RE.search(text)
    if not match:
        return {"ok": False, "changed": False, "detail": "README.md has no 'skills in total' line"}
    actual = len(skill_meta.list_skills(root))
    old = int(match.group(1).replace(",", ""))
    if old == actual:
        return {"ok": True, "changed": False, "detail": f"README skill count is already {actual:,}"}
    new_text = text[: match.start(1)] + f"{actual:,}" + text[match.end(1) :]
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would update README skill count from {old:,} to {actual:,}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"updated README skill count from {old:,} to {actual:,}",
    }


def _act_readme_version(root, dry_run):
    version, _, error = changelog_info(root)
    if not version:
        return {"ok": False, "changed": False, "detail": error or "no version in CHANGELOG.md"}
    path = os.path.join(root, "README.md")
    if not os.path.isfile(path):
        return {"ok": False, "changed": False, "detail": "README.md not found"}
    text = read_text(path)
    match = README_VERSION_RE.search(text)
    if match:
        old = match.group(2)
        if old == version:
            return {"ok": True, "changed": False, "detail": f"README version is already {version}"}
        new_text = text[: match.start(2)] + version + text[match.end(2) :]
        change = f"from {old} to {version}"
    else:
        eol = "\r\n" if "\r\n" in text else "\n"
        line = f"Current version: {version}{eol}"
        if text.startswith("#"):
            first = text.find("\n")
            if first == -1:
                new_text = text + eol + eol + line
            else:
                head = text[: first + 1]
                rest = text[first + 1 :]
                if rest.startswith("\r\n"):
                    rest = rest[2:]
                elif rest.startswith("\n"):
                    rest = rest[1:]
                new_text = head + eol + line + eol + rest
        else:
            new_text = line + eol + text
        change = f"by adding version {version}"
    if dry_run:
        return {"ok": True, "changed": True, "detail": f"would update README version {change}"}
    write_text(path, new_text)
    return {"ok": True, "changed": True, "detail": f"updated README version {change}"}


def _act_tools_readme(root, dry_run):
    tools_dir, names = tool_files(root)
    if tools_dir is None:
        return {"ok": False, "changed": False, "detail": "tools folder not found"}
    path = os.path.join(tools_dir, "README.md")
    existing = read_text(path) if os.path.isfile(path) else ""
    missing = [name for name in names if name not in existing]
    if not missing:
        return {"ok": True, "changed": False, "detail": "tools/README.md lists every tool"}
    rows = [
        f"| `{name}` | {TOOL_DESCRIPTIONS.get(name, 'Small helper tool.')} |"
        for name in missing
    ]
    if not existing:
        lines = [
            "# Tools",
            "",
            "Small Python tools for the skills library. No extra packages are needed.",
            "",
            "| Tool | What it does |",
            "| --- | --- |",
        ]
        lines.extend(rows)
        new_text = "\n".join(lines) + "\n"
        change = "create tools/README.md with " + ", ".join(missing)
    else:
        eol = "\r\n" if "\r\n" in existing else "\n"
        lines = existing.splitlines(keepends=True)
        insert_at = None
        for index, line in enumerate(lines):
            if line.strip().startswith("|"):
                insert_at = index + 1
            elif insert_at is not None:
                break
        new_rows = "".join(row + eol for row in rows)
        if insert_at is None:
            base = existing.rstrip("\r\n")
            new_text = (
                base
                + eol
                + eol
                + f"| Tool | What it does |{eol}| --- | --- |{eol}"
                + new_rows
            )
        else:
            if insert_at > 0 and not lines[insert_at - 1].endswith(("\n", "\r")):
                lines[insert_at - 1] += eol
            new_text = "".join(lines[:insert_at]) + new_rows + "".join(lines[insert_at:])
        change = "add " + ", ".join(missing) + " to tools/README.md"
    if dry_run:
        return {"ok": True, "changed": True, "detail": "would " + change}
    write_text(path, new_text)
    return {"ok": True, "changed": True, "detail": change}


def _act_changelog_date(root, dry_run, now_dt):
    path = os.path.join(root, "CHANGELOG.md")
    if not os.path.isfile(path):
        return {"ok": False, "changed": False, "detail": "CHANGELOG.md not found"}
    text = read_text(path)
    match = VERSION_RE.search(text)
    if not match:
        return {"ok": False, "changed": False, "detail": "no version heading in CHANGELOG.md"}
    version = match.group(1)
    old_date = match.group(2)
    if old_date and check_skills.is_date(old_date):
        return {"ok": True, "changed": False, "detail": f"CHANGELOG {version} already has date {old_date}"}
    today = now_dt.strftime("%Y-%m-%d")
    line_end = text.find("\n", match.start())
    if line_end == -1:
        line_end = len(text)
    line = text[match.start() : line_end]
    eol = "\r" if line.endswith("\r") else ""
    heading = f"## {version} - {today}{eol}"
    new_text = text[: match.start()] + heading + text[line_end:]
    if dry_run:
        return {"ok": True, "changed": True, "detail": f"would set CHANGELOG {version} date to {today}"}
    write_text(path, new_text)
    return {"ok": True, "changed": True, "detail": f"set CHANGELOG {version} date to {today}"}


def _clean_scope(entry):
    wins = max(_int(entry.get("wins")), 0)
    losses = max(_int(entry.get("losses")), 0)
    streak = max(_int(entry.get("streak")), 0)
    if streak > losses:
        streak = losses
    last = str(entry.get("last", "") or "")
    if last and parse_ts(last) is None:
        last = ""
    return {
        "wins": wins,
        "losses": losses,
        "tries": wins + losses,
        "last": last,
        "streak": streak,
    }


def _compact_memory(raw, now_dt):
    """Return a clean memory object and notes about what changed."""
    notes = []
    memory = new_memory()
    stats = raw.get("stats") if isinstance(raw, dict) else None
    if isinstance(stats, dict):
        for kind in sorted(stats):
            entry = stats[kind]
            if not isinstance(entry, dict):
                notes.append(f"dropped bad stats for {kind}")
                continue
            clean = _clean_scope(entry)
            if clean["tries"] != _int(entry.get("tries"), clean["tries"]):
                notes.append(f"fixed counts for {kind}")
            raw_last = str(entry.get("last", "") or "")
            if raw_last and not clean["last"]:
                notes.append(f"cleared bad last date for {kind}")
            memory["stats"][str(kind)] = clean
    elif stats is not None:
        notes.append("reset stats")
    contexts = raw.get("contexts") if isinstance(raw, dict) else None
    if isinstance(contexts, dict):
        for kind in sorted(contexts):
            scopes = contexts[kind]
            if not isinstance(scopes, dict):
                notes.append(f"dropped bad contexts for {kind}")
                continue
            clean_scopes = {}
            for context in sorted(scopes):
                entry = scopes[context]
                if not isinstance(entry, dict):
                    notes.append(f"dropped bad context {kind} [{context}]")
                    continue
                clean_scope = _clean_scope(entry)
                raw_last = str(entry.get("last", "") or "")
                if raw_last and not clean_scope["last"]:
                    notes.append(f"cleared bad last date for {kind} [{context}]")
                clean_scopes[str(context)] = clean_scope
            if clean_scopes:
                memory["contexts"][str(kind)] = clean_scopes
    elif contexts is not None:
        notes.append("reset contexts")
    blocked = raw.get("blocked") if isinstance(raw, dict) else None
    merged = {}
    if isinstance(blocked, list):
        for item in blocked:
            if not isinstance(item, dict) or not item.get("kind"):
                notes.append("dropped bad blocked entry")
                continue
            kind = str(item.get("kind"))
            context = str(item.get("context") or "")
            failures = max(_int(item.get("failures"), 0), 0)
            if failures < BLOCK_LIMIT:
                notes.append(f"dropped weak block {kind} [{context}]")
                continue
            raw_since = item.get("since")
            since = parse_ts(raw_since)
            if raw_since not in (None, "") and since is None:
                notes.append(f"fixed bad since date for {kind} [{context}]")
            until = parse_ts(item.get("until"))
            if until is None:
                base = since or now_dt
                until = base + datetime.timedelta(seconds=_block_cooldown_seconds(failures))
                notes.append(f"added cooldown to {kind} [{context}]")
            if (now_dt - until).total_seconds() > STALE_BLOCK_SECONDS:
                notes.append(f"dropped stale block {kind} [{context}]")
                continue
            key = (kind, context)
            existing = merged.get(key)
            if existing is None:
                merged[key] = {
                    "kind": kind,
                    "context": context,
                    "failures": failures,
                    "since": format_ts(since or now_dt),
                    "until": format_ts(until),
                }
            else:
                notes.append(f"merged duplicate block {kind} [{context}]")
                existing["failures"] = max(existing["failures"], failures)
                old_since = parse_ts(existing["since"])
                if since and old_since and since < old_since:
                    existing["since"] = format_ts(since)
                old_until = parse_ts(existing["until"])
                if old_until is None or until > old_until:
                    existing["until"] = format_ts(until)
    elif blocked is not None:
        notes.append("reset blocked list")
    memory["blocked"] = sorted(merged.values(), key=lambda item: (item["kind"], item["context"]))
    history = raw.get("history") if isinstance(raw, dict) else None
    if isinstance(history, list):
        clean_history = []
        dropped = 0
        for entry in history:
            if not _history_entry_ok(entry):
                dropped += 1
                continue
            clean_history.append(entry)
        if dropped:
            notes.append(f"dropped {dropped} bad history entries")
        if len(clean_history) > HISTORY_LIMIT:
            notes.append(f"trimmed history to {HISTORY_LIMIT} entries")
            clean_history = clean_history[-HISTORY_LIMIT:]
        memory["history"] = clean_history
    elif history is not None:
        notes.append("reset history")
    if isinstance(raw, dict) and "last_observation" in raw:
        if _last_observation_ok(raw.get("last_observation")):
            memory["last_observation"] = raw["last_observation"]
        else:
            notes.append("dropped bad last_observation")
    return memory, notes


def _act_compact_memory(root, opts, dry_run, now_dt):
    path = memory_path(opts)
    if not path or not os.path.isfile(path):
        return {"ok": True, "changed": False, "detail": "no memory file to compact"}
    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, ValueError):
        raw = None
        broken = True
    else:
        broken = not isinstance(raw, dict)
    if broken:
        if dry_run:
            return {
                "ok": True,
                "changed": True,
                "detail": "would archive broken memory and start fresh",
            }
        folder = os.path.dirname(path) or "."
        os.makedirs(folder, exist_ok=True)
        stamp = now_dt.strftime("%Y%m%dT%H%M%SZ")
        archived = os.path.join(folder, f"memory.corrupt-{stamp}.json")
        counter = 2
        while os.path.exists(archived):
            archived = os.path.join(folder, f"memory.corrupt-{stamp}-{counter}.json")
            counter += 1
        try:
            shutil.copy2(path, archived)
        except OSError:
            pass
        save_memory(path, new_memory())
        return {
            "ok": True,
            "changed": True,
            "detail": "archived broken memory to " + os.path.basename(archived) + " and started fresh",
        }
    issues = _memory_issues(raw, now_dt)
    if not issues:
        return {"ok": True, "changed": False, "detail": "memory is already clean"}
    memory, notes = _compact_memory(raw, now_dt)
    summary = ", ".join(notes[:3]) if notes else "; ".join(issues[:3])
    if len(notes) > 3:
        summary += f" (+{len(notes) - 3} more)"
    verb = "would repair" if dry_run else "repaired"
    detail = f"{verb} {len(issues)} memory issues: {summary}"
    if dry_run:
        return {"ok": True, "changed": True, "detail": detail}
    save_memory(path, memory)
    return {"ok": True, "changed": True, "detail": detail}


def _split_changelog_sections(text):
    """Return (preamble, [(version, section text)]) for CHANGELOG.md."""
    headings = list(CHANGELOG_HEADING_RE.finditer(text))
    if not headings:
        return text, []
    preamble = text[: headings[0].start()]
    sections = []
    for index, match in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        sections.append((match.group(1), text[match.start() : end]))
    return preamble, sections


def _act_changelog_order(root, dry_run):
    path = os.path.join(root, "CHANGELOG.md")
    if not os.path.isfile(path):
        return {"ok": False, "changed": False, "detail": "CHANGELOG.md not found"}
    text = read_text(path)
    preamble, sections = _split_changelog_sections(text)
    if not sections:
        return {"ok": False, "changed": False, "detail": "no version heading in CHANGELOG.md"}
    versions = [version for version, _ in sections]
    if len(set(versions)) != len(versions):
        return {"ok": False, "changed": False, "detail": "CHANGELOG has duplicate versions; fix them by hand"}
    ordered = sorted(sections, key=lambda item: _version_key(item[0]), reverse=True)
    if [version for version, _ in ordered] == versions:
        return {"ok": True, "changed": False, "detail": "CHANGELOG versions are already newest first"}
    new_text = preamble + "".join(section for _, section in ordered)
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would sort {len(sections)} CHANGELOG entries newest first",
        }
    write_text(path, new_text)
    after = changelog_history_info(root)
    if after["out_of_order"]:
        write_text(path, text)
        return {"ok": False, "changed": False, "detail": "CHANGELOG order is still wrong after sorting"}
    return {
        "ok": True,
        "changed": True,
        "detail": f"sorted {len(sections)} CHANGELOG entries newest first",
    }


def _act_write_duplicate_report(root, dry_run):
    info = duplicates_info(root)
    groups = info["groups"]
    if not groups:
        return {"ok": True, "changed": False, "detail": "no duplicate skill names"}
    path = os.path.join(root, DUPLICATE_REPORT_PATH)
    new_text = duplicate_report_text(groups, info.get("details") or {})
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"duplicate report is up to date ({len(groups)} groups)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {len(groups)} duplicate groups ({info['folders']} folders) "
            f"to {DUPLICATE_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {len(groups)} duplicate groups ({info['folders']} folders) to {DUPLICATE_REPORT_PATH}",
    }


def _act_write_skill_errors_report(root, dry_run):
    info = skill_errors_info(root)
    if info.get("error"):
        return {"ok": False, "changed": False, "detail": "cannot list skill errors: " + info["error"]}
    if not info["skills"]:
        return {"ok": True, "changed": False, "detail": "no skill errors to report"}
    path = os.path.join(root, SKILL_ERRORS_REPORT_PATH)
    new_text = skill_errors_report_text(info["items"])
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"skill errors report is up to date ({info['skills']:,} skills)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {info['skills']:,} error skills ({info['errors']:,} errors) "
            f"to {SKILL_ERRORS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {info['skills']:,} error skills ({info['errors']:,} errors) to {SKILL_ERRORS_REPORT_PATH}",
    }


def _act_write_warning_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    total = _int(scan.get("total"))
    with_warnings = _int(scan.get("with_warnings"))
    warnings = _int(scan.get("warnings"))
    if warnings <= 0:
        return {"ok": True, "changed": False, "detail": "no skill warnings to report"}
    path = os.path.join(root, WARNING_REPORT_PATH)
    new_text = warning_report_text(total, with_warnings, warnings, scan.get("warning_kinds") or {})
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"skill warnings report is up to date ({with_warnings:,} skills)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {warnings:,} warnings ({with_warnings:,} skills) to {WARNING_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {warnings:,} warnings ({with_warnings:,} skills) to {WARNING_REPORT_PATH}",
    }


def _act_write_skill_names_report(root, dry_run):
    try:
        skills = skill_meta.list_skills(root)
    except OSError as exc:
        return {"ok": False, "changed": False, "detail": "cannot list skill folders: " + str(exc)}
    dups = duplicates_info(root, skills=skills)
    if dups.get("error"):
        return {"ok": False, "changed": False, "detail": "cannot list skill folders: " + dups["error"]}
    skip = {folder for group in dups["groups"] for folder in group.get("folders") or []}
    info = skill_names_info(root, skills=skills, skip_folders=skip)
    if info.get("error"):
        return {"ok": False, "changed": False, "detail": "cannot list skill folders: " + info["error"]}
    if not info["items"]:
        return {"ok": True, "changed": False, "detail": "every skill folder name is lowercase kebab-case"}
    path = os.path.join(root, SKILL_NAMES_REPORT_PATH)
    new_text = skill_names_report_text(info["items"], info["total"])
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"skill names report is up to date ({len(info['items']):,} folders)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {len(info['items']):,} folder names (of {info['total']:,} skills) "
            f"to {SKILL_NAMES_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {len(info['items']):,} folder names (of {info['total']:,} skills) "
        f"to {SKILL_NAMES_REPORT_PATH}",
    }


def _act_write_tag_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = tag_report_data(scan)
    if data["distinct"] < TAG_REPORT_MIN_TAGS:
        return {"ok": True, "changed": False, "detail": "no tag report needed yet"}
    path = os.path.join(root, TAG_REPORT_PATH)
    new_text = tag_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"tag report is up to date ({data['distinct']:,} tags)",
        }
    summary = f"top {TAG_REPORT_LIMIT} tags ({data['distinct']:,} tags, {data['tagged']:,} skills)"
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {TAG_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {TAG_REPORT_PATH}",
    }


def _act_write_tool_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = tool_report_data(scan)
    if data["distinct"] < TOOL_REPORT_MIN_TOOLS:
        return {"ok": True, "changed": False, "detail": "no tool report needed yet"}
    path = os.path.join(root, TOOL_REPORT_PATH)
    new_text = tool_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"tool report is up to date ({data['distinct']:,} tools)",
        }
    summary = f"top {TOOL_REPORT_LIMIT} tools ({data['distinct']:,} tools, {data['tagged']:,} skills)"
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {TOOL_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {TOOL_REPORT_PATH}",
    }


def _act_write_source_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = source_report_data(scan)
    if max(data["source_count"], data["author_count"]) < SOURCE_REPORT_MIN_VALUES:
        return {"ok": True, "changed": False, "detail": "no source report needed yet"}
    path = os.path.join(root, SOURCE_REPORT_PATH)
    new_text = source_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"source report is up to date ({data['source_count']:,} sources, "
            f"{data['author_count']:,} authors)",
        }
    summary = (
        f"top {SOURCE_REPORT_LIMIT} sources and authors "
        f"({data['source_count']:,} sources, {data['author_count']:,} authors)"
    )
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {SOURCE_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {SOURCE_REPORT_PATH}",
    }


def _act_write_date_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = date_report_data(scan)
    if not _date_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no date report needed yet"}
    path = os.path.join(root, DATE_REPORT_PATH)
    new_text = date_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['dated']:,} dated skills ({data['year_count']} years, "
        f"{data['month_count']} months)"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"date report is up to date ({data['dated']:,} dated skills)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {DATE_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {DATE_REPORT_PATH}",
    }


def _act_write_size_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = size_report_data(scan)
    if not _size_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no size report needed yet"}
    path = os.path.join(root, SIZE_REPORT_PATH)
    new_text = size_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['sized']:,} skills in {data['bucket_count']} size groups"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"size report is up to date ({data['sized']:,} skills)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {SIZE_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {SIZE_REPORT_PATH}",
    }


def _act_write_coverage_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = coverage_report_data(scan)
    if not _coverage_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no coverage report needed yet"}
    path = os.path.join(root, COVERAGE_REPORT_PATH)
    new_text = coverage_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['total']:,} skills and {data['field_count']} fields"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"coverage report is up to date ({data['total']:,} skills)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {COVERAGE_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {COVERAGE_REPORT_PATH}",
    }


def _act_write_description_length_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = description_length_report_data(scan)
    if not _description_length_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no description length report needed yet"}
    path = os.path.join(root, DESCRIPTION_LENGTH_REPORT_PATH)
    new_text = description_length_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['total']:,} skills, {data['described']:,} with a description"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"description length report is up to date ({data['total']:,} skills)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {DESCRIPTION_LENGTH_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {DESCRIPTION_LENGTH_REPORT_PATH}",
    }


def _act_write_source_risk_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = source_risks_report_data(scan)
    if not _source_risks_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no source risk report needed yet"}
    path = os.path.join(root, SOURCE_RISKS_REPORT_PATH)
    new_text = source_risks_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['risky']:,} high or critical skills in {data['sources']:,} sources"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"source risk report is up to date ({data['risky']:,} high or critical skills)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {SOURCE_RISKS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {SOURCE_RISKS_REPORT_PATH}",
    }


def _act_write_warning_skills_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_skills_report_data(scan)
    if not _warning_skills_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning skills report needed yet"}
    path = os.path.join(root, WARNING_SKILLS_REPORT_PATH)
    new_text = warning_skills_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['with_warnings']:,} skills with warnings ({data['warnings']:,} warnings)"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning skills report is up to date ({data['with_warnings']:,} skills with warnings)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_SKILLS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_SKILLS_REPORT_PATH}",
    }


def _act_write_warning_tags_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_tags_report_data(scan)
    if not _warning_tags_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning tags report needed yet"}
    path = os.path.join(root, WARNING_TAGS_REPORT_PATH)
    new_text = warning_tags_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['warning_tagged']:,} skills with warnings and tags in {data['tags']:,} tags"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning tags report is up to date ({data['warning_tagged']:,} skills with warnings and tags)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_TAGS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_TAGS_REPORT_PATH}",
    }


def _act_write_warning_tools_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_tools_report_data(scan)
    if not _warning_tools_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning tools report needed yet"}
    path = os.path.join(root, WARNING_TOOLS_REPORT_PATH)
    new_text = warning_tools_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['warning_tooled']:,} skills with warnings and tools in {data['tools']:,} tools"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning tools report is up to date ({data['warning_tooled']:,} skills with warnings and tools)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_TOOLS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_TOOLS_REPORT_PATH}",
    }


def _act_write_warning_sources_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_sources_report_data(scan)
    if not _warning_sources_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning sources report needed yet"}
    path = os.path.join(root, WARNING_SOURCES_REPORT_PATH)
    new_text = warning_sources_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['warning_sourced']:,} skills with warnings and sources in {data['sources']:,} sources"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning sources report is up to date ({data['warning_sourced']:,} skills with warnings and sources)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_SOURCES_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_SOURCES_REPORT_PATH}",
    }


def _act_write_warning_authors_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_authors_report_data(scan)
    if not _warning_authors_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning authors report needed yet"}
    path = os.path.join(root, WARNING_AUTHORS_REPORT_PATH)
    new_text = warning_authors_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['warning_authored']:,} skills with warnings and authors in {data['authors']:,} authors"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning authors report is up to date ({data['warning_authored']:,} skills with warnings and authors)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_AUTHORS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_AUTHORS_REPORT_PATH}",
    }


def _act_write_tag_risk_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = tag_risks_report_data(scan)
    if not _tag_risks_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no tag risk report needed yet"}
    path = os.path.join(root, TAG_RISKS_REPORT_PATH)
    new_text = tag_risks_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['risky_tagged']:,} high or critical skills with tags in {data['tags']:,} tags"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"tag risk report is up to date ({data['risky_tagged']:,} high or critical skills with tags)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {TAG_RISKS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {TAG_RISKS_REPORT_PATH}",
    }


def _act_write_author_risk_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = author_risks_report_data(scan)
    if not _author_risks_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no author risk report needed yet"}
    path = os.path.join(root, AUTHOR_RISKS_REPORT_PATH)
    new_text = author_risks_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['risky_authored']:,} high or critical skills with authors in {data['authors']:,} authors"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"author risk report is up to date ({data['risky_authored']:,} high or critical skills with authors)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {AUTHOR_RISKS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {AUTHOR_RISKS_REPORT_PATH}",
    }


def _act_write_tool_risk_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = tool_risks_report_data(scan)
    if not _tool_risks_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no tool risk report needed yet"}
    path = os.path.join(root, TOOL_RISKS_REPORT_PATH)
    new_text = tool_risks_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['risky_tooled']:,} high or critical skills with tools in {data['tools']:,} tools"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"tool risk report is up to date ({data['risky_tooled']:,} high or critical skills with tools)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {TOOL_RISKS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {TOOL_RISKS_REPORT_PATH}",
    }


def _act_write_date_risk_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = date_risks_report_data(scan)
    if not _date_risks_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no date risk report needed yet"}
    path = os.path.join(root, DATE_RISKS_REPORT_PATH)
    new_text = date_risks_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['risky_dated']:,} high or critical skills with dates in {data['months']:,} months"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"date risk report is up to date ({data['risky_dated']:,} high or critical skills with dates)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {DATE_RISKS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {DATE_RISKS_REPORT_PATH}",
    }


def _act_write_warning_dates_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_dates_report_data(scan)
    if not _warning_dates_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning dates report needed yet"}
    path = os.path.join(root, WARNING_DATES_REPORT_PATH)
    new_text = warning_dates_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['warning_dated']:,} skills with warnings and dates in {data['months']:,} months"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning dates report is up to date ({data['warning_dated']:,} skills with warnings and dates)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_DATES_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_DATES_REPORT_PATH}",
    }


def _act_write_risk_warnings_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = risk_warnings_report_data(scan)
    if not _risk_warnings_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no risk warnings report needed yet"}
    path = os.path.join(root, RISK_WARNINGS_REPORT_PATH)
    new_text = risk_warnings_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['with_warnings']:,} skills with warnings in {data['risks']:,} risk levels"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"risk warnings report is up to date ({data['with_warnings']:,} skills with warnings)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {RISK_WARNINGS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {RISK_WARNINGS_REPORT_PATH}",
    }


def _act_write_warning_pairs_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_pairs_report_data(scan)
    if not _warning_pairs_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning pairs report needed yet"}
    path = os.path.join(root, WARNING_PAIRS_REPORT_PATH)
    new_text = warning_pairs_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['with_warnings']:,} skills with warnings, {data['pairs']:,} warning pairs"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning pairs report is up to date ({data['pairs']:,} warning pairs)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_PAIRS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_PAIRS_REPORT_PATH}",
    }


def _act_write_clean_sources_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = clean_sources_report_data(scan)
    if not _clean_sources_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no clean sources report needed yet"}
    path = os.path.join(root, CLEAN_SOURCES_REPORT_PATH)
    new_text = clean_sources_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['clean_sourced']:,} clean skills in {data['sources']:,} sources"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"clean sources report is up to date ({data['sources']:,} sources)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {CLEAN_SOURCES_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {CLEAN_SOURCES_REPORT_PATH}",
    }


def _act_write_tag_pairs_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = tag_pairs_report_data(scan)
    if not _tag_pairs_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no tag pairs report needed yet"}
    path = os.path.join(root, TAG_PAIRS_REPORT_PATH)
    new_text = tag_pairs_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['tagged']:,} skills with tags, {data['pairs']:,} tag pairs"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"tag pairs report is up to date ({data['pairs']:,} tag pairs)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {TAG_PAIRS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {TAG_PAIRS_REPORT_PATH}",
    }


def _act_write_tool_pairs_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = tool_pairs_report_data(scan)
    if not _tool_pairs_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no tool pairs report needed yet"}
    path = os.path.join(root, TOOL_PAIRS_REPORT_PATH)
    new_text = tool_pairs_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['tooled']:,} skills with tools, {data['pairs']:,} tool pairs"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"tool pairs report is up to date ({data['pairs']:,} tool pairs)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {TOOL_PAIRS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {TOOL_PAIRS_REPORT_PATH}",
    }


def _act_write_clean_tags_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = clean_tags_report_data(scan)
    if not _clean_tags_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no clean tags report needed yet"}
    path = os.path.join(root, CLEAN_TAGS_REPORT_PATH)
    new_text = clean_tags_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['clean_tagged']:,} clean skills in {data['tags']:,} tags"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"clean tags report is up to date ({data['tags']:,} tags)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {CLEAN_TAGS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {CLEAN_TAGS_REPORT_PATH}",
    }


def _act_write_clean_tools_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = clean_tools_report_data(scan)
    if not _clean_tools_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no clean tools report needed yet"}
    path = os.path.join(root, CLEAN_TOOLS_REPORT_PATH)
    new_text = clean_tools_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['clean_tooled']:,} clean skills in {data['tools']:,} tools"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"clean tools report is up to date ({data['tools']:,} tools)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {CLEAN_TOOLS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {CLEAN_TOOLS_REPORT_PATH}",
    }


def _act_write_clean_authors_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = clean_authors_report_data(scan)
    if not _clean_authors_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no clean authors report needed yet"}
    path = os.path.join(root, CLEAN_AUTHORS_REPORT_PATH)
    new_text = clean_authors_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['clean_authored']:,} clean skills in {data['authors']:,} authors"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"clean authors report is up to date ({data['authors']:,} authors)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {CLEAN_AUTHORS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {CLEAN_AUTHORS_REPORT_PATH}",
    }


def _act_write_clean_tool_pairs_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = clean_tool_pairs_report_data(scan)
    if not _clean_tool_pairs_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no clean tool pairs report needed yet"}
    path = os.path.join(root, CLEAN_TOOL_PAIRS_REPORT_PATH)
    new_text = clean_tool_pairs_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['clean_tooled']:,} clean skills with tools, {data['pairs']:,} clean tool pairs"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"clean tool pairs report is up to date ({data['pairs']:,} pairs)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {CLEAN_TOOL_PAIRS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {CLEAN_TOOL_PAIRS_REPORT_PATH}",
    }


def _act_write_clean_tag_pairs_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = clean_tag_pairs_report_data(scan)
    if not _clean_tag_pairs_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no clean tag pairs report needed yet"}
    path = os.path.join(root, CLEAN_TAG_PAIRS_REPORT_PATH)
    new_text = clean_tag_pairs_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['clean_tagged']:,} clean skills with tags, {data['pairs']:,} clean tag pairs"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"clean tag pairs report is up to date ({data['pairs']:,} pairs)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {CLEAN_TAG_PAIRS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {CLEAN_TAG_PAIRS_REPORT_PATH}",
    }


def _act_write_clean_dates_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = clean_dates_report_data(scan)
    if not _clean_dates_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no clean dates report needed yet"}
    path = os.path.join(root, CLEAN_DATES_REPORT_PATH)
    new_text = clean_dates_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['clean_dated']:,} clean skills in {data['months']:,} months"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"clean dates report is up to date ({data['months']:,} months)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {CLEAN_DATES_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {CLEAN_DATES_REPORT_PATH}",
    }


def _act_write_clean_sizes_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = clean_sizes_report_data(scan)
    if not _clean_sizes_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no clean sizes report needed yet"}
    path = os.path.join(root, CLEAN_SIZES_REPORT_PATH)
    new_text = clean_sizes_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['clean_sized']:,} clean readable files in {data['buckets']:,} size groups"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"clean sizes report is up to date ({data['buckets']:,} groups)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {CLEAN_SIZES_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {CLEAN_SIZES_REPORT_PATH}",
    }


def _act_write_clean_description_lengths_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = clean_description_lengths_report_data(scan)
    if not _clean_description_lengths_report_needed(data):
        return {
            "ok": True,
            "changed": False,
            "detail": "no clean description lengths report needed yet",
        }
    path = os.path.join(root, CLEAN_DESCRIPTION_LENGTHS_REPORT_PATH)
    new_text = clean_description_lengths_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['clean_described']:,} clean skills with descriptions "
        f"in {data['groups']:,} length groups"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"clean description lengths report is up to date ({data['groups']:,} groups)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {CLEAN_DESCRIPTION_LENGTHS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {CLEAN_DESCRIPTION_LENGTHS_REPORT_PATH}",
    }


def _act_write_size_risk_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = size_risks_report_data(scan)
    if not _size_risks_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no size risk report needed yet"}
    path = os.path.join(root, SIZE_RISKS_REPORT_PATH)
    new_text = size_risks_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['risky']:,} high or critical readable files in {data['groups']:,} size groups"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"size risk report is up to date ({data['groups']:,} groups)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {SIZE_RISKS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {SIZE_RISKS_REPORT_PATH}",
    }


def _act_write_warning_sizes_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_sizes_report_data(scan)
    if not _warning_sizes_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning sizes report needed yet"}
    path = os.path.join(root, WARNING_SIZES_REPORT_PATH)
    new_text = warning_sizes_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['warning_sized']:,} warning readable files in {data['buckets']:,} size groups"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning sizes report is up to date ({data['buckets']:,} groups)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_SIZES_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_SIZES_REPORT_PATH}",
    }


def _act_write_warning_description_lengths_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_description_lengths_report_data(scan)
    if not _warning_description_lengths_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning description lengths report needed yet"}
    path = os.path.join(root, WARNING_DESCRIPTION_LENGTHS_REPORT_PATH)
    new_text = warning_description_lengths_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['warning_described']:,} warning skills with descriptions "
        f"in {data['groups']:,} length groups"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning description lengths report is up to date ({data['groups']:,} groups)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_DESCRIPTION_LENGTHS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_DESCRIPTION_LENGTHS_REPORT_PATH}",
    }


def _act_write_warning_tag_pairs_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_tag_pairs_report_data(scan)
    if not _warning_tag_pairs_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning tag pairs report needed yet"}
    path = os.path.join(root, WARNING_TAG_PAIRS_REPORT_PATH)
    new_text = warning_tag_pairs_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['warning_tagged']:,} warning skills with tags, {data['pairs']:,} warning tag pairs"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning tag pairs report is up to date ({data['pairs']:,} pairs)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_TAG_PAIRS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_TAG_PAIRS_REPORT_PATH}",
    }


def _act_write_warning_tool_pairs_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = warning_tool_pairs_report_data(scan)
    if not _warning_tool_pairs_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no warning tool pairs report needed yet"}
    path = os.path.join(root, WARNING_TOOL_PAIRS_REPORT_PATH)
    new_text = warning_tool_pairs_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['warning_tooled']:,} warning skills with tools, {data['pairs']:,} warning tool pairs"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"warning tool pairs report is up to date ({data['pairs']:,} pairs)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {WARNING_TOOL_PAIRS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {WARNING_TOOL_PAIRS_REPORT_PATH}",
    }


def _act_write_risky_warning_skills_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = risky_warning_skills_report_data(scan)
    if not _risky_warning_skills_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no risk warning skills report needed yet"}
    path = os.path.join(root, RISKY_WARNING_SKILLS_REPORT_PATH)
    new_text = risky_warning_skills_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = f"{data['risky_warning']:,} high or critical skills with warnings"
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"risk warning skills report is up to date ({data['risky_warning']:,} skills)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {RISKY_WARNING_SKILLS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {RISKY_WARNING_SKILLS_REPORT_PATH}",
    }


def _act_write_risky_warning_sources_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = risky_warning_sources_report_data(scan)
    if not _risky_warning_sources_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no risky warning sources report needed yet"}
    path = os.path.join(root, RISKY_WARNING_SOURCES_REPORT_PATH)
    new_text = risky_warning_sources_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['risky_warning_sourced']:,} high or critical skills with warnings and sources "
        f"in {data['sources']:,} sources"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"risky warning sources report is up to date ({data['sources']:,} sources)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {RISKY_WARNING_SOURCES_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {RISKY_WARNING_SOURCES_REPORT_PATH}",
    }


def _act_write_risky_warning_authors_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = risky_warning_authors_report_data(scan)
    if not _risky_warning_authors_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no risky warning authors report needed yet"}
    path = os.path.join(root, RISKY_WARNING_AUTHORS_REPORT_PATH)
    new_text = risky_warning_authors_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['risky_warning_authored']:,} high or critical skills with warnings and authors "
        f"in {data['authors']:,} authors"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"risky warning authors report is up to date ({data['authors']:,} authors)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {RISKY_WARNING_AUTHORS_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {RISKY_WARNING_AUTHORS_REPORT_PATH}",
    }


def _act_write_risky_warning_dates_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    data = risky_warning_dates_report_data(scan)
    if not _risky_warning_dates_report_needed(data):
        return {"ok": True, "changed": False, "detail": "no risky warning dates report needed yet"}
    path = os.path.join(root, RISKY_WARNING_DATES_REPORT_PATH)
    new_text = risky_warning_dates_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    summary = (
        f"{data['risky_warning_dated']:,} high or critical skills with warnings and dates "
        f"in {data['months']:,} months"
    )
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"risky warning dates report is up to date ({data['months']:,} months)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {summary} to {RISKY_WARNING_DATES_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {summary} to {RISKY_WARNING_DATES_REPORT_PATH}",
    }


def _act_write_risk_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    counts = scan.get("risk_counts") or {}
    items = scan.get("risk_items") or []
    _, risky, missing = _risk_totals(counts)
    if risky == 0 and missing == 0:
        return {"ok": True, "changed": False, "detail": "no risky or missing risk skills to report"}
    path = os.path.join(root, RISK_REPORT_PATH)
    new_text = risk_report_text(counts, items)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"risk report is up to date ({risky:,} high or critical, {missing:,} missing risk)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {risky:,} high or critical skills and {missing:,} missing risk "
            f"to {RISK_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {risky:,} high or critical skills and {missing:,} missing risk to {RISK_REPORT_PATH}",
    }


def _act_write_description_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    groups = _description_groups(scan)
    if not groups:
        return {"ok": True, "changed": False, "detail": "no duplicate skill descriptions to report"}
    skills = sum(len(group["items"]) for group in groups)
    path = os.path.join(root, DESCRIPTION_REPORT_PATH)
    new_text = description_report_text(groups)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == new_text:
        return {
            "ok": True,
            "changed": False,
            "detail": f"description report is up to date ({len(groups):,} groups)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {len(groups):,} description groups ({skills:,} skills) "
            f"to {DESCRIPTION_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {len(groups):,} description groups ({skills:,} skills) to {DESCRIPTION_REPORT_PATH}",
    }


def _act_write_overview_report(root, opts, dry_run):
    scan = _scan_skills(root, dict(opts, dry_run=True))
    if not isinstance(scan, dict):
        return {"ok": False, "changed": False, "detail": "skills scan failed"}
    try:
        skills = skill_meta.list_skills(root)
    except OSError as exc:
        return {"ok": False, "changed": False, "detail": "cannot list skill folders: " + str(exc)}
    dups = duplicates_info(root, skills=skills)
    if dups.get("error"):
        return {"ok": False, "changed": False, "detail": "cannot list skill folders: " + dups["error"]}
    skip = {folder for group in dups["groups"] for folder in group.get("folders") or []}
    names_info = skill_names_info(root, skills=skills, skip_folders=skip)
    if names_info.get("error"):
        return {"ok": False, "changed": False, "detail": "cannot list skill folders: " + names_info["error"]}
    data = overview_data(root, scan, dups, names_info)
    if len(data["reports"]) < OVERVIEW_MIN_REPORTS:
        return {"ok": True, "changed": False, "detail": "no overview needed yet"}
    path = os.path.join(root, OVERVIEW_REPORT_PATH)
    new_text = overview_report_text(data)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == new_text:
        return {"ok": True, "changed": False, "detail": "overview report is up to date"}
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write overview of {data['total']:,} skills to {OVERVIEW_REPORT_PATH}",
        }
    write_text(path, new_text)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote overview of {data['total']:,} skills to {OVERVIEW_REPORT_PATH}",
    }


def _act_write_agent_readme(root, dry_run):
    files = _agent_index_files(root)
    reports = [name for name, _ in files if name != "memory.json"]
    if len(reports) < AGENT_INDEX_MIN_REPORTS:
        return {"ok": True, "changed": False, "detail": "no agent index needed yet"}
    path = os.path.join(root, AGENT_INDEX_PATH)
    expected = agent_readme_text(files)
    existing = ""
    if os.path.isfile(path):
        try:
            existing = read_text(path)
        except (OSError, UnicodeDecodeError):
            existing = ""
    if existing == expected:
        return {
            "ok": True,
            "changed": False,
            "detail": f"agent index is up to date ({len(files)} files)",
        }
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would write {AGENT_INDEX_PATH} with {len(files)} files",
        }
    write_text(path, expected)
    return {
        "ok": True,
        "changed": True,
        "detail": f"wrote {AGENT_INDEX_PATH} with {len(files)} files",
    }


def _risk_word_item(item):
    folder, path = item
    parsed = skill_meta.read_front_matter(path)
    if parsed is None:
        return None
    fields, multiline, fm_error = parsed
    if fm_error:
        return None
    fix = check_skills.risk_word_fix(fields)
    if not fix:
        return None
    return folder, path, fields, multiline, fix


def _act_fix_risk_words(root, dry_run):
    started = time.perf_counter()
    matches = skill_meta.map_skills(root, _risk_word_item)
    fixed = 0
    changes = 0
    kinds = {}
    for item in matches:
        if item is None:
            continue
        folder, path, fields, multiline, fix = item
        text = check_skills.read_skill_text(path)
        if text is None:
            continue
        new_text, applied = check_skills.plan_risk_word(text, folder, fields)
        if new_text is None or not applied:
            continue
        old_errors, old_warnings = check_skills.check_skill(folder, fields, multiline, None)
        new_fields, new_multiline, new_error = skill_meta.parse_front_matter(new_text)
        if new_error:
            continue
        new_errors, new_warnings = check_skills.check_skill(folder, new_fields, new_multiline, new_error)
        if not set(new_errors).issubset(set(old_errors)):
            continue
        if not set(new_warnings).issubset(set(old_warnings)):
            continue
        if len(new_errors) >= len(old_errors) or new_fields.get("risk") != applied[1]:
            continue
        if not dry_run:
            try:
                check_skills.write_fix(path, new_text)
            except OSError:
                continue
        fixed += 1
        changes += 1
        kinds[applied[0]] = kinds.get(applied[0], 0) + 1
    seconds = time.perf_counter() - started
    if not fixed:
        return {"ok": True, "changed": False, "detail": "no risk words to fix"}
    summary = ", ".join(
        f"{name}: {count:,}" for name, count in sorted(kinds.items(), key=lambda item: (-item[1], item[0]))
    )
    verb = "would fix" if dry_run else "fixed"
    detail = f"{verb} {fixed:,} skills ({changes:,} changes) in {seconds:.1f}s"
    if summary:
        detail += f" [{summary}]"
    return {"ok": True, "changed": True, "detail": detail}


def _replace_doc_flags(text, fixable):
    out = []
    pos = 0
    changes = 0
    for match in DOC_COMMAND_LINE_RE.finditer(text):
        tool = match.group(1)
        rest = match.group(2)
        repls = {item["flag"]: item["replacement"] for item in fixable if item["tool"] == tool}
        if not repls:
            continue
        new_rest = rest
        for flag, replacement in repls.items():
            pattern = re.compile(re.escape(flag) + r"(?![A-Za-z0-9-])")
            new_rest, count = pattern.subn(replacement, new_rest)
            changes += count
        if new_rest != rest:
            out.append(text[pos : match.start(2)])
            out.append(new_rest)
            pos = match.end(2)
    if not changes:
        return text, 0
    out.append(text[pos:])
    return "".join(out), changes


def _act_fix_docs_flags(root, dry_run):
    info = docs_flags_info(root)
    if not info["missing_flags"]:
        return {"ok": True, "changed": False, "detail": "docs flags already match the tools"}
    fixable = info["fixable_flags"]
    if not fixable:
        return {
            "ok": False,
            "changed": False,
            "detail": "docs use flags with no close match: "
            + ", ".join(f"{item['tool']} {item['flag']}" for item in info["missing_flags"][:4]),
        }
    before = len(info["missing_flags"])
    updated = []
    originals = {}
    changes = 0
    for rel in ("README.md", os.path.join("tools", "README.md")):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        try:
            text = read_text(path)
        except (OSError, UnicodeDecodeError):
            continue
        new_text, count = _replace_doc_flags(text, fixable)
        if count:
            originals[path] = text
            updated.append((path, new_text))
            changes += count
    if not changes:
        return {"ok": False, "changed": False, "detail": "no documented flag could be replaced"}
    pairs = ", ".join(f"{item['flag']} -> {item['replacement']}" for item in fixable[:4])
    if dry_run:
        return {
            "ok": True,
            "changed": True,
            "detail": f"would fix {changes} documented flag(s): {pairs}",
        }
    for path, new_text in updated:
        write_text(path, new_text)
    after = docs_flags_info(root)
    if len(after["missing_flags"]) >= before:
        for path, text in originals.items():
            write_text(path, text)
        return {"ok": False, "changed": False, "detail": "docs flag fix did not remove a missing flag"}
    return {
        "ok": True,
        "changed": True,
        "detail": f"fixed {changes} documented flag(s): {pairs}; {len(after['missing_flags'])} missing left",
    }


def act(candidate, options=None):
    """Apply one safe action, or compute what would change in dry-run mode."""
    opts = _options(options)
    root = repo_root(opts)
    dry_run = is_dry_run(opts)
    now_dt = _now_dt(opts)
    kind = candidate.get("kind")
    try:
        if kind == "fix_skills_safe":
            return _act_fix_skills(root, dry_run)
        if kind == "fix_risk_words":
            return _act_fix_risk_words(root, dry_run)
        if kind == "fix_readme_count":
            return _act_readme_count(root, dry_run)
        if kind == "bump_version_consistency":
            return _act_readme_version(root, dry_run)
        if kind == "fix_tools_readme":
            return _act_tools_readme(root, dry_run)
        if kind == "fix_docs_flags":
            return _act_fix_docs_flags(root, dry_run)
        if kind == "compact_memory":
            return _act_compact_memory(root, opts, dry_run, now_dt)
        if kind == "fix_changelog_date":
            return _act_changelog_date(root, dry_run, now_dt)
        if kind == "fix_changelog_order":
            return _act_changelog_order(root, dry_run)
        if kind == "write_duplicate_report":
            return _act_write_duplicate_report(root, dry_run)
        if kind == "write_skill_errors_report":
            return _act_write_skill_errors_report(root, dry_run)
        if kind == "write_warning_report":
            return _act_write_warning_report(root, opts, dry_run)
        if kind == "write_skill_names_report":
            return _act_write_skill_names_report(root, dry_run)
        if kind == "write_tag_report":
            return _act_write_tag_report(root, opts, dry_run)
        if kind == "write_tool_report":
            return _act_write_tool_report(root, opts, dry_run)
        if kind == "write_source_report":
            return _act_write_source_report(root, opts, dry_run)
        if kind == "write_date_report":
            return _act_write_date_report(root, opts, dry_run)
        if kind == "write_size_report":
            return _act_write_size_report(root, opts, dry_run)
        if kind == "write_coverage_report":
            return _act_write_coverage_report(root, opts, dry_run)
        if kind == "write_description_length_report":
            return _act_write_description_length_report(root, opts, dry_run)
        if kind == "write_source_risk_report":
            return _act_write_source_risk_report(root, opts, dry_run)
        if kind == "write_warning_skills_report":
            return _act_write_warning_skills_report(root, opts, dry_run)
        if kind == "write_warning_tags_report":
            return _act_write_warning_tags_report(root, opts, dry_run)
        if kind == "write_warning_tools_report":
            return _act_write_warning_tools_report(root, opts, dry_run)
        if kind == "write_warning_sources_report":
            return _act_write_warning_sources_report(root, opts, dry_run)
        if kind == "write_warning_authors_report":
            return _act_write_warning_authors_report(root, opts, dry_run)
        if kind == "write_tag_risk_report":
            return _act_write_tag_risk_report(root, opts, dry_run)
        if kind == "write_author_risk_report":
            return _act_write_author_risk_report(root, opts, dry_run)
        if kind == "write_tool_risk_report":
            return _act_write_tool_risk_report(root, opts, dry_run)
        if kind == "write_date_risk_report":
            return _act_write_date_risk_report(root, opts, dry_run)
        if kind == "write_warning_dates_report":
            return _act_write_warning_dates_report(root, opts, dry_run)
        if kind == "write_risk_warnings_report":
            return _act_write_risk_warnings_report(root, opts, dry_run)
        if kind == "write_warning_pairs_report":
            return _act_write_warning_pairs_report(root, opts, dry_run)
        if kind == "write_clean_sources_report":
            return _act_write_clean_sources_report(root, opts, dry_run)
        if kind == "write_tag_pairs_report":
            return _act_write_tag_pairs_report(root, opts, dry_run)
        if kind == "write_tool_pairs_report":
            return _act_write_tool_pairs_report(root, opts, dry_run)
        if kind == "write_clean_tags_report":
            return _act_write_clean_tags_report(root, opts, dry_run)
        if kind == "write_clean_tools_report":
            return _act_write_clean_tools_report(root, opts, dry_run)
        if kind == "write_clean_authors_report":
            return _act_write_clean_authors_report(root, opts, dry_run)
        if kind == "write_clean_tool_pairs_report":
            return _act_write_clean_tool_pairs_report(root, opts, dry_run)
        if kind == "write_clean_tag_pairs_report":
            return _act_write_clean_tag_pairs_report(root, opts, dry_run)
        if kind == "write_clean_dates_report":
            return _act_write_clean_dates_report(root, opts, dry_run)
        if kind == "write_clean_sizes_report":
            return _act_write_clean_sizes_report(root, opts, dry_run)
        if kind == "write_clean_description_lengths_report":
            return _act_write_clean_description_lengths_report(root, opts, dry_run)
        if kind == "write_size_risk_report":
            return _act_write_size_risk_report(root, opts, dry_run)
        if kind == "write_warning_sizes_report":
            return _act_write_warning_sizes_report(root, opts, dry_run)
        if kind == "write_warning_description_lengths_report":
            return _act_write_warning_description_lengths_report(root, opts, dry_run)
        if kind == "write_warning_tag_pairs_report":
            return _act_write_warning_tag_pairs_report(root, opts, dry_run)
        if kind == "write_warning_tool_pairs_report":
            return _act_write_warning_tool_pairs_report(root, opts, dry_run)
        if kind == "write_risky_warning_skills_report":
            return _act_write_risky_warning_skills_report(root, opts, dry_run)
        if kind == "write_risky_warning_sources_report":
            return _act_write_risky_warning_sources_report(root, opts, dry_run)
        if kind == "write_risky_warning_authors_report":
            return _act_write_risky_warning_authors_report(root, opts, dry_run)
        if kind == "write_risky_warning_dates_report":
            return _act_write_risky_warning_dates_report(root, opts, dry_run)
        if kind == "write_risk_report":
            return _act_write_risk_report(root, opts, dry_run)
        if kind == "write_description_report":
            return _act_write_description_report(root, opts, dry_run)
        if kind == "write_overview_report":
            return _act_write_overview_report(root, opts, dry_run)
        if kind == "write_agent_readme":
            return _act_write_agent_readme(root, dry_run)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        return {"ok": False, "changed": False, "detail": f"{kind} failed: {exc}"}
    return {"ok": False, "changed": False, "detail": f"unknown action kind: {kind}"}


def _failure_streak(history, kind, context):
    count = 0
    since = None
    for entry in reversed(history):
        if not isinstance(entry, dict):
            continue
        if entry.get("kind") != kind or entry.get("context") != context:
            continue
        if entry.get("ok"):
            break
        count += 1
        since = entry.get("ts", since)
    return count, since


def _update_scope(entry, ok, stamp):
    entry["tries"] = max(_int(entry.get("tries")), 0) + 1
    if ok:
        entry["wins"] = max(_int(entry.get("wins")), 0) + 1
        entry["streak"] = 0
    else:
        entry["losses"] = max(_int(entry.get("losses")), 0) + 1
        entry["streak"] = max(_int(entry.get("streak")), 0) + 1
    entry["last"] = stamp


def learn(candidate, result, options=None):
    """Save the outcome in memory and return the new memory summary."""
    opts = _options(options)
    path = memory_path(opts)
    now_dt = _now_dt(opts)
    stamp = format_ts(now_dt)
    memory = load_memory(path)
    kind = str(candidate.get("kind", "unknown"))
    context = str(candidate.get("context", ""))
    ok = bool(result.get("ok"))
    changed = bool(result.get("changed", ok))
    detail = str(result.get("detail", ""))
    if len(detail) > 500:
        detail = detail[:497] + "..."

    stats = memory["stats"].get(kind)
    if not isinstance(stats, dict):
        stats = {"wins": 0, "losses": 0, "tries": 0, "last": stamp, "streak": 0}
        memory["stats"][kind] = stats
    _update_scope(stats, ok, stamp)

    scopes = memory["contexts"].get(kind)
    if not isinstance(scopes, dict):
        scopes = {}
        memory["contexts"][kind] = scopes
    ctx_stats = scopes.get(context)
    if not isinstance(ctx_stats, dict):
        ctx_stats = {"wins": 0, "losses": 0, "tries": 0, "last": stamp, "streak": 0}
        scopes[context] = ctx_stats
    _update_scope(ctx_stats, ok, stamp)

    history = list(memory["history"])
    entry = {
        "ts": stamp,
        "kind": kind,
        "title": str(candidate.get("title", "") or ""),
        "context": context,
        "score": candidate.get("score", 0),
        "ok": ok,
        "changed": changed,
        "explored": bool(opts.get("explored")),
        "detail": detail,
    }
    seconds = opts.get("seconds")
    if seconds is not None:
        try:
            entry["seconds"] = round(max(float(seconds), 0.0), 3)
        except (TypeError, ValueError):
            pass
    history.append(entry)
    if len(history) > HISTORY_LIMIT:
        history = history[-HISTORY_LIMIT:]
    memory["history"] = history

    blocked = [item for item in memory["blocked"] if isinstance(item, dict)]
    if ok:
        blocked = [
            item
            for item in blocked
            if not (item.get("kind") == kind and item.get("context") == context)
        ]
    else:
        streak = max(_int(ctx_stats.get("streak")), 0)
        if streak >= BLOCK_LIMIT:
            failures = streak
            _, first_ts = _failure_streak(history, kind, context)
            since = first_ts or stamp
            raw_cooldown = opts.get("cooldown_seconds")
            base = BLOCK_COOLDOWN_SECONDS if raw_cooldown is None else max(_int(raw_cooldown), 0)
            cooldown = _block_cooldown_seconds(failures, base)
            until = format_ts(now_dt + datetime.timedelta(seconds=cooldown))
            found = False
            for item in blocked:
                if item.get("kind") == kind and item.get("context") == context:
                    item["failures"] = failures
                    item["since"] = item.get("since") or since
                    item["until"] = until
                    found = True
                    break
            if not found:
                blocked.append(
                    {
                        "kind": kind,
                        "context": context,
                        "failures": failures,
                        "since": since,
                        "until": until,
                    }
                )
    memory["blocked"] = blocked
    save_memory(path, memory)
    return summarize(memory, now_dt)


def blocked_keys(memory, now_dt=None):
    """Return (kind, context) pairs with an active block or cooldown."""
    keys = set()
    for item in (memory or {}).get("blocked", []):
        if not isinstance(item, dict):
            continue
        until = parse_ts(item.get("until"))
        if until is not None and now_dt is not None and now_dt >= until:
            continue
        keys.add((item.get("kind"), str(item.get("context") or "")))
    return keys


def _context_tries(memory, kind, context):
    """Return how many times one action scope has run."""
    entries = _scope_entries((memory or {}).get("history") or [], kind, context)
    if entries:
        return len(entries)
    stats = (((memory or {}).get("contexts") or {}).get(kind) or {}).get(context)
    if isinstance(stats, dict):
        return max(_int(stats.get("tries")), 0)
    return 0


def _effective_tries(memory, now_dt=None):
    """Return time-weighted tries for confidence and exploration.

    Old outcomes fade with the same time weight as the recency rate, so an
    agent with only old outcomes gets its exploration margin back. With no
    history it falls back to the saved stats tries.
    """
    memory = memory or {}
    history = memory.get("history") or []
    entries = [entry for entry in history if isinstance(entry, dict) and "ok" in entry]
    if not entries:
        _, tries = totals(memory)
        return tries
    if now_dt is None:
        now_dt = datetime.datetime.now(datetime.timezone.utc)
    return sum(_outcome_evidence(entry, now_dt) for entry in entries[-RECENCY_WINDOW:])


def _trend_margin_bonus(memory, now_dt=None):
    """Return extra explore margin when the recent raw win rate drops."""
    memory = memory or {}
    recent = _overall_recent(memory.get("history") or [])
    if not recent["tries"]:
        return 0.0
    wins, tries = totals(memory)
    overall = wins / tries if tries else 0.0
    recent_raw = recent["wins"] / recent["tries"]
    drop = overall - recent_raw
    if drop <= 0:
        return 0.0
    return TREND_EXPLORE_BONUS * min(drop / TREND_DROP_SPAN, 1.0)


def _explore_margin_parts(memory, now_dt=None):
    """Return (base, uncertainty, trend) parts of the near-tie margin."""
    uncertainty = EXPLORE_UNCERTAIN_BONUS * (
        1.0 - confidence(_effective_tries(memory, now_dt))
    )
    return EXPLORE_MARGIN, uncertainty, _trend_margin_bonus(memory, now_dt)


def _explore_margin(memory, now_dt=None):
    """Return the score gap that still counts as a near tie.

    The agent explores wider when it has few recent outcomes and narrows
    the gap as its confidence grows. Old outcomes fade, so confidence drops
    when the agent has not acted in a while. When the recent raw win rate
    drops below the overall hit rate, the margin widens by up to
    TREND_EXPLORE_BONUS.
    """
    base, uncertainty, trend = _explore_margin_parts(memory, now_dt)
    return base + uncertainty + trend


def _scope_streak(memory, kind, context, now_dt=None):
    """Return the current failure streak for one action scope or kind.

    A failure streak older than STREAK_STALE_SECONDS expires, so an old
    failure no longer widens probation or ranks the scope below a fresh one.
    """
    memory = memory or {}
    if now_dt is None:
        now_dt = datetime.datetime.now(datetime.timezone.utc)
    streak = _active_streak((memory.get("stats") or {}).get(kind), now_dt)
    scopes = (memory.get("contexts") or {}).get(kind)
    context_streak = None
    if isinstance(scopes, dict):
        stats = scopes.get(context)
        if isinstance(stats, dict) and "streak" in stats:
            context_streak = _active_streak(stats, now_dt)
    if context_streak is None:
        history = memory.get("history") or []
        context_streak, _ = _failure_streak(history, kind, context)
        if context_streak:
            latest = None
            for entry in reversed(history):
                if not isinstance(entry, dict):
                    continue
                if entry.get("kind") != kind or entry.get("context") != context:
                    continue
                if entry.get("ok"):
                    break
                latest = entry.get("ts")
                break
            if _streak_stale(latest, now_dt):
                context_streak = 0
    return max(streak, context_streak)


def _explore_tries(memory, kind, context, now_dt=None):
    """Return time-weighted tries for one scope, for near-tie exploration."""
    entries = [
        entry
        for entry in _scope_entries((memory or {}).get("history") or [], kind, context)
        if isinstance(entry, dict) and "ok" in entry
    ]
    if entries:
        if now_dt is None:
            now_dt = datetime.datetime.now(datetime.timezone.utc)
        return sum(_outcome_evidence(entry, now_dt) for entry in entries[-RECENCY_WINDOW:])
    return _context_tries(memory, kind, context)


def _effective_kind_tries(memory, kind, now_dt=None):
    """Return time-weighted tries for one action kind, for exploration."""
    memory = memory or {}
    entries = [
        entry
        for entry in (memory.get("history") or [])
        if isinstance(entry, dict)
        and entry.get("kind") == kind
        and "ok" in entry
    ]
    if entries:
        if now_dt is None:
            now_dt = datetime.datetime.now(datetime.timezone.utc)
        return sum(_outcome_evidence(entry, now_dt) for entry in entries[-RECENCY_WINDOW:])
    stats = (memory.get("stats") or {}).get(kind)
    if isinstance(stats, dict):
        return max(_int(stats.get("tries")), 0)
    return 0


def _weighted_avg_seconds(entries, now_dt=None):
    """Return the recency and time weighted average seconds for history entries."""
    if not entries:
        return None
    if now_dt is None:
        now_dt = datetime.datetime.now(datetime.timezone.utc)
    window = entries[-RECENCY_WINDOW:]
    if len(window) == 1:
        return float(window[0]["seconds"])
    weight = 1.0
    total_weight = 0.0
    weighted = 0.0
    for entry in reversed(window):
        effective = weight * _outcome_weight(entry, now_dt)
        weighted += float(entry["seconds"]) * effective
        total_weight += effective
        weight *= RECENCY_DECAY
    if total_weight <= 0:
        return None
    return weighted / total_weight


def _scope_last_ts(memory, kind, context=None):
    """Return the last outcome timestamp for one scope or kind, or an empty string."""
    entries = _scope_entries((memory or {}).get("history") or [], kind, context)
    if entries:
        return str(entries[-1].get("ts") or "")
    if context is None:
        stats = ((memory or {}).get("stats") or {}).get(kind)
    else:
        stats = (((memory or {}).get("contexts") or {}).get(kind) or {}).get(context)
    if isinstance(stats, dict):
        return str(stats.get("last") or "")
    return ""


def _scope_avg_seconds(memory, kind, context, now_dt=None):
    """Return the recent average action time for one scope from history, or None.

    Newer runs count more and old runs fade with the same time weight as the
    learned rate, so one slow run from long ago no longer slows a scope forever.
    Failed runs and no-op wins are skipped, so one slow failure or no-op win
    no longer slows a scope either.
    """
    entries = []
    for entry in _scope_entries((memory or {}).get("history") or [], kind, context):
        if (
            not isinstance(entry, dict)
            or entry.get("ok") is False
            or entry.get("changed") is False
        ):
            continue
        seconds = entry.get("seconds")
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or seconds < 0:
            continue
        entries.append(entry)
    return _weighted_avg_seconds(entries, now_dt)


def _overall_avg_seconds(memory, now_dt=None):
    """Return the recent average action time across every kind from history, or None.

    Failed runs and no-op wins are skipped, so one slow failure or no-op win
    does not skew the overall time.
    """
    entries = []
    for entry in (memory or {}).get("history") or []:
        if (
            not isinstance(entry, dict)
            or entry.get("ok") is False
            or entry.get("changed") is False
        ):
            continue
        seconds = entry.get("seconds")
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or seconds < 0:
            continue
        entries.append(entry)
    return _weighted_avg_seconds(entries, now_dt)


def _entries_recent_avg_seconds(entries, limit=RECENT_TREND_LIMIT):
    """Return the plain average action time for the last changed wins in entries."""
    seconds = []
    for entry in entries or []:
        if (
            not isinstance(entry, dict)
            or entry.get("ok") is False
            or entry.get("changed") is False
        ):
            continue
        value = entry.get("seconds")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            continue
        seconds.append(float(value))
    if not seconds:
        return None
    window = seconds[-limit:]
    return sum(window) / len(window)


def _recent_avg_seconds(memory, limit=RECENT_TREND_LIMIT):
    """Return the plain average action time for the last changed wins, or None."""
    return _entries_recent_avg_seconds((memory or {}).get("history") or [], limit)


def _scope_recent_avg_seconds(memory, kind, context=None, limit=RECENT_TREND_LIMIT):
    """Return the plain average action time for the last changed wins of one scope or kind."""
    entries = _scope_entries((memory or {}).get("history") or [], kind, context)
    return _entries_recent_avg_seconds(entries, limit)


def _pick_candidate(candidates, memory):
    """Pick the best open candidate, exploring on a near tie or after a failure.

    The near-tie gap also widens by up to KIND_EXPLORE_BONUS when the top
    action kind has few recent outcomes and by up to SCOPE_EXPLORE_BONUS
    when the top scope has few recent tries, so new or idle scopes get
    compared with close alternatives. A scope with fewer active failures
    wins over a scope with more. On an equal try count, a scope with a
    higher learned rate wins before the faster average action time, and an
    older last attempt wins when those are equal too.
    """
    if not candidates:
        return None
    top = candidates[0]
    top_score = top["score"]
    now_dt = datetime.datetime.now(datetime.timezone.utc)
    margin = (
        _explore_margin(memory)
        + KIND_EXPLORE_BONUS * (1.0 - confidence(_effective_kind_tries(memory, top.get("kind"), now_dt)))
        + SCOPE_EXPLORE_BONUS
        * (1.0 - confidence(_explore_tries(memory, top.get("kind"), top.get("context"), now_dt)))
    )
    if _scope_streak(memory, top.get("kind"), top.get("context"), now_dt) > 0:
        margin += PROBATION_MARGIN

    def rank(candidate):
        streak = _scope_streak(memory, candidate.get("kind"), candidate.get("context"), now_dt)
        tries = _explore_tries(memory, candidate.get("kind"), candidate.get("context"), now_dt)
        scope_rate = rate(candidate.get("kind"), memory, candidate.get("context"), now=now_dt)
        avg_seconds = _scope_avg_seconds(memory, candidate.get("kind"), candidate.get("context"), now_dt)
        last_ts = _scope_last_ts(memory, candidate.get("kind"), candidate.get("context"))
        return (streak, tries, -scope_rate, avg_seconds is None, avg_seconds or 0.0, last_ts)

    best = top
    best_rank = rank(top)
    for candidate in candidates[1:]:
        if top_score - candidate["score"] > margin:
            break
        candidate_rank = rank(candidate)
        if candidate_rank < best_rank:
            best, best_rank = candidate, candidate_rank
    return best


def observation_snapshot(observation):
    """Return a small copy of an observation to keep in memory."""
    metrics = observation.get("metrics") or {}
    checks = observation.get("checks") or []
    skills = metrics.get("skills") or {}
    tests = observation.get("tests") or {}
    fixable = metrics.get("fixable") or {}
    risk_words = fixable.get("risk_words") or {}
    duplicates = metrics.get("duplicates") or {}
    skill_errors = metrics.get("skill_errors") or {}
    warning_report = metrics.get("warning_report") or {}
    skill_names = metrics.get("skill_names") or {}
    agent_readme = metrics.get("agent_readme") or {}
    docs_reports = metrics.get("docs_reports") or {}
    risk_report = metrics.get("risk_report") or {}
    description_report = metrics.get("description_report") or {}
    overview_report = metrics.get("overview_report") or {}
    tag_report = metrics.get("tag_report") or {}
    tool_report = metrics.get("tool_report") or {}
    source_report = metrics.get("source_report") or {}
    date_report = metrics.get("date_report") or {}
    size_report = metrics.get("size_report") or {}
    coverage_report = metrics.get("coverage_report") or {}
    description_length_report = metrics.get("description_length_report") or {}
    source_risks_report = metrics.get("source_risks_report") or {}
    warning_skills_report = metrics.get("warning_skills_report") or {}
    warning_tags_report = metrics.get("warning_tags_report") or {}
    warning_tools_report = metrics.get("warning_tools_report") or {}
    warning_sources_report = metrics.get("warning_sources_report") or {}
    warning_authors_report = metrics.get("warning_authors_report") or {}
    tag_risks_report = metrics.get("tag_risks_report") or {}
    author_risks_report = metrics.get("author_risks_report") or {}
    tool_risks_report = metrics.get("tool_risks_report") or {}
    date_risks_report = metrics.get("date_risks_report") or {}
    warning_dates_report = metrics.get("warning_dates_report") or {}
    risk_warnings_report = metrics.get("risk_warnings_report") or {}
    warning_pairs_report = metrics.get("warning_pairs_report") or {}
    clean_sources_report = metrics.get("clean_sources_report") or {}
    tag_pairs_report = metrics.get("tag_pairs_report") or {}
    clean_tags_report = metrics.get("clean_tags_report") or {}
    clean_tools_report = metrics.get("clean_tools_report") or {}
    clean_authors_report = metrics.get("clean_authors_report") or {}
    clean_tool_pairs_report = metrics.get("clean_tool_pairs_report") or {}
    clean_tag_pairs_report = metrics.get("clean_tag_pairs_report") or {}
    warning_tag_pairs_report = metrics.get("warning_tag_pairs_report") or {}
    warning_tool_pairs_report = metrics.get("warning_tool_pairs_report") or {}
    risky_warning_skills_report = metrics.get("risky_warning_skills_report") or {}
    risky_warning_sources_report = metrics.get("risky_warning_sources_report") or {}
    risky_warning_authors_report = metrics.get("risky_warning_authors_report") or {}
    risky_warning_dates_report = metrics.get("risky_warning_dates_report") or {}
    clean_dates_report = metrics.get("clean_dates_report") or {}
    clean_sizes_report = metrics.get("clean_sizes_report") or {}
    clean_description_lengths_report = metrics.get("clean_description_lengths_report") or {}
    size_risks_report = metrics.get("size_risks_report") or {}
    warning_sizes_report = metrics.get("warning_sizes_report") or {}
    warning_description_lengths_report = metrics.get("warning_description_lengths_report") or {}
    tool_pairs_report = metrics.get("tool_pairs_report") or {}
    errors = list(observation.get("errors") or [])
    return {
        "timestamp": observation.get("timestamp"),
        "version": observation.get("version"),
        "checks_ok": sum(1 for check in checks if check.get("ok")),
        "checks_total": len(checks),
        "checks_failed": [check.get("name") for check in checks if not check.get("ok")],
        "skills": {
            "total": _int(skills.get("total")),
            "errors": _int(skills.get("errors")),
            "warnings": _int(skills.get("warnings")),
            "missing_files": _int(skills.get("missing_files")),
            "empty_bodies": _int(skills.get("empty_bodies")),
        },
        "fixable": {
            "skills": _int(fixable.get("skills")),
            "changes": _int(fixable.get("changes")),
            "risk_words": _int(risk_words.get("skills")),
        },
        "tests": {
            "total": _int(tests.get("total")),
            "passed": _int(tests.get("passed")),
            "failed": _int(tests.get("failed")),
        },
        "duplicates": {
            "groups": len(duplicates.get("groups") or []),
            "report_current": bool(duplicates.get("report_current")),
        },
        "skill_errors": {
            "skills": _int(skill_errors.get("skills")),
            "report_current": bool(skill_errors.get("report_current")),
        },
        "warning_report": {
            "skills": _int(warning_report.get("skills")),
            "report_current": bool(warning_report.get("report_current")),
        },
        "skill_names": {
            "folders": _int(skill_names.get("folders")),
            "report_current": bool(skill_names.get("report_current")),
        },
        "agent_readme": {
            "ok": bool(agent_readme.get("ok", True)),
            "reports": _int(agent_readme.get("reports")),
        },
        "docs_reports": {
            "ok": bool(docs_reports.get("ok", True)),
            "reports": len(docs_reports.get("reports") or []),
        },
        "risk_report": {
            "high_critical": _int(risk_report.get("high_critical")),
            "missing": _int(risk_report.get("missing")),
            "report_current": bool(risk_report.get("report_current")),
        },
        "description_report": {
            "groups": _int(description_report.get("groups")),
            "skills": _int(description_report.get("skills")),
            "report_current": bool(description_report.get("report_current")),
        },
        "overview_report": {
            "reports": _int(overview_report.get("reports")),
            "report_current": bool(overview_report.get("report_current")),
        },
        "tag_report": {
            "tags": _int(tag_report.get("tags")),
            "skills": _int(tag_report.get("skills")),
            "report_current": bool(tag_report.get("report_current")),
        },
        "tool_report": {
            "tools": _int(tool_report.get("tools")),
            "skills": _int(tool_report.get("skills")),
            "report_current": bool(tool_report.get("report_current")),
        },
        "source_report": {
            "sources": _int(source_report.get("sources")),
            "authors": _int(source_report.get("authors")),
            "report_current": bool(source_report.get("report_current")),
        },
        "date_report": {
            "dated": _int(date_report.get("dated")),
            "months": _int(date_report.get("months")),
            "years": _int(date_report.get("years")),
            "report_current": bool(date_report.get("report_current")),
        },
        "size_report": {
            "sized": _int(size_report.get("sized")),
            "buckets": _int(size_report.get("buckets")),
            "report_current": bool(size_report.get("report_current")),
        },
        "coverage_report": {
            "total": _int(coverage_report.get("total")),
            "fields": _int(coverage_report.get("fields")),
            "report_current": bool(coverage_report.get("report_current")),
        },
        "description_length_report": {
            "total": _int(description_length_report.get("total")),
            "described": _int(description_length_report.get("described")),
            "report_current": bool(description_length_report.get("report_current")),
        },
        "source_risks_report": {
            "risky": _int(source_risks_report.get("risky")),
            "sources": _int(source_risks_report.get("sources")),
            "report_current": bool(source_risks_report.get("report_current")),
        },
        "warning_skills_report": {
            "with_warnings": _int(warning_skills_report.get("with_warnings")),
            "warnings": _int(warning_skills_report.get("warnings")),
            "report_current": bool(warning_skills_report.get("report_current")),
        },
        "warning_tags_report": {
            "with_warnings": _int(warning_tags_report.get("with_warnings")),
            "tagged": _int(warning_tags_report.get("tagged")),
            "tags": _int(warning_tags_report.get("tags")),
            "report_current": bool(warning_tags_report.get("report_current")),
        },
        "warning_tools_report": {
            "with_warnings": _int(warning_tools_report.get("with_warnings")),
            "tooled": _int(warning_tools_report.get("tooled")),
            "tools": _int(warning_tools_report.get("tools")),
            "report_current": bool(warning_tools_report.get("report_current")),
        },
        "warning_sources_report": {
            "with_warnings": _int(warning_sources_report.get("with_warnings")),
            "sourced": _int(warning_sources_report.get("sourced")),
            "sources": _int(warning_sources_report.get("sources")),
            "report_current": bool(warning_sources_report.get("report_current")),
        },
        "warning_authors_report": {
            "with_warnings": _int(warning_authors_report.get("with_warnings")),
            "authored": _int(warning_authors_report.get("authored")),
            "authors": _int(warning_authors_report.get("authors")),
            "report_current": bool(warning_authors_report.get("report_current")),
        },
        "tag_risks_report": {
            "risky": _int(tag_risks_report.get("risky")),
            "tagged": _int(tag_risks_report.get("tagged")),
            "tags": _int(tag_risks_report.get("tags")),
            "report_current": bool(tag_risks_report.get("report_current")),
        },
        "author_risks_report": {
            "risky": _int(author_risks_report.get("risky")),
            "risky_authored": _int(author_risks_report.get("risky_authored")),
            "authors": _int(author_risks_report.get("authors")),
            "report_current": bool(author_risks_report.get("report_current")),
        },
        "tool_risks_report": {
            "risky": _int(tool_risks_report.get("risky")),
            "risky_tooled": _int(tool_risks_report.get("risky_tooled")),
            "tools": _int(tool_risks_report.get("tools")),
            "report_current": bool(tool_risks_report.get("report_current")),
        },
        "date_risks_report": {
            "risky": _int(date_risks_report.get("risky")),
            "risky_dated": _int(date_risks_report.get("risky_dated")),
            "months": _int(date_risks_report.get("months")),
            "report_current": bool(date_risks_report.get("report_current")),
        },
        "warning_dates_report": {
            "with_warnings": _int(warning_dates_report.get("with_warnings")),
            "dated": _int(warning_dates_report.get("dated")),
            "months": _int(warning_dates_report.get("months")),
            "report_current": bool(warning_dates_report.get("report_current")),
        },
        "risk_warnings_report": {
            "total": _int(risk_warnings_report.get("total")),
            "with_warnings": _int(risk_warnings_report.get("with_warnings")),
            "risks": _int(risk_warnings_report.get("risks")),
            "report_current": bool(risk_warnings_report.get("report_current")),
        },
        "warning_pairs_report": {
            "total": _int(warning_pairs_report.get("total")),
            "with_warnings": _int(warning_pairs_report.get("with_warnings")),
            "pairs": _int(warning_pairs_report.get("pairs")),
            "report_current": bool(warning_pairs_report.get("report_current")),
        },
        "clean_sources_report": {
            "total": _int(clean_sources_report.get("total")),
            "clean": _int(clean_sources_report.get("clean")),
            "clean_sourced": _int(clean_sources_report.get("clean_sourced")),
            "sources": _int(clean_sources_report.get("sources")),
            "report_current": bool(clean_sources_report.get("report_current")),
        },
        "tag_pairs_report": {
            "total": _int(tag_pairs_report.get("total")),
            "tagged": _int(tag_pairs_report.get("tagged")),
            "pairs": _int(tag_pairs_report.get("pairs")),
            "report_current": bool(tag_pairs_report.get("report_current")),
        },
        "clean_tags_report": {
            "total": _int(clean_tags_report.get("total")),
            "clean": _int(clean_tags_report.get("clean")),
            "clean_tagged": _int(clean_tags_report.get("clean_tagged")),
            "tags": _int(clean_tags_report.get("tags")),
            "report_current": bool(clean_tags_report.get("report_current")),
        },
        "clean_tools_report": {
            "total": _int(clean_tools_report.get("total")),
            "clean": _int(clean_tools_report.get("clean")),
            "clean_tooled": _int(clean_tools_report.get("clean_tooled")),
            "tools": _int(clean_tools_report.get("tools")),
            "report_current": bool(clean_tools_report.get("report_current")),
        },
        "tool_pairs_report": {
            "total": _int(tool_pairs_report.get("total")),
            "tooled": _int(tool_pairs_report.get("tooled")),
            "pairs": _int(tool_pairs_report.get("pairs")),
            "report_current": bool(tool_pairs_report.get("report_current")),
        },
        "clean_authors_report": {
            "total": _int(clean_authors_report.get("total")),
            "clean": _int(clean_authors_report.get("clean")),
            "clean_authored": _int(clean_authors_report.get("clean_authored")),
            "authors": _int(clean_authors_report.get("authors")),
            "report_current": bool(clean_authors_report.get("report_current")),
        },
        "clean_tool_pairs_report": {
            "total": _int(clean_tool_pairs_report.get("total")),
            "clean": _int(clean_tool_pairs_report.get("clean")),
            "clean_tooled": _int(clean_tool_pairs_report.get("clean_tooled")),
            "pairs": _int(clean_tool_pairs_report.get("pairs")),
            "report_current": bool(clean_tool_pairs_report.get("report_current")),
        },
        "clean_tag_pairs_report": {
            "total": _int(clean_tag_pairs_report.get("total")),
            "clean": _int(clean_tag_pairs_report.get("clean")),
            "clean_tagged": _int(clean_tag_pairs_report.get("clean_tagged")),
            "pairs": _int(clean_tag_pairs_report.get("pairs")),
            "report_current": bool(clean_tag_pairs_report.get("report_current")),
        },
        "warning_tag_pairs_report": {
            "total": _int(warning_tag_pairs_report.get("total")),
            "with_warnings": _int(warning_tag_pairs_report.get("with_warnings")),
            "warning_tagged": _int(warning_tag_pairs_report.get("warning_tagged")),
            "pairs": _int(warning_tag_pairs_report.get("pairs")),
            "report_current": bool(warning_tag_pairs_report.get("report_current")),
        },
        "warning_tool_pairs_report": {
            "total": _int(warning_tool_pairs_report.get("total")),
            "with_warnings": _int(warning_tool_pairs_report.get("with_warnings")),
            "warning_tooled": _int(warning_tool_pairs_report.get("warning_tooled")),
            "pairs": _int(warning_tool_pairs_report.get("pairs")),
            "report_current": bool(warning_tool_pairs_report.get("report_current")),
        },
        "risky_warning_skills_report": {
            "total": _int(risky_warning_skills_report.get("total")),
            "risky": _int(risky_warning_skills_report.get("risky")),
            "risky_warning": _int(risky_warning_skills_report.get("risky_warning")),
            "report_current": bool(risky_warning_skills_report.get("report_current")),
        },
        "risky_warning_sources_report": {
            "risky_warning": _int(risky_warning_sources_report.get("risky_warning")),
            "sourced": _int(risky_warning_sources_report.get("sourced")),
            "sources": _int(risky_warning_sources_report.get("sources")),
            "report_current": bool(risky_warning_sources_report.get("report_current")),
        },
        "risky_warning_authors_report": {
            "risky_warning": _int(risky_warning_authors_report.get("risky_warning")),
            "authored": _int(risky_warning_authors_report.get("authored")),
            "authors": _int(risky_warning_authors_report.get("authors")),
            "report_current": bool(risky_warning_authors_report.get("report_current")),
        },
        "risky_warning_dates_report": {
            "risky_warning": _int(risky_warning_dates_report.get("risky_warning")),
            "dated": _int(risky_warning_dates_report.get("dated")),
            "months": _int(risky_warning_dates_report.get("months")),
            "report_current": bool(risky_warning_dates_report.get("report_current")),
        },
        "clean_dates_report": {
            "total": _int(clean_dates_report.get("total")),
            "clean": _int(clean_dates_report.get("clean")),
            "clean_dated": _int(clean_dates_report.get("clean_dated")),
            "months": _int(clean_dates_report.get("months")),
            "report_current": bool(clean_dates_report.get("report_current")),
        },
        "clean_sizes_report": {
            "total": _int(clean_sizes_report.get("total")),
            "clean": _int(clean_sizes_report.get("clean")),
            "clean_sized": _int(clean_sizes_report.get("clean_sized")),
            "buckets": _int(clean_sizes_report.get("buckets")),
            "report_current": bool(clean_sizes_report.get("report_current")),
        },
        "clean_description_lengths_report": {
            "total": _int(clean_description_lengths_report.get("total")),
            "clean": _int(clean_description_lengths_report.get("clean")),
            "clean_described": _int(clean_description_lengths_report.get("clean_described")),
            "groups": _int(clean_description_lengths_report.get("groups")),
            "report_current": bool(clean_description_lengths_report.get("report_current")),
        },
        "size_risks_report": {
            "total": _int(size_risks_report.get("total")),
            "sized": _int(size_risks_report.get("sized")),
            "risky": _int(size_risks_report.get("risky")),
            "groups": _int(size_risks_report.get("groups")),
            "report_current": bool(size_risks_report.get("report_current")),
        },
        "warning_sizes_report": {
            "total": _int(warning_sizes_report.get("total")),
            "with_warnings": _int(warning_sizes_report.get("with_warnings")),
            "warning_sized": _int(warning_sizes_report.get("warning_sized")),
            "buckets": _int(warning_sizes_report.get("buckets")),
            "report_current": bool(warning_sizes_report.get("report_current")),
        },
        "warning_description_lengths_report": {
            "total": _int(warning_description_lengths_report.get("total")),
            "with_warnings": _int(warning_description_lengths_report.get("with_warnings")),
            "warning_described": _int(warning_description_lengths_report.get("warning_described")),
            "groups": _int(warning_description_lengths_report.get("groups")),
            "report_current": bool(warning_description_lengths_report.get("report_current")),
        },
        "errors": errors[:3],
        "top_error": errors[0] if errors else None,
    }


def run_cycle(options=None):
    """Run one observe, decide, act, learn cycle."""
    opts = _options(options)
    dry_run = is_dry_run(opts)
    path = memory_path(opts)
    now_dt = _now_dt(opts)
    observation = observe(opts)
    memory = load_memory(path)
    candidates = decide(observation, memory, opts)
    active = blocked_keys(memory, now_dt)
    skipped = [
        candidate["id"]
        for candidate in candidates
        if (candidate.get("kind"), candidate.get("context")) in active
    ]
    open_candidates = [
        candidate
        for candidate in candidates
        if (candidate.get("kind"), candidate.get("context")) not in active
    ]
    chosen = _pick_candidate(open_candidates, memory)
    explored = bool(chosen is not None and candidates and chosen.get("id") != candidates[0].get("id"))
    result = None
    if chosen is not None:
        act_options = dict(opts)
        if dry_run:
            act_options["dryRun"] = True
        act_started = time.perf_counter()
        result = act(chosen, act_options)
        act_seconds = time.perf_counter() - act_started
        if not dry_run:
            learn_options = dict(opts)
            learn_options["explored"] = explored
            learn_options["seconds"] = act_seconds
            learn(chosen, result, learn_options)
    if not dry_run:
        memory = load_memory(path)
        memory["last_observation"] = observation_snapshot(observation)
        save_memory(path, memory)
    summary = summarize(memory, now_dt)
    title = chosen["title"] if chosen else "nothing to do"
    return {
        "observation": observation,
        "candidates": candidates,
        "chosen": chosen,
        "result": result,
        "explored": explored,
        "skipped_blocked": skipped,
        "memory": {
            "hit_rate": summary["hit_rate"],
            "confidence": summary["confidence"],
            "per_kind": summary["per_kind"],
            "blocked": summary["blocked"],
        },
        "report_line": report_line(title, memory, now_dt),
    }


def status(options=None):
    """Return the memory summary."""
    opts = _options(options)
    now_dt = _now_dt(opts)
    path = memory_path(opts)
    summary = summarize(load_memory(path), now_dt)
    summary["health"] = memory_health(path, now=now_dt)
    return summary


def reset_memory(options=None):
    """Archive the current memory file and start fresh."""
    opts = _options(options)
    path = memory_path(opts)
    archived = None
    if os.path.isfile(path):
        folder = os.path.dirname(path) or "."
        os.makedirs(folder, exist_ok=True)
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        archived = os.path.join(folder, f"memory.archive-{stamp}.json")
        counter = 2
        while os.path.exists(archived):
            archived = os.path.join(folder, f"memory.archive-{stamp}-{counter}.json")
            counter += 1
        shutil.copy2(path, archived)
    save_memory(path, new_memory())
    return {"archived": archived, "memory": path, "status": summarize(new_memory())}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Run the repo agent for the skills library.")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(subparser):
        subparser.add_argument("--root", default=DEFAULT_ROOT, help="repo root (default: the repo root)")
        subparser.add_argument("--memory", default=None, help="memory file (default: <root>/.agent/memory.json)")

    p_run = sub.add_parser("run", help="run one observe, decide, act, learn cycle")
    p_run.add_argument("--dry-run", action="store_true", help="show what would change and write nothing")
    p_run.add_argument("--json", action="store_true", help="print the full report as JSON")
    p_run.add_argument("--refresh-tests", action="store_true", help="run the full test suite again")
    p_run.add_argument("--skip-tests", action="store_true", help="use the saved test result only")
    p_run.add_argument("--refresh-scan", action="store_true", help="scan every skill again and ignore the scan cache")
    p_run.add_argument("--tests-timeout", type=int, default=None, help="seconds before the test run times out")
    add_common(p_run)

    p_status = sub.add_parser("status", help="show the memory summary")
    p_status.add_argument("--json", action="store_true", help="print the summary as JSON")
    add_common(p_status)

    p_reset = sub.add_parser("reset-memory", help="archive memory and start fresh")
    p_reset.add_argument("--json", action="store_true", help="print the result as JSON")
    add_common(p_reset)

    args = parser.parse_args(argv)
    options = {"root": args.root, "memory_path": args.memory}

    if args.command == "run":
        if args.dry_run:
            options["dryRun"] = True
        if args.refresh_tests:
            options["refresh_tests"] = True
        if args.skip_tests:
            options["run_tests"] = False
        if args.refresh_scan:
            options["refresh_scan"] = True
        if args.tests_timeout is not None:
            options["tests_timeout"] = args.tests_timeout
        report = run_cycle(options)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(report["report_line"])
            if report["chosen"] is None:
                if report["candidates"]:
                    print("  every candidate is blocked")
                else:
                    print("  nothing to do")
            else:
                if report.get("explored"):
                    if report.get("skipped_blocked"):
                        print("  explored a lower action; blocked: " + ", ".join(report.get("skipped_blocked", [])))
                    else:
                        print("  explored a lower action with fewer tries")
                result = report["result"] or {}
                print(f"  {report['chosen']['kind']}: {result.get('detail', '')}")
                if args.dry_run:
                    print("  dry run: nothing was written")
        result = report["result"]
        return 0 if not result or result.get("ok") else 1

    if args.command == "status":
        summary = status(options)
        if args.json:
            print(json.dumps(summary, indent=2, ensure_ascii=False))
        else:
            last = summary["last"]
            if isinstance(last, dict):
                title = last.get("title") or last.get("kind")
            else:
                title = "nothing to do"
            memory = {
                "stats": summary["per_kind"],
                "blocked": summary["blocked"],
                "history": [],
            }
            print(report_line(title or "nothing to do", memory))
            if isinstance(last, dict):
                if not last.get("ok"):
                    state = "failed"
                elif last.get("changed", True):
                    state = "ok"
                else:
                    state = "no-op"
                print(f"  last: {last.get('kind')} · {state} · {last.get('detail', '')}")
            else:
                print("  last: none")
            last_ts = summary.get("last_ts")
            if last_ts:
                print(f"  last run: {last_ts}")
            avg_seconds = summary.get("avg_seconds")
            if isinstance(avg_seconds, (int, float)):
                print(f"  avg action time: {avg_seconds:.2f}s")
            recent_avg_seconds = summary.get("recent_avg_seconds")
            if isinstance(recent_avg_seconds, (int, float)):
                print(f"  recent avg action time: {recent_avg_seconds:.2f}s")
            slowest = summary.get("slowest_kind")
            if isinstance(slowest, dict):
                print(
                    f"  slowest kind: {slowest.get('kind')} · "
                    f"avg {float(slowest.get('avg_seconds', 0.0)):.2f}s"
                )
            fastest = summary.get("fastest_kind")
            if isinstance(fastest, dict):
                print(
                    f"  fastest kind: {fastest.get('kind')} · "
                    f"avg {float(fastest.get('avg_seconds', 0.0)):.2f}s"
                )
            best_kind = summary.get("best_kind")
            if isinstance(best_kind, dict):
                print(
                    f"  best kind: {best_kind.get('kind')} · "
                    f"rate {int(round(best_kind.get('rate', 0.0) * 100))}% "
                    f"({best_kind.get('wins', 0)}/{best_kind.get('tries', 0)})"
                )
            worst_kind = summary.get("worst_kind")
            if isinstance(worst_kind, dict):
                print(
                    f"  worst kind: {worst_kind.get('kind')} · "
                    f"rate {int(round(worst_kind.get('rate', 0.0) * 100))}% "
                    f"({worst_kind.get('wins', 0)}/{worst_kind.get('tries', 0)})"
                )
            best_trend_kind = summary.get("best_trend_kind")
            if isinstance(best_trend_kind, dict):
                print(
                    f"  best trend kind: {best_trend_kind.get('kind')} · "
                    f"{_trend_text(best_trend_kind.get('trend', 0.0))} (recent "
                    f"{int(round(best_trend_kind.get('recent_rate', 0.0) * 100))}% vs overall "
                    f"{int(round(best_trend_kind.get('rate', 0.0) * 100))}%)"
                )
            worst_trend_kind = summary.get("worst_trend_kind")
            if isinstance(worst_trend_kind, dict):
                print(
                    f"  worst trend kind: {worst_trend_kind.get('kind')} · "
                    f"{_trend_text(worst_trend_kind.get('trend', 0.0))} (recent "
                    f"{int(round(worst_trend_kind.get('recent_rate', 0.0) * 100))}% vs overall "
                    f"{int(round(worst_trend_kind.get('rate', 0.0) * 100))}%)"
                )
            slowest_scope = summary.get("slowest_scope")
            if isinstance(slowest_scope, dict):
                print(
                    f"  slowest scope: {slowest_scope.get('kind')} "
                    f"[{slowest_scope.get('context')}] · "
                    f"avg {float(slowest_scope.get('avg_seconds', 0.0)):.2f}s"
                )
            fastest_scope = summary.get("fastest_scope")
            if isinstance(fastest_scope, dict):
                print(
                    f"  fastest scope: {fastest_scope.get('kind')} "
                    f"[{fastest_scope.get('context')}] · "
                    f"avg {float(fastest_scope.get('avg_seconds', 0.0)):.2f}s"
                )
            best_scope = summary.get("best_scope")
            if isinstance(best_scope, dict):
                print(
                    f"  best scope: {best_scope.get('kind')} [{best_scope.get('context')}] · "
                    f"rate {int(round(best_scope.get('rate', 0.0) * 100))}% "
                    f"({best_scope.get('wins', 0)}/{best_scope.get('tries', 0)})"
                )
            worst_scope = summary.get("worst_scope")
            if isinstance(worst_scope, dict):
                print(
                    f"  worst scope: {worst_scope.get('kind')} [{worst_scope.get('context')}] · "
                    f"rate {int(round(worst_scope.get('rate', 0.0) * 100))}% "
                    f"({worst_scope.get('wins', 0)}/{worst_scope.get('tries', 0)})"
                )
            best_trend_scope = summary.get("best_trend_scope")
            if isinstance(best_trend_scope, dict):
                print(
                    f"  best trend scope: {best_trend_scope.get('kind')} "
                    f"[{best_trend_scope.get('context')}] · "
                    f"{_trend_text(best_trend_scope.get('trend', 0.0))} (recent "
                    f"{int(round(best_trend_scope.get('recent_rate', 0.0) * 100))}% vs overall "
                    f"{int(round(best_trend_scope.get('rate', 0.0) * 100))}%)"
                )
            worst_trend_scope = summary.get("worst_trend_scope")
            if isinstance(worst_trend_scope, dict):
                print(
                    f"  worst trend scope: {worst_trend_scope.get('kind')} "
                    f"[{worst_trend_scope.get('context')}] · "
                    f"{_trend_text(worst_trend_scope.get('trend', 0.0))} (recent "
                    f"{int(round(worst_trend_scope.get('recent_rate', 0.0) * 100))}% vs overall "
                    f"{int(round(worst_trend_scope.get('rate', 0.0) * 100))}%)"
                )
            best_recent = summary.get("best_recent_kind")
            if isinstance(best_recent, dict):
                print(
                    f"  best recent kind: {best_recent.get('kind')} · "
                    f"recent rate {int(round(best_recent.get('recent_rate', 0.0) * 100))}% "
                    f"({best_recent.get('recent_wins', 0)}/{best_recent.get('recent_tries', 0)})"
                )
            worst_recent = summary.get("worst_recent_kind")
            if isinstance(worst_recent, dict):
                print(
                    f"  worst recent kind: {worst_recent.get('kind')} · "
                    f"recent rate {int(round(worst_recent.get('recent_rate', 0.0) * 100))}% "
                    f"({worst_recent.get('recent_wins', 0)}/{worst_recent.get('recent_tries', 0)})"
                )
            best_scope = summary.get("best_recent_scope")
            if isinstance(best_scope, dict):
                print(
                    f"  best recent scope: {best_scope.get('kind')} [{best_scope.get('context')}] · "
                    f"recent rate {int(round(best_scope.get('recent_rate', 0.0) * 100))}% "
                    f"({best_scope.get('recent_wins', 0)}/{best_scope.get('recent_tries', 0)})"
                )
            worst_scope = summary.get("worst_recent_scope")
            if isinstance(worst_scope, dict):
                print(
                    f"  worst recent scope: {worst_scope.get('kind')} [{worst_scope.get('context')}] · "
                    f"recent rate {int(round(worst_scope.get('recent_rate', 0.0) * 100))}% "
                    f"({worst_scope.get('recent_wins', 0)}/{worst_scope.get('recent_tries', 0)})"
                )
            slowest_recent = summary.get("slowest_recent_kind")
            if isinstance(slowest_recent, dict):
                print(
                    f"  slowest recent kind: {slowest_recent.get('kind')} · "
                    f"recent avg {float(slowest_recent.get('recent_avg_seconds', 0.0)):.2f}s"
                )
            fastest_recent = summary.get("fastest_recent_kind")
            if isinstance(fastest_recent, dict):
                print(
                    f"  fastest recent kind: {fastest_recent.get('kind')} · "
                    f"recent avg {float(fastest_recent.get('recent_avg_seconds', 0.0)):.2f}s"
                )
            slowest_recent_scope = summary.get("slowest_recent_scope")
            if isinstance(slowest_recent_scope, dict):
                print(
                    f"  slowest recent scope: {slowest_recent_scope.get('kind')} "
                    f"[{slowest_recent_scope.get('context')}] · "
                    f"recent avg {float(slowest_recent_scope.get('recent_avg_seconds', 0.0)):.2f}s"
                )
            fastest_recent_scope = summary.get("fastest_recent_scope")
            if isinstance(fastest_recent_scope, dict):
                print(
                    f"  fastest recent scope: {fastest_recent_scope.get('kind')} "
                    f"[{fastest_recent_scope.get('context')}] · "
                    f"recent avg {float(fastest_recent_scope.get('recent_avg_seconds', 0.0)):.2f}s"
                )
            print(
                f"  confidence: {int(round(summary.get('confidence', 0.0) * 100))}% "
                f"({summary.get('tries', 0)} tries)"
            )
            print(
                f"  explore confidence: {int(round(summary.get('explore_confidence', 0.0) * 100))}% "
                f"({summary.get('effective_tries', 0.0):.1f} weighted tries)"
            )
            trend_margin = summary.get("explore_margin_trend", 0.0)
            trend_margin_text = (
                f" + trend {trend_margin:.4f}" if isinstance(trend_margin, (int, float)) and trend_margin > 0 else ""
            )
            print(
                f"  explore margin: {summary.get('explore_margin', 0.0):.4f} "
                f"(base {summary.get('explore_margin_base', 0.0):.4f} + "
                f"uncertainty {summary.get('explore_margin_uncertainty', 0.0):.4f}{trend_margin_text})"
            )
            health = summary.get("health") or {}
            if health.get("detail"):
                print(f"  memory: {health.get('detail')}")
            explored = summary.get("explored") or {}
            if explored.get("tries"):
                print(
                    f"  explored: {explored.get('wins', 0)} wins, {explored.get('tries', 0)} tries · "
                    f"rate {int(round(explored.get('rate', 0.0) * 100))}%"
                )
            recent = summary.get("recent") or {}
            if recent.get("tries"):
                outcomes = summary.get("recent_outcomes") or ""
                outcome_text = f" · outcomes {outcomes}" if outcomes else ""
                print(
                    f"  recent: {recent.get('wins', 0)}/{recent.get('tries', 0)} wins · "
                    f"rate {int(round(recent.get('rate', 0.0) * 100))}% (last {recent.get('tries', 0)})"
                    + outcome_text
                )
            trend = summary.get("trend")
            if isinstance(trend, (int, float)):
                print(
                    f"  trend: {_trend_text(trend)} (recent "
                    f"{int(round(recent.get('rate', 0.0) * 100))}% vs overall "
                    f"{int(round(summary.get('hit_rate', 0.0) * 100))}%)"
                )
            if summary.get("noop_wins"):
                print(f"  no-op wins: {summary.get('noop_wins', 0)}")
            if summary["per_kind"]:
                print("  kinds:")
                for kind in sorted(
                    summary["per_kind"],
                    key=lambda name: (-summary["per_kind"][name].get("tries", 0), name),
                ):
                    stats = summary["per_kind"][kind]
                    avg_seconds = stats.get("avg_seconds")
                    avg_text = (
                        f" · avg {avg_seconds:.2f}s" if isinstance(avg_seconds, (int, float)) else ""
                    )
                    recent_avg_seconds = stats.get("recent_avg_seconds")
                    recent_avg_text = (
                        f" · recent avg {recent_avg_seconds:.2f}s"
                        if isinstance(recent_avg_seconds, (int, float))
                        else ""
                    )
                    noop = stats.get("noop_wins") or 0
                    noop_text = f" · no-op wins {noop}" if noop else ""
                    recent_rate = stats.get("recent_rate")
                    recent_rate_text = (
                        f" · recent rate {int(round(recent_rate * 100))}% "
                        f"({stats.get('recent_wins', 0)}/{stats.get('recent_tries', 0)})"
                        if isinstance(recent_rate, (int, float))
                        else ""
                    )
                    print(
                        f"    {kind}: {stats.get('wins', 0)} wins, "
                        f"{stats.get('losses', 0)} losses, {stats.get('tries', 0)} tries · "
                        f"rate {int(round(stats.get('rate', 0.0) * 100))}% · "
                        f"confidence {int(round(stats.get('confidence', 0.0) * 100))}% · "
                        f"recent confidence {int(round(stats.get('recent_confidence', 0.0) * 100))}% "
                        f"({stats.get('effective_tries', 0.0):.1f} weighted tries) · "
                        f"streak {stats.get('streak', 0)} · "
                        f"recent {stats.get('recent') or '-'}{recent_rate_text}{noop_text}{avg_text}{recent_avg_text}"
                    )
                    for context in sorted(
                        (summary.get("contexts") or {}).get(kind, {}),
                        key=lambda name: (
                            -((summary.get("contexts") or {}).get(kind, {}).get(name) or {}).get("tries", 0),
                            name,
                        ),
                    ):
                        ctx = summary["contexts"][kind][context]
                        avg_seconds = ctx.get("avg_seconds")
                        avg_text = (
                            f" · avg {avg_seconds:.2f}s"
                            if isinstance(avg_seconds, (int, float))
                            else ""
                        )
                        recent_avg_seconds = ctx.get("recent_avg_seconds")
                        recent_avg_text = (
                            f" · recent avg {recent_avg_seconds:.2f}s"
                            if isinstance(recent_avg_seconds, (int, float))
                            else ""
                        )
                        noop = ctx.get("noop_wins") or 0
                        noop_text = f" · no-op wins {noop}" if noop else ""
                        recent_rate = ctx.get("recent_rate")
                        recent_rate_text = (
                            f" · recent rate {int(round(recent_rate * 100))}% "
                            f"({ctx.get('recent_wins', 0)}/{ctx.get('recent_tries', 0)})"
                            if isinstance(recent_rate, (int, float))
                            else ""
                        )
                        print(
                            f"      [{context}] {ctx.get('wins', 0)} wins, "
                            f"{ctx.get('losses', 0)} losses, {ctx.get('tries', 0)} tries · "
                            f"rate {int(round(ctx.get('rate', 0.0) * 100))}% · "
                            f"confidence {int(round(ctx.get('confidence', 0.0) * 100))}% · "
                            f"recent confidence {int(round(ctx.get('recent_confidence', 0.0) * 100))}% "
                            f"({ctx.get('effective_tries', 0.0):.1f} weighted tries) · "
                            f"streak {ctx.get('streak', 0)} · "
                            f"recent {ctx.get('recent') or '-'}{recent_rate_text}{noop_text}{avg_text}{recent_avg_text}"
                        )
            if summary["blocked"]:
                print("  blocked:")
                for item in summary["blocked"]:
                    state = "active" if item.get("active") else "expired"
                    line = (
                        f"    {item.get('kind')} [{item.get('context')}]: "
                        f"{item.get('failures', 0)} failures since {item.get('since', '')}"
                    )
                    if item.get("until"):
                        line += f" · cooldown until {item.get('until')} ({state})"
                    if item.get("active") and item.get("cooldown_left"):
                        line += f" · retry in {_cooldown_text(item.get('cooldown_left'))}"
                    print(line)
            observation = summary.get("last_observation")
            if isinstance(observation, dict):
                if isinstance(observation.get("checks_total"), int) and not isinstance(
                    observation.get("checks_total"), bool
                ):
                    checks_text = f"{observation.get('checks_ok')}/{observation.get('checks_total')} checks ok"
                else:
                    checks_text = f"{observation.get('checks_ok')} checks ok"
                print(
                    f"  last observation: {observation.get('timestamp')} · "
                    f"version {observation.get('version')} · {checks_text}"
                )
                failed = observation.get("checks_failed")
                if isinstance(failed, list) and failed:
                    print("    failed: " + ", ".join(str(name) for name in failed))
        return 0

    result = reset_memory(options)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        if result["archived"]:
            print("Archived memory to " + result["archived"])
        else:
            print("No memory to archive.")
        print("Started fresh memory at " + result["memory"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
