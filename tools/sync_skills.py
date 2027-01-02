#!/usr/bin/env python3
"""Copy skills that are missing in the library from another skills folder."""

import argparse
import json
import os
import shutil
import sys

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_FILE = "SKILL.md"


def folder_names(root):
    """Return a dict of lowercase folder name -> folder name for every folder in root."""
    names = {}
    if not os.path.isdir(root):
        return names
    for name in os.listdir(root):
        path = os.path.join(root, name)
        if os.path.isdir(path) and not name.startswith("."):
            names.setdefault(name.lower(), name)
    return names


def source_skills(source):
    """Return a dict of lowercase skill name -> folder name for folders with a SKILL.md."""
    names = {}
    if not os.path.isdir(source):
        return names
    for name in os.listdir(source):
        path = os.path.join(source, name)
        if name.startswith(".") or not os.path.isdir(path):
            continue
        if os.path.isfile(os.path.join(path, SKILL_FILE)):
            names.setdefault(name.lower(), name)
    return names


def missing_skills(source, root):
    """Return sorted folder names of skills in source that are not in root."""
    have = folder_names(root)
    skills = source_skills(source)
    return [skills[key] for key in sorted(skills) if key not in have]


def sync_skills(source, root, limit=0, dry_run=False):
    """Copy missing skills from source into root. Copies only the SKILL.md file."""
    names = missing_skills(source, root)
    picked = names[:limit] if limit and limit > 0 else names
    copied = []
    errors = []
    for name in picked:
        src_file = os.path.join(source, name, SKILL_FILE)
        dst_dir = os.path.join(root, name)
        dst_file = os.path.join(dst_dir, SKILL_FILE)
        if os.path.exists(dst_file):
            continue
        if not dry_run:
            try:
                os.makedirs(dst_dir, exist_ok=True)
                shutil.copyfile(src_file, dst_file)
            except OSError as exc:
                errors.append({"name": name, "error": str(exc)})
                continue
        copied.append(name)
    return {
        "missing": len(names),
        "copied": copied,
        "copied_count": len(copied),
        "remaining": len(names) - len(copied),
        "errors": errors,
        "dry_run": dry_run,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Copy skills that are missing in the library from another skills folder."
    )
    parser.add_argument("--source", required=True, help="skills folder to copy missing skills from")
    parser.add_argument("--root", default=DEFAULT_ROOT, help="library folder (default: the repo root)")
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="copy at most N missing skills (default is 0, all of them)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="show what would be copied and write nothing",
    )
    parser.add_argument("--json", action="store_true", help="print the sync result as JSON")
    args = parser.parse_args(argv)

    if args.limit < 0:
        parser.error("--limit must be 0 or more")
    if not os.path.isdir(args.source):
        print("Not a folder: %s" % args.source, file=sys.stderr)
        return 2
    if not os.path.isdir(args.root):
        print("Not a folder: %s" % args.root, file=sys.stderr)
        return 2

    result = sync_skills(args.source, args.root, limit=args.limit, dry_run=args.dry_run)
    if args.json:
        data = {
            "missing": result["missing"],
            "copied_count": result["copied_count"],
            "remaining": result["remaining"],
            "errors": result["errors"],
            "dry_run": result["dry_run"],
        }
        print(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True))
        return 1 if result["errors"] else 0
    verb = "would copy" if args.dry_run else "copied"
    print(
        "Missing: %s · %s: %s · left: %s"
        % (
            format(result["missing"], ","),
            verb,
            format(result["copied_count"], ","),
            format(result["remaining"], ","),
        )
    )
    if args.dry_run and result["copied"]:
        print("First names: " + ", ".join(result["copied"][:10]))
    for error in result["errors"]:
        print("Error: %s: %s" % (error["name"], error["error"]), file=sys.stderr)
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
