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


def filter_values(value):
    """Return cleaned lowercase filter values from one value or a list."""
    values = value if isinstance(value, (list, tuple)) else [value]
    return [str(item).strip().lower() for item in values if item and str(item).strip()]


def count_text(count, word):
    """Return a count and word with a simple plural."""
    return f"{count} {word}" + ("" if count == 1 else "s")


def tag_counts(
    root,
    risk=None,
    source=None,
    tool=None,
    author=None,
    missing=None,
    clean=False,
    exclude_tag=None,
    exclude_tool=None,
    exclude_risk=None,
    exclude_source=None,
    exclude_author=None,
    has_warnings=False,
    has_errors=False,
    min_warnings=0,
    max_warnings=None,
    min_tags=0,
    max_tags=None,
    min_tools=0,
    max_tools=None,
):
    """Return (total_skills, {tag: count}) sorted by count then tag."""
    counts = find_skill.count_skills(
        root,
        risk=risk,
        source=source,
        tool=tool,
        author=author,
        missing=missing,
        clean=clean,
        exclude_tag=exclude_tag,
        exclude_tool=exclude_tool,
        exclude_risk=exclude_risk,
        exclude_source=exclude_source,
        exclude_author=exclude_author,
        has_warnings=has_warnings,
        has_errors=has_errors,
        min_warnings=min_warnings,
        max_warnings=max_warnings,
        min_tags=min_tags,
        max_tags=max_tags,
        min_tools=min_tools,
        max_tools=max_tools,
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
    exclude_tag=None,
    exclude_tool=None,
    exclude_risk=None,
    exclude_source=None,
    exclude_author=None,
    has_warnings=False,
    has_errors=False,
    min_warnings=0,
    max_warnings=None,
    min_tags=0,
    max_tags=None,
    min_tools=0,
    max_tools=None,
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
        exclude_tag=exclude_tag,
        exclude_tool=exclude_tool,
        exclude_risk=exclude_risk,
        exclude_source=exclude_source,
        exclude_author=exclude_author,
        has_warnings=has_warnings,
        has_errors=has_errors,
        min_warnings=min_warnings,
        max_warnings=max_warnings,
        min_tags=min_tags,
        max_tags=max_tags,
        min_tools=min_tools,
        max_tools=max_tools,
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
    total,
    counts,
    top=50,
    risk=None,
    source=None,
    tool=None,
    author=None,
    missing=None,
    clean=False,
    exclude_tag=None,
    exclude_tool=None,
    exclude_risk=None,
    exclude_source=None,
    exclude_author=None,
    has_warnings=False,
    has_errors=False,
    min_warnings=0,
    max_warnings=None,
    min_tags=0,
    max_tags=None,
    min_tools=0,
    max_tools=None,
):
    """Print the tag index as short text."""
    filters = []
    excludes = []
    if risk:
        filters.extend("risk " + name for name in filter_values(risk))
    if source:
        filters.extend("source " + name for name in filter_values(source))
    if tool:
        filters.extend("tool " + name for name in filter_values(tool))
    if author:
        author_values = author if isinstance(author, (list, tuple)) else [author]
        filters.extend(
            "author " + str(item).strip()
            for item in author_values
            if item and str(item).strip()
        )
    if missing:
        filters.extend("missing " + name for name in filter_values(missing))
    if clean:
        filters.append("clean")
    if has_warnings:
        filters.append("warnings")
    if has_errors:
        filters.append("errors")
    if min_warnings and max_warnings is not None:
        if min_warnings == max_warnings:
            filters.append("exactly " + count_text(min_warnings, "warning"))
        else:
            filters.append("at least " + count_text(min_warnings, "warning"))
            filters.append("at most " + count_text(max_warnings, "warning"))
    elif min_warnings:
        filters.append("at least " + count_text(min_warnings, "warning"))
    elif max_warnings is not None:
        filters.append("at most " + count_text(max_warnings, "warning"))
    if min_tags and max_tags is not None:
        if min_tags == max_tags:
            filters.append("exactly " + count_text(min_tags, "tag"))
        else:
            filters.append("at least " + count_text(min_tags, "tag"))
            filters.append("at most " + count_text(max_tags, "tag"))
    elif min_tags:
        filters.append("at least " + count_text(min_tags, "tag"))
    elif max_tags is not None:
        filters.append("at most " + count_text(max_tags, "tag"))
    if min_tools and max_tools is not None:
        if min_tools == max_tools:
            filters.append("exactly " + count_text(min_tools, "tool"))
        else:
            filters.append("at least " + count_text(min_tools, "tool"))
            filters.append("at most " + count_text(max_tools, "tool"))
    elif min_tools:
        filters.append("at least " + count_text(min_tools, "tool"))
    elif max_tools is not None:
        filters.append("at most " + count_text(max_tools, "tool"))
    if exclude_tag:
        excludes.extend("without tag " + name for name in filter_values(exclude_tag))
    if exclude_tool:
        excludes.extend("without tool " + name for name in filter_values(exclude_tool))
    if exclude_risk:
        excludes.extend("without risk " + name for name in filter_values(exclude_risk))
    if exclude_source:
        excludes.extend("without source " + name for name in filter_values(exclude_source))
    if exclude_author:
        excludes.extend("without author " + name for name in filter_values(exclude_author))
    if filters or excludes:
        parts = []
        if filters:
            parts.append("with " + " and ".join(filters))
        if excludes:
            parts.append(" and ".join(excludes))
        print("Skills " + " and ".join(parts) + ": %s" % f"{total:,}")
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


def print_items(
    items,
    total,
    wanted,
    limit=0,
    clean=False,
    min_warnings=0,
    max_warnings=None,
    min_tags=0,
    max_tags=None,
    min_tools=0,
    max_tools=None,
):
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
    if min_warnings and max_warnings is not None:
        if min_warnings == max_warnings:
            suffix += f" ({count_text(min_warnings, 'warning')})"
        else:
            suffix += f" ({min_warnings} to {max_warnings} warnings)"
    elif min_warnings:
        suffix += f" (at least {count_text(min_warnings, 'warning')})"
    elif max_warnings is not None:
        suffix += f" (at most {count_text(max_warnings, 'warning')})"
    if min_tags and max_tags is not None:
        if min_tags == max_tags:
            suffix += f" ({count_text(min_tags, 'tag')})"
        else:
            suffix += f" ({min_tags} to {max_tags} tags)"
    elif min_tags:
        suffix += f" (at least {count_text(min_tags, 'tag')})"
    elif max_tags is not None:
        suffix += f" (at most {count_text(max_tags, 'tag')})"
    if min_tools and max_tools is not None:
        if min_tools == max_tools:
            suffix += f" ({count_text(min_tools, 'tool')})"
        else:
            suffix += f" ({min_tools} to {max_tools} tools)"
    elif min_tools:
        suffix += f" (at least {count_text(min_tools, 'tool')})"
    elif max_tools is not None:
        suffix += f" (at most {count_text(max_tools, 'tool')})"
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
    parser.add_argument(
        "--risk",
        action="append",
        help="only skills with this risk value (repeat for more values; any must match)",
    )
    parser.add_argument(
        "--exclude-risk",
        action="append",
        help="skip skills with this risk value (repeat for more values; any must match)",
    )
    parser.add_argument(
        "--exclude-source",
        action="append",
        help="skip skills with this source (repeat for more values; any must match)",
    )
    parser.add_argument(
        "--exclude-author",
        action="append",
        help="skip skills with this author (repeat for more values; any must match)",
    )
    parser.add_argument(
        "--source",
        action="append",
        help="only skills with this source (repeat for more values; any must match)",
    )
    parser.add_argument(
        "--tool",
        action="append",
        help="only skills with this tool (repeat for more tools; all must match)",
    )
    parser.add_argument(
        "--exclude-tag",
        action="append",
        help="skip skills with this tag (repeat for more tags; any must match)",
    )
    parser.add_argument(
        "--exclude-tool",
        action="append",
        help="skip skills with this tool (repeat for more tools; any must match)",
    )
    parser.add_argument(
        "--author",
        action="append",
        help="only skills with this author (repeat for more values; any must match)",
    )
    parser.add_argument(
        "--missing",
        action="append",
        choices=find_skill.MISSING_FIELDS,
        help="only skills without this field (repeat for more fields; any must match): tags, tools, source, author, date or risk",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="only skills with no errors and no warnings",
    )
    parser.add_argument(
        "--has-warnings",
        action="store_true",
        help="only skills with one or more warnings",
    )
    parser.add_argument(
        "--has-errors",
        action="store_true",
        help="only skills with one or more errors",
    )
    parser.add_argument(
        "--min-warnings",
        type=int,
        default=0,
        help="only skills with at least this many warnings (default: 0)",
    )
    parser.add_argument(
        "--max-warnings",
        type=int,
        default=None,
        help="only skills with at most this many warnings (default: no limit)",
    )
    parser.add_argument(
        "--min-tags",
        type=int,
        default=0,
        help="only skills with at least this many tags (default: 0)",
    )
    parser.add_argument(
        "--max-tags",
        type=int,
        default=None,
        help="only skills with at most this many tags (default: no limit)",
    )
    parser.add_argument(
        "--min-tools",
        type=int,
        default=0,
        help="only skills with at least this many tools (default: 0)",
    )
    parser.add_argument(
        "--max-tools",
        type=int,
        default=None,
        help="only skills with at most this many tools (default: no limit)",
    )
    parser.add_argument(
        "--sort",
        choices=find_skill.SORT_MODES,
        default="relevance",
        help="order for the skill list: relevance, name, risk, date, author, source, tool, size, warnings, errors or clean (default: relevance)",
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
    if args.min_warnings < 0:
        parser.error("--min-warnings must be 0 or more")
    if args.max_warnings is not None and args.max_warnings < 0:
        parser.error("--max-warnings must be 0 or more")
    if args.min_tags < 0:
        parser.error("--min-tags must be 0 or more")
    if args.max_tags is not None and args.max_tags < 0:
        parser.error("--max-tags must be 0 or more")
    if args.min_tools < 0:
        parser.error("--min-tools must be 0 or more")
    if args.max_tools is not None and args.max_tools < 0:
        parser.error("--max-tools must be 0 or more")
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
            exclude_tag=args.exclude_tag,
            exclude_tool=args.exclude_tool,
            exclude_risk=args.exclude_risk,
            exclude_source=args.exclude_source,
            exclude_author=args.exclude_author,
            has_warnings=args.has_warnings,
            has_errors=args.has_errors,
            min_warnings=args.min_warnings,
            max_warnings=args.max_warnings,
            min_tags=args.min_tags,
            max_tags=args.max_tags,
            min_tools=args.min_tools,
            max_tools=args.max_tools,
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
                args.exclude_tag,
                args.exclude_tool,
                args.exclude_risk,
                args.exclude_source,
                args.exclude_author,
                args.has_warnings,
                args.has_errors,
                args.min_warnings,
                args.max_warnings,
                args.min_tags,
                args.max_tags,
                args.min_tools,
                args.max_tools,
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
        exclude_tag=args.exclude_tag,
        exclude_tool=args.exclude_tool,
        exclude_risk=args.exclude_risk,
        exclude_source=args.exclude_source,
        exclude_author=args.exclude_author,
        has_warnings=args.has_warnings,
        has_errors=args.has_errors,
        min_warnings=args.min_warnings,
        max_warnings=args.max_warnings,
        min_tags=args.min_tags,
        max_tags=args.max_tags,
        min_tools=args.min_tools,
        max_tools=args.max_tools,
    )
    if args.json:
        print(json.dumps(items, indent=2, ensure_ascii=False))
    else:
        print_items(
            items,
            total,
            wanted,
            args.limit,
            args.clean,
            args.min_warnings,
            args.max_warnings,
            args.min_tags,
            args.max_tags,
            args.min_tools,
            args.max_tools,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
