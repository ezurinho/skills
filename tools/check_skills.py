#!/usr/bin/env python3
"""Check every SKILL.md in the library and print a short summary."""

import argparse
import collections
import datetime
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skill_meta import map_skills, read_front_matter  # noqa: E402

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RISKS = ("low", "medium", "high", "critical")


def is_date(value):
    """Return True when value looks like a real YYYY-MM-DD date."""
    if len(value) != 10 or value[4] != "-" or value[7] != "-":
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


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
    elif risk.strip().lower() not in RISKS:
        errors.append("risk is not low, medium, high or critical")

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


def check_one(item):
    """Check one skill folder and return (folder, errors, warnings)."""
    folder, path = item
    parsed = read_front_matter(path)
    if parsed is None:
        if os.path.isfile(path):
            return folder, ["cannot read SKILL.md"], []
        return folder, ["missing SKILL.md"], []
    fields, multiline, fm_error = parsed
    errors, warnings = check_skill(folder, fields, multiline, fm_error)
    return folder, errors, warnings


def check_root(root):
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

    for folder, errors, warnings in map_skills(root, check_one):
        total += 1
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
        if not errors and not warnings:
            clean += 1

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
    samples = result["error_samples"] + result["warning_samples"]
    if show > 0 and samples:
        print(f"First {min(show, len(samples))} issues:")
        for folder, level, message in samples[:show]:
            print(f"  {folder}: {level}: {message}")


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
    args = parser.parse_args(argv)

    if not os.path.isdir(args.root):
        print("Not a folder: %s" % args.root, file=sys.stderr)
        return 2
    if args.show < 0:
        parser.error("--show must be 0 or more")

    result = check_root(args.root)
    print_summary(result, args.show)
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
