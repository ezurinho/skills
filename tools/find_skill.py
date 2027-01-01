#!/usr/bin/env python3
"""Find skills by word, risk, tag, author, source, tool or missing field, sort them, and count skills by risk and tag."""

import argparse
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_skills  # noqa: E402
from skill_meta import map_skills, read_front_matter  # noqa: E402

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNIPPET_CHARS = 160
NO_RISK = "no risk"
SORT_MODES = ("relevance", "name", "risk", "date", "author", "source", "tool", "size", "warnings", "errors", "clean")
MISSING_FIELDS = ("tags", "tools", "source", "author", "date", "risk")
RISK_SORT_ORDER = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
    "missing": 4,
    "invalid": 5,
    NO_RISK: 6,
}


def clean_text(value):
    """Collapse spaces and new lines into one line."""
    if not isinstance(value, str):
        return ""
    return " ".join(value.split())


def snippet(text, limit=SNIPPET_CHARS):
    """Return the first part of text, with ... when it is cut."""
    text = clean_text(text)
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "..."


def load_matches(
    root,
    query="",
    risk=None,
    tag=None,
    author=None,
    source=None,
    tool=None,
    exclude_tag=None,
    exclude_tool=None,
    exclude_risk=None,
    exclude_source=None,
    exclude_author=None,
    sort="relevance",
    missing=None,
    clean=False,
    has_warnings=False,
    has_errors=False,
    min_warnings=0,
    max_warnings=None,
    min_tags=0,
    max_tags=None,
    min_tools=0,
    max_tools=None,
):
    """Return sorted (score, folder_lower, item) rows for the filters."""
    min_warnings = int(min_warnings or 0)
    if min_warnings < 0:
        raise ValueError("min_warnings must be 0 or more")
    if max_warnings is not None:
        max_warnings = int(max_warnings)
        if max_warnings < 0:
            raise ValueError("max_warnings must be 0 or more")
    min_tags = int(min_tags or 0)
    if min_tags < 0:
        raise ValueError("min_tags must be 0 or more")
    if max_tags is not None:
        max_tags = int(max_tags)
        if max_tags < 0:
            raise ValueError("max_tags must be 0 or more")
    min_tools = int(min_tools or 0)
    if min_tools < 0:
        raise ValueError("min_tools must be 0 or more")
    if max_tools is not None:
        max_tools = int(max_tools)
        if max_tools < 0:
            raise ValueError("max_tools must be 0 or more")
    words = [word.lower() for word in query.split() if word]
    risk_values = risk if isinstance(risk, (list, tuple)) else [risk]
    risk_filters = [str(value).strip().lower() for value in risk_values if value and str(value).strip()]
    exclude_risk_values = exclude_risk if isinstance(exclude_risk, (list, tuple)) else [exclude_risk]
    exclude_risk_filters = [
        str(value).strip().lower()
        for value in exclude_risk_values
        if value and str(value).strip()
    ]
    exclude_source_values = exclude_source if isinstance(exclude_source, (list, tuple)) else [exclude_source]
    exclude_source_filters = [
        str(value).strip().lower()
        for value in exclude_source_values
        if value and str(value).strip()
    ]
    exclude_author_values = exclude_author if isinstance(exclude_author, (list, tuple)) else [exclude_author]
    exclude_author_filters = [
        str(value).strip().lower()
        for value in exclude_author_values
        if value and str(value).strip()
    ]
    tag_values = tag if isinstance(tag, (list, tuple)) else [tag]
    tag_filters = [str(value).strip().lower() for value in tag_values if value and str(value).strip()]
    author_values = author if isinstance(author, (list, tuple)) else [author]
    author_filters = [str(value).strip().lower() for value in author_values if value and str(value).strip()]
    source_values = source if isinstance(source, (list, tuple)) else [source]
    source_filters = [str(value).strip().lower() for value in source_values if value and str(value).strip()]
    tool_values = tool if isinstance(tool, (list, tuple)) else [tool]
    tool_filters = [str(value).strip().lower() for value in tool_values if value and str(value).strip()]
    exclude_tag_values = exclude_tag if isinstance(exclude_tag, (list, tuple)) else [exclude_tag]
    exclude_tag_filters = [
        str(value).strip().lower()
        for value in exclude_tag_values
        if value and str(value).strip()
    ]
    exclude_tool_values = exclude_tool if isinstance(exclude_tool, (list, tuple)) else [exclude_tool]
    exclude_tool_filters = [
        str(value).strip().lower()
        for value in exclude_tool_values
        if value and str(value).strip()
    ]
    missing_values_raw = missing if isinstance(missing, (list, tuple)) else [missing]
    missing_filters = [str(value).strip().lower() for value in missing_values_raw if value and str(value).strip()]
    for field in missing_filters:
        if field not in MISSING_FIELDS:
            raise ValueError("unknown missing field: " + str(field))
    sort_mode = (sort or "relevance").strip().lower()
    if sort_mode not in SORT_MODES:
        raise ValueError("unknown sort: " + str(sort))

    def check_one(item):
        folder, path = item
        parsed = read_front_matter(path)
        if parsed is None:
            return None
        fields, multiline, fm_error = parsed
        if fm_error:
            fields = {}
        front_name = fields.get("name") if isinstance(fields.get("name"), str) else ""
        description = fields.get("description") if isinstance(fields.get("description"), str) else ""
        risk_value = fields.get("risk") if isinstance(fields.get("risk"), str) else ""
        author_value = fields.get("author") if isinstance(fields.get("author"), str) else ""
        source_value = fields.get("source") if isinstance(fields.get("source"), str) else ""
        date_value = fields.get("date_added") if isinstance(fields.get("date_added"), str) else ""
        tags = fields.get("tags") if isinstance(fields.get("tags"), list) else []
        tools = fields.get("tools") if isinstance(fields.get("tools"), list) else []

        risk_text = risk_value.strip().lower()
        missing_values = {
            "tags": any(str(value).strip() for value in tags),
            "tools": any(str(value).strip() for value in tools),
            "source": bool(source_value.strip()),
            "author": bool(author_value.strip()),
            "date": bool(date_value.strip()),
            "risk": bool(risk_value.strip()),
        }
        if missing_filters and all(missing_values[field] for field in missing_filters):
            return None
        if risk_filters and risk_text not in risk_filters:
            return None
        if exclude_risk_filters and risk_text in exclude_risk_filters:
            return None
        tags_lower = [value.lower() for value in tags]
        tag_count = sum(1 for value in tags if str(value).strip())
        if min_tags > 0 and tag_count < min_tags:
            return None
        if max_tags is not None and tag_count > max_tags:
            return None
        if tag_filters and not all(value in tags_lower for value in tag_filters):
            return None
        if exclude_tag_filters and any(value in tags_lower for value in exclude_tag_filters):
            return None
        if author_filters and author_value.strip().lower() not in author_filters:
            return None
        if exclude_author_filters and author_value.strip().lower() in exclude_author_filters:
            return None
        if source_filters and source_value.strip().lower() not in source_filters:
            return None
        if exclude_source_filters and source_value.strip().lower() in exclude_source_filters:
            return None
        tools_lower = [value.lower() for value in tools]
        tool_count = sum(1 for value in tools if str(value).strip())
        if min_tools > 0 and tool_count < min_tools:
            return None
        if max_tools is not None and tool_count > max_tools:
            return None
        if tool_filters and not all(value in tools_lower for value in tool_filters):
            return None
        if exclude_tool_filters and any(value in tools_lower for value in exclude_tool_filters):
            return None

        haystack = " ".join([
            folder,
            front_name,
            description,
            " ".join(tags),
            author_value,
            risk_value,
        ]).lower()
        if any(word not in haystack for word in words):
            return None

        errors = warnings = None
        if (
            clean
            or has_warnings
            or has_errors
            or min_warnings > 0
            or max_warnings is not None
            or sort_mode in ("warnings", "errors", "clean")
        ):
            errors, warnings = check_skills.check_skill(folder, fields, multiline, fm_error)
            if clean and (errors or warnings):
                return None
            if has_warnings and not warnings:
                return None
            if has_errors and not errors:
                return None
            if min_warnings > 0 and len(warnings) < min_warnings:
                return None
            if max_warnings is not None and len(warnings) > max_warnings:
                return None

        score = 0
        if words:
            name_text = (folder + " " + front_name).lower()
            tag_text = " ".join(tags).lower()
            if all(word in name_text for word in words):
                score = 0
            elif all(word in tag_text for word in words):
                score = 1
            else:
                score = 2

        try:
            size_bytes = os.path.getsize(path)
        except OSError:
            size_bytes = 0
        item = {
            "name": folder,
            "risk": risk_text,
            "description": clean_text(description),
            "author": author_value.strip(),
            "tags": tags,
            "tools": tools,
            "source": source_value.strip(),
            "date_added": date_value.strip(),
            "size_bytes": size_bytes,
            "path": folder + "/SKILL.md",
        }
        if min_tags > 0 or max_tags is not None:
            item["tag_count"] = tag_count
        if min_tools > 0 or max_tools is not None:
            item["tool_count"] = tool_count
        if clean or sort_mode == "clean":
            item["errors"] = len(errors)
            item["warnings"] = len(warnings)
        elif sort_mode == "warnings":
            item["warnings"] = len(warnings)
        elif sort_mode == "errors":
            item["errors"] = len(errors)
        elif min_warnings > 0 or max_warnings is not None:
            item["warnings"] = len(warnings)
        return (score, folder.lower(), item)

    matches = [row for row in map_skills(root, check_one) if row is not None]
    if sort_mode == "name":
        matches.sort(key=lambda item: item[1])
    elif sort_mode == "risk":
        matches.sort(
            key=lambda item: (
                RISK_SORT_ORDER.get(item[2]["risk"] or NO_RISK, 7),
                item[1],
            )
        )
    elif sort_mode == "date":
        matches.sort(key=lambda item: item[1])
        matches.sort(key=lambda item: item[2]["date_added"], reverse=True)
    elif sort_mode == "author":
        matches.sort(
            key=lambda item: (
                not item[2]["author"],
                item[2]["author"].lower(),
                item[1],
            )
        )
    elif sort_mode == "source":
        matches.sort(
            key=lambda item: (
                not item[2]["source"],
                item[2]["source"].lower(),
                item[1],
            )
        )
    elif sort_mode == "tool":
        matches.sort(
            key=lambda item: (
                not item[2]["tools"],
                " ".join(item[2]["tools"]).lower(),
                item[1],
            )
        )
    elif sort_mode == "size":
        matches.sort(key=lambda item: (-item[2]["size_bytes"], item[1]))
    elif sort_mode == "warnings":
        matches.sort(
            key=lambda item: (
                -item[2].get("warnings", 0),
                RISK_SORT_ORDER.get(item[2]["risk"] or NO_RISK, 7),
                item[1],
            )
        )
    elif sort_mode == "errors":
        matches.sort(
            key=lambda item: (
                -item[2].get("errors", 0),
                RISK_SORT_ORDER.get(item[2]["risk"] or NO_RISK, 7),
                item[1],
            )
        )
    elif sort_mode == "clean":
        matches.sort(
            key=lambda item: (
                item[2].get("errors", 0) + item[2].get("warnings", 0),
                RISK_SORT_ORDER.get(item[2]["risk"] or NO_RISK, 7),
                item[1],
            )
        )
    else:
        matches.sort(key=lambda item: (item[0], item[1]))
    return matches


def search_skills(
    root,
    query="",
    risk=None,
    tag=None,
    author=None,
    source=None,
    tool=None,
    exclude_tag=None,
    exclude_tool=None,
    exclude_risk=None,
    exclude_source=None,
    exclude_author=None,
    limit=20,
    sort="relevance",
    missing=None,
    clean=False,
    has_warnings=False,
    has_errors=False,
    min_warnings=0,
    max_warnings=None,
    min_tags=0,
    max_tags=None,
    min_tools=0,
    max_tools=None,
):
    """Return (results, total_matches) for the given search."""
    matches = load_matches(
        root,
        query=query,
        risk=risk,
        tag=tag,
        author=author,
        source=source,
        tool=tool,
        exclude_tag=exclude_tag,
        exclude_tool=exclude_tool,
        exclude_risk=exclude_risk,
        exclude_source=exclude_source,
        exclude_author=exclude_author,
        sort=sort,
        missing=missing,
        clean=clean,
        has_warnings=has_warnings,
        has_errors=has_errors,
        min_warnings=min_warnings,
        max_warnings=max_warnings,
        min_tags=min_tags,
        max_tags=max_tags,
        min_tools=min_tools,
        max_tools=max_tools,
    )
    total = len(matches)
    results = [item[2] for item in matches]
    if limit > 0:
        results = results[:limit]
    return results, total


def count_skills(
    root,
    query="",
    risk=None,
    tag=None,
    author=None,
    source=None,
    tool=None,
    exclude_tag=None,
    exclude_tool=None,
    exclude_risk=None,
    exclude_source=None,
    exclude_author=None,
    missing=None,
    clean=False,
    has_warnings=False,
    has_errors=False,
    min_warnings=0,
    max_warnings=None,
    min_tags=0,
    max_tags=None,
    min_tools=0,
    max_tools=None,
):
    """Return counts by risk and tag for all matching skills."""
    matches = load_matches(
        root,
        query=query,
        risk=risk,
        tag=tag,
        author=author,
        source=source,
        tool=tool,
        exclude_tag=exclude_tag,
        exclude_tool=exclude_tool,
        exclude_risk=exclude_risk,
        exclude_source=exclude_source,
        exclude_author=exclude_author,
        missing=missing,
        clean=clean,
        has_warnings=has_warnings,
        has_errors=has_errors,
        min_warnings=min_warnings,
        max_warnings=max_warnings,
        min_tags=min_tags,
        max_tags=max_tags,
        min_tools=min_tools,
        max_tools=max_tools,
    )
    risk_counts = collections.Counter()
    tag_counts = collections.Counter()
    for _, _, item in matches:
        risk_counts[item["risk"] or NO_RISK] += 1
        for value in item["tags"]:
            tag_counts[value.strip().lower()] += 1
    return {
        "total": len(matches),
        "risk": dict(sorted(risk_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        "tags": dict(sorted(tag_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
    }


def print_counts(counts, top=20):
    """Print risk and tag counts as short text."""
    print("Total: %s" % f"{counts['total']:,}")
    print("Risk:")
    risk_items = list(counts["risk"].items())
    if risk_items:
        width = max(len(name) for name, _ in risk_items)
        for name, count in risk_items:
            print("  %-*s  %s" % (width, name, f"{count:,}"))
    else:
        print("  (none)")
    tags = list(counts["tags"].items())
    shown = tags if top <= 0 else tags[:top]
    if top > 0 and len(tags) > top:
        print("Tags (top %d of %d):" % (len(shown), len(tags)))
    else:
        print("Tags:")
    if shown:
        width = max(len(name) for name, _ in shown)
        for name, count in shown:
            print("  %-*s  %s" % (width, name, f"{count:,}"))
    else:
        print("  (none)")


def print_results(results, total):
    """Print results as short text blocks."""
    if not results:
        print("No skills found.")
        return
    for item in results:
        risk = item["risk"] or NO_RISK
        head = "%s  [%s]" % (item["name"], risk)
        if "errors" in item and "warnings" in item:
            errors = item["errors"]
            warnings = item["warnings"]
            if errors + warnings == 0:
                head += "  clean"
            else:
                head += "  %d error%s, %d warning%s" % (
                    errors,
                    "" if errors == 1 else "s",
                    warnings,
                    "" if warnings == 1 else "s",
                )
        elif "warnings" in item:
            count = item["warnings"]
            head += "  %d warning%s" % (count, "" if count == 1 else "s")
        elif "errors" in item:
            count = item["errors"]
            head += "  %d error%s" % (count, "" if count == 1 else "s")
        print(head)
        text = snippet(item["description"])
        print("  " + (text if text else "(no description)"))
    if len(results) < total:
        print("Showing %d of %d skills." % (len(results), total))
    else:
        print("Found %d skills." % total)


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Find skills by word in name, description, tags, author or risk, with source, tool and missing field filters and sorting."
    )
    parser.add_argument("words", nargs="*", help="words to find (all must match)")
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
        "--exclude-author",
        action="append",
        help="skip skills with this author (repeat for more values; any must match)",
    )
    parser.add_argument(
        "--exclude-source",
        action="append",
        help="skip skills with this source (repeat for more values; any must match)",
    )
    parser.add_argument(
        "--tag",
        action="append",
        help="only skills with this tag (repeat for more tags; all must match)",
    )
    parser.add_argument(
        "--author",
        action="append",
        help="only skills with this author (repeat for more values; any must match)",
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
        "--missing",
        action="append",
        choices=MISSING_FIELDS,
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
        "--limit",
        type=int,
        default=20,
        help="how many skills to show (default: 20, 0 shows all)",
    )
    parser.add_argument(
        "--counts",
        action="store_true",
        help="print counts by risk and tag instead of a skill list",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=20,
        help="how many tags to show with --counts (default: 20, 0 shows all)",
    )
    parser.add_argument(
        "--sort",
        choices=SORT_MODES,
        default="relevance",
        help="order for skill list: relevance, name, risk, date, author, source, tool, size, warnings, errors or clean (default: relevance)",
    )
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument(
        "--root",
        default=DEFAULT_ROOT,
        help="skills folder to search (default: the repo root)",
    )
    args = parser.parse_args(argv)

    if args.limit < 0:
        parser.error("--limit must be 0 or more")
    if args.top < 0:
        parser.error("--top must be 0 or more")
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

    query = " ".join(args.words)
    if args.counts:
        counts = count_skills(
            args.root,
            query=query,
            risk=args.risk,
            tag=args.tag,
            author=args.author,
            source=args.source,
            tool=args.tool,
            exclude_tag=args.exclude_tag,
            exclude_tool=args.exclude_tool,
            exclude_risk=args.exclude_risk,
            exclude_source=args.exclude_source,
            exclude_author=args.exclude_author,
            missing=args.missing,
            clean=args.clean,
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
            tags = list(counts["tags"].items())
            if args.top > 0:
                tags = tags[:args.top]
            data = {
                "total": counts["total"],
                "risk": counts["risk"],
                "tags": dict(tags),
            }
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print_counts(counts, args.top)
        return 0

    results, total = search_skills(
        args.root,
        query=query,
        risk=args.risk,
        tag=args.tag,
        author=args.author,
        source=args.source,
        tool=args.tool,
        exclude_tag=args.exclude_tag,
        exclude_tool=args.exclude_tool,
        exclude_risk=args.exclude_risk,
        exclude_source=args.exclude_source,
        exclude_author=args.exclude_author,
        limit=args.limit,
        sort=args.sort,
        missing=args.missing,
        clean=args.clean,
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
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print_results(results, total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
