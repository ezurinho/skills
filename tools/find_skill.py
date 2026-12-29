#!/usr/bin/env python3
"""Find skills by word, risk, tag or author."""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skill_meta import map_skills, read_front_matter  # noqa: E402

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNIPPET_CHARS = 160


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


def search_skills(root, query="", risk=None, tag=None, author=None, limit=20):
    """Return (results, total_matches) for the given search."""
    words = [word.lower() for word in query.split() if word]
    risk_filter = risk.strip().lower() if risk else None
    tag_filter = tag.strip().lower() if tag else None
    author_filter = author.strip().lower() if author else None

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
        if risk_filter is not None and risk_text != risk_filter:
            return None
        if tag_filter is not None and tag_filter not in [value.lower() for value in tags]:
            return None
        if author_filter is not None and author_value.strip().lower() != author_filter:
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

        return (score, folder.lower(), {
            "name": folder,
            "risk": risk_text,
            "description": clean_text(description),
            "author": author_value.strip(),
            "tags": tags,
            "tools": tools,
            "source": source_value.strip(),
            "date_added": date_value.strip(),
            "path": folder + "/SKILL.md",
        })

    matches = [row for row in map_skills(root, check_one) if row is not None]
    matches.sort(key=lambda item: (item[0], item[1]))
    total = len(matches)
    results = [item[2] for item in matches]
    if limit > 0:
        results = results[:limit]
    return results, total


def print_results(results, total):
    """Print results as short text blocks."""
    if not results:
        print("No skills found.")
        return
    for item in results:
        risk = item["risk"] or "no risk"
        print("%s  [%s]" % (item["name"], risk))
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
        description="Find skills by word in name, description, tags, author or risk."
    )
    parser.add_argument("words", nargs="*", help="words to find (all must match)")
    parser.add_argument("--risk", help="only skills with this risk value")
    parser.add_argument("--tag", help="only skills with this tag")
    parser.add_argument("--author", help="only skills with this author")
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="how many skills to show (default: 20, 0 shows all)",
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
    if not os.path.isdir(args.root):
        print("Not a folder: %s" % args.root, file=sys.stderr)
        return 2

    query = " ".join(args.words)
    results, total = search_skills(
        args.root,
        query=query,
        risk=args.risk,
        tag=args.tag,
        author=args.author,
        limit=args.limit,
    )
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print_results(results, total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
