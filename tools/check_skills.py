#!/usr/bin/env python3
"""Check, fix and report on every SKILL.md in the library."""

import argparse
import collections
import csv
import datetime
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skill_meta import map_skills, parse_front_matter, read_front_matter_with_body  # noqa: E402

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RISKS = ("low", "medium", "high", "critical")
RISK_WORDS = {"safe": "low", "none": "low"}
QUOTES = ("'", '"')
FIX_NAME = "name from folder"
FIX_DESCRIPTION = "description one line"
FIX_RISK = "risk case"
FIX_LIST = "list from text"
LIST_KEYS = ("tags", "tools")
SIZE_BUCKETS = (
    ("under 1 KB", 1024),
    ("1-4 KB", 4096),
    ("4-16 KB", 16384),
    ("16-64 KB", 65536),
    ("64 KB and up", None),
)
LARGEST_SKILL_LIMIT = 20
DESCRIPTION_SHORT_CHARS = 30
DESCRIPTION_MEDIUM_CHARS = 80
DESCRIPTION_LONG_CHARS = 160
DESCRIPTION_SHORTEST_LIMIT = 20
WARNING_SKILLS_LIMIT = 20
RISKY_WARNING_SKILLS_LIMIT = 20
TAG_PAIR_LIMIT = 50
TOOL_PAIR_LIMIT = 50
CSV_HEADER = ["level", "kind", "count"]


def is_date(value):
    """Return True when value looks like a real YYYY-MM-DD date."""
    if len(value) != 10 or value[4] != "-" or value[7] != "-":
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def size_bucket(size):
    """Return the size group label for one SKILL.md file size."""
    for label, limit in SIZE_BUCKETS:
        if limit is None or size < limit:
            return label
    return SIZE_BUCKETS[-1][0]


def check_skill(folder, fields, multiline, fm_error):
    """Return (errors, warnings) for one parsed skill."""
    errors = []
    warnings = []
    if fm_error:
        errors.append(fm_error)
        return errors, warnings

    name = fields.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append("missing name")
    elif name != folder:
        errors.append("name does not match folder")

    description = fields.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append("missing description")
    elif "description" in multiline:
        errors.append("description is not one line")

    risk = fields.get("risk")
    if not isinstance(risk, str) or not risk.strip():
        warnings.append("missing risk")
    else:
        risk_lower = risk.strip().lower()
        if risk_lower not in RISKS:
            errors.append("risk is not low, medium, high or critical")
        elif risk != risk_lower:
            warnings.append("risk is not lowercase")

    date_added = fields.get("date_added")
    if not isinstance(date_added, str) or not date_added.strip():
        warnings.append("missing date_added")
    elif not is_date(date_added.strip()):
        errors.append("date_added is not a date")

    for key in ("tags", "tools"):
        if key not in fields:
            warnings.append("missing " + key)
            continue
        value = fields[key]
        if isinstance(value, list):
            if not value:
                warnings.append(key + " list is empty")
        elif isinstance(value, str) and not value.strip():
            warnings.append(key + " list is empty")
        else:
            errors.append(key + " is not a list")

    return errors, warnings


def needs_name_fix(folder, fields):
    """Return True when name is missing or does not match the folder."""
    name = fields.get("name")
    return not isinstance(name, str) or not name.strip() or name != folder


def needs_description_fix(fields, multiline):
    """Return True when description is there but spans many lines."""
    description = fields.get("description")
    return (
        isinstance(description, str)
        and bool(description.strip())
        and "description" in multiline
    )


def needs_risk_fix(fields):
    """Return True when risk is valid but not in lowercase."""
    risk = fields.get("risk")
    if not isinstance(risk, str) or not risk.strip():
        return False
    return risk.strip().lower() in RISKS and risk != risk.strip().lower()


def risk_word_fix(fields):
    """Return (old word, new word) for a risk word that means low, or None."""
    risk = fields.get("risk")
    if not isinstance(risk, str):
        return None
    word = risk.strip().lower()
    target = RISK_WORDS.get(word)
    if not target:
        return None
    return word, target


def split_list_text(value):
    """Split a one-line tags or tools text value into list items."""
    text = value.strip()
    if not text:
        return []
    if text.startswith("- "):
        parts = text[2:].split(" - ")
    else:
        parts = text.split(",")
    items = []
    for part in parts:
        item = part.strip()
        if len(item) >= 2 and item[0] == item[-1] and item[0] in QUOTES:
            item = item[1:-1].strip()
        if item:
            items.append(item)
    return items


def list_fixes_for(fields):
    """Return {key: items} for tags or tools stored as plain text."""
    fixes = {}
    for key in LIST_KEYS:
        value = fields.get(key)
        if isinstance(value, str) and value.strip():
            items = split_list_text(value)
            if items:
                fixes[key] = items
    return fixes


def fix_kinds_for(folder, fields, multiline):
    """Return the list of safe fixes that apply to one skill."""
    kinds = []
    if needs_name_fix(folder, fields):
        kinds.append(FIX_NAME)
    if needs_description_fix(fields, multiline):
        kinds.append(FIX_DESCRIPTION)
    if needs_risk_fix(fields):
        kinds.append(FIX_RISK)
    if list_fixes_for(fields):
        kinds.append(FIX_LIST)
    return kinds


def looks_numeric(value):
    """Return True when a value would read as a number in YAML."""
    try:
        float(value)
    except ValueError:
        return False
    return True


def format_scalar(value):
    """Return a value as a safe one-line front matter value."""
    if not value:
        return "''"
    lower = value.lower()
    needs_quote = (
        value[0] in "-?:,[]{}#&*!|>'\"%@`~="
        or ": " in value
        or value.endswith(":")
        or " #" in value
        or "\t" in value
        or value != value.strip()
        or lower in ("true", "false", "null", "~", "yes", "no", "on", "off")
        or looks_numeric(value)
    )
    if not needs_quote:
        return value
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return '"' + escaped + '"'


def clean_description(value, raw_value):
    """Collapse a description to one line and drop YAML quote wrappers."""
    clean = " ".join(value.split())
    if raw_value == "" and len(clean) >= 2 and clean[0] == clean[-1] and clean[0] in QUOTES:
        quote = clean[0]
        inner = clean[1:-1]
        if quote == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        else:
            inner = inner.replace("''", "'")
        clean = " ".join(inner.split())
    return clean


def split_eol(line):
    """Split one line into its text and its line ending."""
    if line.endswith("\r\n"):
        return line[:-2], "\r\n"
    if line.endswith("\n"):
        return line[:-1], "\n"
    if line.endswith("\r"):
        return line[:-1], "\r"
    return line, ""


def front_matter_end(lines):
    """Return the index of the closing --- line, or None."""
    if not lines or split_eol(lines[0])[0].strip() != "---":
        return None
    for index in range(1, len(lines)):
        if split_eol(lines[index])[0].strip() == "---":
            return index
    return None


def find_key_lines(lines, end, key):
    """Return (index, value, eol) for top-level front matter keys."""
    found = []
    for index in range(1, end):
        content, eol = split_eol(lines[index])
        if not content or content[0] in " \t" or content.startswith("-"):
            continue
        if ":" not in content:
            continue
        name, value = content.split(":", 1)
        if name.strip() == key:
            found.append((index, value.strip(), eol))
    return found


def span_drops(lines, start, end):
    """Return indices of value lines that belong to the key at start."""
    drops = []
    index = start + 1
    while index < end:
        content, _ = split_eol(lines[index])
        stripped = content.strip()
        if not stripped:
            index += 1
            continue
        if content.startswith("#"):
            index += 1
            continue
        if content[0] in " \t" or stripped == "-" or stripped.startswith("- "):
            drops.append(index)
            index += 1
            continue
        break
    return drops


def plan_fixes(text, folder, fields, kinds):
    """Build the fixed text for one skill.

    Returns (new_text, applied) or (None, []) when nothing can be fixed.
    """
    bom = "\ufeff" if text.startswith("\ufeff") else ""
    body = text[len(bom):]
    lines = body.splitlines(keepends=True)
    end = front_matter_end(lines)
    if end is None:
        return None, []

    opening_eol = split_eol(lines[0])[1] or "\n"
    replace = {}
    drop = set()
    insert_after = {}
    applied = []

    if FIX_NAME in kinds:
        keys = find_key_lines(lines, end, "name")
        value = "name: " + format_scalar(folder)
        if keys:
            first_index, _, eol = keys[0]
            replace[first_index] = value + (eol or opening_eol)
            drop.update(span_drops(lines, first_index, end))
            for extra_index, _, _ in keys[1:]:
                drop.add(extra_index)
                drop.update(span_drops(lines, extra_index, end))
        else:
            insert_after.setdefault(0, []).append(value + opening_eol)
        applied.append(FIX_NAME)

    if FIX_DESCRIPTION in kinds:
        keys = find_key_lines(lines, end, "description")
        if keys:
            index, raw_value, eol = keys[0]
            clean = clean_description(fields.get("description", ""), raw_value)
            if clean:
                replace[index] = "description: " + format_scalar(clean) + (eol or opening_eol)
                drop.update(span_drops(lines, index, end))
                applied.append(FIX_DESCRIPTION)

    if FIX_RISK in kinds:
        keys = find_key_lines(lines, end, "risk")
        if keys:
            index, _, eol = keys[0]
            new_risk = fields.get("risk", "").strip().lower()
            replace[index] = "risk: " + new_risk + (eol or opening_eol)
            drop.update(span_drops(lines, index, end))
            applied.append(FIX_RISK)

    if FIX_LIST in kinds:
        list_fixes = list_fixes_for(fields)
        list_applied = False
        for key in LIST_KEYS:
            if key not in list_fixes:
                continue
            keys = find_key_lines(lines, end, key)
            if not keys:
                continue
            index, _, eol = keys[0]
            newline = eol or opening_eol
            replace[index] = key + ":" + newline
            drop.update(span_drops(lines, index, end))
            insert_after.setdefault(index, []).extend(
                "- " + format_scalar(item) + newline for item in list_fixes[key]
            )
            for extra_index, _, _ in keys[1:]:
                drop.add(extra_index)
                drop.update(span_drops(lines, extra_index, end))
            list_applied = True
        if list_applied:
            applied.append(FIX_LIST)

    if not applied:
        return None, []

    out = []
    for index, line in enumerate(lines):
        if index in replace:
            out.append(replace[index])
        elif index not in drop:
            out.append(line)
        if index in insert_after:
            out.extend(insert_after[index])
    return bom + "".join(out), applied


def plan_risk_word(text, folder, fields):
    """Build the fixed text for a risk word that means low.

    Returns (new_text, (old word, new word)) or (None, None) when there is
    nothing to change. The rest of the file stays the same.
    """
    fix = risk_word_fix(fields)
    if not fix:
        return None, None
    bom = "\ufeff" if text.startswith("\ufeff") else ""
    body = text[len(bom):]
    lines = body.splitlines(keepends=True)
    end = front_matter_end(lines)
    if end is None:
        return None, None
    opening_eol = split_eol(lines[0])[1] or "\n"
    keys = find_key_lines(lines, end, "risk")
    if not keys:
        return None, None
    first_index, _, eol = keys[0]
    replace = {first_index: "risk: " + fix[1] + (eol or opening_eol)}
    drop = set()
    drop.update(span_drops(lines, first_index, end))
    for extra_index, _, _ in keys[1:]:
        drop.add(extra_index)
        drop.update(span_drops(lines, extra_index, end))
    out = []
    for index, line in enumerate(lines):
        if index in replace:
            out.append(replace[index])
        elif index not in drop:
            out.append(line)
    return bom + "".join(out), fix


def verify_fix(new_text, folder, old_errors, old_warnings, kinds, old_fields=None):
    """Check that a fix removes issues and does not add new ones."""
    fields, multiline, fm_error = parse_front_matter(new_text)
    if fm_error:
        return False
    errors, warnings = check_skill(folder, fields, multiline, fm_error)
    if not set(errors).issubset(set(old_errors)):
        return False
    if not set(warnings).issubset(set(old_warnings)):
        return False
    if FIX_NAME in kinds and fields.get("name") != folder:
        return False
    if FIX_DESCRIPTION in kinds:
        description = fields.get("description")
        if not isinstance(description, str) or not description.strip():
            return False
        if "description" in multiline:
            return False
    if FIX_RISK in kinds:
        risk = fields.get("risk")
        if not isinstance(risk, str) or risk != risk.strip().lower():
            return False
    if FIX_LIST in kinds and old_fields is not None:
        for key in LIST_KEYS:
            old_value = old_fields.get(key)
            if isinstance(old_value, str) and old_value.strip():
                value = fields.get(key)
                if not isinstance(value, list) or not value:
                    return False
    return True


def read_skill_text(path):
    """Read a full SKILL.md file as text, or None on error."""
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def write_fix(path, new_text):
    """Write fixed text to a temp file and swap it in."""
    tmp = path + ".fix.tmp"
    try:
        with open(tmp, "wb") as handle:
            handle.write(new_text.encode("utf-8"))
        os.replace(tmp, path)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def risk_bucket(fields, fm_error):
    """Return the risk bucket for one skill: a risk value, missing, invalid or no front matter."""
    if fm_error:
        return "no front matter"
    risk = fields.get("risk")
    if not isinstance(risk, str) or not risk.strip():
        return "missing"
    value = risk.strip().lower()
    if value in RISKS:
        return value
    return "invalid"


def short_description(fields):
    """Return the description of one skill on one line."""
    description = fields.get("description")
    if not isinstance(description, str):
        return ""
    return " ".join(description.split())


def skill_list(fields, key):
    """Return the unique lowercase items of one list field as a sorted list."""
    values = fields.get(key)
    if not isinstance(values, list):
        return []
    seen = set()
    for item in values:
        if not isinstance(item, str):
            continue
        value = " ".join(item.strip().lower().split())
        if value:
            seen.add(value)
    return sorted(seen)


def skill_tags(fields):
    """Return the unique lowercase tags of one skill as a sorted list."""
    return skill_list(fields, "tags")


def skill_tools(fields):
    """Return the unique lowercase tools of one skill as a sorted list."""
    return skill_list(fields, "tools")


def skill_field_text(fields, key):
    """Return one text field with spaces cleaned, or an empty string."""
    value = fields.get(key)
    if not isinstance(value, str):
        return ""
    return " ".join(value.strip().split())


def check_one(item, fix=False, dry_run=False):
    """Check one skill folder and return (folder, errors, warnings, fixes, before, risk_word, risk, description, tags, tools, body_ok, source, author, date, date_state, size, name_ok).

    errors and warnings are the state after a fix. before is the pair of
    (errors, warnings) before the fix, so one pass reports both. risk_word
    is (old word, new word) when the risk word means low, else None. risk
    is the risk bucket after the fix, description is its one-line text,
    tags is its list of unique lowercase tags, tools is its list of unique
    lowercase tools, body_ok says whether the file has body text after the
    front matter, source and author are its cleaned text fields, date is
    the valid date_added value or an empty string, date_state is valid,
    missing, invalid or no front matter, size is the SKILL.md file size
    in bytes or None when the file is missing, and name_ok says whether
    the name field matches the folder.
    """
    folder, path = item
    try:
        size = os.path.getsize(path)
    except OSError:
        size = None
    parsed = read_front_matter_with_body(path)
    if parsed is None:
        if os.path.isfile(path):
            errors = ["cannot read SKILL.md"]
        else:
            errors = ["missing SKILL.md"]
        return folder, errors, [], [], (list(errors), []), None, "no front matter", "", [], [], None, "", "", "", "no front matter", size, False
    fields, multiline, fm_error, body_ok = parsed
    errors, warnings = check_skill(folder, fields, multiline, fm_error)
    before_errors = list(errors)
    before_warnings = list(warnings)
    fixes = []
    if fix and not fm_error:
        kinds = fix_kinds_for(folder, fields, multiline)
        if kinds:
            text = read_skill_text(path)
            if text is not None:
                new_text, applied = plan_fixes(text, folder, fields, kinds)
                if new_text is not None and applied and verify_fix(
                    new_text, folder, errors, warnings, applied, fields
                ):
                    if not dry_run:
                        try:
                            write_fix(path, new_text)
                        except OSError:
                            applied = []
                    if applied:
                        fixes = applied
                        new_fields, new_multiline, new_error = parse_front_matter(new_text)
                        errors, warnings = check_skill(folder, new_fields, new_multiline, new_error)
                        fields = new_fields
    risk_word = None if fm_error else risk_word_fix(fields)
    risk_value = risk_bucket(fields, fm_error)
    description = short_description(fields) if not fm_error else ""
    tags = skill_tags(fields)
    tools = skill_tools(fields)
    if fm_error:
        body_ok = None
        source = ""
        author = ""
        date_value = ""
        date_state = "no front matter"
        name_ok = False
    else:
        source = skill_field_text(fields, "source")
        author = skill_field_text(fields, "author")
        raw_date = fields.get("date_added")
        if not isinstance(raw_date, str) or not raw_date.strip():
            date_value = ""
            date_state = "missing"
        elif is_date(raw_date.strip()):
            date_value = raw_date.strip()
            date_state = "valid"
        else:
            date_value = ""
            date_state = "invalid"
        name_value = fields.get("name")
        name_ok = isinstance(name_value, str) and bool(name_value.strip()) and name_value == folder
    return folder, errors, warnings, fixes, (before_errors, before_warnings), risk_word, risk_value, description, tags, tools, body_ok, source, author, date_value, date_state, size, name_ok


def check_root(root, fix=False, dry_run=False):
    """Check every skill under root and return a result dict."""
    started = time.perf_counter()
    total = 0
    clean = 0
    with_errors = 0
    with_warnings = 0
    error_total = 0
    warning_total = 0
    error_kinds = collections.Counter()
    warning_kinds = collections.Counter()
    error_samples = []
    warning_samples = []
    fix_kinds = collections.Counter()
    fix_samples = []
    fixed = 0
    fix_total = 0
    clean_before = 0
    with_errors_before = 0
    with_warnings_before = 0
    errors_before_total = 0
    warnings_before_total = 0
    error_kinds_before = collections.Counter()
    warning_kinds_before = collections.Counter()
    before_error_samples = []
    risk_word_skills = 0
    risk_word_kinds = collections.Counter()
    risk_counts = collections.Counter()
    risk_warning_counts = collections.Counter()
    risk_items = []
    description_groups = {}
    tag_counts = collections.Counter()
    tag_risky_counts = collections.Counter()
    tag_warning_counts = collections.Counter()
    tag_clean_counts = collections.Counter()
    tag_pair_counts = collections.Counter()
    tag_pair_clean_counts = collections.Counter()
    tag_pair_warning_counts = collections.Counter()
    tagged_skills = 0
    risky_tagged_skills = 0
    warning_tagged_skills = 0
    clean_tagged_skills = 0
    untagged_skills = 0
    tool_counts = collections.Counter()
    tool_risky_counts = collections.Counter()
    tool_warning_counts = collections.Counter()
    tool_clean_counts = collections.Counter()
    tool_pair_counts = collections.Counter()
    tool_pair_clean_counts = collections.Counter()
    tool_pair_warning_counts = collections.Counter()
    tooled_skills = 0
    risky_tooled_skills = 0
    warning_tooled_skills = 0
    clean_tooled_skills = 0
    untooled_skills = 0
    empty_body_skills = []
    source_counts = collections.Counter()
    source_risky_counts = collections.Counter()
    source_warning_counts = collections.Counter()
    source_risky_warning_counts = collections.Counter()
    source_clean_counts = collections.Counter()
    sourced_skills = 0
    warning_sourced_skills = 0
    risky_warning_sourced_skills = 0
    clean_sourced_skills = 0
    unsourced_skills = 0
    author_counts = collections.Counter()
    author_risky_counts = collections.Counter()
    author_warning_counts = collections.Counter()
    author_risky_warning_counts = collections.Counter()
    author_clean_counts = collections.Counter()
    authored_skills = 0
    risky_authored_skills = 0
    warning_authored_skills = 0
    risky_warning_authored_skills = 0
    clean_authored_skills = 0
    unauthored_skills = 0
    date_counts = collections.Counter()
    date_risky_counts = collections.Counter()
    date_warning_counts = collections.Counter()
    date_clean_counts = collections.Counter()
    date_risky_warning_counts = collections.Counter()
    year_counts = collections.Counter()
    dated_skills = 0
    risky_dated_skills = 0
    warning_dated_skills = 0
    risky_warning_dated_skills = 0
    clean_dated_skills = 0
    undated_skills = 0
    date_missing_skills = 0
    date_invalid_skills = 0
    date_no_front_matter = 0
    size_counts = collections.Counter()
    size_clean_counts = collections.Counter()
    size_risky_counts = collections.Counter()
    size_warning_counts = collections.Counter()
    sized_skills = 0
    clean_sized_skills = 0
    risky_sized_skills = 0
    warning_sized_skills = 0
    total_bytes = 0
    largest = []
    named_skills = 0
    described_skills = 0
    clean_described_skills = 0
    warning_described_skills = 0
    description_length_counts = collections.Counter()
    description_length_clean_counts = collections.Counter()
    description_length_warning_counts = collections.Counter()
    shortest_descriptions = []
    warning_skill_buckets = collections.Counter()
    warning_pair_counts = collections.Counter()
    most_warning_skills = []
    risky_warning_skills = []

    def worker(item):
        return check_one(item, fix, dry_run)

    for folder, errors, warnings, fixes, before, risk_word, risk_value, description, tags, tools, body_ok, source, author, date_value, date_state, size, name_ok in map_skills(root, worker):
        before_errors, before_warnings = before
        total += 1
        risk_counts[risk_value] += 1
        if before_warnings:
            risk_warning_counts[risk_value] += 1
        warning_names = sorted(set(before_warnings))
        if len(warning_names) >= 2:
            for i in range(len(warning_names)):
                for j in range(i + 1, len(warning_names)):
                    warning_pair_counts[warning_names[i] + " + " + warning_names[j]] += 1
        if risk_value in ("high", "critical"):
            risk_items.append((folder, risk_value, description[:120]))
        if description:
            description_groups.setdefault(description, []).append((folder, risk_value))
        if tags:
            tagged_skills += 1
            risky_skill = risk_value in ("high", "critical")
            warning_skill = bool(before_warnings)
            clean_skill = not before_errors and not before_warnings
            if risky_skill:
                risky_tagged_skills += 1
            if warning_skill:
                warning_tagged_skills += 1
            if clean_skill:
                clean_tagged_skills += 1
            for tag in tags:
                tag_counts[tag] += 1
                if risky_skill:
                    tag_risky_counts[tag] += 1
                if warning_skill:
                    tag_warning_counts[tag] += 1
                if clean_skill:
                    tag_clean_counts[tag] += 1
            if len(tags) >= 2:
                for i in range(len(tags)):
                    for j in range(i + 1, len(tags)):
                        pair_name = tags[i] + " + " + tags[j]
                        tag_pair_counts[pair_name] += 1
                        if clean_skill:
                            tag_pair_clean_counts[pair_name] += 1
                        if warning_skill:
                            tag_pair_warning_counts[pair_name] += 1
        else:
            untagged_skills += 1
        if tools:
            tooled_skills += 1
            warning_skill = bool(before_warnings)
            clean_skill = not before_errors and not before_warnings
            if risk_value in ("high", "critical"):
                risky_tooled_skills += 1
            if warning_skill:
                warning_tooled_skills += 1
            if clean_skill:
                clean_tooled_skills += 1
            for tool in tools:
                tool_counts[tool] += 1
                if risk_value in ("high", "critical"):
                    tool_risky_counts[tool] += 1
                if warning_skill:
                    tool_warning_counts[tool] += 1
                if clean_skill:
                    tool_clean_counts[tool] += 1
            if len(tools) >= 2:
                for i in range(len(tools)):
                    for j in range(i + 1, len(tools)):
                        pair_name = tools[i] + " + " + tools[j]
                        tool_pair_counts[pair_name] += 1
                        if clean_skill:
                            tool_pair_clean_counts[pair_name] += 1
                        if warning_skill:
                            tool_pair_warning_counts[pair_name] += 1
        else:
            untooled_skills += 1
        if body_ok is False:
            empty_body_skills.append(folder)
        if source:
            sourced_skills += 1
            source_counts[source] += 1
            warning_skill = bool(before_warnings)
            if warning_skill:
                warning_sourced_skills += 1
                source_warning_counts[source] += 1
                if risk_value in ("high", "critical"):
                    risky_warning_sourced_skills += 1
                    source_risky_warning_counts[source] += 1
            if not before_errors and not before_warnings:
                clean_sourced_skills += 1
                source_clean_counts[source] += 1
            if risk_value in ("high", "critical"):
                source_risky_counts[source] += 1
        else:
            unsourced_skills += 1
        if author:
            authored_skills += 1
            author_counts[author] += 1
            warning_skill = bool(before_warnings)
            clean_skill = not before_errors and not before_warnings
            if warning_skill:
                warning_authored_skills += 1
                author_warning_counts[author] += 1
                if risk_value in ("high", "critical"):
                    risky_warning_authored_skills += 1
                    author_risky_warning_counts[author] += 1
            if clean_skill:
                clean_authored_skills += 1
                author_clean_counts[author] += 1
            if risk_value in ("high", "critical"):
                risky_authored_skills += 1
                author_risky_counts[author] += 1
        else:
            unauthored_skills += 1
        if date_state == "valid":
            dated_skills += 1
            date_counts[date_value[:7]] += 1
            year_counts[date_value[:4]] += 1
            if risk_value in ("high", "critical"):
                risky_dated_skills += 1
                date_risky_counts[date_value[:7]] += 1
            if before_warnings:
                warning_dated_skills += 1
                date_warning_counts[date_value[:7]] += 1
            if risk_value in ("high", "critical") and before_warnings:
                risky_warning_dated_skills += 1
                date_risky_warning_counts[date_value[:7]] += 1
            if not before_errors and not before_warnings:
                clean_dated_skills += 1
                date_clean_counts[date_value[:7]] += 1
        else:
            undated_skills += 1
            if date_state == "missing":
                date_missing_skills += 1
            elif date_state == "invalid":
                date_invalid_skills += 1
            else:
                date_no_front_matter += 1
        if size is not None:
            safe_size = max(size, 0)
            sized_skills += 1
            total_bytes += safe_size
            size_counts[size_bucket(safe_size)] += 1
            if risk_value in ("high", "critical"):
                risky_sized_skills += 1
                size_risky_counts[size_bucket(safe_size)] += 1
            if not before_errors and not before_warnings:
                clean_sized_skills += 1
                size_clean_counts[size_bucket(safe_size)] += 1
            if before_warnings:
                warning_sized_skills += 1
                size_warning_counts[size_bucket(safe_size)] += 1
            largest.append((safe_size, folder))
        if name_ok:
            named_skills += 1
        if description:
            described_skills += 1
            length = len(description)
            if length < DESCRIPTION_SHORT_CHARS:
                length_group = "under_30"
            elif length < DESCRIPTION_MEDIUM_CHARS:
                length_group = "30_79"
            elif length < DESCRIPTION_LONG_CHARS:
                length_group = "80_159"
            else:
                length_group = "160_plus"
            description_length_counts[length_group] += 1
            if not before_errors and not before_warnings:
                clean_described_skills += 1
                description_length_clean_counts[length_group] += 1
            if before_warnings:
                warning_described_skills += 1
                description_length_warning_counts[length_group] += 1
            shortest_descriptions.append((length, folder, description[:120]))
        else:
            description_length_counts["missing"] += 1
        if risk_word:
            risk_word_skills += 1
            risk_word_kinds[risk_word[0]] += 1
        if fixes:
            fixed += 1
            fix_total += len(fixes)
            for kind in fixes:
                fix_kinds[kind] += 1
                fix_samples.append((folder, kind))
        if errors:
            with_errors += 1
            error_total += len(errors)
            for message in errors:
                error_kinds[message] += 1
                error_samples.append((folder, "error", message))
        if warnings:
            with_warnings += 1
            warning_total += len(warnings)
            for message in warnings:
                warning_kinds[message] += 1
                warning_samples.append((folder, "warning", message))
        warning_count = len(before_warnings)
        bucket = "0" if warning_count == 0 else str(warning_count) if warning_count <= 3 else "4_plus"
        warning_skill_buckets[bucket] += 1
        if warning_count:
            most_warning_skills.append((warning_count, folder, ", ".join(before_warnings)))
            if risk_value in ("high", "critical"):
                risky_warning_skills.append((warning_count, folder, risk_value, description[:120]))
        if not errors and not warnings:
            clean += 1
        if before_errors:
            with_errors_before += 1
            errors_before_total += len(before_errors)
            for message in before_errors:
                error_kinds_before[message] += 1
                before_error_samples.append((folder, message))
        if before_warnings:
            with_warnings_before += 1
            warnings_before_total += len(before_warnings)
            for message in before_warnings:
                warning_kinds_before[message] += 1
        if not before_errors and not before_warnings:
            clean_before += 1

    largest_skills = [
        [folder, size]
        for size, folder in sorted(largest, key=lambda item: (-item[0], item[1].lower()))[:LARGEST_SKILL_LIMIT]
    ]
    shortest_skills = [
        [folder, length, text]
        for length, folder, text in sorted(
            shortest_descriptions, key=lambda item: (item[0], item[1].lower())
        )[:DESCRIPTION_SHORTEST_LIMIT]
    ]
    most_warning_items = [
        [folder, count, text]
        for count, folder, text in sorted(
            most_warning_skills, key=lambda item: (-item[0], item[1].lower())
        )[:WARNING_SKILLS_LIMIT]
    ]
    risky_warning_total = len(risky_warning_skills)
    risky_warning_items = [
        [folder, risk, count, text]
        for count, folder, risk, text in sorted(
            risky_warning_skills, key=lambda item: (-item[0], item[1].lower())
        )[:RISKY_WARNING_SKILLS_LIMIT]
    ]

    tag_pair_total = len(tag_pair_counts)
    tag_pair_top = dict(
        sorted(tag_pair_counts.items(), key=lambda item: (-item[1], item[0]))[:TAG_PAIR_LIMIT]
    )
    tag_pair_clean_total = len(tag_pair_clean_counts)
    tag_pair_clean_top = dict(
        sorted(tag_pair_clean_counts.items(), key=lambda item: (-item[1], item[0]))[:TAG_PAIR_LIMIT]
    )
    tag_pair_warning_total = len(tag_pair_warning_counts)
    tag_pair_warning_top = dict(
        sorted(tag_pair_warning_counts.items(), key=lambda item: (-item[1], item[0]))[:TAG_PAIR_LIMIT]
    )

    tool_pair_total = len(tool_pair_counts)
    tool_pair_top = dict(
        sorted(tool_pair_counts.items(), key=lambda item: (-item[1], item[0]))[:TOOL_PAIR_LIMIT]
    )
    tool_pair_clean_total = len(tool_pair_clean_counts)
    tool_pair_clean_top = dict(
        sorted(tool_pair_clean_counts.items(), key=lambda item: (-item[1], item[0]))[:TOOL_PAIR_LIMIT]
    )
    tool_pair_warning_total = len(tool_pair_warning_counts)
    tool_pair_warning_top = dict(
        sorted(tool_pair_warning_counts.items(), key=lambda item: (-item[1], item[0]))[:TOOL_PAIR_LIMIT]
    )

    duplicate_descriptions = []
    for description in sorted(
        description_groups, key=lambda text: (-len(description_groups[text]), text.lower())
    ):
        entries = description_groups[description]
        if len(entries) > 1:
            duplicate_descriptions.append(
                {
                    "description": description,
                    "items": [
                        [folder, risk]
                        for folder, risk in sorted(entries, key=lambda item: item[0].lower())
                    ],
                }
            )

    return {
        "total": total,
        "clean": clean,
        "with_errors": with_errors,
        "with_warnings": with_warnings,
        "errors": error_total,
        "warnings": warning_total,
        "error_kinds": error_kinds,
        "warning_kinds": warning_kinds,
        "error_samples": error_samples,
        "warning_samples": warning_samples,
        "clean_before": clean_before,
        "with_errors_before": with_errors_before,
        "with_warnings_before": with_warnings_before,
        "errors_before": errors_before_total,
        "warnings_before": warnings_before_total,
        "error_kinds_before": error_kinds_before,
        "warning_kinds_before": warning_kinds_before,
        "before_error_samples": before_error_samples,
        "fixed": fixed,
        "fixes": fix_total,
        "fix_kinds": fix_kinds,
        "fix_samples": fix_samples,
        "risk_word_skills": risk_word_skills,
        "risk_word_kinds": risk_word_kinds,
        "risk_counts": risk_counts,
        "risk_warning_counts": risk_warning_counts,
        "risk_items": risk_items,
        "duplicate_descriptions": duplicate_descriptions,
        "tag_counts": tag_counts,
        "tag_risky_counts": tag_risky_counts,
        "tag_warning_counts": tag_warning_counts,
        "tag_clean_counts": tag_clean_counts,
        "tag_pair_counts": tag_pair_top,
        "tag_pair_total": tag_pair_total,
        "tag_pair_clean_counts": tag_pair_clean_top,
        "tag_pair_clean_total": tag_pair_clean_total,
        "tag_pair_warning_counts": tag_pair_warning_top,
        "tag_pair_warning_total": tag_pair_warning_total,
        "tagged_skills": tagged_skills,
        "risky_tagged_skills": risky_tagged_skills,
        "warning_tagged_skills": warning_tagged_skills,
        "clean_tagged_skills": clean_tagged_skills,
        "untagged_skills": untagged_skills,
        "tool_counts": tool_counts,
        "tool_risky_counts": tool_risky_counts,
        "tool_warning_counts": tool_warning_counts,
        "tool_clean_counts": tool_clean_counts,
        "tooled_skills": tooled_skills,
        "risky_tooled_skills": risky_tooled_skills,
        "warning_tooled_skills": warning_tooled_skills,
        "clean_tooled_skills": clean_tooled_skills,
        "tool_pair_counts": tool_pair_top,
        "tool_pair_total": tool_pair_total,
        "tool_pair_clean_counts": tool_pair_clean_top,
        "tool_pair_clean_total": tool_pair_clean_total,
        "tool_pair_warning_counts": tool_pair_warning_top,
        "tool_pair_warning_total": tool_pair_warning_total,
        "untooled_skills": untooled_skills,
        "empty_body_skills": empty_body_skills,
        "source_counts": source_counts,
        "source_risky_counts": source_risky_counts,
        "source_warning_counts": source_warning_counts,
        "source_risky_warning_counts": source_risky_warning_counts,
        "source_clean_counts": source_clean_counts,
        "sourced_skills": sourced_skills,
        "warning_sourced_skills": warning_sourced_skills,
        "risky_warning_sourced_skills": risky_warning_sourced_skills,
        "clean_sourced_skills": clean_sourced_skills,
        "unsourced_skills": unsourced_skills,
        "author_counts": author_counts,
        "author_risky_counts": author_risky_counts,
        "author_warning_counts": author_warning_counts,
        "author_risky_warning_counts": author_risky_warning_counts,
        "author_clean_counts": author_clean_counts,
        "authored_skills": authored_skills,
        "risky_authored_skills": risky_authored_skills,
        "warning_authored_skills": warning_authored_skills,
        "risky_warning_authored_skills": risky_warning_authored_skills,
        "clean_authored_skills": clean_authored_skills,
        "unauthored_skills": unauthored_skills,
        "date_counts": date_counts,
        "date_risky_counts": date_risky_counts,
        "date_warning_counts": date_warning_counts,
        "date_clean_counts": date_clean_counts,
        "date_risky_warning_counts": date_risky_warning_counts,
        "year_counts": year_counts,
        "dated_skills": dated_skills,
        "risky_dated_skills": risky_dated_skills,
        "warning_dated_skills": warning_dated_skills,
        "risky_warning_dated_skills": risky_warning_dated_skills,
        "clean_dated_skills": clean_dated_skills,
        "undated_skills": undated_skills,
        "date_missing_skills": date_missing_skills,
        "date_invalid_skills": date_invalid_skills,
        "date_no_front_matter": date_no_front_matter,
        "size_counts": size_counts,
        "size_clean_counts": size_clean_counts,
        "size_risky_counts": size_risky_counts,
        "size_warning_counts": size_warning_counts,
        "sized_skills": sized_skills,
        "clean_sized_skills": clean_sized_skills,
        "risky_sized_skills": risky_sized_skills,
        "warning_sized_skills": warning_sized_skills,
        "total_bytes": total_bytes,
        "largest_skills": largest_skills,
        "named_skills": named_skills,
        "described_skills": described_skills,
        "clean_described_skills": clean_described_skills,
        "warning_described_skills": warning_described_skills,
        "description_length_counts": description_length_counts,
        "description_length_clean_counts": description_length_clean_counts,
        "description_length_warning_counts": description_length_warning_counts,
        "shortest_descriptions": shortest_skills,
        "warning_skill_buckets": warning_skill_buckets,
        "warning_pair_counts": warning_pair_counts,
        "most_warning_skills": most_warning_items,
        "risky_warning_skills": risky_warning_items,
        "risky_warning_total": risky_warning_total,
        "fix_mode": fix,
        "dry_run": dry_run,
        "seconds": time.perf_counter() - started,
    }


def print_summary(result, show=5):
    """Print a short report for a check_root result."""
    print(f"Checked {result['total']:,} skills in {result['seconds']:.2f}s")
    print(f"Clean: {result['clean']:,} (no errors, no warnings)")
    print(f"With errors: {result['with_errors']:,}")
    print(f"With warnings: {result['with_warnings']:,}")
    print(f"Errors: {result['errors']:,}")
    for message, count in result["error_kinds"].most_common():
        print(f"  {message}: {count:,}")
    print(f"Warnings: {result['warnings']:,}")
    for message, count in result["warning_kinds"].most_common():
        print(f"  {message}: {count:,}")
    if result.get("fix_mode"):
        verb = "Would fix" if result.get("dry_run") else "Fixed"
        print(f"{verb}: {result['fixed']:,} skills ({result['fixes']:,} changes)")
        for message, count in result["fix_kinds"].most_common():
            print(f"  {message}: {count:,}")
    samples = result["error_samples"] + result["warning_samples"]
    if show > 0 and samples:
        print(f"First {min(show, len(samples))} issues:")
        for folder, level, message in samples[:show]:
            print(f"  {folder}: {level}: {message}")
    fix_samples = result.get("fix_samples") or []
    if show > 0 and fix_samples:
        print(f"First {min(show, len(fix_samples))} fixes:")
        for folder, kind in fix_samples[:show]:
            print(f"  {folder}: {kind}")


def csv_rows(result):
    """Return (level, kind, count) rows sorted by count then kind."""
    rows = []
    groups = [("error", "error_kinds"), ("warning", "warning_kinds")]
    if result.get("fix_mode"):
        groups.append(("fix", "fix_kinds"))
    for level, key in groups:
        counter = result.get(key) or {}
        for kind, count in sorted(counter.items(), key=lambda item: (-item[1], item[0])):
            rows.append((level, kind, count))
    return rows


def write_csv(result, target):
    """Write counts by type as CSV to stdout ("-") or a file."""
    rows = csv_rows(result)
    if target == "-":
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(CSV_HEADER)
        writer.writerows(rows)
        return
    with open(target, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(CSV_HEADER)
        writer.writerows(rows)


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Check every SKILL.md in the skills library."
    )
    parser.add_argument(
        "--root",
        default=DEFAULT_ROOT,
        help="skills folder to check (default: the repo root)",
    )
    parser.add_argument(
        "--show",
        type=int,
        default=5,
        help="how many sample issues to print (default: 5, 0 hides them)",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="fix safe issues in place: name from folder, one-line description, risk case",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="with --fix, show what would change and write nothing",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="print counts by type only, with no sample issues",
    )
    parser.add_argument(
        "--csv",
        nargs="?",
        const="-",
        default=None,
        metavar="FILE",
        help="print counts by type as CSV, or write them to FILE",
    )
    parser.add_argument("--json", action="store_true", help="print the check summary as JSON")
    args = parser.parse_args(argv)

    if args.show < 0:
        parser.error("--show must be 0 or more")
    if args.dry_run and not args.fix:
        parser.error("--dry-run needs --fix")
    if args.summary:
        args.show = 0
    if not os.path.isdir(args.root):
        print("Not a folder: %s" % args.root, file=sys.stderr)
        return 2

    result = check_root(args.root, fix=args.fix, dry_run=args.dry_run)
    if args.json:
        data = {
            "total": result["total"],
            "clean": result["clean"],
            "with_errors": result["with_errors"],
            "with_warnings": result["with_warnings"],
            "errors": result["errors"],
            "warnings": result["warnings"],
            "fixed": result["fixed"],
            "fixes": result["fixes"],
            "error_kinds": dict(result.get("error_kinds") or {}),
            "warning_kinds": dict(result.get("warning_kinds") or {}),
            "fix_kinds": dict(result.get("fix_kinds") or {}),
        }
        print(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True))
        return 1 if result["errors"] else 0
    if args.csv == "-":
        write_csv(result, "-")
    else:
        print_summary(result, args.show)
        if args.csv:
            try:
                write_csv(result, args.csv)
            except OSError as exc:
                print("Cannot write CSV: %s" % exc, file=sys.stderr)
                return 2
            print("Wrote CSV report to %s" % args.csv)
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
