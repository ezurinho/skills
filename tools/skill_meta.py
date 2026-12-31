"""Read SKILL.md front matter with no external libraries."""

import os
from concurrent.futures import ThreadPoolExecutor

READ_BYTES = 4096
MAX_FRONT_MATTER_BYTES = 65536
LIST_KEYS = ("tags", "tools")
SKIP_DIRS = ("tools",)
WORKERS = 8
QUOTES = ("'", '"')


def unquote(value):
    """Remove one pair of matching quotes from a value."""
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1]:
        if value[0] == "'":
            return value[1:-1].replace("''", "'")
        if value[0] == '"':
            return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return value


def parse_inline_list(value):
    """Parse a value like [a, b, c] into a list of strings."""
    inner = value[1:-1].strip()
    if not inner:
        return []
    items = []
    for part in inner.split(","):
        part = unquote(part)
        if part:
            items.append(part)
    return items


def parse_front_matter(text):
    """Parse simple front matter.

    Returns (fields, multiline, error).
    fields is a dict of key -> str or list of str.
    multiline is the set of keys that span more than one line.
    error is None, "no front matter" or "front matter is not closed".
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, set(), "no front matter"

    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return {}, set(), "front matter is not closed"

    fields = {}
    multiline = set()
    current = None
    block = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.startswith("#"):
            continue
        if raw[0] not in " \t" and not raw.startswith("-"):
            if ":" not in raw:
                current = None
                block = None
                continue
            key, value = raw.split(":", 1)
            key = key.strip()
            if not key:
                current = None
                block = None
                continue
            value = value.strip()
            current = key
            block = None
            first = value[:1]
            if first in (">", "|"):
                fields[key] = ""
                multiline.add(key)
                block = key
            elif key in LIST_KEYS:
                unquoted = unquote(value) if first in QUOTES else value
                if unquoted.startswith("[") and unquoted.endswith("]"):
                    fields[key] = parse_inline_list(unquoted)
                else:
                    fields[key] = unquoted
            else:
                fields[key] = unquote(value) if first in QUOTES else value
            continue

        if current is None:
            continue
        stripped = raw.strip()
        if block == current:
            old = fields.get(current, "")
            fields[current] = (old + " " + stripped).strip() if old else stripped
            continue
        if stripped == "-" or stripped.startswith("- "):
            part = stripped[1:].strip()
            item = unquote(part) if part[:1] in QUOTES else part
            if not isinstance(fields.get(current), list):
                fields[current] = []
            if item:
                fields[current].append(item)
            continue
        if isinstance(fields.get(current), list):
            continue
        old = fields.get(current, "")
        fields[current] = (old + " " + stripped).strip() if old else stripped
        multiline.add(current)

    return fields, multiline, None


def has_body(text):
    """Return True when a SKILL.md text has non-empty lines after the front matter."""
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return False
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return False
    return any(line.strip() for line in lines[end + 1:])


def read_front_matter_with_body(path):
    """Read and parse one SKILL.md file and say if it has body text.

    Returns (fields, multiline, error, has_body), or None if the file cannot
    be read.
    """
    try:
        with open(path, "rb") as handle:
            raw = handle.read(READ_BYTES)
    except OSError:
        return None
    text = raw.decode("utf-8", errors="replace")
    fields, multiline, error = parse_front_matter(text)
    if error == "front matter is not closed" and len(raw) == READ_BYTES:
        try:
            with open(path, "rb") as handle:
                raw = handle.read(MAX_FRONT_MATTER_BYTES)
        except OSError:
            return None
        text = raw.decode("utf-8", errors="replace")
        fields, multiline, error = parse_front_matter(text)
    body = error is None and has_body(text)
    if error is None and not body:
        try:
            size = os.path.getsize(path)
        except OSError:
            size = len(raw)
        if size > len(raw):
            try:
                with open(path, "rb") as handle:
                    full = handle.read()
            except OSError:
                full = None
            if full is not None:
                body = has_body(full.decode("utf-8", errors="replace"))
    return fields, multiline, error, body


def read_front_matter(path):
    """Read and parse one SKILL.md file.

    Returns (fields, multiline, error), or None if the file cannot be read.
    """
    parsed = read_front_matter_with_body(path)
    if parsed is None:
        return None
    return parsed[0], parsed[1], parsed[2]


def list_skills(root):
    """List (folder name, SKILL.md path) for each skill folder in root."""
    skills = []
    with os.scandir(root) as entries:
        for entry in entries:
            if entry.name.startswith(".") or entry.name in SKIP_DIRS:
                continue
            try:
                if not entry.is_dir():
                    continue
            except OSError:
                continue
            skills.append((entry.name, os.path.join(entry.path, "SKILL.md")))
    skills.sort(key=lambda item: item[0].lower())
    return skills


def map_skills(root, func):
    """Run func((folder, path)) for every skill and keep folder order."""
    skills = list_skills(root)
    if not skills:
        return []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        return list(pool.map(func, skills))
