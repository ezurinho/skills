#!/usr/bin/env python3
"""List tags with counts, or list the skills that have a tag, with risk, source, tool, author, missing field and sort options."""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import find_skill  # noqa: E402

DEFAULT_ROOT = find_skill.DEFAULT_ROOT
LINE_CHARS = 80


def clean_tags(tags):
    """Return tags in lowercase, in order, with no blanks or repeats."""
    result = []
    for value in tags:
        tag = value.strip().lower()
        if tag and tag not in result:
            result.append(tag)
    return result


def tag_counts(root, risk=None, source=None, tool=None, author=None, missing=None, clean=False):
    """Return (total_skills, {tag: count}) sorted by count then tag."""
    counts = find_skill.count_skills(
        root, risk=risk, source=source, tool=tool, author=author, missing=missing, clean=clean
    )
    return counts["total"], counts["tags"]


def list_by_tags(
    root,
    tags,
    risk=None,
    source=None,
    tool=None,
    author=None,
    limit=0,
    sort="relevance",
    missing=None,
    clean=False,
):
    """Return (items, total) for skills that have every tag in tags."""
    wanted = clean_tags(tags)
    if not wanted:
        return [], 0
    items, _ = find_skill.search_skills(
        root,
        tag=wanted[0],
        risk=risk,
        source=source,
        tool=tool,
        author=author,
        limit=0,
        sort=sort,
        missing=missing,
        clean=clean,
    )
    if len(wanted) > 1:
        rest = wanted[1:]
        items = [
            item for item in items
            if all(tag in [value.lower() for value in item["tags"]] for tag in rest)
        ]
    total = len(items)
    if limit > 0:
        items = items[:limit]
    return items, total


def print_tag_index(
    total, counts, top=50, risk=None, source=None, tool=None, author=None, missing=None, clean=False
):
    """Print the tag index as short text."""
    filters = []
    if risk:
        filters.append("risk " + risk.strip().lower())
    if source:
        filters.append("source " + source.strip().lower())
    if tool:
        tool_values = tool if isinstance(tool, (list, tuple)) else [tool]
        tool_names = [
            str(value).strip().lower()
            for value in tool_values
            if value and str(value).strip()
        ]
        filters.extend("tool " + name for name in tool_names)
    if author:
        filters.append("author " + author.strip())
    if missing:
        filters.append("missing " + missing.strip().lower())
    if clean:
        filters.append("clean")
    if filters:
        print("Skills with " + " and ".join(filters) + ": %s" % f"{total:,}")
    else:
        print("Skills: %s" % f"{total:,}")
    items = list(counts.items())
    shown = items if top <= 0 else items[:top]
    if not shown:
        print("No tags found.")
        return
    if top > 0 and len(items) > top:
        print("Tags (top %d of %d):" % (len(shown), len(items)))
    else:
        print("Tags:")
    width = max(len(name) for name, _ in shown)
    for name, count in shown:
        print("  %-*s  %s" % (width, name, f"{count:,}"))


def print_items(items, total, wanted, limit=0, clean=False):
    """Print skills for a tag search as short lines."""
    if not items:
        print("No clean skills found." if clean else "No skills found.")
        return
    for item in items:
        risk = item["risk"] or find_skill.NO_RISK
        line = "%s  [%s]" % (item["name"], risk)
        text = find_skill.snippet(item["description"], LINE_CHARS)
        if text:
            line += "  " + text
        print(line)
    noun = "skill" if total == 1 else "skills"
    label = "tag" if len(wanted) == 1 else "tags"
    names = ", ".join(wanted)
    suffix = " (clean)" if clean else ""
    if len(items) < total:
        print("Showing %d of %d %s with %s: %s%s." % (len(items), total, noun, label, names, suffix))
    else:
        print("Found %d %s with %s: %s%s." % (total, noun, label, names, suffix))


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="List tags with counts, or list the skills that have a tag, with risk, source, tool, author, missing field and sort options."
    )
    parser.add_argument(
        "tags",
        nargs="*",
        help="tags to list skills for (all must match; no tags shows the tag index)",
    )
    parser.add_argument("--risk", help="only skills with this risk value")
    parser.add_argument("--source", help="only skills with this source")
    parser.add_argument(
        "--tool",
        action="append",
        help="only skills with this tool (repeat for more tools; all must match)",
    )
    parser.add_argument("--author", help="only skills with this author")
    parser.add_argument(
        "--missing",
        choices=find_skill.MISSING_FIELDS,
        help="only skills without this field: tags, tools, source, author, date or risk",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="only skills with no errors and no warnings",
    )
    parser.add_argument(
        "--sort",
        choices=find_skill.SORT_MODES,
        default="relevance",
        help="order for the skill list: relevance, name, risk, date, author, source, tool, warnings, errors or clean (default: relevance)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=50,
        help="how many tags to show in the index (default: 50, 0 shows all)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="how many skills to show for a tag (default: 0 shows all)",
    )
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument(
        "--root",
        default=DEFAULT_ROOT,
        help="skills folder to scan (default: the repo root)",
    )
    args = parser.parse_args(argv)

    if args.top < 0:
        parser.error("--top must be 0 or more")
    if args.limit < 0:
        parser.error("--limit must be 0 or more")
    if not os.path.isdir(args.root):
        print("Not a folder: %s" % args.root, file=sys.stderr)
        return 2

    if not args.tags:
        total, counts = tag_counts(
            args.root,
            risk=args.risk,
            source=args.source,
            tool=args.tool,
            author=args.author,
            missing=args.missing,
            clean=args.clean,
        )
        shown = list(counts.items())
        if args.top > 0:
            shown = shown[:args.top]
        if args.json:
            data = {"total": total, "tags": dict(shown)}
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print_tag_index(
                total,
                counts,
                args.top,
                args.risk,
                args.source,
                args.tool,
                args.author,
                args.missing,
                args.clean,
            )
        return 0

    wanted = clean_tags(args.tags)
    items, total = list_by_tags(
        args.root,
        args.tags,
        risk=args.risk,
        source=args.source,
        tool=args.tool,
        author=args.author,
        limit=args.limit,
        sort=args.sort,
        missing=args.missing,
        clean=args.clean,
    )
    if args.json:
        print(json.dumps(items, indent=2, ensure_ascii=False))
    else:
        print_items(items, total, wanted, args.limit, args.clean)
    return 0


if __name__ == "__main__":
    sys.exit(main())
