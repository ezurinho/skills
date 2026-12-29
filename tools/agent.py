#!/usr/bin/env python3
"""Repo agent for the skills library: observe, decide, act and learn."""

import argparse
import ast
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_skills  # noqa: E402
import skill_meta  # noqa: E402

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMORY_VERSION = 1
HISTORY_LIMIT = 200
TEST_COMMAND = "python tools/test_tools.py"
TEST_CACHE_SECONDS = 3600
TEST_TIMEOUT = 120
VERSION_RE = re.compile(r"^##\s+(\d+\.\d+\.\d+)(?:\s+-\s+(\d{4}-\d{2}-\d{2}))?\s*$", re.M)
README_COUNT_RE = re.compile(r"([\d,]+)\s+skills in total")
README_VERSION_RE = re.compile(r"(Current version:\s*)(\d+\.\d+\.\d+)")
TOOL_DESCRIPTIONS = {
    "agent.py": "Run one repo agent cycle and show its memory.",
    "check_skills.py": "Check every `SKILL.md`, fix safe issues and print a report.",
    "find_skill.py": "Search skills, and count skills by risk and tag.",
    "list_by_tag.py": "List tags with counts, or list skills with a tag.",
    "skill_meta.py": "Read front matter. Used by the other tools.",
    "test_tools.py": "Tests for all tools.",
}


def utc_now():
    """Return the current UTC time as an ISO 8601 string."""
    return (
        datetime.datetime.now(datetime.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def new_memory():
    """Return an empty memory object."""
    return {"version": MEMORY_VERSION, "stats": {}, "blocked": [], "history": []}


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
    stats = data.get("stats")
    blocked = data.get("blocked")
    history = data.get("history")
    return {
        "version": MEMORY_VERSION,
        "stats": stats if isinstance(stats, dict) else {},
        "blocked": blocked if isinstance(blocked, list) else [],
        "history": history if isinstance(history, list) else [],
    }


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


def rate(kind, memory):
    """Return the learned success rate for one action kind."""
    stats = memory.get("stats", {}).get(kind, {})
    wins = int(stats.get("wins", 0))
    losses = int(stats.get("losses", 0))
    return (wins + 1) / (wins + losses + 2)


def totals(memory):
    """Return total wins and tries across every action kind."""
    wins = 0
    tries = 0
    for stats in memory.get("stats", {}).values():
        if not isinstance(stats, dict):
            continue
        wins += int(stats.get("wins", 0))
        tries += int(stats.get("tries", 0))
    return wins, tries


def hit_rate(memory):
    """Return total wins divided by total tries, or 0 with no tries."""
    wins, tries = totals(memory)
    return wins / tries if tries else 0.0


def summarize(memory):
    """Return the memory summary used by status and reports."""
    wins, tries = totals(memory)
    return {
        "hit_rate": hit_rate(memory),
        "wins": wins,
        "tries": tries,
        "per_kind": memory.get("stats", {}),
        "blocked": memory.get("blocked", []),
        "last": memory["history"][-1] if memory.get("history") else None,
    }


def report_line(title, memory):
    """Return the shared one-line agent report."""
    wins, tries = totals(memory)
    percent = int(round(hit_rate(memory) * 100))
    blocked = len(memory.get("blocked", []))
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
        "total": int(tests.get("total", 0)),
        "passed": int(tests.get("passed", 0)),
        "failed": int(tests.get("failed", 0)),
        "skipped": int(tests.get("skipped", 0)),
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
    payload = {"timestamp": utc_now(), "tests": tests, "ok": bool(ok), "detail": detail}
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


def observe(options=None):
    """Read the real repo state: version, tests, checks, CI, errors and deps."""
    opts = _options(options)
    root = repo_root(opts)
    dry_run = is_dry_run(opts)
    checks = []
    metrics = {}

    version, changelog_date, changelog_error = changelog_info(root)
    version_text = version or "unknown"

    try:
        skills = check_skills.check_root(root)
        skills_failure = None
    except Exception as exc:  # noqa: BLE001
        skills = None
        skills_failure = str(exc)

    fixable = {"skills": 0, "changes": 0, "kinds": {}, "errors_after": 0}
    if skills is not None and skills["errors"] > 0:
        try:
            plan = check_skills.check_root(root, fix=True, dry_run=True)
            fixable = {
                "skills": int(plan["fixed"]),
                "changes": int(plan["fixes"]),
                "kinds": dict(plan["fix_kinds"]),
                "errors_after": int(plan["errors"]),
            }
        except Exception as exc:  # noqa: BLE001
            fixable["error"] = str(exc)

    if skills is None:
        checks.append({"name": "skills_check", "ok": False, "detail": "check failed: " + (skills_failure or "unknown")})
        skills_metrics = {
            "total": 0,
            "clean": 0,
            "with_errors": 0,
            "with_warnings": 0,
            "errors": 0,
            "warnings": 0,
        }
        error_kinds = {}
    else:
        detail = (
            f"{skills['total']:,} skills: {skills['with_errors']:,} with errors, "
            f"{skills['with_warnings']:,} with warnings; {skills['errors']:,} errors, "
            f"{skills['warnings']:,} warnings"
        )
        if fixable["changes"]:
            detail += (
                f"; {fixable['skills']:,} skills can be fixed safely "
                f"({fixable['changes']:,} changes)"
            )
        checks.append({"name": "skills_check", "ok": skills["errors"] == 0, "detail": detail})
        skills_metrics = {
            key: int(skills[key])
            for key in ("total", "clean", "with_errors", "with_warnings", "errors", "warnings")
        }
        error_kinds = dict(skills["error_kinds"])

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

    tools = tools_readme_info(root)
    checks.append({"name": "tools_readme", "ok": tools["ok"], "detail": tools["detail"]})
    imports = imports_info(root)
    checks.append({"name": "stdlib_only", "ok": imports["ok"], "detail": imports["detail"]})
    ci = ci_info(root)

    error_strings = []
    if skills is not None:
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
    metrics["tools"] = {"files": tools["files"], "missing": tools["missing"]}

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


def make_candidate(kind, context, title, reason, expected, base, memory):
    """Build one ranked candidate with the learned success rate."""
    learned = rate(kind, memory)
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
    candidates = []
    metrics = observation.get("metrics") or {}
    skills = metrics.get("skills") or {}
    fixable = metrics.get("fixable") or {}
    errors = int(skills.get("errors", 0))
    total = int(skills.get("total", 0))
    fix_skills = int(fixable.get("skills", 0))
    changes = int(fixable.get("changes", 0))
    if errors > 0 and fix_skills > 0 and changes > 0:
        kinds = fixable.get("kinds") or {}
        risk_fixes = int(kinds.get(check_skills.FIX_RISK, 0))
        error_fixes = max(changes - risk_fixes, 0)
        errors_after = fixable.get("errors_after")
        if errors_after is None:
            errors_after = max(errors - error_fixes, 0)
        candidates.append(
            make_candidate(
                "fix_skills_safe",
                "skills",
                "Fix safe skill issues",
                f"{errors:,} errors in {total:,} skills; {fix_skills:,} skills have safe fixes",
                f"about {int(errors_after):,} errors left; {fix_skills:,} skills fixed ({changes:,} changes)",
                0.95,
                memory,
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


def act(candidate, options=None):
    """Apply one safe action, or compute what would change in dry-run mode."""
    opts = _options(options)
    root = repo_root(opts)
    dry_run = is_dry_run(opts)
    kind = candidate.get("kind")
    try:
        if kind == "fix_skills_safe":
            return _act_fix_skills(root, dry_run)
        if kind == "fix_readme_count":
            return _act_readme_count(root, dry_run)
        if kind == "bump_version_consistency":
            return _act_readme_version(root, dry_run)
        if kind == "fix_tools_readme":
            return _act_tools_readme(root, dry_run)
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


def learn(candidate, result, options=None):
    """Save the outcome in memory and return the new memory summary."""
    opts = _options(options)
    path = memory_path(opts)
    memory = load_memory(path)
    stamp = utc_now()
    kind = str(candidate.get("kind", "unknown"))
    context = str(candidate.get("context", ""))
    ok = bool(result.get("ok"))
    detail = str(result.get("detail", ""))
    if len(detail) > 500:
        detail = detail[:497] + "..."

    stats = memory["stats"].get(kind)
    if not isinstance(stats, dict):
        stats = {"wins": 0, "losses": 0, "tries": 0, "last": stamp}
        memory["stats"][kind] = stats
    stats["tries"] = int(stats.get("tries", 0)) + 1
    if ok:
        stats["wins"] = int(stats.get("wins", 0)) + 1
    else:
        stats["losses"] = int(stats.get("losses", 0)) + 1
    stats["last"] = stamp

    history = list(memory["history"])
    history.append(
        {
            "ts": stamp,
            "kind": kind,
            "context": context,
            "score": candidate.get("score", 0),
            "ok": ok,
            "detail": detail,
        }
    )
    if len(history) > HISTORY_LIMIT:
        history = history[-HISTORY_LIMIT:]
    memory["history"] = history

    blocked = list(memory["blocked"])
    if ok:
        blocked = [
            item
            for item in blocked
            if not (isinstance(item, dict) and item.get("kind") == kind and item.get("context") == context)
        ]
    else:
        failures, since = _failure_streak(history, kind, context)
        if failures >= 2:
            found = False
            for item in blocked:
                if not isinstance(item, dict):
                    continue
                if item.get("kind") == kind and item.get("context") == context:
                    item["failures"] = failures
                    item["since"] = since or item.get("since") or stamp
                    found = True
                    break
            if not found:
                blocked.append(
                    {
                        "kind": kind,
                        "context": context,
                        "failures": failures,
                        "since": since or stamp,
                    }
                )
    memory["blocked"] = blocked
    save_memory(path, memory)
    return summarize(memory)


def run_cycle(options=None):
    """Run one observe, decide, act, learn cycle."""
    opts = _options(options)
    dry_run = is_dry_run(opts)
    path = memory_path(opts)
    observation = observe(opts)
    memory = load_memory(path)
    candidates = decide(observation, memory)
    blocked = {
        (item.get("kind"), item.get("context"))
        for item in memory.get("blocked", [])
        if isinstance(item, dict)
    }
    open_candidates = [
        candidate
        for candidate in candidates
        if (candidate.get("kind"), candidate.get("context")) not in blocked
    ]
    chosen = open_candidates[0] if open_candidates else None
    result = None
    if chosen is not None:
        act_options = dict(opts)
        if dry_run:
            act_options["dryRun"] = True
        result = act(chosen, act_options)
        if not dry_run:
            learn(chosen, result, opts)
            memory = load_memory(path)
    summary = summarize(memory)
    title = chosen["title"] if chosen else "nothing to do"
    return {
        "observation": observation,
        "candidates": candidates,
        "chosen": chosen,
        "result": result,
        "memory": {
            "hit_rate": summary["hit_rate"],
            "per_kind": summary["per_kind"],
            "blocked": summary["blocked"],
        },
        "report_line": report_line(title, memory),
    }


def status(options=None):
    """Return the memory summary."""
    return summarize(load_memory(memory_path(options)))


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
            title = last.get("kind") if isinstance(last, dict) else "nothing to do"
            memory = {
                "stats": summary["per_kind"],
                "blocked": summary["blocked"],
                "history": [],
            }
            print(report_line(title or "nothing to do", memory))
            if isinstance(last, dict):
                state = "ok" if last.get("ok") else "failed"
                print(f"  last: {last.get('kind')} · {state} · {last.get('detail', '')}")
            else:
                print("  last: none")
            if summary["per_kind"]:
                print("  kinds:")
                for kind in sorted(summary["per_kind"]):
                    stats = summary["per_kind"][kind]
                    print(
                        f"    {kind}: {stats.get('wins', 0)} wins, "
                        f"{stats.get('losses', 0)} losses, {stats.get('tries', 0)} tries"
                    )
            if summary["blocked"]:
                print("  blocked:")
                for item in summary["blocked"]:
                    print(
                        f"    {item.get('kind')} [{item.get('context')}]: "
                        f"{item.get('failures', 0)} failures since {item.get('since', '')}"
                    )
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
