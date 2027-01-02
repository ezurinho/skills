#!/usr/bin/env python3
"""Tests for the skill library tools with small temp fixtures."""

import csv
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS_DIR)

import agent  # noqa: E402
import check_skills  # noqa: E402
import find_skill  # noqa: E402
import list_by_tag  # noqa: E402
import skill_meta  # noqa: E402
import sync_skills  # noqa: E402


def write_skill(root, folder, text):
    path = os.path.join(root, folder)
    os.makedirs(path, exist_ok=True)
    with open(os.path.join(path, "SKILL.md"), "w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def write_file(root, name, text):
    path = os.path.join(root, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def skill_text(name, description="Does a test job.", risk="low", date="2026-03-06",
               author="alice", tags=None, tools=None, extra=""):
    lines = ["---", "name: " + name, "description: " + description]
    if risk is not None:
        lines.append("risk: " + risk)
    lines.append("source: community")
    if date is not None:
        lines.append("date_added: '" + date + "'")
    if author is not None:
        lines.append("author: " + author)
    if tags is not None:
        lines.append("tags:")
        for tag in tags:
            lines.append("- " + tag)
    if tools is not None:
        lines.append("tools:")
        for tool in tools:
            lines.append("- " + tool)
    if extra:
        lines.append(extra)
    lines.extend(["---", "", "# " + name, "", "Body text."])
    return "\n".join(lines) + "\n"


def run_tool(script, args):
    cmd = [sys.executable, os.path.join(TOOLS_DIR, script)] + list(args)
    kwargs = {"capture_output": True, "text": True, "encoding": "utf-8"}
    if os.name == "nt":
        kwargs["creationflags"] = 0x08000000
    return subprocess.run(cmd, **kwargs)


class TempRootCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()


class ParserTests(unittest.TestCase):
    def test_quotes_and_inline_list(self):
        text = (
            "---\n"
            "name: 'alpha'\n"
            'description: "Use when: x, y."\n'
            "risk: critical\n"
            'date_added: "2026-12-01"\n'
            'tags: "[web, api]"\n'
            "tools: [claude, codex]\n"
            "---\n"
        )
        fields, multiline, error = skill_meta.parse_front_matter(text)
        self.assertIsNone(error)
        self.assertEqual(fields["name"], "alpha")
        self.assertEqual(fields["description"], "Use when: x, y.")
        self.assertEqual(fields["tags"], ["web", "api"])
        self.assertEqual(fields["tools"], ["claude", "codex"])
        self.assertEqual(multiline, set())

    def test_block_list_and_block_scalar(self):
        text = (
            "---\r\n"
            "name: alpha\r\n"
            "description: >-\r\n"
            "  First line.\r\n"
            "  Second line.\r\n"
            "tags:\r\n"
            "- one\r\n"
            "- two\r\n"
            "tools:\r\n"
            "  - claude\r\n"
            "  - cursor\r\n"
            "---\r\n"
        )
        fields, multiline, error = skill_meta.parse_front_matter(text)
        self.assertIsNone(error)
        self.assertEqual(fields["description"], "First line. Second line.")
        self.assertIn("description", multiline)
        self.assertEqual(fields["tags"], ["one", "two"])
        self.assertEqual(fields["tools"], ["claude", "cursor"])
        self.assertNotIn("tags", multiline)

    def test_bom_and_comments(self):
        text = "\ufeff---\n# a comment\nname: alpha\ndescription: ok\n---\n"
        fields, multiline, error = skill_meta.parse_front_matter(text)
        self.assertIsNone(error)
        self.assertEqual(fields["name"], "alpha")
        self.assertEqual(fields["description"], "ok")

    def test_errors(self):
        self.assertEqual(skill_meta.parse_front_matter("# Title\n")[2], "no front matter")
        self.assertEqual(
            skill_meta.parse_front_matter("---\nname: alpha\n")[2],
            "front matter is not closed",
        )

    def test_dates(self):
        self.assertTrue(check_skills.is_date("2026-03-06"))
        self.assertTrue(check_skills.is_date("2024-02-29"))
        self.assertFalse(check_skills.is_date("2026-02-30"))
        self.assertFalse(check_skills.is_date("2026-3-6"))
        self.assertFalse(check_skills.is_date("March 6, 2026"))

    def test_format_scalar_roundtrip(self):
        values = [
            "Plain text.",
            'Has: colon and "quotes".',
            "Backslash \\ path",
            "it's fine",
            "ends with colon:",
            "hash # tag",
            "- dash start",
            "007",
            "true",
            '"quoted start',
            'Say "hi" now',
        ]
        for value in values:
            text = "---\nname: alpha\ndescription: " + check_skills.format_scalar(value) + "\n---\n"
            fields, _, error = skill_meta.parse_front_matter(text)
            self.assertIsNone(error)
            self.assertEqual(fields["description"], value, value)
        self.assertEqual(check_skills.format_scalar("Plain text."), "Plain text.")
        self.assertEqual(check_skills.format_scalar("Has: colon"), '"Has: colon"')
        self.assertEqual(check_skills.format_scalar("007"), '"007"')


class CheckTests(TempRootCase):
    def test_large_front_matter_fallback(self):
        pad = "x" * 5000
        text = "---\nname: big\ndescription: Big one.\nnotes: " + pad + "\n---\nBody\n"
        write_skill(self.root, "big", text)
        fields, _, error = skill_meta.read_front_matter(
            os.path.join(self.root, "big", "SKILL.md")
        )
        self.assertIsNone(error)
        self.assertEqual(fields["name"], "big")
        self.assertEqual(fields["description"], "Big one.")
        write_skill(self.root, "huge", "---\nname: huge\ndescription: x\nnotes: " + ("y" * 70000))
        parsed = skill_meta.read_front_matter(os.path.join(self.root, "huge", "SKILL.md"))
        self.assertEqual(parsed[2], "front matter is not closed")

    def test_valid_skills_are_clean(self):
        write_skill(self.root, "alpha", skill_text(
            "alpha", risk="low", date="2026-03-06", author="alice",
            tags=["testing", "search"], tools=["claude-code", "cursor"],
        ))
        write_skill(self.root, "beta", skill_text(
            "beta", description='"Beta: does "quoted" work?"', risk="critical",
            date="2026-12-01", author="bob", tags=["web"], tools=["codex"],
        ))
        result = check_skills.check_root(self.root)
        self.assertEqual(result["total"], 2)
        self.assertEqual(result["clean"], 2)
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)

    def test_no_front_matter(self):
        write_skill(self.root, "broken", "# No front matter\n\nJust text.\n")
        result = check_skills.check_root(self.root)
        self.assertEqual(result["errors"], 1)
        self.assertEqual(result["error_kinds"]["no front matter"], 1)

    def test_unclosed_front_matter(self):
        write_skill(self.root, "broken", "---\nname: broken\ndescription: x\n")
        result = check_skills.check_root(self.root)
        self.assertEqual(result["error_kinds"]["front matter is not closed"], 1)

    def test_name_mismatch_and_missing(self):
        write_skill(self.root, "alpha", skill_text("other"))
        write_skill(self.root, "beta", "---\ndescription: No name here.\n---\n")
        result = check_skills.check_root(self.root)
        self.assertEqual(result["error_kinds"]["name does not match folder"], 1)
        self.assertEqual(result["error_kinds"]["missing name"], 1)

    def test_description_checks(self):
        write_skill(self.root, "missing", "---\nname: missing\n---\n")
        write_skill(self.root, "empty", "---\nname: empty\ndescription: ''\n---\n")
        write_skill(self.root, "block", (
            "---\nname: block\ndescription: >-\n  Line one.\n  Line two.\n---\n"
        ))
        write_skill(self.root, "wrapped", (
            "---\nname: wrapped\ndescription: Starts here\n  and ends here.\n---\n"
        ))
        result = check_skills.check_root(self.root)
        self.assertEqual(result["error_kinds"]["missing description"], 2)
        self.assertEqual(result["error_kinds"]["description is not one line"], 2)

    def test_risk_checks(self):
        write_skill(self.root, "bad", skill_text("bad", risk="safe"))
        write_skill(self.root, "missing", skill_text("missing", risk=None))
        write_skill(self.root, "upper", skill_text("upper", risk="HIGH", tags=["a"], tools=["b"]))
        write_skill(self.root, "good", skill_text("good", risk="high", tags=["a"], tools=["b"]))
        result = check_skills.check_root(self.root)
        self.assertEqual(result["error_kinds"]["risk is not low, medium, high or critical"], 1)
        self.assertEqual(result["warning_kinds"]["missing risk"], 1)
        self.assertEqual(result["warning_kinds"]["risk is not lowercase"], 1)
        self.assertEqual(result["clean"], 1)

    def test_date_checks(self):
        write_skill(self.root, "bad1", skill_text("bad1", date="2026-13-40"))
        write_skill(self.root, "bad2", skill_text("bad2", date="March 6, 2026"))
        write_skill(self.root, "missing", skill_text("missing", date=None))
        write_skill(self.root, "good", skill_text("good", date="2024-02-29", tags=["a"], tools=["b"]))
        result = check_skills.check_root(self.root)
        self.assertEqual(result["error_kinds"]["date_added is not a date"], 2)
        self.assertEqual(result["warning_kinds"]["missing date_added"], 1)
        self.assertEqual(result["clean"], 1)

    def test_tags_and_tools_checks(self):
        write_skill(self.root, "comma", (
            "---\nname: comma\ndescription: x\nrisk: low\ndate_added: '2026-03-06'\n"
            "tags: web, api\ntools: Read, Write\n---\n"
        ))
        write_skill(self.root, "empty", (
            "---\nname: empty\ndescription: x\nrisk: low\ndate_added: '2026-03-06'\n"
            "tags: []\ntools:\n---\n"
        ))
        write_skill(self.root, "missing", (
            "---\nname: missing\ndescription: x\nrisk: low\ndate_added: '2026-03-06'\n---\n"
        ))
        result = check_skills.check_root(self.root)
        self.assertEqual(result["error_kinds"]["tags is not a list"], 1)
        self.assertEqual(result["error_kinds"]["tools is not a list"], 1)
        self.assertEqual(result["warning_kinds"]["tags list is empty"], 1)
        self.assertEqual(result["warning_kinds"]["tools list is empty"], 1)
        self.assertEqual(result["warning_kinds"]["missing tags"], 1)
        self.assertEqual(result["warning_kinds"]["missing tools"], 1)

    def test_missing_skill_file_and_skipped_dirs(self):
        os.makedirs(os.path.join(self.root, "empty-folder"))
        write_skill(self.root, "tools", skill_text("tools"))
        write_skill(self.root, ".hidden", skill_text(".hidden"))
        os.makedirs(os.path.join(self.root, "tools", "inner"))
        with open(os.path.join(self.root, "tools", "inner", "SKILL.md"), "w", encoding="utf-8") as handle:
            handle.write("broken")
        with open(os.path.join(self.root, "README.md"), "w", encoding="utf-8") as handle:
            handle.write("# Notes\n")
        result = check_skills.check_root(self.root)
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["error_kinds"]["missing SKILL.md"], 1)

    def test_risk_counts_and_items(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["a"], tools=["b"]))
        write_skill(
            self.root,
            "danger",
            skill_text("danger", description="Runs system changes.", risk="critical", tags=["a"], tools=["b"]),
        )
        write_skill(self.root, "missing", skill_text("missing", risk=None, tags=["a"], tools=["b"]))
        write_skill(self.root, "odd", skill_text("odd", risk="unknown", tags=["a"], tools=["b"]))
        write_skill(self.root, "broken", "# No front matter\n")
        result = check_skills.check_root(self.root)
        self.assertEqual(result["risk_counts"]["low"], 1)
        self.assertEqual(result["risk_counts"]["critical"], 1)
        self.assertEqual(result["risk_counts"]["missing"], 1)
        self.assertEqual(result["risk_counts"]["invalid"], 1)
        self.assertEqual(result["risk_counts"]["no front matter"], 1)
        self.assertEqual(result["risk_items"], [("danger", "critical", "Runs system changes.")])

    def test_duplicate_descriptions(self):
        shared = "This is a long shared description for tests."
        write_skill(self.root, "alpha-one", skill_text("alpha-one", description=shared, tags=["a"], tools=["b"]))
        write_skill(
            self.root,
            "alpha-two",
            skill_text("alpha-two", description=shared, risk="high", tags=["a"], tools=["b"]),
        )
        write_skill(
            self.root,
            "beta",
            skill_text(
                "beta",
                description="A different long description for the beta skill.",
                tags=["a"],
                tools=["b"],
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(
            result["duplicate_descriptions"],
            [{"description": shared, "items": [["alpha-one", "low"], ["alpha-two", "high"]]}],
        )

    def test_tag_counts(self):
        write_skill(self.root, "one", skill_text("one", tags=["Web", "web", "API"], tools=["b"]))
        write_skill(self.root, "two", skill_text("two", tags=[], tools=["b"]))
        write_skill(self.root, "broken", "# No front matter\n")
        result = check_skills.check_root(self.root)
        self.assertEqual(result["tagged_skills"], 1)
        self.assertEqual(result["untagged_skills"], 2)
        self.assertEqual(result["tag_counts"]["web"], 1)
        self.assertEqual(result["tag_counts"]["api"], 1)

    def test_tool_counts(self):
        write_skill(
            self.root,
            "one",
            skill_text("one", tags=["web"], tools=["Claude-Code", "cursor"]),
        )
        write_skill(self.root, "two", skill_text("two", tags=["web"], tools=[]))
        write_skill(self.root, "broken", "# No front matter\n")
        result = check_skills.check_root(self.root)
        self.assertEqual(result["tooled_skills"], 1)
        self.assertEqual(result["untooled_skills"], 2)
        self.assertEqual(result["tool_counts"]["claude-code"], 1)
        self.assertEqual(result["tool_counts"]["cursor"], 1)

    def test_empty_body_and_source_counts(self):
        write_skill(
            self.root,
            "with-body",
            skill_text("with-body", author="alice", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "no-body",
            (
                "---\nname: no-body\ndescription: Has no body text.\nrisk: low\n"
                "source: community\ndate_added: '2026-03-06'\nauthor: bob\n"
                "tags: [web]\ntools: [claude-code]\n---\n\n   \n"
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["empty_body_skills"], ["no-body"])
        self.assertEqual(result["sourced_skills"], 2)
        self.assertEqual(result["unsourced_skills"], 0)
        self.assertEqual(result["source_counts"]["community"], 2)
        self.assertEqual(result["authored_skills"], 2)
        self.assertEqual(result["author_counts"]["alice"], 1)
        self.assertEqual(result["author_counts"]["bob"], 1)

    def test_date_counts(self):
        write_skill(
            self.root,
            "old-one",
            skill_text("old-one", date="2025-12-01", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "new-one",
            skill_text("new-one", date="2026-01-15", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "new-two",
            skill_text("new-two", date="2026-03-06", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "no-date",
            skill_text("no-date", date=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "bad-date",
            skill_text("bad-date", date="2026-13-40", tags=["web"], tools=["claude-code"]),
        )
        write_skill(self.root, "no-front", "# No front matter\n")
        result = check_skills.check_root(self.root)
        self.assertEqual(result["dated_skills"], 3)
        self.assertEqual(result["undated_skills"], 3)
        self.assertEqual(result["date_missing_skills"], 1)
        self.assertEqual(result["date_invalid_skills"], 1)
        self.assertEqual(result["date_no_front_matter"], 1)
        self.assertEqual(result["date_counts"]["2025-12"], 1)
        self.assertEqual(result["date_counts"]["2026-01"], 1)
        self.assertEqual(result["date_counts"]["2026-03"], 1)
        self.assertEqual(result["year_counts"]["2025"], 1)
        self.assertEqual(result["year_counts"]["2026"], 2)

    def test_date_risky_counts(self):
        write_skill(
            self.root,
            "low-jan",
            skill_text("low-jan", risk="low", date="2026-01-10", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "high-jan",
            skill_text("high-jan", risk="high", date="2026-01-20", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "critical-feb",
            skill_text("critical-feb", risk="critical", date="2026-02-05", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "low-feb",
            skill_text("low-feb", risk="low", date="2026-02-15", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "high-mar",
            skill_text("high-mar", risk="high", date="2026-03-01", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "high-nodate",
            skill_text("high-nodate", risk="high", date=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "high-baddate",
            skill_text("high-baddate", risk="high", date="not-a-date", tags=["web"], tools=["claude-code"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["dated_skills"], 5)
        self.assertEqual(result["risky_dated_skills"], 3)
        self.assertEqual(result["date_counts"]["2026-01"], 2)
        self.assertEqual(result["date_counts"]["2026-02"], 2)
        self.assertEqual(result["date_counts"]["2026-03"], 1)
        self.assertEqual(result["date_risky_counts"]["2026-01"], 1)
        self.assertEqual(result["date_risky_counts"]["2026-02"], 1)
        self.assertEqual(result["date_risky_counts"]["2026-03"], 1)
        self.assertEqual(result["date_risky_counts"].get("2026-04", 0), 0)

    def test_date_clean_counts(self):
        write_skill(
            self.root,
            "clean-mar",
            skill_text("clean-mar", date="2026-03-06", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "clean-apr",
            skill_text("clean-apr", date="2026-04-01", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-mar",
            skill_text("warn-mar", date="2026-03-10", tags=["web"], tools=[]),
        )
        write_skill(
            self.root,
            "error-may",
            skill_text(
                "error-may", risk="weird", date="2026-05-01", tags=["web"], tools=["claude-code"]
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["clean"], 2)
        self.assertEqual(result["clean_dated_skills"], 2)
        self.assertEqual(result["date_clean_counts"]["2026-03"], 1)
        self.assertEqual(result["date_clean_counts"]["2026-04"], 1)
        self.assertEqual(result["date_clean_counts"].get("2026-05", 0), 0)

    def test_date_warning_counts(self):
        write_skill(
            self.root,
            "clean-jan",
            skill_text("clean-jan", date="2026-01-10", author="alice", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-jan",
            skill_text("warn-jan", date="2026-01-20", tags=["web"], tools=[]),
        )
        write_skill(
            self.root,
            "clean-feb",
            skill_text("clean-feb", date="2026-02-05", author="alice", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-feb",
            skill_text("warn-feb", date="2026-02-15", tags=["web"], tools=[]),
        )
        write_skill(
            self.root,
            "clean-mar",
            skill_text("clean-mar", date="2026-03-01", author="alice", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-mar",
            skill_text("warn-mar", date="2026-03-05", tags=["web"], tools=[]),
        )
        write_skill(
            self.root,
            "warn-nodate",
            skill_text("warn-nodate", date=None, tags=["web"], tools=[]),
        )
        write_skill(
            self.root,
            "warn-baddate",
            skill_text("warn-baddate", date="not-a-date", tags=["web"], tools=[]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["dated_skills"], 6)
        self.assertEqual(result["warning_dated_skills"], 3)
        self.assertEqual(result["date_counts"]["2026-01"], 2)
        self.assertEqual(result["date_counts"]["2026-02"], 2)
        self.assertEqual(result["date_counts"]["2026-03"], 2)
        self.assertEqual(result["date_warning_counts"]["2026-01"], 1)
        self.assertEqual(result["date_warning_counts"]["2026-02"], 1)
        self.assertEqual(result["date_warning_counts"]["2026-03"], 1)
        self.assertEqual(result["date_warning_counts"].get("2026-04", 0), 0)

    def test_risk_warning_counts(self):
        write_skill(
            self.root,
            "critical-clean",
            skill_text("critical-clean", risk="critical", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "critical-warn",
            skill_text("critical-warn", risk="critical", tags=["web"], tools=[]),
        )
        write_skill(
            self.root,
            "low-clean",
            skill_text("low-clean", risk="low", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "low-warn",
            skill_text("low-warn", risk="low", date=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "missing-risk",
            skill_text("missing-risk", risk=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "invalid-risk",
            skill_text("invalid-risk", risk="unknown", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "medium-clean",
            skill_text("medium-clean", risk="medium", tags=["web"], tools=["claude-code"]),
        )
        write_skill(self.root, "broken", "# No front matter\n")
        result = check_skills.check_root(self.root)
        self.assertEqual(result["risk_counts"]["critical"], 2)
        self.assertEqual(result["risk_counts"]["low"], 2)
        self.assertEqual(result["risk_counts"]["medium"], 1)
        self.assertEqual(result["risk_counts"]["missing"], 1)
        self.assertEqual(result["risk_counts"]["invalid"], 1)
        self.assertEqual(result["risk_counts"]["no front matter"], 1)
        self.assertEqual(result["risk_warning_counts"]["critical"], 1)
        self.assertEqual(result["risk_warning_counts"]["low"], 1)
        self.assertEqual(result["risk_warning_counts"]["missing"], 1)
        self.assertEqual(result["risk_warning_counts"].get("medium", 0), 0)
        self.assertEqual(result["risk_warning_counts"].get("invalid", 0), 0)
        self.assertEqual(result["risk_warning_counts"].get("no front matter", 0), 0)

    def test_warning_pair_counts(self):
        write_skill(
            self.root,
            "pair-a",
            skill_text("pair-a", tags=None, tools=None),
        )
        write_skill(
            self.root,
            "pair-b",
            skill_text("pair-b", date=None, tags=None, tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "pair-c",
            skill_text("pair-c", date=None, tags=["web"], tools=None),
        )
        write_skill(
            self.root,
            "pair-d",
            skill_text("pair-d", date=None, tags=None, tools=None),
        )
        write_skill(
            self.root,
            "single-warning",
            skill_text("single-warning", tags=None, tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "clean-skill",
            skill_text("clean-skill", tags=["web"], tools=["claude-code"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["with_warnings"], 5)
        self.assertEqual(result["warning_pair_counts"]["missing tags + missing tools"], 2)
        self.assertEqual(result["warning_pair_counts"]["missing date_added + missing tags"], 2)
        self.assertEqual(result["warning_pair_counts"]["missing date_added + missing tools"], 2)
        self.assertEqual(len(result["warning_pair_counts"]), 3)
        self.assertEqual(result["warning_pair_counts"].get("missing risk + missing tags", 0), 0)

    def test_source_clean_counts(self):
        write_skill(
            self.root,
            "clean-source-skill",
            skill_text("clean-source-skill", tags=["web"], tools=["claude-code"]).replace(
                "source: community", "source: clean-source"
            ),
        )
        write_skill(
            self.root,
            "warn-source-skill",
            skill_text("warn-source-skill", tags=None, tools=None, date=None, risk=None).replace(
                "source: community", "source: warn-source"
            ),
        )
        write_skill(
            self.root,
            "error-source-skill",
            skill_text("error-source-skill", risk="weird", tags=["web"], tools=["claude-code"]).replace(
                "source: community", "source: error-source"
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["clean"], 1)
        self.assertEqual(result["clean_sourced_skills"], 1)
        self.assertEqual(result["source_clean_counts"]["clean-source"], 1)
        self.assertEqual(result["source_clean_counts"].get("warn-source", 0), 0)
        self.assertEqual(result["source_clean_counts"].get("error-source", 0), 0)

    def test_tag_pair_counts(self):
        write_skill(self.root, "pair-a", skill_text("pair-a", tags=["web", "api"]))
        write_skill(self.root, "pair-b", skill_text("pair-b", tags=["api", "web"]))
        write_skill(self.root, "pair-c", skill_text("pair-c", tags=["web", "tools"]))
        write_skill(self.root, "pair-d", skill_text("pair-d", tags=["web"]))
        write_skill(
            self.root, "pair-e", skill_text("pair-e", tags=["web", "api", "tools"])
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["tagged_skills"], 5)
        self.assertEqual(result["tag_pair_total"], 3)
        self.assertEqual(result["tag_pair_counts"]["api + web"], 3)
        self.assertEqual(result["tag_pair_counts"]["tools + web"], 2)
        self.assertEqual(result["tag_pair_counts"]["api + tools"], 1)
        self.assertEqual(result["tag_pair_counts"].get("api + seo", 0), 0)

    def test_tag_pair_clean_counts(self):
        write_skill(
            self.root,
            "pair-a",
            skill_text("pair-a", tags=["web", "api"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "pair-b",
            skill_text("pair-b", tags=["api", "web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "pair-c",
            skill_text(
                "pair-c", date=None, tags=["web", "api", "tools"], tools=["claude-code"]
            ),
        )
        write_skill(
            self.root,
            "pair-d",
            skill_text("pair-d", tags=["web"], tools=["claude-code"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["clean"], 3)
        self.assertEqual(result["clean_tagged_skills"], 3)
        self.assertEqual(result["tag_pair_clean_total"], 1)
        self.assertEqual(result["tag_pair_clean_counts"]["api + web"], 2)
        self.assertEqual(result["tag_pair_clean_counts"].get("api + tools", 0), 0)

    def test_tag_pair_warning_counts(self):
        write_skill(
            self.root,
            "pair-a",
            skill_text("pair-a", tags=["web", "api"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "pair-b",
            skill_text("pair-b", date=None, tags=["api", "web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "pair-c",
            skill_text(
                "pair-c", date=None, tags=["web", "api", "tools"], tools=["claude-code"]
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["warning_tagged_skills"], 2)
        self.assertEqual(result["tag_pair_warning_total"], 3)
        self.assertEqual(result["tag_pair_warning_counts"]["api + web"], 2)
        self.assertEqual(result["tag_pair_warning_counts"]["api + tools"], 1)
        self.assertEqual(result["tag_pair_warning_counts"]["tools + web"], 1)
        self.assertEqual(result["tag_pair_warning_counts"].get("web + web", 0), 0)

    def test_tag_clean_counts(self):
        write_skill(
            self.root, "clean-a", skill_text("clean-a", tags=["web", "api"], tools=["claude-code"])
        )
        write_skill(
            self.root, "clean-b", skill_text("clean-b", tags=["web"], tools=["claude-code"])
        )
        write_skill(
            self.root,
            "warn-c",
            skill_text("warn-c", tags=["web"], tools=None),
        )
        write_skill(
            self.root,
            "error-d",
            skill_text("error-d", risk="weird", tags=["api"], tools=["claude-code"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["clean"], 2)
        self.assertEqual(result["clean_tagged_skills"], 2)
        self.assertEqual(result["tag_clean_counts"]["web"], 2)
        self.assertEqual(result["tag_clean_counts"]["api"], 1)
        self.assertEqual(result["tag_clean_counts"].get("missing-tag", 0), 0)

    def test_tool_clean_counts(self):
        write_skill(
            self.root,
            "clean-a",
            skill_text("clean-a", tags=["web"], tools=["claude-code", "cursor"]),
        )
        write_skill(
            self.root,
            "clean-b",
            skill_text("clean-b", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-c",
            skill_text("warn-c", date=None, tags=["web"], tools=["cursor"]),
        )
        write_skill(
            self.root,
            "error-d",
            skill_text("error-d", risk="weird", tags=["web"], tools=["claude-code", "cursor"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["clean"], 2)
        self.assertEqual(result["clean_tooled_skills"], 2)
        self.assertEqual(result["tool_clean_counts"]["claude-code"], 2)
        self.assertEqual(result["tool_clean_counts"]["cursor"], 1)
        self.assertEqual(result["tool_clean_counts"].get("missing-tool", 0), 0)

    def test_tool_pair_counts(self):
        write_skill(self.root, "pair-a", skill_text("pair-a", tools=["claude-code", "cursor"]))
        write_skill(self.root, "pair-b", skill_text("pair-b", tools=["claude-code", "cursor"]))
        write_skill(
            self.root,
            "pair-c",
            skill_text("pair-c", tools=["claude-code", "cursor", "codex"]),
        )
        write_skill(self.root, "pair-d", skill_text("pair-d", tools=["claude-code"]))
        result = check_skills.check_root(self.root)
        self.assertEqual(result["tooled_skills"], 4)
        self.assertEqual(result["tool_pair_total"], 3)
        self.assertEqual(result["tool_pair_counts"]["claude-code + cursor"], 3)
        self.assertEqual(result["tool_pair_counts"]["claude-code + codex"], 1)
        self.assertEqual(result["tool_pair_counts"]["codex + cursor"], 1)
        self.assertEqual(result["tool_pair_counts"].get("claude-code + gemini", 0), 0)

    def test_tool_pair_clean_counts(self):
        write_skill(
            self.root,
            "pair-a",
            skill_text("pair-a", tags=["web"], tools=["claude-code", "cursor"]),
        )
        write_skill(
            self.root,
            "pair-b",
            skill_text("pair-b", tags=["web"], tools=["claude-code", "cursor"]),
        )
        write_skill(
            self.root,
            "pair-c",
            skill_text(
                "pair-c", date=None, tags=["web"], tools=["claude-code", "cursor", "codex"]
            ),
        )
        write_skill(
            self.root,
            "pair-d",
            skill_text("pair-d", tags=["web"], tools=["claude-code"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["clean"], 3)
        self.assertEqual(result["clean_tooled_skills"], 3)
        self.assertEqual(result["tool_pair_clean_total"], 1)
        self.assertEqual(result["tool_pair_clean_counts"]["claude-code + cursor"], 2)
        self.assertEqual(result["tool_pair_clean_counts"].get("claude-code + codex", 0), 0)

    def test_tool_pair_warning_counts(self):
        write_skill(
            self.root,
            "pair-a",
            skill_text("pair-a", tags=["web"], tools=["claude-code", "cursor"]),
        )
        write_skill(
            self.root,
            "pair-b",
            skill_text("pair-b", date=None, tags=["web"], tools=["claude-code", "cursor"]),
        )
        write_skill(
            self.root,
            "pair-c",
            skill_text(
                "pair-c", date=None, tags=["web"], tools=["claude-code", "cursor", "codex"]
            ),
        )
        write_skill(
            self.root,
            "pair-d",
            skill_text("pair-d", date=None, tags=["web"], tools=["claude-code"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["warning_tooled_skills"], 3)
        self.assertEqual(result["tool_pair_warning_total"], 3)
        self.assertEqual(result["tool_pair_warning_counts"]["claude-code + cursor"], 2)
        self.assertEqual(result["tool_pair_warning_counts"]["claude-code + codex"], 1)
        self.assertEqual(result["tool_pair_warning_counts"]["codex + cursor"], 1)
        self.assertEqual(result["tool_pair_warning_counts"].get("claude-code + gemini", 0), 0)

    def test_author_clean_counts(self):
        write_skill(
            self.root,
            "clean-a",
            skill_text("clean-a", author="alice", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "clean-b",
            skill_text("clean-b", author="alice", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "clean-c",
            skill_text("clean-c", author="carol", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-d",
            skill_text("warn-d", author="bob", date=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "error-e",
            skill_text("error-e", author="bob", risk="weird", tags=["web"], tools=["claude-code"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["clean"], 3)
        self.assertEqual(result["clean_authored_skills"], 3)
        self.assertEqual(result["author_clean_counts"]["alice"], 2)
        self.assertEqual(result["author_clean_counts"]["carol"], 1)
        self.assertEqual(result["author_clean_counts"].get("bob", 0), 0)
        self.assertEqual(result["author_counts"]["alice"], 2)
        self.assertEqual(result["author_counts"]["bob"], 2)
        self.assertEqual(result["author_counts"]["carol"], 1)

    def test_size_counts(self):
        write_skill(
            self.root,
            "tiny",
            skill_text("tiny", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "medium",
            skill_text("medium", tags=["web"], tools=["claude-code"], extra="# " + ("a" * 2000)),
        )
        write_skill(
            self.root,
            "large",
            skill_text("large", tags=["web"], tools=["claude-code"], extra="# " + ("b" * 20000)),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["sized_skills"], 3)
        self.assertEqual(result["size_counts"]["under 1 KB"], 1)
        self.assertEqual(result["size_counts"]["1-4 KB"], 1)
        self.assertEqual(result["size_counts"]["16-64 KB"], 1)
        self.assertEqual(result["largest_skills"][0][0], "large")
        self.assertEqual(result["largest_skills"][1][0], "medium")
        self.assertEqual(result["largest_skills"][2][0], "tiny")
        self.assertGreater(result["largest_skills"][0][1], result["largest_skills"][1][1])
        self.assertGreater(result["total_bytes"], 22000)

    def test_size_clean_counts(self):
        write_skill(
            self.root,
            "tiny-clean",
            skill_text("tiny-clean", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "medium-clean",
            skill_text(
                "medium-clean",
                tags=["web"],
                tools=["claude-code"],
                extra="# " + ("a" * 2000),
            ),
        )
        write_skill(
            self.root,
            "medium-warning",
            skill_text(
                "medium-warning",
                risk="HIGH",
                tags=["web"],
                tools=["claude-code"],
                extra="# " + ("b" * 2000),
            ),
        )
        write_skill(
            self.root,
            "medium-error",
            skill_text(
                "wrong-name",
                tags=["web"],
                tools=["claude-code"],
                extra="# " + ("c" * 2000),
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["sized_skills"], 4)
        self.assertEqual(result["clean_sized_skills"], 2)
        self.assertEqual(result["size_counts"]["under 1 KB"], 1)
        self.assertEqual(result["size_counts"]["1-4 KB"], 3)
        self.assertEqual(result["size_clean_counts"]["under 1 KB"], 1)
        self.assertEqual(result["size_clean_counts"]["1-4 KB"], 1)

    def test_size_risky_counts(self):
        write_skill(
            self.root,
            "tiny-high",
            skill_text("tiny-high", risk="high", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "medium-critical",
            skill_text(
                "medium-critical",
                risk="critical",
                tags=["web"],
                tools=["claude-code"],
                extra="# " + ("a" * 2000),
            ),
        )
        write_skill(
            self.root,
            "medium-low",
            skill_text(
                "medium-low",
                risk="low",
                tags=["web"],
                tools=["claude-code"],
                extra="# " + ("b" * 2000),
            ),
        )
        write_skill(
            self.root,
            "large-medium",
            skill_text(
                "large-medium",
                risk="medium",
                tags=["web"],
                tools=["claude-code"],
                extra="# " + ("c" * 20000),
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["sized_skills"], 4)
        self.assertEqual(result["risky_sized_skills"], 2)
        self.assertEqual(result["size_risky_counts"]["under 1 KB"], 1)
        self.assertEqual(result["size_risky_counts"]["1-4 KB"], 1)

    def test_size_warning_counts(self):
        write_skill(
            self.root,
            "tiny-clean",
            skill_text("tiny-clean", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "tiny-warning",
            skill_text("tiny-warning", tags=None, tools=None),
        )
        write_skill(
            self.root,
            "medium-warning",
            skill_text(
                "medium-warning",
                tags=None,
                tools=None,
                extra="# " + ("a" * 2000),
            ),
        )
        write_skill(
            self.root,
            "large-clean",
            skill_text(
                "large-clean",
                tags=["web"],
                tools=["claude-code"],
                extra="# " + ("b" * 20000),
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["sized_skills"], 4)
        self.assertEqual(result["warning_sized_skills"], 2)
        self.assertEqual(result["size_warning_counts"]["under 1 KB"], 1)
        self.assertEqual(result["size_warning_counts"]["1-4 KB"], 1)

    def test_description_length_clean_counts(self):
        write_skill(
            self.root,
            "tiny-desc",
            skill_text("tiny-desc", description="Tiny job.", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "long-desc",
            skill_text(
                "long-desc",
                description="Long description " + ("x" * 70),
                tags=["web"],
                tools=["claude-code"],
            ),
        )
        write_skill(
            self.root,
            "short-warning",
            skill_text(
                "short-warning",
                description="Tiny job.",
                risk="HIGH",
                tags=["web"],
                tools=["claude-code"],
            ),
        )
        write_skill(
            self.root,
            "wrong-name",
            skill_text(
                "other-name",
                description="Medium description for the test skill.",
                tags=["web"],
                tools=["claude-code"],
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["described_skills"], 4)
        self.assertEqual(result["clean_described_skills"], 2)
        self.assertEqual(result["description_length_counts"]["under_30"], 2)
        self.assertEqual(result["description_length_counts"]["30_79"], 1)
        self.assertEqual(result["description_length_counts"]["80_159"], 1)
        self.assertEqual(result["description_length_clean_counts"]["under_30"], 1)
        self.assertEqual(result["description_length_clean_counts"]["80_159"], 1)

    def test_description_length_warning_counts(self):
        write_skill(
            self.root,
            "short-clean",
            skill_text("short-clean", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "long-clean",
            skill_text(
                "long-clean",
                description="Long description " + ("x" * 70),
                tags=["web"],
                tools=["claude-code"],
            ),
        )
        write_skill(
            self.root,
            "short-warning",
            skill_text(
                "short-warning",
                description="Tiny job.",
                risk="HIGH",
                tags=["web"],
                tools=["claude-code"],
            ),
        )
        write_skill(
            self.root,
            "long-warning",
            skill_text(
                "long-warning",
                description="Long description " + ("y" * 70),
                risk="HIGH",
                tags=["web"],
                tools=["claude-code"],
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["described_skills"], 4)
        self.assertEqual(result["warning_described_skills"], 2)
        self.assertEqual(result["description_length_counts"]["under_30"], 2)
        self.assertEqual(result["description_length_counts"]["80_159"], 2)
        self.assertEqual(result["description_length_warning_counts"]["under_30"], 1)
        self.assertEqual(result["description_length_warning_counts"]["80_159"], 1)

    def test_coverage_counts(self):
        write_skill(
            self.root,
            "alpha",
            skill_text("alpha", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "no-desc",
            (
                "---\nname: no-desc\nrisk: low\ndate_added: '2026-03-06'\n---\nBody\n"
            ),
        )
        write_skill(
            self.root,
            "wrong-name",
            skill_text("other", tags=["web"], tools=["claude-code"]),
        )
        write_skill(self.root, "no-front", "# No front matter\n")
        result = check_skills.check_root(self.root)
        self.assertEqual(result["named_skills"], 2)
        self.assertEqual(result["described_skills"], 2)

    def test_description_length_counts(self):
        write_skill(
            self.root,
            "short-one",
            skill_text("short-one", description="Tiny.", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "medium-one",
            skill_text("medium-one", description="m" * 40, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "long-one",
            skill_text("long-one", description="l" * 100, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "huge-one",
            skill_text("huge-one", description="h" * 200, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "no-desc",
            "---\nname: no-desc\nrisk: low\ndate_added: '2026-03-06'\n---\nBody\n",
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["described_skills"], 4)
        self.assertEqual(
            dict(result["description_length_counts"]),
            {"under_30": 1, "30_79": 1, "80_159": 1, "160_plus": 1, "missing": 1},
        )
        self.assertEqual(
            [item[0] for item in result["shortest_descriptions"]],
            ["short-one", "medium-one", "long-one", "huge-one"],
        )
        self.assertEqual(result["shortest_descriptions"][0][1], 5)
        self.assertEqual(result["shortest_descriptions"][0][2], "Tiny.")

    def test_source_risky_counts(self):
        write_skill(
            self.root,
            "low-one",
            skill_text("low-one", risk="low", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "high-one",
            skill_text("high-one", risk="high", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "critical-one",
            skill_text("critical-one", risk="critical", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "high-two",
            skill_text("high-two", risk="high", tags=["web"], tools=["claude-code"]).replace(
                "source: community", "source: other"
            ),
        )
        write_skill(
            self.root,
            "missing-risk",
            skill_text("missing-risk", risk=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "no-source",
            skill_text("no-source", risk="high", tags=["web"], tools=["claude-code"]).replace(
                "source: community\n", ""
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["sourced_skills"], 5)
        self.assertEqual(result["source_counts"]["community"], 4)
        self.assertEqual(result["source_counts"]["other"], 1)
        self.assertEqual(dict(result["source_risky_counts"]), {"community": 2, "other": 1})

    def test_warning_skill_buckets(self):
        write_skill(
            self.root,
            "clean-one",
            skill_text("clean-one", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "one-warning",
            skill_text("one-warning", date=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "two-warning",
            skill_text("two-warning", date=None, tags=None, tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "three-warning",
            skill_text("three-warning", risk=None, date=None, tags=None, tools=["claude-code"]),
        )
        for index in range(21):
            name = f"four-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(name, risk=None, date=None, tags=None, tools=None),
            )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["with_warnings"], 24)
        self.assertEqual(result["warnings"], 90)
        self.assertEqual(
            dict(result["warning_skill_buckets"]),
            {"0": 1, "1": 1, "2": 1, "3": 1, "4_plus": 21},
        )
        self.assertEqual(len(result["most_warning_skills"]), 20)
        self.assertEqual(
            result["most_warning_skills"][0],
            ["four-00", 4, "missing risk, missing date_added, missing tags, missing tools"],
        )
        self.assertEqual(result["most_warning_skills"][-1][0], "four-19")
        self.assertNotIn("four-20", [item[0] for item in result["most_warning_skills"]])

    def test_risky_warning_skill_counts(self):
        write_skill(
            self.root,
            "low-warn",
            skill_text("low-warn", risk="low", date=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "high-clean",
            skill_text("high-clean", risk="high", tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "high-warn",
            skill_text("high-warn", risk="high", date=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "critical-warn",
            skill_text(
                "critical-warn", risk="critical", date=None, tags=None, tools=["x"]
            ),
        )
        for index in range(21):
            name = f"high-many-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name, risk="high", date=None, tags=None, tools=None
                ),
            )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["risky_warning_total"], 23)
        self.assertEqual(len(result["risky_warning_skills"]), 20)
        self.assertEqual(result["risky_warning_skills"][0][0], "high-many-00")
        self.assertEqual(result["risky_warning_skills"][0][1], "high")
        self.assertEqual(result["risky_warning_skills"][0][2], 3)
        self.assertEqual(result["risky_warning_skills"][0][3], "Does a test job.")
        self.assertEqual(result["risky_warning_skills"][-1][0], "high-many-19")
        self.assertNotIn("critical-warn", [item[0] for item in result["risky_warning_skills"]])
        self.assertNotIn("high-warn", [item[0] for item in result["risky_warning_skills"]])
        self.assertNotIn("low-warn", [item[0] for item in result["risky_warning_skills"]])
        self.assertNotIn("high-clean", [item[0] for item in result["risky_warning_skills"]])

    def test_risky_warning_source_counts(self):
        write_skill(
            self.root,
            "risky-src-a",
            skill_text(
                "risky-src-a", risk="high", date=None, tags=["web"], tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "risky-src-b",
            skill_text(
                "risky-src-b", risk="critical", date=None, tags=None, tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "risky-clean",
            skill_text(
                "risky-clean", risk="high", tags=["web"], tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "low-warn",
            skill_text(
                "low-warn", risk="low", date=None, tags=["web"], tools=["x"]
            ).replace("source: community\n", "source: other\n"),
        )
        write_skill(
            self.root,
            "risky-other",
            skill_text(
                "risky-other", risk="critical", date=None, tags=["web"], tools=["x"]
            ).replace("source: community\n", "source: other\n"),
        )
        write_skill(
            self.root,
            "risky-no-src",
            skill_text(
                "risky-no-src", risk="critical", date=None, tags=["web"], tools=["x"]
            ).replace("source: community\n", ""),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["risky_warning_total"], 4)
        self.assertEqual(result["risky_warning_sourced_skills"], 3)
        self.assertEqual(dict(result["source_risky_warning_counts"]), {"community": 2, "other": 1})

    def test_risky_warning_author_counts(self):
        write_skill(
            self.root,
            "risky-auth-a",
            skill_text(
                "risky-auth-a", risk="high", date=None, tags=["web"], tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "risky-auth-b",
            skill_text(
                "risky-auth-b", risk="critical", date=None, tags=None, tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "risky-clean",
            skill_text("risky-clean", risk="high", tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "low-warn",
            skill_text(
                "low-warn", risk="low", date=None, tags=["web"], tools=["x"], author="bob"
            ),
        )
        write_skill(
            self.root,
            "risky-other",
            skill_text(
                "risky-other", risk="critical", date=None, tags=["web"], tools=["x"], author="bob"
            ),
        )
        write_skill(
            self.root,
            "risky-no-auth",
            skill_text(
                "risky-no-auth", risk="critical", date=None, tags=["web"], tools=["x"], author=None
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["risky_warning_total"], 4)
        self.assertEqual(result["risky_warning_authored_skills"], 3)
        self.assertEqual(dict(result["author_risky_warning_counts"]), {"alice": 2, "bob": 1})

    def test_risky_warning_date_counts(self):
        write_skill(
            self.root,
            "risky-date-a",
            skill_text(
                "risky-date-a", risk="high", date="2026-03-06", tags=None, tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "risky-date-b",
            skill_text(
                "risky-date-b", risk="critical", date="2026-03-15", tags=["web"], tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "risky-date-c",
            skill_text(
                "risky-date-c", risk="high", date="2026-04-06", tags=None, tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "risky-date-d",
            skill_text(
                "risky-date-d", risk="high", date="2026-04-07", tags=None, tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "low-warn-date",
            skill_text(
                "low-warn-date", risk="low", date="2026-04-06", tags=None, tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "risky-undated",
            skill_text(
                "risky-undated", risk="critical", date=None, tags=["web"], tools=["x"]
            ),
        )
        write_skill(
            self.root,
            "risky-clean-date",
            skill_text(
                "risky-clean-date", risk="high", date="2026-05-06", tags=["web"], tools=["x"]
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["risky_warning_total"], 4)
        self.assertEqual(result["risky_warning_dated_skills"], 3)
        self.assertEqual(
            dict(result["date_risky_warning_counts"]), {"2026-03": 1, "2026-04": 2}
        )

    def test_tag_risky_counts(self):
        write_skill(
            self.root,
            "low-one",
            skill_text("low-one", risk="low", tags=["web", "mcp"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "high-one",
            skill_text("high-one", risk="high", tags=["mcp", "rust"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "critical-one",
            skill_text(
                "critical-one", risk="critical", tags=["mcp", "testing"], tools=["claude-code"]
            ),
        )
        write_skill(
            self.root,
            "high-two",
            skill_text("high-two", risk="high", tags=["rust"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "no-tags",
            skill_text("no-tags", risk="high", tags=None, tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "missing-risk",
            skill_text("missing-risk", risk=None, tags=["mcp"], tools=["claude-code"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["tagged_skills"], 5)
        self.assertEqual(result["risky_tagged_skills"], 3)
        self.assertEqual(result["tag_counts"]["mcp"], 4)
        self.assertEqual(result["tag_counts"]["web"], 1)
        self.assertEqual(dict(result["tag_risky_counts"]), {"mcp": 2, "rust": 2, "testing": 1})

    def test_tag_warning_counts(self):
        write_skill(
            self.root,
            "clean-one",
            skill_text("clean-one", tags=["web", "mcp"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-one",
            skill_text("warn-one", date=None, tags=["mcp", "rust"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-two",
            skill_text(
                "warn-two", risk=None, date=None, tags=["mcp"], tools=["claude-code"]
            ),
        )
        write_skill(
            self.root,
            "warn-three",
            skill_text("warn-three", date=None, tags=["rust"], tools=None),
        )
        write_skill(
            self.root,
            "no-tags",
            skill_text("no-tags", date=None, tags=None, tools=["claude-code"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["with_warnings"], 4)
        self.assertEqual(result["tagged_skills"], 4)
        self.assertEqual(result["warning_tagged_skills"], 3)
        self.assertEqual(result["tag_counts"]["mcp"], 3)
        self.assertEqual(result["tag_counts"]["rust"], 2)
        self.assertEqual(dict(result["tag_warning_counts"]), {"mcp": 2, "rust": 2})

    def test_tool_risky_counts(self):
        write_skill(
            self.root,
            "low-one",
            skill_text("low-one", risk="low", tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "high-one",
            skill_text("high-one", risk="high", tools=["claude-code", "cursor"]),
        )
        write_skill(
            self.root,
            "critical-one",
            skill_text("critical-one", risk="critical", tools=["cursor"]),
        )
        write_skill(
            self.root,
            "high-two",
            skill_text("high-two", risk="high", tools=["cursor"]),
        )
        write_skill(
            self.root,
            "high-three",
            skill_text("high-three", risk="high", tools=None),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["tooled_skills"], 4)
        self.assertEqual(result["risky_tooled_skills"], 3)
        self.assertEqual(result["untooled_skills"], 1)
        self.assertEqual(result["tool_counts"]["claude-code"], 2)
        self.assertEqual(result["tool_counts"]["cursor"], 3)
        self.assertEqual(dict(result["tool_risky_counts"]), {"claude-code": 1, "cursor": 3})

    def test_tool_warning_counts(self):
        write_skill(
            self.root,
            "clean-one",
            skill_text("clean-one", risk="low", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-one",
            skill_text("warn-one", date=None, tags=["web"], tools=["claude-code", "cursor"]),
        )
        write_skill(
            self.root,
            "warn-two",
            skill_text("warn-two", risk=None, date=None, tags=["web"], tools=["cursor"]),
        )
        write_skill(
            self.root,
            "warn-three",
            skill_text("warn-three", date=None, tags=["web"], tools=None),
        )
        write_skill(
            self.root,
            "clean-two",
            skill_text("clean-two", risk="low", tags=["web"], tools=["claude-code"]),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["with_warnings"], 3)
        self.assertEqual(result["tooled_skills"], 4)
        self.assertEqual(result["warning_tooled_skills"], 2)
        self.assertEqual(result["untooled_skills"], 1)
        self.assertEqual(result["tool_counts"]["claude-code"], 3)
        self.assertEqual(result["tool_counts"]["cursor"], 2)
        self.assertEqual(dict(result["tool_warning_counts"]), {"claude-code": 1, "cursor": 2})

    def test_source_warning_counts(self):
        write_skill(
            self.root,
            "clean-one",
            skill_text("clean-one", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-one",
            skill_text("warn-one", date=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-two",
            skill_text("warn-two", date=None, tags=["web"], tools=["claude-code"]).replace(
                "source: community", "source: other"
            ),
        )
        write_skill(
            self.root,
            "warn-three",
            skill_text(
                "warn-three", risk=None, date=None, tags=["web"], tools=["claude-code"]
            ).replace("source: community", "source: other"),
        )
        write_skill(
            self.root,
            "no-source",
            skill_text("no-source", tags=["web"], tools=["claude-code"]).replace(
                "source: community\n", ""
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["with_warnings"], 3)
        self.assertEqual(result["sourced_skills"], 4)
        self.assertEqual(result["warning_sourced_skills"], 3)
        self.assertEqual(result["unsourced_skills"], 1)
        self.assertEqual(result["source_counts"]["community"], 2)
        self.assertEqual(result["source_counts"]["other"], 2)
        self.assertEqual(
            dict(result["source_warning_counts"]), {"community": 1, "other": 2}
        )

    def test_author_warning_counts(self):
        write_skill(
            self.root,
            "clean-one",
            skill_text("clean-one", author="alice", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-one",
            skill_text("warn-one", author="alice", date=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-two",
            skill_text("warn-two", author="bob", date=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-three",
            skill_text(
                "warn-three", author="bob", risk=None, date=None, tags=["web"], tools=["claude-code"]
            ),
        )
        write_skill(
            self.root,
            "no-author",
            skill_text("no-author", tags=["web"], tools=["claude-code"]).replace(
                "author: alice\n", ""
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["with_warnings"], 3)
        self.assertEqual(result["authored_skills"], 4)
        self.assertEqual(result["warning_authored_skills"], 3)
        self.assertEqual(result["unauthored_skills"], 1)
        self.assertEqual(result["author_counts"]["alice"], 2)
        self.assertEqual(result["author_counts"]["bob"], 2)
        self.assertEqual(
            dict(result["author_warning_counts"]), {"alice": 1, "bob": 2}
        )

    def test_author_risky_counts(self):
        write_skill(
            self.root,
            "low-one",
            skill_text("low-one", risk="low", author="alice", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "high-one",
            skill_text("high-one", risk="high", author="bob", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "critical-one",
            skill_text(
                "critical-one", risk="critical", author="bob", tags=["web"], tools=["claude-code"]
            ),
        )
        write_skill(
            self.root,
            "high-two",
            skill_text("high-two", risk="high", author="carol", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "high-three",
            skill_text(
                "high-three", risk="high", author=None, tags=["web"], tools=["claude-code"]
            ),
        )
        write_skill(
            self.root,
            "missing-risk",
            skill_text(
                "missing-risk", risk=None, author="dave", tags=["web"], tools=["claude-code"]
            ),
        )
        result = check_skills.check_root(self.root)
        self.assertEqual(result["authored_skills"], 5)
        self.assertEqual(result["risky_authored_skills"], 3)
        self.assertEqual(result["author_counts"]["bob"], 2)
        self.assertEqual(result["author_counts"]["alice"], 1)
        self.assertEqual(dict(result["author_risky_counts"]), {"bob": 2, "carol": 1})

    def test_cli_exit_codes_and_summary(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["a"], tools=["b"]))
        proc = run_tool("check_skills.py", ["--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Checked 1 skills", proc.stdout)
        self.assertIn("Errors: 0", proc.stdout)
        self.assertIn("Warnings: 0", proc.stdout)

        write_skill(self.root, "broken", "# No front matter\n")
        proc = run_tool("check_skills.py", ["--root", self.root, "--show", "5"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Errors: 1", proc.stdout)
        self.assertIn("no front matter: 1", proc.stdout)
        self.assertIn("broken: error: no front matter", proc.stdout)

    def test_cli_bad_root(self):
        proc = run_tool("check_skills.py", ["--root", os.path.join(self.root, "nope")])
        self.assertEqual(proc.returncode, 2)


class FindTests(TempRootCase):
    def setUp(self):
        super().setUp()
        write_skill(self.root, "alpha-search", skill_text(
            "alpha-search", description="Find widgets in a box.", risk="low",
            author="alice", tags=["search", "tools"], tools=["claude-code"],
        ))
        write_skill(self.root, "beta-web", skill_text(
            "beta-web", description="Build pages for the web.", risk="critical",
            author="bob", tags=["web", "api"], tools=["cursor"],
        ))
        write_skill(self.root, "gamma-web", skill_text(
            "gamma-web", description="Check web pages and widgets.", risk="medium",
            author="carol", tags=["web"], tools=["codex"],
        ))
        write_skill(self.root, "delta", (
            "---\nname: delta\ndescription: No tags or tools here.\n---\n"
        ))
        write_skill(self.root, "tools", skill_text(
            "tools", description="widgets in a skipped folder", risk="low",
            tags=["search"], tools=["claude-code"],
        ))

    def names(self, results):
        return [item["name"] for item in results]

    def test_word_in_each_field(self):
        for word, expected in (
            ("alpha", "alpha-search"),
            ("widgets", "alpha-search"),
            ("web", "beta-web"),
            ("alice", "alpha-search"),
            ("critical", "beta-web"),
            ("search", "alpha-search"),
        ):
            results, total = find_skill.search_skills(self.root, query=word, limit=0)
            self.assertIn(expected, self.names(results), word)
            self.assertGreaterEqual(total, 1)

    def test_all_words_must_match(self):
        results, _ = find_skill.search_skills(self.root, query="web widgets", limit=0)
        self.assertEqual(self.names(results), ["gamma-web"])
        results, total = find_skill.search_skills(self.root, query="web nothing", limit=0)
        self.assertEqual(results, [])
        self.assertEqual(total, 0)

    def test_filters(self):
        results, _ = find_skill.search_skills(self.root, risk="low", limit=0)
        self.assertEqual(self.names(results), ["alpha-search"])
        results, _ = find_skill.search_skills(self.root, tag="web", limit=0)
        self.assertEqual(sorted(self.names(results)), ["beta-web", "gamma-web"])
        results, _ = find_skill.search_skills(self.root, author="bob", limit=0)
        self.assertEqual(self.names(results), ["beta-web"])
        results, _ = find_skill.search_skills(
            self.root, query="web", risk="medium", tag="web", author="carol", limit=0
        )
        self.assertEqual(self.names(results), ["gamma-web"])

    def test_source_and_tool_filters(self):
        write_skill(
            self.root,
            "omega-other",
            skill_text(
                "omega-other",
                description="A special source and tool.",
                risk="low",
                author="dave",
                tags=["other"],
                tools=["my-tool"],
            ).replace("source: community", "source: other"),
        )
        results, _ = find_skill.search_skills(self.root, source="other", limit=0)
        self.assertEqual(self.names(results), ["omega-other"])
        results, _ = find_skill.search_skills(self.root, tool="my-tool", limit=0)
        self.assertEqual(self.names(results), ["omega-other"])
        results, _ = find_skill.search_skills(
            self.root, source="COMMUNITY", tool="claude-code", limit=0
        )
        self.assertEqual(self.names(results), ["alpha-search"])
        counts = find_skill.count_skills(self.root, source="community", tool="cursor")
        self.assertEqual(counts["total"], 1)
        self.assertEqual(counts["risk"], {"critical": 1})
        self.assertEqual(list(counts["tags"].items()), [("api", 1), ("web", 1)])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--source", "other", "--tool", "my-tool", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["omega-other"])
        proc = run_tool(
            "find_skill.py",
            [
                "--root",
                self.root,
                "--source",
                "community",
                "--tool",
                "cursor",
                "--counts",
                "--json",
            ],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["total"], 1)

    def test_missing_filter(self):
        write_skill(
            self.root,
            "omega-missing",
            (
                "---\nname: omega-missing\ndescription: Missing fields test.\n"
                "risk: low\n---\nBody\n"
            ),
        )
        write_skill(
            self.root,
            "omega-norisk",
            (
                "---\nname: omega-norisk\ndescription: Missing risk test.\n"
                "source: community\nauthor: alice\ndate_added: '2026-03-06'\n"
                "tags:\n- web\ntools:\n- claude-code\n---\nBody\n"
            ),
        )
        for field in ("tags", "tools", "source", "author", "date"):
            results, total = find_skill.search_skills(
                self.root, query="omega-missing", missing=field, limit=0
            )
            self.assertEqual(self.names(results), ["omega-missing"], field)
            self.assertEqual(total, 1)
        results, total = find_skill.search_skills(
            self.root, query="omega-norisk", missing="risk", limit=0
        )
        self.assertEqual(self.names(results), ["omega-norisk"])
        self.assertEqual(total, 1)
        results, _ = find_skill.search_skills(self.root, missing="tags", limit=0)
        self.assertEqual(self.names(results), ["delta", "omega-missing"])
        results, _ = find_skill.search_skills(
            self.root, query="missing", missing="tags", limit=0
        )
        self.assertEqual(self.names(results), ["omega-missing"])
        counts = find_skill.count_skills(self.root, query="omega-missing", missing="tags")
        self.assertEqual(counts["total"], 1)
        self.assertEqual(counts["risk"], {"low": 1})
        self.assertEqual(counts["tags"], {})
        with self.assertRaises(ValueError):
            find_skill.load_matches(self.root, missing="bad")
        proc = run_tool(
            "find_skill.py", ["--root", self.root, "--missing", "tags", "--json"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(
            [item["name"] for item in json.loads(proc.stdout)],
            ["delta", "omega-missing"],
        )
        proc = run_tool(
            "find_skill.py",
            [
                "omega-missing",
                "--root",
                self.root,
                "--missing",
                "author",
                "--counts",
                "--json",
            ],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["risk"], {"low": 1})
        proc = run_tool("find_skill.py", ["--root", self.root, "--missing", "bad"])
        self.assertEqual(proc.returncode, 2)

    def test_sort_modes(self):
        write_skill(self.root, "sort-z", skill_text("sort-z", risk="low", date="2026-01-01"))
        write_skill(self.root, "sort-a", skill_text("sort-a", risk="critical", date="2026-05-01"))
        write_skill(self.root, "sort-m", skill_text("sort-m", risk="high", date="2026-03-01"))
        write_skill(self.root, "sort-b", skill_text("sort-b", risk="medium", date="2026-05-01"))
        write_skill(self.root, "sort-n", skill_text("sort-n", risk=None, date="2026-02-01"))
        write_skill(self.root, "sort-c", skill_text("sort-c", risk="low", date=None))
        by_name, _ = find_skill.search_skills(self.root, query="sort", limit=0, sort="name")
        self.assertEqual(
            self.names(by_name),
            ["sort-a", "sort-b", "sort-c", "sort-m", "sort-n", "sort-z"],
        )
        by_risk, _ = find_skill.search_skills(self.root, query="sort", limit=0, sort="risk")
        self.assertEqual(
            self.names(by_risk),
            ["sort-a", "sort-m", "sort-b", "sort-c", "sort-z", "sort-n"],
        )
        by_date, _ = find_skill.search_skills(self.root, query="sort", limit=0, sort="date")
        self.assertEqual(
            self.names(by_date),
            ["sort-a", "sort-b", "sort-m", "sort-n", "sort-z", "sort-c"],
        )
        with self.assertRaises(ValueError):
            find_skill.load_matches(self.root, sort="bad")
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "sort", "--sort", "risk", "--limit", "0", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(
            [item["name"] for item in data],
            ["sort-a", "sort-m", "sort-b", "sort-c", "sort-z", "sort-n"],
        )
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "sort", "--sort", "date", "--limit", "0", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(
            [item["name"] for item in data],
            ["sort-a", "sort-b", "sort-m", "sort-n", "sort-z", "sort-c"],
        )
        self.assertEqual(
            run_tool("find_skill.py", ["--root", self.root, "--sort", "bad"]).returncode,
            2,
        )

    def test_ranking_name_then_tag_then_other(self):
        write_skill(self.root, "tag-only", skill_text(
            "tag-only", description="Nothing here.", tags=["web"], tools=["x"],
        ))
        write_skill(self.root, "desc-only", skill_text(
            "desc-only", description="A web thing.", tags=["other"], tools=["x"],
        ))
        results, _ = find_skill.search_skills(self.root, query="web", limit=0)
        self.assertEqual(
            self.names(results),
            ["beta-web", "gamma-web", "tag-only", "desc-only"],
        )

    def test_limit(self):
        for index in range(25):
            name = "common-%02d" % index
            write_skill(self.root, name, skill_text(name, tags=["common"], tools=["x"]))
        results, total = find_skill.search_skills(self.root, query="common")
        self.assertEqual(len(results), 20)
        self.assertEqual(total, 25)
        results, _ = find_skill.search_skills(self.root, query="common", limit=5)
        self.assertEqual(len(results), 5)
        results, _ = find_skill.search_skills(self.root, query="common", limit=0)
        self.assertEqual(len(results), 25)

    def test_json_output(self):
        proc = run_tool("find_skill.py", ["--root", self.root, "widgets", "--json", "--limit", "5"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(len(data), 2)
        item = [row for row in data if row["name"] == "alpha-search"][0]
        self.assertEqual(item["risk"], "low")
        self.assertEqual(item["description"], "Find widgets in a box.")
        self.assertEqual(item["author"], "alice")
        self.assertEqual(item["tags"], ["search", "tools"])
        self.assertEqual(item["tools"], ["claude-code"])
        self.assertEqual(item["path"], "alpha-search/SKILL.md")

    def test_sort_by_author_source_tool(self):
        write_skill(
            self.root,
            "sortme-z",
            skill_text("sortme-z", author="zoe", tags=["x"], tools=["zed"]),
        )
        write_skill(
            self.root,
            "sortme-a",
            skill_text("sortme-a", author="amy", tags=["x"], tools=["alpha"]).replace(
                "source: community", "source: zeta"
            ),
        )
        write_skill(
            self.root,
            "sortme-m",
            skill_text("sortme-m", author="amy", tags=["x"], tools=["alpha"]).replace(
                "source: community", "source: beta"
            ),
        )
        by_author, _ = find_skill.search_skills(
            self.root, query="sortme", limit=0, sort="author"
        )
        self.assertEqual(
            self.names(by_author), ["sortme-a", "sortme-m", "sortme-z"]
        )
        by_source, _ = find_skill.search_skills(
            self.root, query="sortme", limit=0, sort="source"
        )
        self.assertEqual(
            self.names(by_source), ["sortme-m", "sortme-z", "sortme-a"]
        )
        by_tool, _ = find_skill.search_skills(
            self.root, query="sortme", limit=0, sort="tool"
        )
        self.assertEqual(
            self.names(by_tool), ["sortme-a", "sortme-m", "sortme-z"]
        )
        all_by_author, _ = find_skill.search_skills(self.root, limit=0, sort="author")
        self.assertEqual(self.names(all_by_author)[-1], "delta")
        proc = run_tool(
            "find_skill.py", ["--root", self.root, "sortme", "--sort", "author", "--json"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(
            [item["name"] for item in json.loads(proc.stdout)],
            ["sortme-a", "sortme-m", "sortme-z"],
        )

    def test_sort_by_warnings(self):
        write_skill(
            self.root,
            "warn-high",
            skill_text("warn-high", risk=None, date=None, tags=["web"], tools=None),
        )
        write_skill(
            self.root,
            "warn-mid",
            skill_text("warn-mid", risk=None, date=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-low",
            skill_text("warn-low", risk=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "warn-clean",
            skill_text("warn-clean", tags=["web"], tools=["claude-code"]),
        )
        by_warnings, _ = find_skill.search_skills(
            self.root, query="warn-", limit=0, sort="warnings"
        )
        self.assertEqual(
            self.names(by_warnings), ["warn-high", "warn-mid", "warn-low", "warn-clean"]
        )
        self.assertEqual([item["warnings"] for item in by_warnings], [3, 2, 1, 0])
        tagged, _ = list_by_tag.list_by_tags(self.root, ["web"], sort="warnings")
        self.assertEqual(
            self.names(tagged),
            ["warn-high", "warn-mid", "warn-low", "beta-web", "gamma-web", "warn-clean"],
        )
        proc = run_tool(
            "find_skill.py", ["--root", self.root, "warn-", "--sort", "warnings", "--json"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["warn-high", "warn-mid", "warn-low", "warn-clean"])
        self.assertEqual([item["warnings"] for item in data], [3, 2, 1, 0])
        proc = run_tool(
            "find_skill.py", ["--root", self.root, "warn-high", "--sort", "warnings"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("warn-high  [no risk]  3 warnings", proc.stdout)

    def test_sort_by_errors(self):
        write_skill(
            self.root,
            "err-two",
            skill_text(
                "err-two", risk="bad", date="not-a-date", tags=["web"], tools=["claude-code"]
            ),
        )
        write_skill(
            self.root,
            "err-one",
            skill_text("err-one", risk="bad", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "err-none",
            skill_text("err-none", tags=["web"], tools=["claude-code"]),
        )
        by_errors, _ = find_skill.search_skills(
            self.root, query="err-", limit=0, sort="errors"
        )
        self.assertEqual(self.names(by_errors), ["err-two", "err-one", "err-none"])
        self.assertEqual([item["errors"] for item in by_errors], [2, 1, 0])
        tagged, _ = list_by_tag.list_by_tags(self.root, ["web"], sort="errors")
        self.assertEqual(
            self.names(tagged),
            ["err-two", "err-one", "beta-web", "gamma-web", "err-none"],
        )
        proc = run_tool(
            "find_skill.py", ["--root", self.root, "err-", "--sort", "errors", "--json"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["err-two", "err-one", "err-none"])
        self.assertEqual([item["errors"] for item in data], [2, 1, 0])
        proc = run_tool(
            "find_skill.py", ["--root", self.root, "err-two", "--sort", "errors"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("err-two  [bad]  2 errors", proc.stdout)

    def test_sort_by_clean(self):
        write_skill(
            self.root,
            "clean-zero",
            skill_text("clean-zero", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "clean-one",
            skill_text("clean-one", date=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "clean-two",
            skill_text("clean-two", date=None, tags=["web"], tools=None),
        )
        by_clean, _ = find_skill.search_skills(
            self.root, query="clean-", limit=0, sort="clean"
        )
        self.assertEqual(self.names(by_clean), ["clean-zero", "clean-one", "clean-two"])
        self.assertEqual([item["errors"] for item in by_clean], [0, 0, 0])
        self.assertEqual([item["warnings"] for item in by_clean], [0, 1, 2])
        tagged, _ = list_by_tag.list_by_tags(self.root, ["web"], sort="clean")
        self.assertEqual(
            self.names(tagged),
            ["beta-web", "gamma-web", "clean-zero", "clean-one", "clean-two"],
        )
        proc = run_tool(
            "find_skill.py", ["--root", self.root, "clean-", "--sort", "clean", "--json"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["clean-zero", "clean-one", "clean-two"])
        self.assertEqual([item["warnings"] for item in data], [0, 1, 2])
        proc = run_tool(
            "find_skill.py", ["--root", self.root, "clean-zero", "--sort", "clean"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("clean-zero  [low]  clean", proc.stdout)
        proc = run_tool(
            "find_skill.py", ["--root", self.root, "clean-two", "--sort", "clean"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("clean-two  [low]  0 errors, 2 warnings", proc.stdout)

    def test_sort_by_size(self):
        write_skill(
            self.root,
            "size-small",
            skill_text("size-small", description="Small skill.", tags=["size"], tools=["x"]),
        )
        write_skill(
            self.root,
            "size-large",
            skill_text(
                "size-large",
                description="Large skill.",
                tags=["size"],
                tools=["x"],
                extra="# " + ("a" * 5000),
            ),
        )
        results, _ = find_skill.search_skills(
            self.root, query="size-", limit=0, sort="size"
        )
        self.assertEqual(self.names(results), ["size-large", "size-small"])
        self.assertGreater(results[0]["size_bytes"], results[1]["size_bytes"])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "size-", "--sort", "size", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["size-large", "size-small"])
        self.assertGreater(data[0]["size_bytes"], data[1]["size_bytes"])

    def test_clean_filter(self):
        write_skill(
            self.root,
            "filter-clean",
            skill_text("filter-clean", tags=["web", "cleanonly"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "filter-warn",
            skill_text("filter-warn", date=None, tags=["web", "cleanonly"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "filter-error",
            skill_text("filter-error", risk="bad", tags=["web", "cleanonly"], tools=["claude-code"]),
        )
        results, total = find_skill.search_skills(self.root, query="filter-", limit=0, clean=True)
        self.assertEqual(self.names(results), ["filter-clean"])
        self.assertEqual(total, 1)
        self.assertEqual(results[0]["errors"], 0)
        self.assertEqual(results[0]["warnings"], 0)
        counts = find_skill.count_skills(self.root, query="filter-", clean=True)
        self.assertEqual(counts["total"], 1)
        tagged, tag_total = list_by_tag.list_by_tags(self.root, ["cleanonly"], clean=True)
        self.assertEqual(self.names(tagged), ["filter-clean"])
        self.assertEqual(tag_total, 1)
        tag_total, tags = list_by_tag.tag_counts(self.root, clean=True)
        self.assertEqual(tag_total, 4)
        self.assertEqual(tags["web"], 3)
        self.assertEqual(tags["cleanonly"], 1)
        proc = run_tool("find_skill.py", ["--root", self.root, "filter-", "--clean", "--json"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["filter-clean"])
        self.assertEqual(data[0]["errors"], 0)
        self.assertEqual(data[0]["warnings"], 0)
        proc = run_tool("find_skill.py", ["--root", self.root, "filter-clean", "--clean"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("filter-clean  [low]  clean", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "--clean", "--top", "5"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with clean: 4", proc.stdout)
        self.assertIn("web", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "cleanonly", "--clean"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 1 skill with tag: cleanonly (clean).", proc.stdout)

    def test_multiple_tag_filters(self):
        write_skill(
            self.root,
            "multi-both",
            skill_text("multi-both", tags=["web", "api"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "multi-web",
            skill_text("multi-web", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "multi-api",
            skill_text("multi-api", tags=["api"], tools=["claude-code"]),
        )
        results, total = find_skill.search_skills(
            self.root, query="multi-", tag=["web", "api"], limit=0
        )
        self.assertEqual(self.names(results), ["multi-both"])
        self.assertEqual(total, 1)
        counts = find_skill.count_skills(self.root, query="multi-", tag=["web", "api"])
        self.assertEqual(counts["total"], 1)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "multi-", "--tag", "web", "--tag", "api", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["multi-both"])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "multi-", "--tag", "web", "--tag", "api"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("multi-both  [low]", proc.stdout)

    def test_multiple_tool_filters(self):
        write_skill(
            self.root,
            "multi-tool-both",
            skill_text("multi-tool-both", tools=["claude-code", "cursor"]),
        )
        write_skill(
            self.root,
            "multi-tool-one",
            skill_text("multi-tool-one", tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "multi-tool-other",
            skill_text("multi-tool-other", tools=["cursor"]),
        )
        results, total = find_skill.search_skills(
            self.root, query="multi-tool-", tool=["claude-code", "cursor"], limit=0
        )
        self.assertEqual(self.names(results), ["multi-tool-both"])
        self.assertEqual(total, 1)
        counts = find_skill.count_skills(
            self.root, query="multi-tool-", tool=["claude-code", "cursor"]
        )
        self.assertEqual(counts["total"], 1)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "multi-tool-", "--tool", "claude-code", "--tool", "cursor", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["multi-tool-both"])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "multi-tool-", "--tool", "claude-code", "--tool", "cursor"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("multi-tool-both  [low]", proc.stdout)

    def test_exclude_filters(self):
        write_skill(
            self.root,
            "exclude-a",
            skill_text("exclude-a", tags=["web", "api"], tools=["claude-code", "cursor"]),
        )
        write_skill(
            self.root,
            "exclude-b",
            skill_text("exclude-b", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "exclude-c",
            skill_text("exclude-c", tags=["api"], tools=["cursor"]),
        )
        results, total = find_skill.search_skills(
            self.root, query="exclude-", exclude_tag=["api"], limit=0
        )
        self.assertEqual(self.names(results), ["exclude-b"])
        self.assertEqual(total, 1)
        results, total = find_skill.search_skills(
            self.root, query="exclude-", exclude_tool=["cursor"], limit=0
        )
        self.assertEqual(self.names(results), ["exclude-b"])
        self.assertEqual(total, 1)
        counts = find_skill.count_skills(
            self.root, query="exclude-", exclude_tag=["api"], exclude_tool=["cursor"]
        )
        self.assertEqual(counts["total"], 1)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "exclude-", "--exclude-tag", "api", "--exclude-tag", "web", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout), [])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "exclude-", "--exclude-tag", "api", "--exclude-tool", "cursor"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("exclude-b  [low]", proc.stdout)
        self.assertNotIn("exclude-a", proc.stdout)
        self.assertNotIn("exclude-c", proc.stdout)
        proc = run_tool(
            "find_skill.py",
            [
                "--root",
                self.root,
                "exclude-",
                "--exclude-tool",
                "cursor",
                "--counts",
                "--top",
                "0",
            ],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total: 1", proc.stdout)

    def test_text_output_and_snippet(self):
        long_desc = "word " * 60
        write_skill(self.root, "long-one", skill_text("long-one", description=long_desc.strip()))
        proc = run_tool("find_skill.py", ["--root", self.root, "long-one"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("long-one  [low]", proc.stdout)
        self.assertIn("...", proc.stdout)
        proc = run_tool("find_skill.py", ["--root", self.root, "delta"])
        self.assertIn("delta  [no risk]", proc.stdout)
        self.assertIn("No tags or tools here.", proc.stdout)

    def test_no_results_and_bad_args(self):
        proc = run_tool("find_skill.py", ["--root", self.root, "zzz-no-match"])
        self.assertEqual(proc.returncode, 0)
        self.assertIn("No skills found.", proc.stdout)
        proc = run_tool("find_skill.py", ["--root", self.root, "zzz-no-match", "--json"])
        self.assertEqual(json.loads(proc.stdout), [])
        proc = run_tool("find_skill.py", ["--root", self.root, "web", "--limit", "-1"])
        self.assertEqual(proc.returncode, 2)
        proc = run_tool("find_skill.py", ["--root", os.path.join(self.root, "nope"), "web"])
        self.assertEqual(proc.returncode, 2)

    def test_counts(self):
        counts = find_skill.count_skills(self.root)
        self.assertEqual(counts["total"], 4)
        self.assertEqual(
            list(counts["risk"].items()),
            [("critical", 1), ("low", 1), ("medium", 1), ("no risk", 1)],
        )
        self.assertEqual(
            list(counts["tags"].items()),
            [("web", 2), ("api", 1), ("search", 1), ("tools", 1)],
        )
        counts = find_skill.count_skills(self.root, query="web")
        self.assertEqual(counts["total"], 2)
        self.assertEqual(counts["risk"], {"critical": 1, "medium": 1})
        self.assertEqual(list(counts["tags"].items()), [("web", 2), ("api", 1)])
        counts = find_skill.count_skills(self.root, risk="low")
        self.assertEqual(counts["total"], 1)
        self.assertEqual(list(counts["tags"].items()), [("search", 1), ("tools", 1)])
        counts = find_skill.count_skills(self.root, tag="web")
        self.assertEqual(counts["total"], 2)
        counts = find_skill.count_skills(self.root, author="alice")
        self.assertEqual(counts["total"], 1)
        counts = find_skill.count_skills(self.root, query="zzz")
        self.assertEqual(counts, {"total": 0, "risk": {}, "tags": {}})

    def test_counts_cli(self):
        proc = run_tool("find_skill.py", ["--root", self.root, "--counts"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total: 4", proc.stdout)
        self.assertIn("Risk:", proc.stdout)
        self.assertIn("no risk", proc.stdout)
        self.assertIn("Tags:", proc.stdout)
        self.assertIn("web", proc.stdout)
        proc = run_tool("find_skill.py", ["--root", self.root, "--counts", "--top", "1"])
        self.assertIn("Tags (top 1 of 4):", proc.stdout)
        self.assertIn("web", proc.stdout)
        self.assertNotIn("api", proc.stdout)
        proc = run_tool("find_skill.py", ["--root", self.root, "--counts", "--top", "0", "--json"])
        data = json.loads(proc.stdout)
        self.assertEqual(data["total"], 4)
        self.assertEqual(list(data["tags"]), ["web", "api", "search", "tools"])
        self.assertEqual(data["risk"]["no risk"], 1)
        proc = run_tool("find_skill.py", ["--root", self.root, "--counts", "--json", "--top", "1"])
        self.assertEqual(list(json.loads(proc.stdout)["tags"]), ["web"])
        proc = run_tool("find_skill.py", ["--root", self.root, "--counts", "--risk", "low"])
        self.assertIn("Total: 1", proc.stdout)
        self.assertIn("search", proc.stdout)
        self.assertNotIn("web", proc.stdout)
        proc = run_tool("find_skill.py", ["--root", self.root, "zzz", "--counts"])
        self.assertIn("Total: 0", proc.stdout)
        self.assertEqual(proc.stdout.count("(none)"), 2)
        proc = run_tool("find_skill.py", ["--root", self.root, "--counts", "--top", "-1"])
        self.assertEqual(proc.returncode, 2)

    def test_multiple_risk_filters(self):
        results, total = find_skill.search_skills(
            self.root, risk=["low", "medium"], limit=0
        )
        self.assertEqual(sorted(self.names(results)), ["alpha-search", "gamma-web"])
        self.assertEqual(total, 2)
        results, total = find_skill.search_skills(
            self.root, risk=("LOW", "critical"), limit=0
        )
        self.assertEqual(sorted(self.names(results)), ["alpha-search", "beta-web"])
        self.assertEqual(total, 2)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--counts", "--risk", "low", "--risk", "medium"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total: 2", proc.stdout)
        self.assertIn("low", proc.stdout)
        self.assertIn("medium", proc.stdout)
        self.assertNotIn("critical", proc.stdout)
        self.assertNotIn("no risk", proc.stdout)

    def test_multiple_source_author_filters(self):
        write_skill(
            self.root,
            "zeta",
            skill_text(
                "zeta",
                description="Zeta skill.",
                risk="low",
                author="dave",
                tags=["web"],
                tools=["cursor"],
            ).replace("source: community\n", "source: capy\n"),
        )
        write_skill(
            self.root,
            "eta",
            skill_text(
                "eta",
                description="Eta skill.",
                risk="low",
                author="erin",
                tags=["web"],
                tools=["cursor"],
            ).replace("source: community\n", "source: capy\n"),
        )
        results, total = find_skill.search_skills(
            self.root, source=["community", "capy"], limit=0
        )
        self.assertEqual(
            sorted(self.names(results)),
            ["alpha-search", "beta-web", "eta", "gamma-web", "zeta"],
        )
        self.assertEqual(total, 5)
        results, total = find_skill.search_skills(self.root, source="capy", limit=0)
        self.assertEqual(sorted(self.names(results)), ["eta", "zeta"])
        self.assertEqual(total, 2)
        results, total = find_skill.search_skills(
            self.root, author=["alice", "dave"], limit=0
        )
        self.assertEqual(sorted(self.names(results)), ["alpha-search", "zeta"])
        self.assertEqual(total, 2)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--counts", "--source", "community", "--source", "capy"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total: 5", proc.stdout)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--counts", "--author", "alice", "--author", "dave"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total: 2", proc.stdout)

    def test_multiple_missing_filters(self):
        write_skill(
            self.root,
            "only-tags",
            skill_text(
                "only-tags",
                description="Only tags.",
                tags=["web"],
                tools=None,
            ),
        )
        write_skill(
            self.root,
            "only-tools",
            skill_text(
                "only-tools",
                description="Only tools.",
                tags=None,
                tools=["claude-code"],
            ),
        )
        results, total = find_skill.search_skills(self.root, missing="tags", limit=0)
        self.assertEqual(sorted(self.names(results)), ["delta", "only-tools"])
        self.assertEqual(total, 2)
        results, total = find_skill.search_skills(
            self.root, missing=["tags", "tools"], limit=0
        )
        self.assertEqual(
            sorted(self.names(results)), ["delta", "only-tags", "only-tools"]
        )
        self.assertEqual(total, 3)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--counts", "--missing", "tags", "--missing", "tools"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total: 3", proc.stdout)
        proc = run_tool("find_skill.py", ["--root", self.root, "--counts", "--missing", "tags"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total: 2", proc.stdout)

    def test_exclude_risk_filter(self):
        results, total = find_skill.search_skills(
            self.root, exclude_risk="critical", limit=0
        )
        self.assertEqual(
            sorted(self.names(results)), ["alpha-search", "delta", "gamma-web"]
        )
        self.assertEqual(total, 3)
        results, total = find_skill.search_skills(
            self.root, exclude_risk=["critical", "medium"], limit=0
        )
        self.assertEqual(sorted(self.names(results)), ["alpha-search", "delta"])
        self.assertEqual(total, 2)
        proc = run_tool(
            "find_skill.py",
            [
                "--root",
                self.root,
                "--counts",
                "--exclude-risk",
                "critical",
                "--exclude-risk",
                "medium",
            ],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total: 2", proc.stdout)
        self.assertNotIn("critical", proc.stdout)
        self.assertNotIn("medium", proc.stdout)

    def test_exclude_source_and_author_filters(self):
        write_skill(
            self.root,
            "omega-other",
            skill_text(
                "omega-other",
                description="A special source and author.",
                risk="low",
                author="dave",
                tags=["other"],
                tools=["my-tool"],
            ).replace("source: community", "source: other"),
        )
        results, total = find_skill.search_skills(
            self.root, exclude_source="community", limit=0
        )
        self.assertEqual(sorted(self.names(results)), ["delta", "omega-other"])
        self.assertEqual(total, 2)
        results, total = find_skill.search_skills(
            self.root, exclude_author=["alice", "bob"], limit=0
        )
        self.assertEqual(
            sorted(self.names(results)), ["delta", "gamma-web", "omega-other"]
        )
        self.assertEqual(total, 3)
        proc = run_tool(
            "find_skill.py",
            [
                "--root",
                self.root,
                "--counts",
                "--exclude-source",
                "community",
                "--exclude-source",
                "other",
            ],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total: 1", proc.stdout)
        proc = run_tool(
            "find_skill.py",
            [
                "--root",
                self.root,
                "--json",
                "--exclude-author",
                "alice",
                "--exclude-author",
                "bob",
            ],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(
            sorted(item["name"] for item in data), ["delta", "gamma-web", "omega-other"]
        )

    def test_has_warnings_and_has_errors_filters(self):
        write_skill(
            self.root,
            "warn-only",
            skill_text("warn-only", risk=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "err-only",
            skill_text("err-only", risk="bad", tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "both-bad",
            skill_text("both-bad", risk="bad", date=None, tags=["web"], tools=["x"]),
        )
        results, total = find_skill.search_skills(
            self.root, has_warnings=True, limit=0
        )
        self.assertEqual(
            sorted(self.names(results)), ["both-bad", "delta", "warn-only"]
        )
        self.assertEqual(total, 3)
        results, total = find_skill.search_skills(
            self.root, has_errors=True, limit=0
        )
        self.assertEqual(sorted(self.names(results)), ["both-bad", "err-only"])
        self.assertEqual(total, 2)
        results, total = find_skill.search_skills(
            self.root, has_warnings=True, has_errors=True, limit=0
        )
        self.assertEqual(self.names(results), ["both-bad"])
        self.assertEqual(total, 1)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--counts", "--has-warnings"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total: 3", proc.stdout)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--json", "--has-errors"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(
            sorted(item["name"] for item in data), ["both-bad", "err-only"]
        )
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--json", "--has-warnings", "--has-errors"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(
            [item["name"] for item in json.loads(proc.stdout)], ["both-bad"]
        )

    def test_min_warnings_filter(self):
        write_skill(
            self.root,
            "warn-one",
            skill_text("warn-one", risk=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "warn-two",
            skill_text("warn-two", risk=None, date=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "warn-three",
            skill_text("warn-three", risk=None, date=None, tags=None, tools=["x"]),
        )
        results, total = find_skill.search_skills(
            self.root, query="warn-", min_warnings=2, limit=0
        )
        self.assertEqual(self.names(results), ["warn-three", "warn-two"])
        self.assertEqual([item["warnings"] for item in results], [3, 2])
        self.assertEqual(total, 2)
        results, total = find_skill.search_skills(
            self.root, query="warn-", min_warnings=3, limit=0
        )
        self.assertEqual(self.names(results), ["warn-three"])
        self.assertEqual(total, 1)
        counts = find_skill.count_skills(self.root, query="warn-", min_warnings=2)
        self.assertEqual(counts["total"], 2)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "warn-", "--min-warnings", "2", "--json", "--limit", "0"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["warn-three", "warn-two"])
        self.assertEqual([item["warnings"] for item in data], [3, 2])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "warn-", "--min-warnings", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--min-warnings must be 0 or more", proc.stderr)
        with self.assertRaises(ValueError):
            find_skill.search_skills(self.root, min_warnings=-1)

    def test_max_warnings_filter(self):
        write_skill(
            self.root,
            "warn-one",
            skill_text("warn-one", risk=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "warn-two",
            skill_text("warn-two", risk=None, date=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "warn-three",
            skill_text("warn-three", risk=None, date=None, tags=None, tools=["x"]),
        )
        results, total = find_skill.search_skills(
            self.root, query="warn-", max_warnings=2, limit=0
        )
        self.assertEqual(self.names(results), ["warn-one", "warn-two"])
        self.assertEqual([item["warnings"] for item in results], [1, 2])
        self.assertEqual(total, 2)
        results, total = find_skill.search_skills(
            self.root, query="warn-", max_warnings=1, limit=0
        )
        self.assertEqual(self.names(results), ["warn-one"])
        self.assertEqual(total, 1)
        results, total = find_skill.search_skills(
            self.root, query="warn-", min_warnings=1, max_warnings=2, limit=0
        )
        self.assertEqual(self.names(results), ["warn-one", "warn-two"])
        self.assertEqual(total, 2)
        counts = find_skill.count_skills(self.root, query="warn-", max_warnings=2)
        self.assertEqual(counts["total"], 2)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "warn-", "--max-warnings", "2", "--json", "--limit", "0"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["warn-one", "warn-two"])
        self.assertEqual([item["warnings"] for item in data], [1, 2])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "warn-", "--max-warnings", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--max-warnings must be 0 or more", proc.stderr)
        with self.assertRaises(ValueError):
            find_skill.search_skills(self.root, max_warnings=-1)

    def test_min_and_max_tags_filter(self):
        results, total = find_skill.search_skills(
            self.root, min_tags=2, max_tags=2, limit=0
        )
        self.assertEqual(self.names(results), ["alpha-search", "beta-web"])
        self.assertEqual([item["tag_count"] for item in results], [2, 2])
        self.assertEqual(total, 2)
        results, total = find_skill.search_skills(
            self.root, min_tags=2, limit=0
        )
        self.assertEqual(self.names(results), ["alpha-search", "beta-web"])
        self.assertEqual(total, 2)
        results, total = find_skill.search_skills(
            self.root, query="web", max_tags=1, limit=0
        )
        self.assertEqual(self.names(results), ["gamma-web"])
        self.assertEqual([item["tag_count"] for item in results], [1])
        self.assertEqual(total, 1)
        results, total = find_skill.search_skills(
            self.root, query="delta", max_tags=0, limit=0
        )
        self.assertEqual(self.names(results), ["delta"])
        self.assertEqual([item["tag_count"] for item in results], [0])
        self.assertEqual(total, 1)
        counts = find_skill.count_skills(self.root, min_tags=2)
        self.assertEqual(counts["total"], 2)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--min-tags", "2", "--max-tags", "2", "--json", "--limit", "0"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["alpha-search", "beta-web"])
        self.assertEqual([item["tag_count"] for item in data], [2, 2])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "web", "--max-tags", "1", "--json", "--limit", "0"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["gamma-web"])
        self.assertEqual([item["tag_count"] for item in data], [1])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--min-tags", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--min-tags must be 0 or more", proc.stderr)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--max-tags", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--max-tags must be 0 or more", proc.stderr)
        with self.assertRaises(ValueError):
            find_skill.search_skills(self.root, min_tags=-1)
        with self.assertRaises(ValueError):
            find_skill.search_skills(self.root, max_tags=-1)

    def test_min_and_max_tools_filter(self):
        write_skill(
            self.root,
            "epsilon-tools",
            skill_text(
                "epsilon-tools",
                description="Build web pages with two tools.",
                risk="low",
                author="dave",
                tags=["web"],
                tools=["claude-code", "cursor"],
            ),
        )
        results, total = find_skill.search_skills(
            self.root, min_tools=2, max_tools=2, limit=0
        )
        self.assertEqual(self.names(results), ["epsilon-tools"])
        self.assertEqual([item["tool_count"] for item in results], [2])
        self.assertEqual(total, 1)
        results, total = find_skill.search_skills(self.root, min_tools=2, limit=0)
        self.assertEqual(self.names(results), ["epsilon-tools"])
        self.assertEqual(total, 1)
        results, total = find_skill.search_skills(
            self.root, query="web", max_tools=1, limit=0
        )
        self.assertEqual(self.names(results), ["beta-web", "gamma-web"])
        self.assertEqual([item["tool_count"] for item in results], [1, 1])
        self.assertEqual(total, 2)
        results, total = find_skill.search_skills(
            self.root, query="delta", max_tools=0, limit=0
        )
        self.assertEqual(self.names(results), ["delta"])
        self.assertEqual([item["tool_count"] for item in results], [0])
        self.assertEqual(total, 1)
        counts = find_skill.count_skills(self.root, min_tools=2)
        self.assertEqual(counts["total"], 1)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--min-tools", "2", "--max-tools", "2", "--json", "--limit", "0"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["epsilon-tools"])
        self.assertEqual([item["tool_count"] for item in data], [2])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "web", "--max-tools", "1", "--json", "--limit", "0"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["beta-web", "gamma-web"])
        self.assertEqual([item["tool_count"] for item in data], [1, 1])
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--min-tools", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--min-tools must be 0 or more", proc.stderr)
        proc = run_tool(
            "find_skill.py",
            ["--root", self.root, "--max-tools", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--max-tools must be 0 or more", proc.stderr)
        with self.assertRaises(ValueError):
            find_skill.search_skills(self.root, min_tools=-1)
        with self.assertRaises(ValueError):
            find_skill.search_skills(self.root, max_tools=-1)


class FixTests(TempRootCase):
    def read_bytes(self, folder):
        with open(os.path.join(self.root, folder, "SKILL.md"), "rb") as handle:
            return handle.read()

    def read_text(self, folder):
        return self.read_bytes(folder).decode("utf-8")

    def parsed(self, folder):
        return skill_meta.parse_front_matter(self.read_text(folder))

    def test_fix_name_from_folder(self):
        write_skill(self.root, "alpha", skill_text("other", tags=["a"], tools=["b"]))
        write_skill(self.root, "beta", (
            "---\r\ntitle: No name\r\ndescription: Fine text.\r\nrisk: low\r\n"
            "date_added: '2026-03-06'\r\ntags: [a]\r\ntools: [b]\r\n---\r\nBody\r\n"
        ))
        write_skill(self.root, "007", skill_text("wrong", tags=["a"], tools=["b"]))
        result = check_skills.check_root(self.root, fix=True)
        self.assertEqual(result["fixed"], 3)
        self.assertEqual(result["fix_kinds"][check_skills.FIX_NAME], 3)
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["clean"], 3)
        self.assertEqual(self.parsed("alpha")[0]["name"], "alpha")
        self.assertEqual(self.parsed("007")[0]["name"], "007")
        self.assertIn('name: "007"', self.read_text("007"))
        beta = self.read_bytes("beta")
        self.assertTrue(beta.startswith(b"---\r\nname: beta\r\n"))
        self.assertEqual(beta.count(b"\n"), beta.count(b"\r\n"))
        self.assertIn(b"title: No name\r\n", beta)
        self.assertFalse(os.path.exists(os.path.join(self.root, "alpha", "SKILL.md.fix.tmp")))

    def test_fix_description_one_line(self):
        write_skill(self.root, "block", skill_text(
            "block", description='>-\n  First line: with "quotes".\n  Second line.',
            tags=["a"], tools=["b"],
        ))
        write_skill(self.root, "wrapped", skill_text(
            "wrapped", description="Starts here\n  and ends here.", tags=["a"], tools=["b"],
        ))
        write_skill(self.root, "quoted", (
            "---\r\nname: quoted\r\ndescription:\r\n  \"Line one\r\n  line two.\"\r\n"
            "risk: low\r\ndate_added: '2026-03-06'\r\ntags: [a]\r\ntools: [b]\r\n---\r\nBody\r\n"
        ))
        result = check_skills.check_root(self.root, fix=True)
        self.assertEqual(result["fixed"], 3)
        self.assertEqual(result["fix_kinds"][check_skills.FIX_DESCRIPTION], 3)
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)
        fields, multiline, _ = self.parsed("block")
        self.assertEqual(fields["description"], 'First line: with "quotes". Second line.')
        self.assertNotIn("description", multiline)
        self.assertIn('description: "First line: with \\"quotes\\". Second line."', self.read_text("block"))
        fields, multiline, _ = self.parsed("wrapped")
        self.assertEqual(fields["description"], "Starts here and ends here.")
        self.assertNotIn("description", multiline)
        fields, multiline, _ = self.parsed("quoted")
        self.assertEqual(fields["description"], "Line one line two.")
        self.assertNotIn("description", multiline)
        quoted = self.read_bytes("quoted")
        self.assertEqual(quoted.count(b"\n"), quoted.count(b"\r\n"))
        self.assertIn(b"Body\r\n", quoted)

    def test_fix_risk_case(self):
        write_skill(self.root, "upper", skill_text("upper", risk="HIGH", tags=["a"], tools=["b"]))
        write_skill(self.root, "spaced", skill_text("spaced", risk='" Low "', tags=["a"], tools=["b"]))
        write_skill(self.root, "bad", skill_text("bad", risk="safe", tags=["a"], tools=["b"]))
        write_skill(self.root, "missing", skill_text("missing", risk=None, tags=["a"], tools=["b"]))
        result = check_skills.check_root(self.root, fix=True)
        self.assertEqual(result["fixed"], 2)
        self.assertEqual(result["fix_kinds"][check_skills.FIX_RISK], 2)
        self.assertEqual(result["errors"], 1)
        self.assertEqual(result["error_kinds"]["risk is not low, medium, high or critical"], 1)
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(result["warning_kinds"]["missing risk"], 1)
        self.assertEqual(result["clean"], 2)
        self.assertEqual(self.parsed("upper")[0]["risk"], "high")
        self.assertEqual(self.parsed("spaced")[0]["risk"], "low")
        self.assertIn("risk: safe", self.read_text("bad"))
        self.assertNotIn("risk:", self.read_text("missing"))

    def test_risk_word_helper_and_counts(self):
        write_skill(self.root, "safe-one", skill_text("safe-one", risk="safe", tags=["a"], tools=["b"]))
        write_skill(self.root, "none-one", skill_text("none-one", risk="none", tags=["a"], tools=["b"]))
        write_skill(self.root, "unknown-one", skill_text("unknown-one", risk="unknown", tags=["a"], tools=["b"]))
        write_skill(self.root, "good-one", skill_text("good-one", risk="low", tags=["a"], tools=["b"]))
        dry = check_skills.check_root(self.root, fix=True, dry_run=True)
        self.assertEqual(dry["fixed"], 0)
        self.assertEqual(dry["risk_word_skills"], 2)
        self.assertEqual(dry["risk_word_kinds"], {"safe": 1, "none": 1})
        result = check_skills.check_root(self.root, fix=True)
        self.assertEqual(result["fixed"], 0)
        self.assertEqual(result["risk_word_skills"], 2)
        self.assertEqual(result["risk_word_kinds"], {"safe": 1, "none": 1})
        self.assertEqual(result["errors"], 3)
        self.assertIn("risk: safe", self.read_text("safe-one"))
        fields, _, _ = self.parsed("safe-one")
        self.assertEqual(check_skills.risk_word_fix(fields), ("safe", "low"))
        self.assertIsNone(check_skills.risk_word_fix(self.parsed("unknown-one")[0]))
        new_text, applied = check_skills.plan_risk_word(self.read_text("safe-one"), "safe-one", fields)
        self.assertEqual(applied, ("safe", "low"))
        self.assertIn("risk: low", new_text)
        self.assertNotIn("risk: safe", new_text)
        crlf = (
            "---\r\nname: crlf-one\r\ndescription: Fine.\r\nrisk: none\r\n"
            "date_added: '2026-03-06'\r\ntags: [a]\r\ntools: [b]\r\n---\r\nBody\r\n"
        )
        write_skill(self.root, "crlf-one", crlf)
        fields, _, _ = self.parsed("crlf-one")
        new_text, applied = check_skills.plan_risk_word(crlf, "crlf-one", fields)
        self.assertEqual(applied, ("none", "low"))
        self.assertEqual(new_text.count("\n"), new_text.count("\r\n"))
        self.assertIn("risk: low\r\n", new_text)
        self.assertIn("Body\r\n", new_text)

    def test_fix_preserves_bom_crlf_body_and_extra_keys(self):
        raw = (
            "\ufeff---\r\n"
            "# keep this comment\r\n"
            "name: wrong-name\r\n"
            "description: >-\r\n"
            "  Line one.\r\n"
            "  Line two: \"quoted\".\r\n"
            "risk: Critical\r\n"
            "date_added: '2026-03-06'\r\n"
            "author: alice\r\n"
            "tags:\r\n"
            "- web\r\n"
            "tools:\r\n"
            "- claude\r\n"
            "metadata:\r\n"
            "  version: '1.0.0'\r\n"
            "---\r\n"
            "\r\n"
            "# Body\r\n"
            "\r\n"
            "Keep this text.\r\n"
        )
        write_skill(self.root, "bom-skill", raw)
        result = check_skills.check_root(self.root, fix=True)
        self.assertEqual(result["fixed"], 1)
        self.assertEqual(result["fix_kinds"][check_skills.FIX_NAME], 1)
        self.assertEqual(result["fix_kinds"][check_skills.FIX_DESCRIPTION], 1)
        self.assertEqual(result["fix_kinds"][check_skills.FIX_RISK], 1)
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["clean"], 1)
        fixed = self.read_bytes("bom-skill")
        self.assertTrue(fixed.startswith(b"\xef\xbb\xbf---\r\n"))
        self.assertEqual(fixed.count(b"\n"), fixed.count(b"\r\n"))
        self.assertIn(b"# keep this comment\r\n", fixed)
        self.assertIn(b"  version: '1.0.0'\r\n", fixed)
        self.assertIn(b"# Body\r\n\r\nKeep this text.\r\n", fixed)
        fields, multiline, _ = self.parsed("bom-skill")
        self.assertEqual(fields["name"], "bom-skill")
        self.assertEqual(fields["risk"], "critical")
        self.assertEqual(fields["description"], 'Line one. Line two: "quoted".')
        self.assertNotIn("description", multiline)
        self.assertEqual(fields["tags"], ["web"])
        self.assertEqual(fields["tools"], ["claude"])
        self.assertFalse(os.path.exists(os.path.join(self.root, "bom-skill", "SKILL.md.fix.tmp")))

    def test_fix_skips_unsafe_files(self):
        cases = {
            "no-fm": "# Just a title\n",
            "safe-risk": skill_text("safe-risk", risk="safe", tags=["a"], tools=["b"]),
            "no-desc": (
                "---\nname: no-desc\nrisk: low\ndate_added: '2026-03-06'\n"
                "tags: [a]\ntools: [b]\n---\n"
            ),
            "unclosed": "---\nname: unclosed\ndescription: x\n",
            "empty-block": (
                "---\nname: empty-block\ndescription: >\nrisk: low\n"
                "date_added: '2026-03-06'\ntags: [a]\ntools: [b]\n---\n"
            ),
        }
        for folder, text in cases.items():
            write_skill(self.root, folder, text)
        before = {folder: self.read_bytes(folder) for folder in cases}
        result = check_skills.check_root(self.root, fix=True)
        self.assertEqual(result["fixed"], 0)
        self.assertEqual(result["fixes"], 0)
        self.assertEqual(result["errors"], 5)
        self.assertEqual(result["warnings"], 0)
        for folder in cases:
            self.assertEqual(self.read_bytes(folder), before[folder], folder)

    def test_fix_list_from_text(self):
        write_skill(self.root, "comma", (
            "---\nname: comma\ndescription: Fine.\nrisk: low\ndate_added: '2026-03-06'\n"
            "tags: web, api\ntools: Read, Write, Edit\n---\nBody\n"
        ))
        write_skill(self.root, "dash", (
            "---\r\nname: dash\r\ndescription: Fine.\r\nrisk: low\r\ndate_added: '2026-03-06'\r\n"
            "tags: [web]\r\ntools: - browser/open - browser/click\r\n---\r\nBody\r\n"
        ))
        write_skill(self.root, "quoted", (
            "---\nname: quoted\ndescription: Fine.\nrisk: low\ndate_added: '2026-03-06'\n"
            "tags: 'one, two'\ntools: [read]\n---\nBody\n"
        ))
        dry = check_skills.check_root(self.root, fix=True, dry_run=True)
        self.assertEqual(dry["fixed"], 3)
        self.assertEqual(dry["fixes"], 3)
        self.assertEqual(dry["fix_kinds"][check_skills.FIX_LIST], 3)
        self.assertEqual(dry["errors_before"], 4)
        self.assertEqual(dry["error_kinds_before"]["tools is not a list"], 2)
        self.assertEqual(dry["error_kinds_before"]["tags is not a list"], 2)
        self.assertEqual(dry["errors"], 0)
        result = check_skills.check_root(self.root, fix=True)
        self.assertEqual(result["fixed"], 3)
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(self.parsed("comma")[0]["tags"], ["web", "api"])
        self.assertEqual(self.parsed("comma")[0]["tools"], ["Read", "Write", "Edit"])
        self.assertEqual(self.parsed("dash")[0]["tags"], ["web"])
        self.assertEqual(self.parsed("dash")[0]["tools"], ["browser/open", "browser/click"])
        self.assertEqual(self.parsed("quoted")[0]["tags"], ["one", "two"])
        dash_text = self.read_text("dash")
        self.assertIn("- browser/open\r\n- browser/click\r\n", dash_text)
        self.assertIn("tools:\r\n", dash_text)
        self.assertEqual(dash_text.count("\n"), dash_text.count("\r\n"))
        again = check_skills.check_root(self.root, fix=True)
        self.assertEqual(again["fixed"], 0)
        self.assertEqual(again["errors"], 0)

    def test_fix_dry_run_and_cli(self):
        write_skill(self.root, "alpha", skill_text(
            "wrong", description=">-\n  One line.\n  Two line.", risk="HIGH",
            tags=["a"], tools=["b"],
        ))
        original = self.read_bytes("alpha")
        dry = check_skills.check_root(self.root, fix=True, dry_run=True)
        self.assertTrue(dry["dry_run"])
        self.assertEqual(dry["fixed"], 1)
        self.assertEqual(dry["fixes"], 3)
        self.assertEqual(dry["errors"], 0)
        self.assertEqual(dry["warnings"], 0)
        self.assertEqual(self.read_bytes("alpha"), original)

        proc = run_tool("check_skills.py", ["--root", self.root, "--dry-run"])
        self.assertEqual(proc.returncode, 2)
        proc = run_tool("check_skills.py", ["--root", self.root, "--fix", "--dry-run", "--show", "0"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Would fix: 1 skills (3 changes)", proc.stdout)
        self.assertIn("name from folder: 1", proc.stdout)
        self.assertIn("description one line: 1", proc.stdout)
        self.assertIn("risk case: 1", proc.stdout)
        self.assertEqual(self.read_bytes("alpha"), original)

        proc = run_tool("check_skills.py", ["--root", self.root, "--fix", "--show", "0"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Fixed: 1 skills (3 changes)", proc.stdout)
        fields, multiline, _ = self.parsed("alpha")
        self.assertEqual(fields["name"], "alpha")
        self.assertEqual(fields["description"], "One line. Two line.")
        self.assertEqual(fields["risk"], "high")
        self.assertNotIn("description", multiline)

        proc = run_tool("check_skills.py", ["--root", self.root, "--fix", "--show", "0"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Fixed: 0 skills (0 changes)", proc.stdout)

    def test_cli_fix_leaves_unfixable_errors(self):
        write_skill(self.root, "alpha", skill_text("wrong", tags=["a"], tools=["b"]))
        write_skill(self.root, "broken", "# No front matter\n")
        write_skill(self.root, "unsafe", skill_text("unsafe", risk="safe", tags=["a"], tools=["b"]))
        proc = run_tool("check_skills.py", ["--root", self.root, "--fix", "--show", "5"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Fixed: 1 skills (1 changes)", proc.stdout)
        self.assertIn("no front matter: 1", proc.stdout)
        self.assertIn("risk is not low, medium, high or critical: 1", proc.stdout)
        self.assertIn("broken: error: no front matter", proc.stdout)
        self.assertIn("name: alpha", self.read_text("alpha"))


class ReportTests(TempRootCase):
    def setUp(self):
        super().setUp()
        write_skill(self.root, "alpha", skill_text("alpha", tags=["a"], tools=["b"]))
        write_skill(self.root, "beta", skill_text("other", risk="HIGH", tags=["a"], tools=["b"]))
        write_skill(self.root, "broken", "# No front matter\n")

    def test_summary_cli(self):
        proc = run_tool("check_skills.py", ["--root", self.root])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("First 3 issues:", proc.stdout)
        self.assertIn("beta: error: name does not match folder", proc.stdout)
        self.assertIn("broken: error: no front matter", proc.stdout)
        proc = run_tool("check_skills.py", ["--root", self.root, "--summary"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Checked 3 skills", proc.stdout)
        self.assertIn("Errors: 2", proc.stdout)
        self.assertIn("name does not match folder: 1", proc.stdout)
        self.assertIn("no front matter: 1", proc.stdout)
        self.assertIn("Warnings: 1", proc.stdout)
        self.assertIn("risk is not lowercase: 1", proc.stdout)
        self.assertNotIn("First", proc.stdout)
        self.assertNotIn("broken: error", proc.stdout)

    def test_json_cli(self):
        proc = run_tool("check_skills.py", ["--root", self.root, "--json"])
        self.assertEqual(proc.returncode, 1)
        data = json.loads(proc.stdout)
        self.assertEqual(data["total"], 3)
        self.assertEqual(data["clean"], 1)
        self.assertEqual(data["with_errors"], 2)
        self.assertEqual(data["with_warnings"], 1)
        self.assertEqual(data["errors"], 2)
        self.assertEqual(data["warnings"], 1)
        self.assertEqual(data["fixed"], 0)
        self.assertEqual(data["fixes"], 0)
        self.assertEqual(
            data["error_kinds"],
            {"name does not match folder": 1, "no front matter": 1},
        )
        self.assertEqual(data["warning_kinds"], {"risk is not lowercase": 1})
        self.assertEqual(data["fix_kinds"], {})
        proc = run_tool("check_skills.py", ["--root", self.root, "--fix", "--dry-run", "--json"])
        self.assertEqual(proc.returncode, 1)
        data = json.loads(proc.stdout)
        self.assertEqual(data["fixed"], 1)
        self.assertEqual(data["fixes"], 2)
        self.assertEqual(
            data["fix_kinds"], {"name from folder": 1, "risk case": 1}
        )

    def test_csv_stdout(self):
        proc = run_tool("check_skills.py", ["--root", self.root, "--csv"])
        self.assertEqual(proc.returncode, 1)
        rows = list(csv.reader(io.StringIO(proc.stdout)))
        self.assertEqual(rows[0], ["level", "kind", "count"])
        self.assertEqual(rows[1:], [
            ["error", "name does not match folder", "1"],
            ["error", "no front matter", "1"],
            ["warning", "risk is not lowercase", "1"],
        ])
        self.assertNotIn("Checked", proc.stdout)

    def test_csv_file_and_error(self):
        out = os.path.join(self.root, "report.csv")
        proc = run_tool("check_skills.py", ["--root", self.root, "--csv", out, "--show", "0"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Checked 3 skills", proc.stdout)
        self.assertIn("Wrote CSV report to", proc.stdout)
        with open(out, encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))
        self.assertEqual(rows[0], ["level", "kind", "count"])
        self.assertEqual(len(rows), 4)
        proc = run_tool("check_skills.py", ["--root", self.root, "--csv", self.root])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("Cannot write CSV", proc.stderr)

    def test_csv_with_fix_dry_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_skill(tmp, "beta", skill_text("other", risk="HIGH", tags=["a"], tools=["b"]))
            proc = run_tool("check_skills.py", ["--root", tmp, "--fix", "--dry-run", "--csv"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            rows = list(csv.reader(io.StringIO(proc.stdout)))
            self.assertEqual(rows, [
                ["level", "kind", "count"],
                ["fix", "name from folder", "1"],
                ["fix", "risk case", "1"],
            ])
            with open(os.path.join(tmp, "beta", "SKILL.md"), encoding="utf-8") as handle:
                self.assertIn("name: other", handle.read())


class ListByTagTests(TempRootCase):
    def setUp(self):
        super().setUp()
        write_skill(self.root, "alpha", skill_text(
            "alpha", description="Find widgets.", risk="low",
            tags=["search", "tools"], tools=["claude-code"],
        ))
        write_skill(self.root, "beta", skill_text(
            "beta", description="Build pages.", risk="critical",
            tags=["web", "api"], tools=["cursor"],
        ))
        write_skill(self.root, "gamma", skill_text(
            "gamma", description="Check pages.", risk="medium",
            tags=["web"], tools=["codex"],
        ))
        write_skill(self.root, "delta", "---\nname: delta\ndescription: No tags here.\n---\n")
        write_skill(self.root, "tools", skill_text(
            "tools", description="Skipped folder.", risk="low",
            tags=["web"], tools=["x"],
        ))

    def test_index_counts(self):
        total, counts = list_by_tag.tag_counts(self.root)
        self.assertEqual(total, 4)
        self.assertEqual(counts, {"web": 2, "api": 1, "search": 1, "tools": 1})
        self.assertEqual(list(counts), ["web", "api", "search", "tools"])
        total, counts = list_by_tag.tag_counts(self.root, risk="low")
        self.assertEqual(total, 1)
        self.assertEqual(counts, {"search": 1, "tools": 1})

    def test_index_cli(self):
        proc = run_tool("list_by_tag.py", ["--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills: 4", proc.stdout)
        self.assertIn("Tags:", proc.stdout)
        for tag in ("web", "api", "search", "tools"):
            self.assertIn(tag, proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "--top", "1"])
        self.assertIn("Tags (top 1 of 4):", proc.stdout)
        self.assertIn("web", proc.stdout)
        self.assertNotIn("api", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "--top", "0"])
        self.assertIn("api", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "--risk", "low"])
        self.assertIn("Skills with risk low: 1", proc.stdout)
        self.assertIn("search", proc.stdout)
        self.assertNotIn("web", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "--json", "--top", "2"])
        self.assertEqual(json.loads(proc.stdout), {"total": 4, "tags": {"web": 2, "api": 1}})
        proc = run_tool("list_by_tag.py", ["--root", self.root, "--json", "--top", "0", "--risk", "medium"])
        self.assertEqual(json.loads(proc.stdout), {"total": 1, "tags": {"web": 1}})

    def test_multiple_risk_filters(self):
        total, counts = list_by_tag.tag_counts(self.root, risk=["low", "medium"])
        self.assertEqual(total, 2)
        self.assertEqual(counts, {"search": 1, "tools": 1, "web": 1})
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], risk=["critical", "medium"]
        )
        self.assertEqual([item["name"] for item in items], ["beta", "gamma"])
        self.assertEqual(total, 2)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--risk", "low", "--risk", "medium"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with risk low and risk medium: 2", proc.stdout)
        self.assertIn("search", proc.stdout)
        self.assertNotIn("critical", proc.stdout)

    def test_multiple_source_author_filters(self):
        write_skill(
            self.root,
            "zeta",
            skill_text(
                "zeta",
                description="Zeta skill.",
                risk="low",
                author="dave",
                tags=["web"],
                tools=["cursor"],
            ).replace("source: community\n", "source: capy\n"),
        )
        write_skill(
            self.root,
            "eta",
            skill_text(
                "eta",
                description="Eta skill.",
                risk="low",
                author="erin",
                tags=["api"],
                tools=["cursor"],
            ).replace("source: community\n", "source: capy\n"),
        )
        total, counts = list_by_tag.tag_counts(
            self.root, source=["community", "capy"]
        )
        self.assertEqual(total, 5)
        self.assertEqual(counts, {"web": 3, "api": 2, "search": 1, "tools": 1})
        total, counts = list_by_tag.tag_counts(self.root, source=["capy"])
        self.assertEqual(total, 2)
        self.assertEqual(counts, {"api": 1, "web": 1})
        total, counts = list_by_tag.tag_counts(
            self.root, author=["dave", "erin"]
        )
        self.assertEqual(total, 2)
        self.assertEqual(counts, {"api": 1, "web": 1})
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], source=["community", "capy"]
        )
        self.assertEqual(sorted(item["name"] for item in items), ["beta", "gamma", "zeta"])
        self.assertEqual(total, 3)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--source", "community", "--source", "capy"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with source community and source capy: 5", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--author", "dave", "--author", "erin"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with author dave and author erin: 2", proc.stdout)

    def test_multiple_missing_filters(self):
        write_skill(
            self.root,
            "only-tags",
            skill_text(
                "only-tags",
                description="Only tags.",
                tags=["web"],
                tools=None,
            ),
        )
        write_skill(
            self.root,
            "only-tools",
            skill_text(
                "only-tools",
                description="Only tools.",
                tags=None,
                tools=["claude-code"],
            ),
        )
        total, counts = list_by_tag.tag_counts(self.root, missing=["tags", "tools"])
        self.assertEqual(total, 3)
        self.assertEqual(counts, {"web": 1})
        total, counts = list_by_tag.tag_counts(self.root, missing="tags")
        self.assertEqual(total, 2)
        self.assertEqual(counts, {})
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--missing", "tags", "--missing", "tools"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with missing tags and missing tools: 3", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "--missing", "tags"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with missing tags: 2", proc.stdout)

    def test_exclude_risk_filter(self):
        total, counts = list_by_tag.tag_counts(self.root, exclude_risk="critical")
        self.assertEqual(total, 3)
        self.assertEqual(counts, {"search": 1, "tools": 1, "web": 1})
        total, counts = list_by_tag.tag_counts(
            self.root, exclude_risk=["critical", "medium"]
        )
        self.assertEqual(total, 2)
        self.assertEqual(counts, {"search": 1, "tools": 1})
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], exclude_risk=["critical"]
        )
        self.assertEqual([item["name"] for item in items], ["gamma"])
        self.assertEqual(total, 1)
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], exclude_risk=["critical", "medium"]
        )
        self.assertEqual(items, [])
        self.assertEqual(total, 0)
        proc = run_tool(
            "list_by_tag.py",
            [
                "--root",
                self.root,
                "--exclude-risk",
                "critical",
                "--exclude-risk",
                "medium",
            ],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills without risk critical and without risk medium: 2", proc.stdout)

    def test_exclude_source_and_author_filters(self):
        write_skill(
            self.root,
            "omega-other",
            skill_text(
                "omega-other",
                description="Other source and author.",
                risk="low",
                author="dave",
                tags=["web"],
                tools=["my-tool"],
            ).replace("source: community", "source: other"),
        )
        total, counts = list_by_tag.tag_counts(self.root, exclude_source="community")
        self.assertEqual(total, 2)
        self.assertEqual(counts, {"web": 1})
        total, counts = list_by_tag.tag_counts(
            self.root, exclude_author=["alice", "dave"]
        )
        self.assertEqual(total, 1)
        self.assertEqual(counts, {})
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], exclude_source="community"
        )
        self.assertEqual([item["name"] for item in items], ["omega-other"])
        self.assertEqual(total, 1)
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], exclude_author=["alice", "dave"]
        )
        self.assertEqual(items, [])
        self.assertEqual(total, 0)
        proc = run_tool(
            "list_by_tag.py",
            [
                "--root",
                self.root,
                "--exclude-source",
                "community",
                "--exclude-source",
                "other",
            ],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(
            "Skills without source community and without source other: 1",
            proc.stdout,
        )
        proc = run_tool(
            "list_by_tag.py",
            [
                "--root",
                self.root,
                "--exclude-author",
                "alice",
                "--exclude-author",
                "dave",
            ],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(
            "Skills without author alice and without author dave: 1",
            proc.stdout,
        )

    def test_has_warnings_and_has_errors_filters(self):
        write_skill(
            self.root,
            "warn-only",
            skill_text("warn-only", risk=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "err-only",
            skill_text("err-only", risk="bad", tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "both-bad",
            skill_text("both-bad", risk="bad", date=None, tags=["web"], tools=["x"]),
        )
        total, counts = list_by_tag.tag_counts(self.root, has_warnings=True)
        self.assertEqual(total, 3)
        self.assertEqual(counts, {"web": 2})
        total, counts = list_by_tag.tag_counts(self.root, has_errors=True)
        self.assertEqual(total, 2)
        self.assertEqual(counts, {"web": 2})
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], has_warnings=True
        )
        self.assertEqual([item["name"] for item in items], ["both-bad", "warn-only"])
        self.assertEqual(total, 2)
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], has_warnings=True, has_errors=True
        )
        self.assertEqual([item["name"] for item in items], ["both-bad"])
        self.assertEqual(total, 1)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--has-warnings"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with warnings: 3", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--has-errors"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with errors: 2", proc.stdout)

    def test_min_warnings_filter(self):
        write_skill(
            self.root,
            "warn-one",
            skill_text("warn-one", risk=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "warn-two",
            skill_text("warn-two", risk=None, date=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "warn-three",
            skill_text("warn-three", risk=None, date=None, tags=["web"], tools=None),
        )
        total, counts = list_by_tag.tag_counts(self.root, min_warnings=2)
        self.assertEqual(total, 3)
        self.assertEqual(counts, {"web": 2})
        items, total = list_by_tag.list_by_tags(self.root, ["web"], min_warnings=2)
        self.assertEqual([item["name"] for item in items], ["warn-three", "warn-two"])
        self.assertEqual([item["warnings"] for item in items], [3, 2])
        self.assertEqual(total, 2)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--min-warnings", "2"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with at least 2 warnings: 3", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--min-warnings", "2", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["warn-three", "warn-two"])
        self.assertEqual([item["warnings"] for item in data], [3, 2])
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--min-warnings", "2"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 2 skills with tag: web (at least 2 warnings).", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--min-warnings", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--min-warnings must be 0 or more", proc.stderr)

    def test_max_warnings_filter(self):
        write_skill(
            self.root,
            "warn-one",
            skill_text("warn-one", risk=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "warn-two",
            skill_text("warn-two", risk=None, date=None, tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "warn-three",
            skill_text("warn-three", risk=None, date=None, tags=["web"], tools=None),
        )
        total, counts = list_by_tag.tag_counts(self.root, max_warnings=2)
        self.assertEqual(total, 5)
        self.assertEqual(counts, {"web": 4, "api": 1, "search": 1, "tools": 1})
        items, total = list_by_tag.list_by_tags(self.root, ["web"], max_warnings=2)
        self.assertEqual(
            [item["name"] for item in items],
            ["beta", "gamma", "warn-one", "warn-two"],
        )
        self.assertEqual([item["warnings"] for item in items], [0, 0, 1, 2])
        self.assertEqual(total, 4)
        items, total = list_by_tag.list_by_tags(self.root, ["web"], max_warnings=0)
        self.assertEqual([item["name"] for item in items], ["beta", "gamma"])
        self.assertEqual(total, 2)
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], min_warnings=1, max_warnings=2
        )
        self.assertEqual([item["name"] for item in items], ["warn-one", "warn-two"])
        self.assertEqual(total, 2)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--max-warnings", "2"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with at most 2 warnings: 5", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--max-warnings", "2", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(
            [item["name"] for item in data],
            ["beta", "gamma", "warn-one", "warn-two"],
        )
        self.assertEqual([item["warnings"] for item in data], [0, 0, 1, 2])
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--max-warnings", "2"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 4 skills with tag: web (at most 2 warnings).", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--min-warnings", "1", "--max-warnings", "2"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 2 skills with tag: web (1 to 2 warnings).", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--min-warnings", "2", "--max-warnings", "2"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with exactly 2 warnings: 1", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--min-warnings", "1", "--max-warnings", "1"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 1 skill with tag: web (1 warning).", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--max-warnings", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--max-warnings must be 0 or more", proc.stderr)

    def test_min_and_max_tags_filter(self):
        total, counts = list_by_tag.tag_counts(self.root, min_tags=2)
        self.assertEqual(total, 2)
        self.assertEqual(counts, {"search": 1, "tools": 1, "web": 1, "api": 1})
        items, total = list_by_tag.list_by_tags(self.root, ["web"], min_tags=2)
        self.assertEqual([item["name"] for item in items], ["beta"])
        self.assertEqual([item["tag_count"] for item in items], [2])
        self.assertEqual(total, 1)
        items, total = list_by_tag.list_by_tags(self.root, ["web"], max_tags=1)
        self.assertEqual([item["name"] for item in items], ["gamma"])
        self.assertEqual([item["tag_count"] for item in items], [1])
        self.assertEqual(total, 1)
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], min_tags=1, max_tags=2
        )
        self.assertEqual([item["name"] for item in items], ["beta", "gamma"])
        self.assertEqual([item["tag_count"] for item in items], [2, 1])
        self.assertEqual(total, 2)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--min-tags", "2", "--top", "5"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with at least 2 tags: 2", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--min-tags", "2", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["beta"])
        self.assertEqual([item["tag_count"] for item in data], [2])
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--min-tags", "2"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 1 skill with tag: web (at least 2 tags).", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--min-tags", "1", "--max-tags", "1"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 1 skill with tag: web (1 tag).", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--min-tags", "1", "--max-tags", "2"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 2 skills with tag: web (1 to 2 tags).", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--min-tags", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--min-tags must be 0 or more", proc.stderr)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--max-tags", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--max-tags must be 0 or more", proc.stderr)

    def test_min_and_max_tools_filter(self):
        write_skill(
            self.root,
            "epsilon",
            skill_text(
                "epsilon",
                description="Build pages with two tools.",
                risk="low",
                tags=["web"],
                tools=["cursor", "codex"],
            ),
        )
        total, counts = list_by_tag.tag_counts(self.root, min_tools=2)
        self.assertEqual(total, 1)
        self.assertEqual(counts, {"web": 1})
        items, total = list_by_tag.list_by_tags(self.root, ["web"], min_tools=2)
        self.assertEqual([item["name"] for item in items], ["epsilon"])
        self.assertEqual([item["tool_count"] for item in items], [2])
        self.assertEqual(total, 1)
        items, total = list_by_tag.list_by_tags(self.root, ["web"], max_tools=1)
        self.assertEqual([item["name"] for item in items], ["beta", "gamma"])
        self.assertEqual([item["tool_count"] for item in items], [1, 1])
        self.assertEqual(total, 2)
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], min_tools=1, max_tools=2
        )
        self.assertEqual([item["name"] for item in items], ["beta", "epsilon", "gamma"])
        self.assertEqual([item["tool_count"] for item in items], [1, 2, 1])
        self.assertEqual(total, 3)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--min-tools", "2", "--top", "5"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with at least 2 tools: 1", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--min-tools", "1", "--max-tools", "1", "--top", "5"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with exactly 1 tool: 3", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--min-tools", "2", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual([item["name"] for item in data], ["epsilon"])
        self.assertEqual([item["tool_count"] for item in data], [2])
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--min-tools", "2"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 1 skill with tag: web (at least 2 tools).", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--min-tools", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--min-tools must be 0 or more", proc.stderr)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--max-tools", "-1"],
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--max-tools must be 0 or more", proc.stderr)
        with self.assertRaises(ValueError):
            list_by_tag.tag_counts(self.root, min_tools=-1)
        with self.assertRaises(ValueError):
            list_by_tag.list_by_tags(self.root, ["web"], max_tools=-1)

    def test_list_skills_by_tag(self):
        self.assertEqual(
            list_by_tag.clean_tags([" Web ", "", "web", "API"]), ["web", "api"]
        )
        items, total = list_by_tag.list_by_tags(self.root, ["web"])
        self.assertEqual(total, 2)
        self.assertEqual([item["name"] for item in items], ["beta", "gamma"])
        items, total = list_by_tag.list_by_tags(self.root, ["web", "api"])
        self.assertEqual(total, 1)
        self.assertEqual([item["name"] for item in items], ["beta"])
        items, total = list_by_tag.list_by_tags(self.root, ["WEB", "web"])
        self.assertEqual(total, 2)
        items, total = list_by_tag.list_by_tags(self.root, ["web"], risk="medium")
        self.assertEqual([item["name"] for item in items], ["gamma"])
        items, total = list_by_tag.list_by_tags(self.root, ["web"], limit=1)
        self.assertEqual(len(items), 1)
        self.assertEqual(total, 2)
        self.assertEqual(list_by_tag.list_by_tags(self.root, ["nope"]), ([], 0))
        self.assertEqual(list_by_tag.list_by_tags(self.root, ["   "]), ([], 0))

    def test_source_and_tool_filters(self):
        total, counts = list_by_tag.tag_counts(self.root, source="community", tool="cursor")
        self.assertEqual(total, 1)
        self.assertEqual(counts, {"web": 1, "api": 1})
        total, counts = list_by_tag.tag_counts(self.root, source="community", tool="claude-code")
        self.assertEqual(total, 1)
        self.assertEqual(counts, {"search": 1, "tools": 1})
        total, counts = list_by_tag.tag_counts(self.root, source="other")
        self.assertEqual(total, 0)
        self.assertEqual(counts, {})
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], source="community", tool="cursor"
        )
        self.assertEqual(total, 1)
        self.assertEqual([item["name"] for item in items], ["beta"])
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], source="community", tool="codex"
        )
        self.assertEqual(total, 1)
        self.assertEqual([item["name"] for item in items], ["gamma"])
        items, total = list_by_tag.list_by_tags(self.root, ["web"], tool="claude-code")
        self.assertEqual((items, total), ([], 0))
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--source", "community", "--tool", "cursor"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with source community and tool cursor: 1", proc.stdout)
        self.assertIn("web", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--source", "community", "--tool", "cursor", "--json"],
        )
        self.assertEqual(json.loads(proc.stdout), {"total": 1, "tags": {"web": 1, "api": 1}})
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--source", "community", "--tool", "cursor"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 1 skill with tag: web.", proc.stdout)
        self.assertIn("beta  [critical]", proc.stdout)
        self.assertNotIn("gamma", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--source", "community", "--tool", "cursor", "--json"],
        )
        self.assertEqual([row["name"] for row in json.loads(proc.stdout)], ["beta"])

    def test_multiple_tool_filters(self):
        write_skill(
            self.root,
            "multi-tool-both",
            skill_text("multi-tool-both", tags=["web"], tools=["claude-code", "cursor"]),
        )
        write_skill(
            self.root,
            "multi-tool-one",
            skill_text("multi-tool-one", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "multi-tool-other",
            skill_text("multi-tool-other", tags=["web"], tools=["cursor"]),
        )
        total, counts = list_by_tag.tag_counts(self.root, tool=["claude-code", "cursor"])
        self.assertEqual(total, 1)
        self.assertEqual(counts, {"web": 1})
        items, total = list_by_tag.list_by_tags(
            self.root, ["web"], tool=["claude-code", "cursor"]
        )
        self.assertEqual(total, 1)
        self.assertEqual([item["name"] for item in items], ["multi-tool-both"])
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--tool", "claude-code", "--tool", "cursor"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with tool claude-code and tool cursor: 1", proc.stdout)
        self.assertIn("web  1", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--tool", "claude-code", "--tool", "cursor"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 1 skill with tag: web.", proc.stdout)
        self.assertIn("multi-tool-both", proc.stdout)
        self.assertNotIn("multi-tool-one", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--tool", "claude-code", "--tool", "cursor", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([row["name"] for row in json.loads(proc.stdout)], ["multi-tool-both"])

    def test_exclude_filters(self):
        total, counts = list_by_tag.tag_counts(self.root, exclude_tag=["web"])
        self.assertEqual(total, 2)
        self.assertEqual(counts, {"search": 1, "tools": 1})
        total, counts = list_by_tag.tag_counts(self.root, exclude_tool=["cursor"])
        self.assertEqual(total, 3)
        self.assertEqual(counts, {"web": 1, "search": 1, "tools": 1})
        items, total = list_by_tag.list_by_tags(self.root, ["web"], exclude_tool=["cursor"])
        self.assertEqual(total, 1)
        self.assertEqual([item["name"] for item in items], ["gamma"])
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--exclude-tag", "web", "--top", "0"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills without tag web: 2", proc.stdout)
        self.assertNotIn("  web", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--source", "community", "--exclude-tag", "web", "--top", "0"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with source community and without tag web: 1", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--exclude-tool", "cursor"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Found 1 skill with tag: web.", proc.stdout)
        self.assertIn("gamma", proc.stdout)
        self.assertNotIn("beta", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--exclude-tool", "cursor", "--json", "--top", "0"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["total"], 3)

    def test_missing_filter(self):
        write_skill(
            self.root,
            "omega-no-source",
            (
                "---\nname: omega-no-source\ndescription: Missing source test.\n"
                "risk: low\ndate_added: '2026-03-06'\nauthor: alice\n"
                "tags:\n- web\ntools:\n- claude-code\n---\nBody\n"
            ),
        )
        total, counts = list_by_tag.tag_counts(self.root, missing="source")
        self.assertEqual(total, 2)
        self.assertEqual(counts, {"web": 1})
        total, counts = list_by_tag.tag_counts(self.root, missing="tags")
        self.assertEqual(total, 1)
        self.assertEqual(counts, {})
        items, total = list_by_tag.list_by_tags(self.root, ["web"], missing="source")
        self.assertEqual(total, 1)
        self.assertEqual([item["name"] for item in items], ["omega-no-source"])
        self.assertEqual(list_by_tag.list_by_tags(self.root, ["web"], missing="tags"), ([], 0))
        proc = run_tool(
            "list_by_tag.py", ["--root", self.root, "--missing", "source", "--top", "5"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with missing source: 2", proc.stdout)
        self.assertIn("web", proc.stdout)
        proc = run_tool(
            "list_by_tag.py", ["--root", self.root, "--missing", "source", "--json"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout), {"total": 2, "tags": {"web": 1}})
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "web", "--missing", "source", "--json"],
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(
            [row["name"] for row in json.loads(proc.stdout)], ["omega-no-source"]
        )
        proc = run_tool("list_by_tag.py", ["--root", self.root, "--missing", "bad"])
        self.assertEqual(proc.returncode, 2)

    def test_sort_by_size(self):
        write_skill(
            self.root,
            "size-small",
            skill_text("size-small", description="Small skill.", tags=["size"], tools=["x"]),
        )
        write_skill(
            self.root,
            "size-large",
            skill_text(
                "size-large",
                description="Large skill.",
                tags=["size"],
                tools=["x"],
                extra="# " + ("a" * 5000),
            ),
        )
        items, total = list_by_tag.list_by_tags(self.root, ["size"], sort="size")
        self.assertEqual(total, 2)
        self.assertEqual([item["name"] for item in items], ["size-large", "size-small"])
        self.assertGreater(items[0]["size_bytes"], items[1]["size_bytes"])

    def test_sort(self):
        write_skill(
            self.root,
            "zeta-web",
            skill_text("zeta-web", risk="low", date="2026-05-01", tags=["web"], tools=["x"]),
        )
        write_skill(
            self.root,
            "aardvark-web",
            skill_text(
                "aardvark-web", risk="high", date="2026-01-01", tags=["web"], tools=["x"]
            ),
        )
        items, total = list_by_tag.list_by_tags(self.root, ["web"], sort="risk")
        self.assertEqual(total, 4)
        self.assertEqual(
            [item["name"] for item in items],
            ["beta", "aardvark-web", "gamma", "zeta-web"],
        )
        items, _ = list_by_tag.list_by_tags(self.root, ["web"], sort="name")
        self.assertEqual(
            [item["name"] for item in items],
            ["aardvark-web", "beta", "gamma", "zeta-web"],
        )
        items, _ = list_by_tag.list_by_tags(self.root, ["web"], sort="date")
        self.assertEqual(
            [item["name"] for item in items],
            ["zeta-web", "beta", "gamma", "aardvark-web"],
        )
        proc = run_tool(
            "list_by_tag.py", ["--root", self.root, "web", "--sort", "risk", "--json"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(
            [row["name"] for row in json.loads(proc.stdout)],
            ["beta", "aardvark-web", "gamma", "zeta-web"],
        )
        proc = run_tool(
            "list_by_tag.py", ["--root", self.root, "web", "--sort", "date", "--json"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(
            [row["name"] for row in json.loads(proc.stdout)],
            ["zeta-web", "beta", "gamma", "aardvark-web"],
        )
        self.assertEqual(
            run_tool("list_by_tag.py", ["--root", self.root, "web", "--sort", "bad"]).returncode,
            2,
        )

    def test_author_filter(self):
        total, counts = list_by_tag.tag_counts(self.root, author="alice")
        self.assertEqual(total, 3)
        self.assertEqual(counts, {"web": 2, "api": 1, "search": 1, "tools": 1})
        total, counts = list_by_tag.tag_counts(self.root, author="bob")
        self.assertEqual(total, 0)
        self.assertEqual(counts, {})
        items, total = list_by_tag.list_by_tags(self.root, ["web"], author="alice")
        self.assertEqual(total, 2)
        self.assertEqual([item["name"] for item in items], ["beta", "gamma"])
        items, total = list_by_tag.list_by_tags(self.root, ["web"], author="bob")
        self.assertEqual((items, total), ([], 0))
        items, total = list_by_tag.list_by_tags(self.root, ["search"], author="alice")
        self.assertEqual(total, 1)
        self.assertEqual([item["name"] for item in items], ["alpha"])
        proc = run_tool("list_by_tag.py", ["--root", self.root, "--author", "alice", "--top", "0"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Skills with author alice: 3", proc.stdout)
        self.assertIn("web", proc.stdout)
        proc = run_tool(
            "list_by_tag.py",
            ["--root", self.root, "--tool", "claude-code", "--author", "alice", "--top", "0"],
        )
        self.assertIn("Skills with tool claude-code and author alice: 1", proc.stdout)
        proc = run_tool(
            "list_by_tag.py", ["--root", self.root, "web", "--author", "alice", "--json"]
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([row["name"] for row in json.loads(proc.stdout)], ["beta", "gamma"])
        proc = run_tool(
            "list_by_tag.py",
            [
                "--root",
                self.root,
                "web",
                "--source",
                "community",
                "--author",
                "alice",
                "--tool",
                "codex",
                "--json",
            ],
        )
        self.assertEqual([row["name"] for row in json.loads(proc.stdout)], ["gamma"])

    def test_list_cli(self):
        proc = run_tool("list_by_tag.py", ["--root", self.root, "web"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("beta  [critical]  Build pages.", proc.stdout)
        self.assertIn("gamma  [medium]  Check pages.", proc.stdout)
        self.assertIn("Found 2 skills with tag: web.", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "web", "--limit", "1"])
        self.assertIn("Showing 1 of 2 skills with tag: web.", proc.stdout)
        self.assertIn("beta  [critical]", proc.stdout)
        self.assertNotIn("gamma", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "web", "--risk", "medium"])
        self.assertIn("Found 1 skill with tag: web.", proc.stdout)
        self.assertIn("gamma  [medium]", proc.stdout)
        self.assertNotIn("beta", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "web", "api"])
        self.assertIn("Found 1 skill with tags: web, api.", proc.stdout)
        self.assertIn("beta  [critical]", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "web", "--json"])
        data = json.loads(proc.stdout)
        self.assertEqual([row["name"] for row in data], ["beta", "gamma"])
        self.assertEqual(data[0]["path"], "beta/SKILL.md")
        self.assertEqual(data[0]["tags"], ["web", "api"])
        proc = run_tool("list_by_tag.py", ["--root", self.root, "nope"])
        self.assertEqual(proc.returncode, 0)
        self.assertIn("No skills found.", proc.stdout)
        proc = run_tool("list_by_tag.py", ["--root", self.root, "nope", "--json"])
        self.assertEqual(json.loads(proc.stdout), [])

    def test_bad_args(self):
        self.assertEqual(run_tool("list_by_tag.py", ["--root", self.root, "--top", "-1"]).returncode, 2)
        self.assertEqual(run_tool("list_by_tag.py", ["--root", self.root, "web", "--limit", "-1"]).returncode, 2)
        self.assertEqual(
            run_tool("list_by_tag.py", ["--root", os.path.join(self.root, "nope")]).returncode, 2
        )



class AgentTests(TempRootCase):
    def make_repo(self, readme_count=2, readme_version="1.2.0", changelog_version="1.2.0"):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "beta", skill_text("wrong", risk="HIGH", tags=["web"], tools=["cursor"]))
        write_file(
            self.root,
            "README.md",
            "# Skills\n\nCurrent version: " + readme_version + "\n\n"
            + str(readme_count) + " skills in total.\n",
        )
        write_file(
            self.root,
            "CHANGELOG.md",
            "# Changelog\n\n## " + changelog_version + " - 2026-12-29\n\n- Start.\n",
        )

    def test_initial_rate_and_score(self):
        memory = agent.new_memory()
        self.assertEqual(agent.rate("fix_skills_safe", memory), 0.5)
        observation = {
            "metrics": {
                "skills": {"total": 2, "errors": 1},
                "fixable": {
                    "skills": 1,
                    "changes": 1,
                    "kinds": {"name from folder": 1},
                    "errors_after": 0,
                },
            }
        }
        candidates = agent.decide(observation, memory=memory)
        self.assertEqual(len(candidates), 1)
        candidate = candidates[0]
        self.assertEqual(candidate["kind"], "fix_skills_safe")
        self.assertEqual(candidate["context"], "skills")
        self.assertAlmostEqual(candidate["score"], 0.95 * (0.25 + 0.75 * 0.5))

    def test_learning_raises_rate_and_changes_choice(self):
        memory = agent.new_memory()
        observation = {
            "metrics": {
                "readme": {"exists": True, "declared": 99, "actual": 2},
                "tools": {"files": ["agent.py"], "missing": ["agent.py"]},
            }
        }
        first = agent.decide(observation, memory=memory)
        self.assertEqual([c["kind"] for c in first], ["fix_readme_count", "fix_tools_readme"])
        count_candidate, tools_candidate = first
        score_before = tools_candidate["score"]
        for _ in range(3):
            agent.learn(tools_candidate, {"ok": True, "changed": True, "detail": "done"}, {"root": self.root})
            agent.learn(count_candidate, {"ok": False, "changed": False, "detail": "fail"}, {"root": self.root})
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        self.assertGreater(agent.rate("fix_tools_readme", memory), 0.5)
        self.assertLess(agent.rate("fix_readme_count", memory), 0.5)
        second = agent.decide(observation, memory=memory)
        self.assertEqual(second[0]["kind"], "fix_tools_readme")
        self.assertGreater(second[0]["score"], score_before)
        self.assertEqual(second[0]["id"], "fix_tools_readme:tools/README.md")

    def test_two_failures_block_and_skip(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n99 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        write_file(self.root, "tools/agent.py", "import json\n")
        count_candidate = {
            "id": "fix_readme_count:README.md",
            "kind": "fix_readme_count",
            "context": "README.md",
            "title": "Fix README skill count",
            "reason": "test",
            "base": 0.8,
            "score": 0.5,
            "expected": "test",
        }
        for _ in range(2):
            summary = agent.learn(count_candidate, {"ok": False, "detail": "cannot write"}, {"root": self.root})
        self.assertEqual(len(summary["blocked"]), 1)
        self.assertEqual(summary["blocked"][0]["kind"], "fix_readme_count")
        self.assertEqual(summary["blocked"][0]["failures"], 2)
        summary = agent.learn(count_candidate, {"ok": False, "detail": "cannot write"}, {"root": self.root})
        self.assertEqual(len(summary["blocked"]), 1)
        self.assertEqual(summary["blocked"][0]["failures"], 3)
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        blocked_only = {
            "version": 1,
            "stats": {},
            "blocked": [
                {
                    "kind": "fix_readme_count",
                    "context": "README.md",
                    "failures": 2,
                    "since": "2026-12-29T00:00:00Z",
                    "until": "2099-01-01T00:00:00Z",
                }
            ],
            "history": [],
        }
        write_file(self.root, ".agent/memory.json", json.dumps(blocked_only))
        report = agent.run_cycle({"root": self.root, "dryRun": True})
        self.assertEqual([c["kind"] for c in report["candidates"]], ["fix_readme_count", "fix_tools_readme"])
        self.assertEqual(report["chosen"]["kind"], "fix_tools_readme")
        self.assertTrue(report["explored"])
        self.assertEqual(report["skipped_blocked"], ["fix_readme_count:README.md"])
        self.assertIn("agent: Update tools README", report["report_line"])
        self.assertIn("1 blocked", report["report_line"])
        tools_candidate = report["chosen"]
        for _ in range(2):
            agent.learn(tools_candidate, {"ok": False, "detail": "cannot write"}, {"root": self.root})
        report = agent.run_cycle({"root": self.root, "dryRun": True})
        self.assertIsNone(report["chosen"])
        self.assertIsNone(report["result"])
        self.assertIn("agent: nothing to do", report["report_line"])
        self.assertIn("2 blocked", report["report_line"])
        with open(os.path.join(self.root, "README.md"), encoding="utf-8") as handle:
            self.assertIn("99 skills in total", handle.read())

    def test_success_clears_block(self):
        candidate = {"kind": "fix_readme_count", "context": "README.md", "score": 0.4}
        agent.learn(candidate, {"ok": False, "detail": "fail"}, {"root": self.root})
        agent.learn(candidate, {"ok": False, "detail": "fail"}, {"root": self.root})
        self.assertEqual(len(agent.status({"root": self.root})["blocked"]), 1)
        summary = agent.learn(candidate, {"ok": True, "detail": "fixed"}, {"root": self.root})
        self.assertEqual(summary["blocked"], [])
        self.assertEqual(summary["per_kind"]["fix_readme_count"]["wins"], 1)
        self.assertEqual(summary["per_kind"]["fix_readme_count"]["losses"], 2)
        self.assertEqual(summary["per_kind"]["fix_readme_count"]["tries"], 3)
        self.assertAlmostEqual(summary["hit_rate"], 1 / 3)

    def test_memory_persists_across_runs(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n99 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        proc = run_tool("agent.py", ["run", "--json", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["chosen"]["kind"], "fix_readme_count")
        self.assertTrue(report["result"]["changed"])
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        self.assertTrue(os.path.isfile(memory_file))
        with open(memory_file, encoding="utf-8") as handle:
            saved = json.load(handle)
        self.assertEqual(saved["version"], 1)
        self.assertEqual(saved["stats"]["fix_readme_count"]["wins"], 1)
        self.assertEqual(saved["stats"]["fix_readme_count"]["tries"], 1)
        self.assertEqual(len(saved["history"]), 1)
        self.assertEqual(saved["history"][0]["kind"], "fix_readme_count")
        self.assertTrue(saved["history"][0]["ok"])
        proc = run_tool("agent.py", ["status", "--json", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        summary = json.loads(proc.stdout)
        self.assertEqual(summary["wins"], 1)
        self.assertEqual(summary["tries"], 1)
        self.assertEqual(summary["hit_rate"], 1.0)
        self.assertEqual(summary["per_kind"]["fix_readme_count"]["wins"], 1)
        self.assertEqual(summary["per_kind"]["fix_readme_count"]["tries"], 1)
        self.assertEqual(summary["per_kind"]["fix_readme_count"]["streak"], 0)
        self.assertGreater(summary["per_kind"]["fix_readme_count"]["confidence"], 0)
        self.assertEqual(summary["contexts"]["fix_readme_count"]["README.md"]["wins"], 1)
        self.assertEqual(summary["last"]["kind"], "fix_readme_count")
        proc = run_tool("agent.py", ["run", "--json", "--root", self.root, "--skip-tests"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertIsNone(report["chosen"])
        self.assertIn("agent: nothing to do", report["report_line"])
        self.assertIn("hit rate 100% (1/1)", report["report_line"])
        with open(memory_file, encoding="utf-8") as handle:
            saved_after = json.load(handle)
        self.assertEqual(saved_after["stats"], saved["stats"])

    def test_dry_run_writes_nothing(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n99 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        readme_path = os.path.join(self.root, "README.md")
        with open(readme_path, encoding="utf-8") as handle:
            before = handle.read()
        proc = run_tool("agent.py", ["run", "--dry-run", "--json", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["chosen"]["kind"], "fix_readme_count")
        self.assertTrue(report["result"]["ok"])
        self.assertTrue(report["result"]["changed"])
        self.assertIn("would update README skill count", report["result"]["detail"])
        with open(readme_path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), before)
        self.assertFalse(os.path.exists(os.path.join(self.root, ".agent")))
        self.assertEqual(report["memory"]["hit_rate"], 0.0)
        self.assertEqual(report["memory"]["blocked"], [])
        self.assertEqual(
            report["report_line"],
            "agent: Fix README skill count · hit rate 0% (0/0) · 0 blocked",
        )

    def test_real_run_cycle_fixes_skills(self):
        self.make_repo()
        proc = run_tool("agent.py", ["run", "--json", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        observation = report["observation"]
        for key in ("version", "tests", "checks", "ci", "errors", "deps", "timestamp"):
            self.assertIn(key, observation)
        self.assertEqual(observation["version"], "1.2.0")
        self.assertEqual(observation["tests"]["total"], 0)
        self.assertEqual(observation["ci"]["status"], "unknown")
        self.assertEqual(observation["deps"]["missing"], 0)
        self.assertEqual(observation["metrics"]["skills"]["errors"], 1)
        self.assertEqual(observation["metrics"]["fixable"]["skills"], 1)
        self.assertEqual(observation["metrics"]["fixable"]["changes"], 2)
        self.assertEqual(report["chosen"]["kind"], "fix_skills_safe")
        self.assertTrue(report["result"]["ok"])
        self.assertTrue(report["result"]["changed"])
        self.assertIn("fixed 1 skills", report["result"]["detail"])
        with open(os.path.join(self.root, "beta", "SKILL.md"), encoding="utf-8") as handle:
            fixed = handle.read()
        self.assertIn("name: beta", fixed)
        self.assertIn("risk: high", fixed)
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        self.assertTrue(os.path.isfile(memory_file))
        with open(memory_file, encoding="utf-8") as handle:
            memory = json.load(handle)
        self.assertEqual(memory["version"], 1)
        self.assertEqual(memory["stats"]["fix_skills_safe"]["wins"], 1)
        self.assertEqual(memory["stats"]["fix_skills_safe"]["tries"], 1)
        self.assertEqual(len(memory["history"]), 1)
        self.assertTrue(memory["history"][0]["ok"])
        self.assertEqual(memory["blocked"], [])
        self.assertEqual(memory["last_observation"]["version"], "1.2.0")
        self.assertEqual(memory["last_observation"]["skills"]["total"], 2)
        self.assertEqual(report["memory"]["hit_rate"], 1.0)
        self.assertEqual(
            report["report_line"],
            "agent: Fix safe skill issues · hit rate 100% (1/1) · 0 blocked",
        )
        result = agent.act({"kind": "fix_skills_safe", "context": "skills"}, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertFalse(result["changed"])

    def test_docs_actions(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n99 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.3.0 - 2026-12-29\n")
        write_file(
            self.root,
            "tools/README.md",
            "# Tools\n\n| Tool | What it does |\n| --- | --- |\n| `skill_meta.py` | Read front matter. |\n",
        )
        write_file(self.root, "tools/skill_meta.py", "import os\n")
        write_file(self.root, "tools/agent.py", "import json\n")
        result = agent.act(
            {"kind": "fix_readme_count", "context": "README.md"},
            {"root": self.root, "dryRun": True},
        )
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        with open(os.path.join(self.root, "README.md"), encoding="utf-8") as handle:
            self.assertIn("99 skills in total", handle.read())
        result = agent.act({"kind": "fix_readme_count", "context": "README.md"}, {"root": self.root})
        self.assertTrue(result["changed"])
        self.assertIn("from 99 to 1", result["detail"])
        result = agent.act({"kind": "fix_readme_count", "context": "README.md"}, {"root": self.root})
        self.assertFalse(result["changed"])
        result = agent.act(
            {"kind": "bump_version_consistency", "context": "README.md"},
            {"root": self.root, "dryRun": True},
        )
        self.assertTrue(result["changed"])
        self.assertIn("would update README version from 1.2.0 to 1.3.0", result["detail"])
        with open(os.path.join(self.root, "README.md"), encoding="utf-8") as handle:
            self.assertIn("Current version: 1.2.0", handle.read())
        result = agent.act({"kind": "bump_version_consistency", "context": "README.md"}, {"root": self.root})
        self.assertTrue(result["changed"])
        self.assertIn("from 1.2.0 to 1.3.0", result["detail"])
        with open(os.path.join(self.root, "README.md"), encoding="utf-8") as handle:
            self.assertIn("Current version: 1.3.0", handle.read())
        result = agent.act(
            {"kind": "fix_tools_readme", "context": "tools/README.md"},
            {"root": self.root, "dryRun": True},
        )
        self.assertTrue(result["changed"])
        with open(os.path.join(self.root, "tools", "README.md"), encoding="utf-8") as handle:
            self.assertNotIn("agent.py", handle.read())
        result = agent.act({"kind": "fix_tools_readme", "context": "tools/README.md"}, {"root": self.root})
        self.assertTrue(result["changed"])
        self.assertIn("agent.py", result["detail"])
        with open(os.path.join(self.root, "tools", "README.md"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("| `agent.py` |", text)
        self.assertIn("| `skill_meta.py` |", text)
        result = agent.act({"kind": "fix_tools_readme", "context": "tools/README.md"}, {"root": self.root})
        self.assertFalse(result["changed"])

    def test_reset_memory_archives(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        agent.learn(candidate, {"ok": True, "detail": "done"}, {"root": self.root})
        proc = run_tool("agent.py", ["reset-memory", "--json", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertTrue(os.path.isfile(data["archived"]))
        self.assertIn("memory.archive-", os.path.basename(data["archived"]))
        with open(os.path.join(self.root, ".agent", "memory.json"), encoding="utf-8") as handle:
            fresh = json.load(handle)
        self.assertEqual(fresh["stats"], {})
        self.assertEqual(fresh["blocked"], [])
        self.assertEqual(fresh["history"], [])
        self.assertEqual(data["status"]["hit_rate"], 0.0)

    def test_status_text_line(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        agent.learn(candidate, {"ok": True, "detail": "fixed 2 skills"}, {"root": self.root})
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("agent: fix_skills_safe · hit rate 100% (1/1) · 0 blocked", proc.stdout)
        self.assertIn("last: fix_skills_safe · ok · fixed 2 skills", proc.stdout)

    def test_observe_shape(self):
        self.make_repo(readme_count=99)
        observation = agent.observe({"root": self.root, "run_tests": False})
        for key in ("version", "tests", "checks", "ci", "errors", "deps", "timestamp"):
            self.assertIn(key, observation)
        self.assertEqual(observation["version"], "1.2.0")
        self.assertTrue(observation["timestamp"].endswith("Z"))
        self.assertEqual(observation["ci"]["status"], "unknown")
        self.assertEqual(observation["deps"]["missing"], 0)
        self.assertEqual(observation["tests"]["command"], "python tools/test_tools.py")
        names = [check["name"] for check in observation["checks"]]
        for name in (
            "skills_check",
            "tests_runner",
            "readme_count",
            "readme_version",
            "changelog",
            "tools_readme",
            "stdlib_only",
            "docs_commands",
            "memory_health",
        ):
            self.assertIn(name, names)
        self.assertIn("memory", observation["metrics"])
        self.assertIn("timings", observation["metrics"])
        self.assertLessEqual(len(observation["errors"]), 10)
        self.assertTrue(all(isinstance(item, str) for item in observation["errors"]))
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skills_check"]["ok"])
        self.assertFalse(checks["readme_count"]["ok"])
        self.assertTrue(checks["readme_version"]["ok"])
        self.assertTrue(checks["changelog"]["ok"])
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [candidate["kind"] for candidate in candidates]
        self.assertEqual(kinds[0], "fix_skills_safe")
        self.assertIn("fix_readme_count", kinds)

    def test_context_aware_rates(self):
        scope_a = {"kind": "fix_tools_readme", "context": "tools/a.md", "score": 0.5}
        scope_b = {"kind": "fix_tools_readme", "context": "tools/b.md", "score": 0.5}
        for _ in range(2):
            agent.learn(scope_a, {"ok": False, "detail": "fail"}, {"root": self.root})
            agent.learn(scope_b, {"ok": True, "detail": "done"}, {"root": self.root})
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        rate_a = agent.rate("fix_tools_readme", memory, "tools/a.md")
        rate_b = agent.rate("fix_tools_readme", memory, "tools/b.md")
        rate_all = agent.rate("fix_tools_readme", memory)
        self.assertLess(rate_a, 0.5)
        self.assertGreater(rate_b, 0.5)
        self.assertLess(rate_a, rate_all)
        self.assertGreater(rate_b, rate_all)
        cand_a = agent.make_candidate("fix_tools_readme", "tools/a.md", "t", "r", "e", 0.8, memory)
        cand_b = agent.make_candidate("fix_tools_readme", "tools/b.md", "t", "r", "e", 0.8, memory)
        self.assertGreater(cand_b["score"], cand_a["score"])
        fresh = agent.make_candidate("fix_tools_readme", "tools/c.md", "t", "r", "e", 0.8, memory)
        self.assertAlmostEqual(fresh["score"], 0.8 * (0.25 + 0.75 * rate_all))
        self.assertEqual(memory["contexts"]["fix_tools_readme"]["tools/a.md"]["losses"], 2)
        self.assertEqual(memory["contexts"]["fix_tools_readme"]["tools/a.md"]["streak"], 2)

    def test_recency_weighted_rate_reacts_faster(self):
        candidate = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        for _ in range(5):
            agent.learn(candidate, {"ok": False, "detail": "fail"}, {"root": self.root})
        for _ in range(3):
            agent.learn(candidate, {"ok": True, "detail": "done"}, {"root": self.root})
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        self.assertGreater(agent.rate("fix_readme_count", memory), (3 + 1) / (5 + 3 + 2))
        self.assertGreater(agent.rate("fix_readme_count", memory), 0.5)
        self.assertLess(agent.rate("fix_readme_count", memory), (3 + 1) / (3 + 2))
        other = {"kind": "fix_tools_readme", "context": "tools/README.md", "score": 0.5}
        for _ in range(8):
            agent.learn(other, {"ok": True, "detail": "done"}, {"root": self.root})
        for _ in range(2):
            agent.learn(other, {"ok": False, "detail": "fail"}, {"root": self.root})
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        self.assertLess(agent.rate("fix_tools_readme", memory), (8 + 1) / (8 + 2 + 2))
        self.assertLess(agent.rate("fix_tools_readme", memory), 0.65)
        self.assertGreater(agent.rate("fix_tools_readme", memory), 0.5)

    def test_failure_streak_resets_on_success(self):
        candidate = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        summary = agent.learn(candidate, {"ok": False, "detail": "fail"}, {"root": self.root})
        self.assertEqual(summary["per_kind"]["fix_readme_count"]["streak"], 1)
        self.assertEqual(summary["contexts"]["fix_readme_count"]["README.md"]["streak"], 1)
        self.assertEqual(summary["blocked"], [])
        summary = agent.learn(candidate, {"ok": True, "detail": "done"}, {"root": self.root})
        self.assertEqual(summary["per_kind"]["fix_readme_count"]["streak"], 0)
        self.assertEqual(summary["contexts"]["fix_readme_count"]["README.md"]["streak"], 0)
        self.assertEqual(summary["blocked"], [])
        summary = agent.learn(candidate, {"ok": False, "detail": "fail"}, {"root": self.root})
        self.assertEqual(summary["blocked"], [])
        self.assertEqual(summary["contexts"]["fix_readme_count"]["README.md"]["streak"], 1)
        summary = agent.learn(candidate, {"ok": False, "detail": "fail"}, {"root": self.root})
        self.assertEqual(len(summary["blocked"]), 1)
        self.assertEqual(summary["blocked"][0]["failures"], 2)
        self.assertTrue(summary["blocked"][0]["until"].endswith("Z"))
        self.assertTrue(summary["blocked"][0]["active"])

    def test_cooldown_before_retry(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n99 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        candidate = {
            "id": "fix_readme_count:README.md",
            "kind": "fix_readme_count",
            "context": "README.md",
            "score": 0.5,
        }
        start = "2026-12-29T10:00:00Z"
        for _ in range(2):
            summary = agent.learn(
                candidate, {"ok": False, "detail": "cannot write"}, {"root": self.root, "now": start}
            )
        self.assertEqual(len(summary["blocked"]), 1)
        self.assertEqual(summary["blocked"][0]["until"], "2026-12-30T10:00:00Z")
        report = agent.run_cycle(
            {"root": self.root, "dryRun": True, "now": "2026-12-29T12:00:00Z", "run_tests": False}
        )
        self.assertIsNone(report["chosen"])
        self.assertIn("1 blocked", report["report_line"])
        self.assertEqual(report["skipped_blocked"], ["fix_readme_count:README.md"])
        report = agent.run_cycle(
            {"root": self.root, "dryRun": True, "now": "2026-12-30T11:00:00Z", "run_tests": False}
        )
        self.assertEqual(report["chosen"]["kind"], "fix_readme_count")
        self.assertFalse(report["explored"])
        status = agent.status({"root": self.root, "now": "2026-12-29T12:00:00Z"})
        self.assertTrue(status["blocked"][0]["active"])
        self.assertEqual(status["blocked"][0]["cooldown_left"], 22 * 3600)
        status = agent.status({"root": self.root, "now": "2026-12-30T11:00:00Z"})
        self.assertFalse(status["blocked"][0]["active"])
        self.assertEqual(status["blocked"][0]["cooldown_left"], 0)
        summary = agent.learn(
            candidate, {"ok": False, "detail": "cannot write"}, {"root": self.root, "now": "2026-12-30T11:00:00Z"}
        )
        self.assertEqual(summary["blocked"][0]["failures"], 3)
        self.assertEqual(summary["blocked"][0]["until"], "2027-01-01T11:00:00Z")
        summary = agent.learn(
            candidate, {"ok": True, "detail": "fixed"}, {"root": self.root, "now": "2026-12-30T12:00:00Z"}
        )
        self.assertEqual(summary["blocked"], [])
        self.assertEqual(summary["per_kind"]["fix_readme_count"]["streak"], 0)
        short_memory = os.path.join(self.root, ".agent", "short.json")
        for _ in range(2):
            summary = agent.learn(
                candidate,
                {"ok": False, "detail": "fail"},
                {"root": self.root, "memory_path": short_memory, "now": start, "cooldown_seconds": 60},
            )
        self.assertEqual(summary["blocked"][0]["until"], "2026-12-29T10:01:00Z")

    def test_block_cooldown_backoff(self):
        self.assertEqual(agent._block_cooldown_seconds(2), 24 * 3600)
        self.assertEqual(agent._block_cooldown_seconds(3), 48 * 3600)
        self.assertEqual(agent._block_cooldown_seconds(4), 96 * 3600)
        self.assertEqual(agent._block_cooldown_seconds(5), 7 * 24 * 3600)
        self.assertEqual(agent._block_cooldown_seconds(2, 60), 60)
        candidate = {
            "kind": "fix_readme_count",
            "context": "README.md",
            "score": 0.5,
        }
        start = "2026-12-29T10:00:00Z"
        for _ in range(4):
            summary = agent.learn(
                candidate, {"ok": False, "detail": "cannot write"}, {"root": self.root, "now": start}
            )
        self.assertEqual(summary["blocked"][0]["failures"], 4)
        self.assertEqual(summary["blocked"][0]["until"], "2027-01-02T10:00:00Z")

    def test_status_shows_slowest_kind(self):
        fast = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        slow = {"kind": "write_tool_report", "context": ".agent/skill-tools.md", "score": 0.5}
        agent.learn(fast, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 1.0})
        agent.learn(slow, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 5.0})
        summary = agent.status({"root": self.root})
        self.assertEqual(summary["slowest_kind"], {"kind": "write_tool_report", "avg_seconds": 5.0})
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("slowest kind: write_tool_report · avg 5.00s", proc.stdout)

    def test_status_shows_best_recent_kind(self):
        alpha = {"kind": "alpha_action", "context": "alpha", "score": 0.5}
        beta = {"kind": "beta_action", "context": "beta", "score": 0.5}
        gamma = {"kind": "gamma_action", "context": "gamma", "score": 0.5}
        zeta = {"kind": "zeta_action", "context": "zeta", "score": 0.5}
        agent.learn(alpha, {"ok": True, "detail": "done"}, {"root": self.root})
        for ok in (True, True, True, False):
            agent.learn(beta, {"ok": ok, "detail": "x"}, {"root": self.root})
        agent.learn(gamma, {"ok": False, "detail": "failed"}, {"root": self.root})
        agent.learn(zeta, {"ok": True, "detail": "done"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertEqual(
            summary["best_recent_kind"],
            {
                "kind": "beta_action",
                "recent_rate": 0.6667,
                "recent_wins": 3,
                "recent_tries": 4,
            },
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("best recent kind: beta_action · recent rate 67% (3/4)", proc.stdout)

    def test_status_shows_slowest_recent_kind(self):
        fast = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        slow = {"kind": "write_tool_report", "context": ".agent/skill-tools.md", "score": 0.5}
        agent.learn(fast, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 1.0})
        agent.learn(slow, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 5.0})
        summary = agent.status({"root": self.root})
        self.assertEqual(
            summary["slowest_recent_kind"],
            {"kind": "write_tool_report", "recent_avg_seconds": 5.0},
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("slowest recent kind: write_tool_report · recent avg 5.00s", proc.stdout)

    def test_status_shows_fastest_kind(self):
        fast = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        slow = {"kind": "write_tool_report", "context": ".agent/skill-tools.md", "score": 0.5}
        agent.learn(fast, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 1.0})
        agent.learn(slow, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 5.0})
        summary = agent.status({"root": self.root})
        self.assertEqual(
            summary["fastest_kind"], {"kind": "fix_readme_count", "avg_seconds": 1.0}
        )
        self.assertEqual(
            summary["fastest_recent_kind"],
            {"kind": "fix_readme_count", "recent_avg_seconds": 1.0},
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("fastest kind: fix_readme_count · avg 1.00s", proc.stdout)
        self.assertIn(
            "fastest recent kind: fix_readme_count · recent avg 1.00s",
            proc.stdout,
        )

    def test_status_shows_scope_times(self):
        fast = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        slow = {"kind": "write_tool_report", "context": ".agent/skill-tools.md", "score": 0.5}
        agent.learn(fast, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 1.0})
        agent.learn(slow, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 5.0})
        summary = agent.status({"root": self.root})
        self.assertEqual(
            summary["slowest_scope"],
            {"kind": "write_tool_report", "context": ".agent/skill-tools.md", "avg_seconds": 5.0},
        )
        self.assertEqual(
            summary["fastest_scope"],
            {"kind": "fix_readme_count", "context": "README.md", "avg_seconds": 1.0},
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(
            "slowest scope: write_tool_report [.agent/skill-tools.md] · avg 5.00s",
            proc.stdout,
        )
        self.assertIn(
            "fastest scope: fix_readme_count [README.md] · avg 1.00s",
            proc.stdout,
        )

    def test_status_shows_best_and_worst_scope(self):
        good = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        bad = {"kind": "write_tag_report", "context": ".agent/skill-tags.md", "score": 0.5}
        agent.learn(good, {"ok": True, "detail": "fixed"}, {"root": self.root})
        agent.learn(bad, {"ok": False, "detail": "x"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        best = summary["best_scope"]
        worst = summary["worst_scope"]
        self.assertEqual(best["kind"], "fix_readme_count")
        self.assertEqual(best["context"], "README.md")
        self.assertEqual(best["wins"], 1)
        self.assertEqual(best["tries"], 1)
        self.assertEqual(worst["kind"], "write_tag_report")
        self.assertEqual(worst["context"], ".agent/skill-tags.md")
        self.assertEqual(worst["wins"], 0)
        self.assertEqual(worst["tries"], 1)
        self.assertGreater(best["rate"], worst["rate"])
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        best_percent = int(round(best["rate"] * 100))
        worst_percent = int(round(worst["rate"] * 100))
        self.assertIn(
            f"best scope: fix_readme_count [README.md] · rate {best_percent}% (1/1)",
            proc.stdout,
        )
        self.assertIn(
            f"worst scope: write_tag_report [.agent/skill-tags.md] · rate {worst_percent}% (0/1)",
            proc.stdout,
        )

    def test_status_shows_best_and_worst_kind(self):
        good = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        bad = {"kind": "write_tag_report", "context": ".agent/skill-tags.md", "score": 0.5}
        agent.learn(good, {"ok": True, "detail": "fixed"}, {"root": self.root})
        agent.learn(bad, {"ok": False, "detail": "x"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        best = summary["best_kind"]
        worst = summary["worst_kind"]
        self.assertEqual(best["kind"], "fix_readme_count")
        self.assertEqual(best["wins"], 1)
        self.assertEqual(best["tries"], 1)
        self.assertEqual(worst["kind"], "write_tag_report")
        self.assertEqual(worst["wins"], 0)
        self.assertEqual(worst["tries"], 1)
        self.assertGreater(best["rate"], worst["rate"])
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        best_percent = int(round(best["rate"] * 100))
        worst_percent = int(round(worst["rate"] * 100))
        self.assertIn(
            f"best kind: fix_readme_count · rate {best_percent}% (1/1)",
            proc.stdout,
        )
        self.assertIn(
            f"worst kind: write_tag_report · rate {worst_percent}% (0/1)",
            proc.stdout,
        )

    def test_status_shows_recent_scope_times(self):
        fast = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        slow = {"kind": "write_tool_report", "context": ".agent/skill-tools.md", "score": 0.5}
        agent.learn(fast, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 1.0})
        agent.learn(slow, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 5.0})
        summary = agent.status({"root": self.root})
        self.assertEqual(
            summary["slowest_recent_scope"],
            {
                "kind": "write_tool_report",
                "context": ".agent/skill-tools.md",
                "recent_avg_seconds": 5.0,
            },
        )
        self.assertEqual(
            summary["fastest_recent_scope"],
            {
                "kind": "fix_readme_count",
                "context": "README.md",
                "recent_avg_seconds": 1.0,
            },
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(
            "slowest recent scope: write_tool_report [.agent/skill-tools.md] · recent avg 5.00s",
            proc.stdout,
        )
        self.assertIn(
            "fastest recent scope: fix_readme_count [README.md] · recent avg 1.00s",
            proc.stdout,
        )

    def test_status_shows_best_recent_scope(self):
        alpha = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        beta = {"kind": "write_tool_report", "context": ".agent/skill-tools.md", "score": 0.5}
        agent.learn(alpha, {"ok": True, "detail": "fixed"}, {"root": self.root})
        for ok in (True, True, True, False):
            agent.learn(beta, {"ok": ok, "detail": "x"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertEqual(
            summary["best_recent_scope"],
            {
                "kind": "write_tool_report",
                "context": ".agent/skill-tools.md",
                "recent_rate": 0.6667,
                "recent_wins": 3,
                "recent_tries": 4,
            },
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(
            "best recent scope: write_tool_report [.agent/skill-tools.md] · recent rate 67% (3/4)",
            proc.stdout,
        )

    def test_status_shows_worst_recent_kind(self):
        good = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        bad = {"kind": "write_tool_report", "context": ".agent/skill-tools.md", "score": 0.5}
        worse = {"kind": "write_tag_report", "context": ".agent/skill-tags.md", "score": 0.5}
        for _ in range(2):
            agent.learn(good, {"ok": True, "detail": "fixed"}, {"root": self.root})
        agent.learn(bad, {"ok": False, "detail": "x"}, {"root": self.root})
        for _ in range(2):
            agent.learn(worse, {"ok": False, "detail": "x"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertEqual(
            summary["worst_recent_kind"],
            {
                "kind": "write_tag_report",
                "recent_rate": 0.25,
                "recent_wins": 0,
                "recent_tries": 2,
            },
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("worst recent kind: write_tag_report · recent rate 25% (0/2)", proc.stdout)

    def test_status_shows_worst_recent_scope(self):
        good = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        bad = {"kind": "write_tool_report", "context": ".agent/skill-tools.md", "score": 0.5}
        worse = {"kind": "write_tag_report", "context": ".agent/skill-tags.md", "score": 0.5}
        for _ in range(2):
            agent.learn(good, {"ok": True, "detail": "fixed"}, {"root": self.root})
        agent.learn(bad, {"ok": False, "detail": "x"}, {"root": self.root})
        for _ in range(2):
            agent.learn(worse, {"ok": False, "detail": "x"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertEqual(
            summary["worst_recent_scope"],
            {
                "kind": "write_tag_report",
                "context": ".agent/skill-tags.md",
                "recent_rate": 0.25,
                "recent_wins": 0,
                "recent_tries": 2,
            },
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(
            "worst recent scope: write_tag_report [.agent/skill-tags.md] · recent rate 25% (0/2)",
            proc.stdout,
        )

    def test_status_sorts_kinds_by_tries(self):
        quiet = {"kind": "quiet_action", "context": "quiet", "score": 0.5}
        busy = {"kind": "busy_action", "context": "busy", "score": 0.5}
        agent.learn(quiet, {"ok": True, "detail": "done"}, {"root": self.root, "seconds": 1.0})
        for _ in range(3):
            agent.learn(busy, {"ok": True, "detail": "done"}, {"root": self.root, "seconds": 1.0})
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("busy_action:", proc.stdout)
        self.assertIn("quiet_action:", proc.stdout)
        self.assertLess(proc.stdout.index("busy_action:"), proc.stdout.index("quiet_action:"))

    def test_status_shows_confidence_and_contexts(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        for _ in range(4):
            agent.learn(candidate, {"ok": True, "detail": "fixed 2 skills"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        kind = summary["per_kind"]["fix_skills_safe"]
        self.assertEqual(kind["tries"], 4)
        self.assertAlmostEqual(kind["confidence"], 0.5)
        self.assertGreater(kind["rate"], 0.5)
        self.assertEqual(kind["streak"], 0)
        ctx = summary["contexts"]["fix_skills_safe"]["skills"]
        self.assertEqual(ctx["wins"], 4)
        self.assertAlmostEqual(ctx["confidence"], 0.5)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("confidence 50%", proc.stdout)
        self.assertIn("streak 0", proc.stdout)
        self.assertIn("[skills]", proc.stdout)
        self.assertIn("rate ", proc.stdout)

    def test_status_shows_explore_confidence(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        for _ in range(4):
            agent.learn(candidate, {"ok": True, "detail": "fixed"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertAlmostEqual(summary["confidence"], 0.5)
        self.assertAlmostEqual(summary["explore_confidence"], 0.5)
        self.assertAlmostEqual(summary["effective_tries"], 4.0)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("explore confidence: 50%", proc.stdout)
        self.assertIn("4.0 weighted tries", proc.stdout)
        raw = {
            "version": 1,
            "stats": {
                "fix_skills_safe": {
                    "wins": 10,
                    "losses": 0,
                    "tries": 10,
                    "last": "2026-01-01T00:00:00Z",
                    "streak": 0,
                }
            },
            "contexts": {},
            "blocked": [],
            "history": [
                {
                    "ts": "2026-01-01T00:00:00Z",
                    "kind": "fix_skills_safe",
                    "context": "skills",
                    "ok": True,
                    "detail": "fixed",
                }
            ],
        }
        faded = agent.summarize(raw, now="2026-12-31T00:00:00Z")
        self.assertAlmostEqual(faded["confidence"], round(10 / 14, 4))
        self.assertLess(faded["explore_confidence"], 0.1)
        self.assertLess(faded["effective_tries"], 1.0)

    def test_status_shows_kind_recent_confidence(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        for _ in range(4):
            agent.learn(candidate, {"ok": True, "detail": "fixed"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        kind = summary["per_kind"]["fix_skills_safe"]
        ctx = summary["contexts"]["fix_skills_safe"]["skills"]
        self.assertAlmostEqual(kind["confidence"], 0.5)
        self.assertAlmostEqual(kind["recent_confidence"], 0.5)
        self.assertAlmostEqual(kind["effective_tries"], 4.0)
        self.assertAlmostEqual(ctx["confidence"], 0.5)
        self.assertAlmostEqual(ctx["recent_confidence"], 0.5)
        self.assertAlmostEqual(ctx["effective_tries"], 4.0)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("recent confidence 50%", proc.stdout)
        raw = {
            "version": 1,
            "stats": {
                "write_tag_report": {
                    "wins": 10,
                    "losses": 0,
                    "tries": 10,
                    "last": "2026-01-01T00:00:00Z",
                    "streak": 0,
                }
            },
            "contexts": {
                "write_tag_report": {
                    ".agent/skill-tags.md": {
                        "wins": 10,
                        "losses": 0,
                        "tries": 10,
                        "last": "2026-01-01T00:00:00Z",
                        "streak": 0,
                    }
                }
            },
            "blocked": [],
            "history": [
                {
                    "ts": "2026-01-01T00:00:00Z",
                    "kind": "write_tag_report",
                    "context": ".agent/skill-tags.md",
                    "ok": True,
                    "detail": "wrote",
                }
            ],
        }
        faded = agent.summarize(raw, now="2026-12-31T00:00:00Z")
        kind = faded["per_kind"]["write_tag_report"]
        ctx = faded["contexts"]["write_tag_report"][".agent/skill-tags.md"]
        self.assertAlmostEqual(kind["confidence"], round(10 / 14, 4))
        self.assertLess(kind["recent_confidence"], 0.1)
        self.assertLess(kind["effective_tries"], 1.0)
        self.assertAlmostEqual(ctx["confidence"], round(10 / 14, 4))
        self.assertLess(ctx["recent_confidence"], 0.1)
        self.assertLess(ctx["effective_tries"], 1.0)

    def test_status_shows_kind_recent_avg_time(self):
        candidate = {"kind": "write_tag_report", "context": ".agent/skill-tags.md", "score": 0.5}
        for seconds in (1.0, 2.0, 9.0):
            agent.learn(
                candidate,
                {"ok": True, "detail": "wrote"},
                {"root": self.root, "seconds": seconds},
            )
        agent.learn(
            candidate,
            {"ok": False, "changed": False, "detail": "failed"},
            {"root": self.root, "seconds": 100.0},
        )
        agent.learn(
            candidate,
            {"ok": True, "changed": False, "detail": "no change"},
            {"root": self.root, "seconds": 50.0},
        )
        summary = agent.status({"root": self.root})
        kind = summary["per_kind"]["write_tag_report"]
        ctx = summary["contexts"]["write_tag_report"][".agent/skill-tags.md"]
        self.assertAlmostEqual(kind["recent_avg_seconds"], 4.0)
        self.assertAlmostEqual(ctx["recent_avg_seconds"], 4.0)
        self.assertGreater(kind["avg_seconds"], 4.0)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("recent avg 4.00s", proc.stdout)

    def test_status_shows_kind_noop_wins(self):
        candidate = {"kind": "write_tag_report", "context": ".agent/skill-tags.md", "score": 0.5}
        agent.learn(
            candidate,
            {"ok": True, "changed": False, "detail": "up to date"},
            {"root": self.root},
        )
        summary = agent.status({"root": self.root})
        self.assertEqual(summary["noop_wins"], 1)
        self.assertEqual(summary["per_kind"]["write_tag_report"]["noop_wins"], 1)
        self.assertEqual(
            summary["contexts"]["write_tag_report"][".agent/skill-tags.md"]["noop_wins"], 1
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("no-op wins 1", proc.stdout)

    def test_status_shows_kind_recent_rate(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        for ok in (True, True, False):
            agent.learn(candidate, {"ok": ok, "detail": "x"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        kind = summary["per_kind"]["fix_skills_safe"]
        ctx = summary["contexts"]["fix_skills_safe"]["skills"]
        self.assertEqual(kind["recent"], "WWL")
        self.assertEqual(kind["recent_wins"], 2)
        self.assertEqual(kind["recent_tries"], 3)
        self.assertAlmostEqual(kind["recent_rate"], 0.6)
        self.assertEqual(ctx["recent_wins"], 2)
        self.assertEqual(ctx["recent_tries"], 3)
        self.assertAlmostEqual(ctx["recent_rate"], 0.6)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("recent rate 60% (2/3)", proc.stdout)
        now = agent.utc_now()
        history = [
            {
                "ts": now,
                "kind": "write_tag_report",
                "context": ".agent/skill-tags.md",
                "ok": ok,
                "detail": "x",
            }
            for ok in (False, True, True, True, True, True)
        ]
        raw = {
            "version": 1,
            "stats": {
                "write_tag_report": {
                    "wins": 5,
                    "losses": 1,
                    "tries": 6,
                    "last": now,
                    "streak": 0,
                }
            },
            "contexts": {},
            "blocked": [],
            "history": history,
        }
        recent = agent.summarize(raw, now=now)
        kind = recent["per_kind"]["write_tag_report"]
        self.assertEqual(kind["recent"], "WWWWW")
        self.assertEqual(kind["recent_wins"], 5)
        self.assertEqual(kind["recent_tries"], 5)
        self.assertAlmostEqual(kind["recent_rate"], round(6 / 7, 4))
        stats_only = {
            "version": 1,
            "stats": {
                "write_tag_report": {
                    "wins": 2,
                    "losses": 0,
                    "tries": 2,
                    "last": now,
                    "streak": 0,
                }
            },
            "contexts": {},
            "blocked": [],
            "history": [],
        }
        no_history = agent.summarize(stats_only, now=now)
        self.assertIsNone(no_history["per_kind"]["write_tag_report"]["recent_rate"])

    def test_status_shows_scope_avg_time(self):
        first = {"kind": "fix_skills_safe", "context": "ctx-a", "score": 0.5}
        second = {"kind": "fix_skills_safe", "context": "ctx-b", "score": 0.5}
        agent.learn(first, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 1.0})
        agent.learn(second, {"ok": True, "detail": "fixed"}, {"root": self.root, "seconds": 4.0})
        summary = agent.status({"root": self.root})
        kind = summary["per_kind"]["fix_skills_safe"]
        self.assertAlmostEqual(kind["avg_seconds"], round(4.75 / 1.75, 3))
        ctx_a = summary["contexts"]["fix_skills_safe"]["ctx-a"]
        ctx_b = summary["contexts"]["fix_skills_safe"]["ctx-b"]
        self.assertAlmostEqual(ctx_a["avg_seconds"], 1.0)
        self.assertAlmostEqual(ctx_b["avg_seconds"], 4.0)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("avg 2.71s", proc.stdout)
        self.assertIn("avg 1.00s", proc.stdout)
        self.assertIn("avg 4.00s", proc.stdout)

    def test_status_recent_confidence_shows_tries(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        for _ in range(4):
            agent.learn(candidate, {"ok": True, "detail": "fixed"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        kind = summary["per_kind"]["fix_skills_safe"]
        ctx = summary["contexts"]["fix_skills_safe"]["skills"]
        self.assertAlmostEqual(kind["recent_confidence"], 0.5)
        self.assertAlmostEqual(kind["effective_tries"], 4.0)
        self.assertAlmostEqual(ctx["recent_confidence"], 0.5)
        self.assertAlmostEqual(ctx["effective_tries"], 4.0)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("recent confidence 50% (4.0 weighted tries)", proc.stdout)
        raw = {
            "version": 1,
            "stats": {
                "write_tag_report": {
                    "wins": 10,
                    "losses": 0,
                    "tries": 10,
                    "last": "2026-01-01T00:00:00Z",
                    "streak": 0,
                }
            },
            "contexts": {},
            "blocked": [],
            "history": [
                {
                    "ts": "2026-01-01T00:00:00Z",
                    "kind": "write_tag_report",
                    "context": ".agent/skill-tags.md",
                    "ok": True,
                    "detail": "wrote",
                }
            ],
        }
        faded = agent.summarize(raw, now="2026-12-31T00:00:00Z")
        kind = faded["per_kind"]["write_tag_report"]
        self.assertLess(kind["recent_confidence"], 0.1)
        self.assertLess(kind["effective_tries"], 1.0)

    def test_status_shows_explore_margin(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        for _ in range(4):
            agent.learn(candidate, {"ok": True, "detail": "fixed"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertAlmostEqual(summary["explore_margin"], 0.03, places=4)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("explore margin: 0.0300", proc.stdout)
        raw = {
            "version": 1,
            "stats": {
                "fix_skills_safe": {
                    "wins": 10,
                    "losses": 0,
                    "tries": 10,
                    "last": "2026-01-01T00:00:00Z",
                    "streak": 0,
                }
            },
            "contexts": {},
            "blocked": [],
            "history": [
                {
                    "ts": "2026-01-01T00:00:00Z",
                    "kind": "fix_skills_safe",
                    "context": "skills",
                    "ok": True,
                    "detail": "fixed",
                }
            ],
        }
        faded = agent.summarize(raw, now="2026-12-31T00:00:00Z")
        self.assertGreater(faded["explore_margin"], 0.0399)
        self.assertLess(faded["explore_confidence"], 0.1)

    def test_status_shows_explore_margin_breakdown(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        for _ in range(4):
            agent.learn(candidate, {"ok": True, "detail": "fixed"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertAlmostEqual(summary["explore_margin"], 0.03, places=4)
        self.assertAlmostEqual(summary["explore_margin_base"], 0.02, places=4)
        self.assertAlmostEqual(summary["explore_margin_uncertainty"], 0.01, places=4)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(
            "explore margin: 0.0300 (base 0.0200 + uncertainty 0.0100)",
            proc.stdout,
        )
        fresh = agent.summarize({"version": 1, "stats": {}, "contexts": {}, "blocked": [], "history": []})
        self.assertAlmostEqual(fresh["explore_margin_base"], 0.02, places=4)
        self.assertAlmostEqual(fresh["explore_margin_uncertainty"], 0.02, places=4)
        self.assertAlmostEqual(
            fresh["explore_margin"],
            fresh["explore_margin_base"] + fresh["explore_margin_uncertainty"],
            places=4,
        )

    def test_status_shows_last_run_and_avg_time(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        agent.learn(
            candidate,
            {"ok": True, "detail": "fixed"},
            {"root": self.root, "now": "2026-12-31T00:00:00Z", "seconds": 2.0},
        )
        agent.learn(
            candidate,
            {"ok": True, "detail": "fixed"},
            {"root": self.root, "now": "2026-12-31T00:01:00Z", "seconds": 4.0},
        )
        summary = agent.status({"root": self.root, "now": "2026-12-31T00:02:00Z"})
        self.assertEqual(summary["last_ts"], "2026-12-31T00:01:00Z")
        self.assertAlmostEqual(summary["avg_seconds"], round(5.5 / 1.75, 3))
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("last run: 2026-12-31T00:01:00Z", proc.stdout)
        self.assertIn("avg action time: 3.14s", proc.stdout)
        fresh = agent.summarize(
            {"version": 1, "stats": {}, "contexts": {}, "blocked": [], "history": []}
        )
        self.assertIsNone(fresh["last_ts"])
        self.assertIsNone(fresh["avg_seconds"])

    def test_status_shows_recent_outcomes(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        agent.learn(
            candidate,
            {"ok": True, "changed": True, "detail": "fixed"},
            {"root": self.root},
        )
        agent.learn(
            candidate,
            {"ok": True, "changed": False, "detail": "no change"},
            {"root": self.root},
        )
        agent.learn(
            candidate,
            {"ok": False, "changed": False, "detail": "failed"},
            {"root": self.root},
        )
        summary = agent.status({"root": self.root})
        self.assertEqual(summary["recent_outcomes"], "WNL")
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("recent: 2/3 wins", proc.stdout)
        self.assertIn("outcomes WNL", proc.stdout)
        fresh = agent.summarize(
            {"version": 1, "stats": {}, "contexts": {}, "blocked": [], "history": []}
        )
        self.assertEqual(fresh["recent_outcomes"], "")

    def test_status_shows_trend(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        for index in range(4):
            agent.learn(
                candidate,
                {"ok": index < 3, "changed": index < 3, "detail": "step"},
                {"root": self.root},
            )
        summary = agent.status({"root": self.root})
        self.assertEqual(summary["trend"], -0.0833)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("trend: -8% (recent 67% vs overall 75%)", proc.stdout)
        self.assertIsNone(agent.summarize(agent.new_memory())["trend"])

    def test_status_shows_trend_kind_and_scope(self):
        up = {"kind": "write_tag_report", "context": ".agent/skill-tags.md", "score": 0.5}
        down = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        for ok in (True,) * 10 + (False,):
            agent.learn(up, {"ok": ok, "detail": "x"}, {"root": self.root})
        for ok in (True,) * 5 + (False,) * 5:
            agent.learn(down, {"ok": ok, "detail": "x"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertEqual(summary["per_kind"]["write_tag_report"]["trend"], 0.0573)
        self.assertEqual(
            summary["contexts"]["write_tag_report"][".agent/skill-tags.md"]["trend"],
            0.0573,
        )
        self.assertEqual(summary["per_kind"]["fix_readme_count"]["trend"], -0.1556)
        self.assertEqual(summary["best_trend_kind"]["kind"], "write_tag_report")
        self.assertEqual(summary["best_trend_kind"]["trend"], 0.0573)
        self.assertEqual(summary["worst_trend_kind"]["kind"], "fix_readme_count")
        self.assertEqual(summary["worst_trend_kind"]["trend"], -0.1556)
        self.assertEqual(summary["best_trend_scope"]["context"], ".agent/skill-tags.md")
        self.assertEqual(summary["best_trend_scope"]["trend"], 0.0573)
        self.assertEqual(summary["worst_trend_scope"]["context"], "README.md")
        self.assertEqual(summary["worst_trend_scope"]["trend"], -0.1556)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(
            "best trend kind: write_tag_report · +6% (recent 71% vs overall 66%)",
            proc.stdout,
        )
        self.assertIn(
            "worst trend kind: fix_readme_count · -16% (recent 14% vs overall 30%)",
            proc.stdout,
        )
        self.assertIn(
            "best trend scope: write_tag_report [.agent/skill-tags.md] · +6% (recent 71% vs overall 66%)",
            proc.stdout,
        )
        self.assertIn(
            "worst trend scope: fix_readme_count [README.md] · -16% (recent 14% vs overall 30%)",
            proc.stdout,
        )
        empty = agent.summarize(agent.new_memory())
        self.assertIsNone(empty["best_trend_kind"])
        self.assertIsNone(empty["worst_trend_kind"])
        self.assertIsNone(empty["best_trend_scope"])
        self.assertIsNone(empty["worst_trend_scope"])

    def test_explore_margin_widens_on_recent_drop(self):
        raw = {
            "version": 1,
            "stats": {
                "fix_skills_safe": {
                    "wins": 3,
                    "losses": 1,
                    "tries": 4,
                    "last": "2026-12-30T00:02:00Z",
                    "streak": 1,
                }
            },
            "contexts": {},
            "blocked": [],
            "history": [
                {
                    "ts": "2026-12-30T00:00:00Z",
                    "kind": "fix_skills_safe",
                    "context": "skills",
                    "ok": True,
                    "changed": True,
                },
                {
                    "ts": "2026-12-30T00:01:00Z",
                    "kind": "fix_skills_safe",
                    "context": "skills",
                    "ok": True,
                    "changed": True,
                },
                {
                    "ts": "2026-12-30T00:02:00Z",
                    "kind": "fix_skills_safe",
                    "context": "skills",
                    "ok": False,
                    "changed": False,
                },
            ],
        }
        summary = agent.summarize(raw)
        self.assertAlmostEqual(summary["explore_margin_trend"], 0.0033, places=4)
        self.assertAlmostEqual(
            summary["explore_margin"],
            summary["explore_margin_base"]
            + summary["explore_margin_uncertainty"]
            + summary["explore_margin_trend"],
            places=3,
        )
        agent.save_memory(agent.memory_path({"root": self.root}), raw)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("+ trend 0.0033", proc.stdout)
        all_wins = dict(raw)
        all_wins["stats"] = {
            "fix_skills_safe": {
                "wins": 3,
                "losses": 0,
                "tries": 3,
                "last": "2026-12-30T00:02:00Z",
                "streak": 0,
            }
        }
        all_wins["history"] = [
            {
                "ts": "2026-12-30T00:00:00Z",
                "kind": "fix_skills_safe",
                "context": "skills",
                "ok": True,
                "changed": True,
            }
        ] * 3
        self.assertEqual(agent.summarize(all_wins)["explore_margin_trend"], 0.0)

    def test_near_tie_prefers_older_last_attempt(self):
        candidates = [
            {"id": "a", "kind": "fix_readme_count", "context": "README.md", "score": 0.5},
            {"id": "b", "kind": "fix_tools_readme", "context": "tools/README.md", "score": 0.49},
        ]
        memory = {
            "stats": {},
            "contexts": {},
            "history": [
                {
                    "ts": "2026-12-28T00:00:00Z",
                    "kind": "fix_tools_readme",
                    "context": "tools/README.md",
                    "ok": True,
                },
                {
                    "ts": "2026-12-29T00:00:00Z",
                    "kind": "fix_readme_count",
                    "context": "README.md",
                    "ok": True,
                },
            ],
        }
        self.assertEqual(
            agent._scope_last_ts(memory, "fix_tools_readme", "tools/README.md"),
            "2026-12-28T00:00:00Z",
        )
        self.assertEqual(agent._pick_candidate(candidates, memory)["id"], "b")
        memory["history"] = [
            {
                "ts": "2026-12-28T00:00:00Z",
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
            },
            {
                "ts": "2026-12-29T00:00:00Z",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "ok": True,
            },
        ]
        self.assertEqual(agent._pick_candidate(candidates, memory)["id"], "a")

    def test_avg_time_ignores_failed_runs(self):
        candidates = [
            {"id": "a", "kind": "write_tag_report", "context": ".agent/skill-tags.md", "score": 0.5},
            {"id": "b", "kind": "write_tool_report", "context": ".agent/skill-tools.md", "score": 0.49},
        ]
        memory = {
            "stats": {
                "write_tag_report": {
                    "wins": 1,
                    "losses": 1,
                    "tries": 2,
                    "last": "2026-01-01T00:00:00Z",
                    "streak": 0,
                },
                "write_tool_report": {
                    "wins": 1,
                    "losses": 1,
                    "tries": 2,
                    "last": "2026-01-01T00:00:00Z",
                    "streak": 0,
                },
            },
            "contexts": {
                "write_tag_report": {
                    ".agent/skill-tags.md": {
                        "wins": 1,
                        "losses": 1,
                        "tries": 2,
                        "last": "2026-01-01T00:00:00Z",
                        "streak": 0,
                    }
                },
                "write_tool_report": {
                    ".agent/skill-tools.md": {
                        "wins": 1,
                        "losses": 1,
                        "tries": 2,
                        "last": "2026-01-01T00:00:00Z",
                        "streak": 0,
                    }
                },
            },
            "blocked": [],
            "history": [
                {
                    "ts": "2026-01-01T00:00:00Z",
                    "kind": "write_tag_report",
                    "context": ".agent/skill-tags.md",
                    "ok": True,
                    "changed": True,
                    "seconds": 1.0,
                },
                {
                    "ts": "2026-01-01T00:00:00Z",
                    "kind": "write_tag_report",
                    "context": ".agent/skill-tags.md",
                    "ok": False,
                    "changed": False,
                    "seconds": 10.0,
                },
                {
                    "ts": "2026-01-01T00:00:00Z",
                    "kind": "write_tool_report",
                    "context": ".agent/skill-tools.md",
                    "ok": True,
                    "changed": True,
                    "seconds": 5.0,
                },
                {
                    "ts": "2026-01-01T00:00:00Z",
                    "kind": "write_tool_report",
                    "context": ".agent/skill-tools.md",
                    "ok": False,
                    "changed": False,
                    "seconds": 0.1,
                },
            ],
        }
        self.assertEqual(
            agent._scope_avg_seconds(memory, "write_tag_report", ".agent/skill-tags.md"),
            1.0,
        )
        self.assertEqual(
            agent._scope_avg_seconds(memory, "write_tool_report", ".agent/skill-tools.md"),
            5.0,
        )
        self.assertEqual(agent._pick_candidate(candidates, memory)["id"], "a")

    def test_avg_time_ignores_noop_wins(self):
        candidates = [
            {"id": "a", "kind": "write_tag_report", "context": ".agent/skill-tags.md", "score": 0.5},
            {"id": "b", "kind": "write_tool_report", "context": ".agent/skill-tools.md", "score": 0.49},
        ]
        memory = {
            "stats": {},
            "contexts": {},
            "blocked": [],
            "history": [
                {
                    "ts": "2026-12-31T00:00:00Z",
                    "kind": "write_tag_report",
                    "context": ".agent/skill-tags.md",
                    "ok": True,
                    "changed": True,
                    "seconds": 1.0,
                },
                {
                    "ts": "2026-12-31T00:00:01Z",
                    "kind": "write_tag_report",
                    "context": ".agent/skill-tags.md",
                    "ok": True,
                    "changed": False,
                    "seconds": 10.0,
                },
                {
                    "ts": "2026-12-31T00:00:01Z",
                    "kind": "write_tool_report",
                    "context": ".agent/skill-tools.md",
                    "ok": False,
                    "changed": False,
                    "seconds": 0.1,
                },
                {
                    "ts": "2026-12-31T00:00:02Z",
                    "kind": "write_tool_report",
                    "context": ".agent/skill-tools.md",
                    "ok": True,
                    "changed": True,
                    "seconds": 5.0,
                },
            ],
        }
        self.assertEqual(
            agent._scope_avg_seconds(memory, "write_tag_report", ".agent/skill-tags.md"),
            1.0,
        )
        self.assertEqual(
            agent._scope_avg_seconds(memory, "write_tool_report", ".agent/skill-tools.md"),
            5.0,
        )
        now_dt = agent.parse_ts("2026-12-31T00:00:03Z")
        self.assertAlmostEqual(agent._overall_avg_seconds(memory, now_dt), 5.75 / 1.75, places=4)
        summary = agent.summarize(memory, now="2026-12-31T00:00:03Z")
        self.assertAlmostEqual(summary["recent_avg_seconds"], 3.0, places=3)
        self.assertEqual(agent._pick_candidate(candidates, memory)["id"], "a")
        write_file(
            self.root,
            ".agent/memory.json",
            json.dumps(dict(memory, version=1)),
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("avg action time: 3.29s", proc.stdout)
        self.assertIn("recent avg action time: 3.00s", proc.stdout)

    def test_compact_memory_action(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        history = [
            {
                "ts": "2026-12-29T00:00:00Z",
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": index % 2 == 0,
            }
            for index in range(agent.HISTORY_LIMIT + 5)
        ]
        history.append({"bad": True})
        raw = {
            "version": 1,
            "stats": {"fix_readme_count": {"wins": 3, "losses": 1, "tries": 99, "last": "x", "streak": 1}},
            "contexts": {
                "fix_readme_count": {
                    "README.md": {"wins": 1, "losses": 0, "tries": 5, "last": "x"}
                }
            },
            "blocked": [
                {
                    "kind": "fix_tools_readme",
                    "context": "tools/README.md",
                    "failures": 2,
                    "since": "2026-12-28T00:00:00Z",
                },
                {
                    "kind": "fix_tools_readme",
                    "context": "tools/README.md",
                    "failures": 3,
                    "since": "2026-12-27T00:00:00Z",
                    "until": "2026-12-31T00:00:00Z",
                },
                {
                    "kind": "weak",
                    "context": "x",
                    "failures": 1,
                    "since": "2026-12-28T00:00:00Z",
                },
            ],
            "history": history,
        }
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        write_file(self.root, ".agent/memory.json", json.dumps(raw))
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["memory_health"]["ok"])
        self.assertTrue(observation["metrics"]["memory"]["issues"])
        candidates = agent.decide(observation, memory=agent.load_memory(memory_file))
        kinds = [item["kind"] for item in candidates]
        self.assertIn("compact_memory", kinds)
        candidate = [item for item in candidates if item["kind"] == "compact_memory"][0]
        dry = agent.act(candidate, {"root": self.root, "dryRun": True, "now": "2026-12-29T12:00:00Z"})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would repair", dry["detail"])
        with open(memory_file, encoding="utf-8") as handle:
            self.assertEqual(json.load(handle), raw)
        result = agent.act(candidate, {"root": self.root, "now": "2026-12-29T12:00:00Z"})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("repaired", result["detail"])
        with open(memory_file, encoding="utf-8") as handle:
            cleaned = json.load(handle)
        self.assertEqual(cleaned["stats"]["fix_readme_count"]["tries"], 4)
        self.assertEqual(cleaned["stats"]["fix_readme_count"]["streak"], 1)
        self.assertEqual(cleaned["contexts"]["fix_readme_count"]["README.md"]["tries"], 1)
        self.assertEqual(cleaned["contexts"]["fix_readme_count"]["README.md"]["streak"], 0)
        self.assertEqual(len(cleaned["history"]), agent.HISTORY_LIMIT)
        self.assertEqual(len(cleaned["blocked"]), 1)
        self.assertEqual(cleaned["blocked"][0]["failures"], 3)
        self.assertEqual(cleaned["blocked"][0]["since"], "2026-12-27T00:00:00Z")
        self.assertEqual(cleaned["blocked"][0]["until"], "2026-12-31T00:00:00Z")
        self.assertEqual(agent.memory_health(memory_file)["issues"], [])
        again = agent.act(candidate, {"root": self.root, "now": "2026-12-29T12:00:00Z"})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("already clean", again["detail"])
        write_file(self.root, ".agent/memory.json", "{not json")
        broken = agent.act(candidate, {"root": self.root, "now": "2026-12-29T12:00:00Z"})
        self.assertTrue(broken["ok"])
        self.assertTrue(broken["changed"])
        self.assertIn("archived broken memory", broken["detail"])
        self.assertTrue(agent.memory_health(memory_file)["ok"])
        archives = [
            name
            for name in os.listdir(os.path.join(self.root, ".agent"))
            if name.startswith("memory.corrupt-")
        ]
        self.assertEqual(len(archives), 1)

    def test_fix_changelog_date_action(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0\n\n- Start.\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["changelog"]["ok"])
        self.assertIn("no date", checks["changelog"]["detail"])
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["fix_changelog_date"])
        candidate = candidates[0]
        dry = agent.act(candidate, {"root": self.root, "dryRun": True, "now": "2026-12-29T12:00:00Z"})
        self.assertTrue(dry["changed"])
        self.assertIn("would set CHANGELOG 1.2.0 date to 2026-12-29", dry["detail"])
        with open(os.path.join(self.root, "CHANGELOG.md"), encoding="utf-8") as handle:
            self.assertIn("## 1.2.0\n", handle.read())
        result = agent.act(candidate, {"root": self.root, "now": "2026-12-29T12:00:00Z"})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("set CHANGELOG 1.2.0 date to 2026-12-29", result["detail"])
        with open(os.path.join(self.root, "CHANGELOG.md"), encoding="utf-8") as handle:
            self.assertIn("## 1.2.0 - 2026-12-29\n\n- Start.\n", handle.read())
        again = agent.act(candidate, {"root": self.root, "now": "2026-12-29T12:00:00Z"})
        self.assertFalse(again["changed"])
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-13-40\n\n- Start.\n")
        result = agent.act(candidate, {"root": self.root, "now": "2026-12-29T12:00:00Z"})
        self.assertTrue(result["changed"])
        with open(os.path.join(self.root, "CHANGELOG.md"), encoding="utf-8") as handle:
            self.assertIn("## 1.2.0 - 2026-12-29\n", handle.read())

    def test_docs_commands_check(self):
        write_file(
            self.root,
            "README.md",
            "# Skills\n\nRun `python tools/agent.py run` and `python tools/check_skills.py`.\n",
        )
        write_file(self.root, "tools/agent.py", "import json\n")
        write_file(self.root, "tools/check_skills.py", "import os\n")
        info = agent.docs_commands_info(self.root)
        self.assertTrue(info["ok"])
        self.assertEqual(info["referenced"], ["agent.py", "check_skills.py"])
        self.assertEqual(info["missing"], [])
        write_file(self.root, "README.md", "# Skills\n\nRun `python tools/ghost.py run`.\n")
        info = agent.docs_commands_info(self.root)
        self.assertFalse(info["ok"])
        self.assertEqual(info["missing"], ["ghost.py"])
        self.assertIn("ghost.py", info["detail"])

    def test_scan_cache_and_single_scan(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "beta", skill_text("wrong", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n2 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        first = agent.observe({"root": self.root, "run_tests": False})
        self.assertFalse(first["metrics"]["timings"]["scan_cached"])
        self.assertEqual(first["metrics"]["skills"]["errors"], 1)
        self.assertEqual(first["metrics"]["fixable"]["skills"], 1)
        self.assertEqual(first["metrics"]["fixable"]["changes"], 1)
        cache_file = os.path.join(self.root, ".agent", "scan-cache.json")
        self.assertTrue(os.path.isfile(cache_file))
        second = agent.observe({"root": self.root, "run_tests": False})
        self.assertTrue(second["metrics"]["timings"]["scan_cached"])
        self.assertEqual(second["metrics"]["skills"]["errors"], 1)
        checks = {check["name"]: check for check in second["checks"]}
        self.assertIn("(cached scan)", checks["skills_check"]["detail"])
        write_skill(self.root, "beta", skill_text("beta", tags=["web"], tools=["claude-code"]))
        third = agent.observe({"root": self.root, "run_tests": False})
        self.assertFalse(third["metrics"]["timings"]["scan_cached"])
        self.assertEqual(third["metrics"]["skills"]["errors"], 0)
        os.remove(cache_file)
        agent.observe({"root": self.root, "run_tests": False, "dryRun": True})
        self.assertFalse(os.path.exists(cache_file))

    def test_nothing_to_do_records_observation(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        report = agent.run_cycle({"root": self.root, "run_tests": False})
        self.assertIsNone(report["chosen"])
        self.assertIsNone(report["result"])
        self.assertEqual(report["candidates"], [])
        self.assertEqual(report["report_line"], "agent: nothing to do · hit rate 0% (0/0) · 0 blocked")
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        self.assertTrue(os.path.isfile(memory_file))
        with open(memory_file, encoding="utf-8") as handle:
            memory = json.load(handle)
        self.assertEqual(memory["stats"], {})
        self.assertEqual(memory["history"], [])
        self.assertEqual(memory["last_observation"]["version"], "1.2.0")
        self.assertEqual(memory["last_observation"]["skills"]["total"], 1)
        self.assertEqual(memory["last_observation"]["skills"]["errors"], 0)
        self.assertIn("timestamp", memory["last_observation"])
        self.assertEqual(agent.memory_health(memory_file)["issues"], [])
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        write_skill(other.name, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(other.name, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(other.name, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        dry = agent.run_cycle({"root": other.name, "run_tests": False, "dryRun": True})
        self.assertIsNone(dry["chosen"])
        self.assertFalse(os.path.exists(os.path.join(other.name, ".agent")))

    def test_fix_risk_words_action(self):
        write_skill(self.root, "safe-one", skill_text("safe-one", risk="safe", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "none-one", skill_text("none-one", risk="none", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "unknown-one", skill_text("unknown-one", risk="unknown", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "good-one", skill_text("good-one", risk="low", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n4 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skills_check"]["ok"])
        self.assertEqual(
            observation["metrics"]["skills"]["error_kinds"]["risk is not low, medium, high or critical"], 3
        )
        self.assertEqual(observation["metrics"]["fixable"]["risk_words"]["skills"], 2)
        self.assertEqual(observation["metrics"]["fixable"]["risk_words"]["kinds"], {"safe": 1, "none": 1})
        self.assertEqual(observation["metrics"]["fixable"]["skills"], 0)
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["fix_risk_words"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], "skills")
        self.assertEqual(candidate["title"], "Fix risk words")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would fix 2 skills", dry["detail"])
        self.assertIn("safe: 1", dry["detail"])
        with open(os.path.join(self.root, "safe-one", "SKILL.md"), encoding="utf-8") as handle:
            self.assertIn("risk: safe", handle.read())
        report = agent.run_cycle({"root": self.root, "run_tests": False})
        self.assertEqual(report["chosen"]["kind"], "fix_risk_words")
        self.assertTrue(report["result"]["changed"])
        self.assertIn("fixed 2 skills", report["result"]["detail"])
        self.assertEqual(report["report_line"], "agent: Fix risk words · hit rate 100% (1/1) · 0 blocked")
        for folder, expected in (("safe-one", "low"), ("none-one", "low"), ("unknown-one", "unknown")):
            with open(os.path.join(self.root, folder, "SKILL.md"), encoding="utf-8") as handle:
                self.assertIn("risk: " + expected, handle.read())
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        self.assertEqual(memory["stats"]["fix_risk_words"]["wins"], 1)
        self.assertEqual(memory["stats"]["fix_risk_words"]["tries"], 1)
        self.assertEqual(memory["last_observation"]["fixable"]["risk_words"], 2)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("no risk words to fix", again["detail"])
        after = agent.observe({"root": self.root, "run_tests": False})
        self.assertEqual(after["metrics"]["skills"]["errors"], 1)
        self.assertEqual(after["metrics"]["fixable"]["risk_words"]["skills"], 0)

    def test_docs_flags_check_and_fix(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(
            self.root,
            "README.md",
            "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n\n"
            "Run `python tools/agent.py run --dryrun --json`.\n",
        )
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        write_file(
            self.root,
            "tools/README.md",
            "# Tools\n\n| Tool | What it does |\n| --- | --- |\n| `agent.py` | Run one repo agent cycle. |\n",
        )
        write_file(
            self.root,
            "tools/agent.py",
            "import argparse\nparser = argparse.ArgumentParser()\n"
            "parser.add_argument('--dry-run')\nparser.add_argument('--json')\n",
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["docs_flags"]["ok"])
        self.assertIn("--dryrun", checks["docs_flags"]["detail"])
        self.assertEqual(len(observation["metrics"]["docs"]["missing_flags"]), 1)
        self.assertEqual(observation["metrics"]["docs"]["fixable_flags"][0]["replacement"], "--dry-run")
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["fix_docs_flags"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], "docs")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["changed"])
        self.assertIn("--dryrun -> --dry-run", dry["detail"])
        with open(os.path.join(self.root, "README.md"), encoding="utf-8") as handle:
            self.assertIn("--dryrun", handle.read())
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("0 missing left", result["detail"])
        with open(os.path.join(self.root, "README.md"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("run --dry-run --json", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("already match", again["detail"])
        self.assertTrue(agent.docs_flags_info(self.root)["ok"])
        write_file(
            self.root,
            "README.md",
            "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n\n"
            "Run `python tools/agent.py run --ghostflag`.\n",
        )
        info = agent.docs_flags_info(self.root)
        self.assertFalse(info["ok"])
        self.assertEqual(info["fixable_flags"], [])
        obs = agent.observe({"root": self.root, "run_tests": False})
        self.assertEqual(agent.decide(obs, memory=agent.new_memory()), [])
        bad = agent.act({"kind": "fix_docs_flags", "context": "docs"}, {"root": self.root})
        self.assertFalse(bad["ok"])
        self.assertIn("no close match", bad["detail"])

    def test_context_rate_blends_with_kind_history(self):
        good = {"kind": "fix_tools_readme", "context": "tools/a.md", "score": 0.5}
        bad = {"kind": "fix_tools_readme", "context": "tools/b.md", "score": 0.5}
        for _ in range(4):
            agent.learn(good, {"ok": True, "detail": "done"}, {"root": self.root})
        agent.learn(bad, {"ok": False, "detail": "fail"}, {"root": self.root})
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        kind_rate = agent.rate("fix_tools_readme", memory)
        ctx_rate = agent.rate("fix_tools_readme", memory, "tools/b.md")
        self.assertGreater(ctx_rate, 1 / 3)
        self.assertLess(ctx_rate, kind_rate)
        self.assertGreater(ctx_rate, 0.5)
        for _ in range(4):
            agent.learn(bad, {"ok": False, "detail": "fail"}, {"root": self.root})
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        later = agent.rate("fix_tools_readme", memory, "tools/b.md")
        self.assertLess(later, ctx_rate)
        self.assertLess(later, 0.5)
        self.assertGreater(later, 0.15)

    def test_report_line_counts_active_blocks(self):
        memory = {
            "stats": {"fix_readme_count": {"wins": 0, "losses": 2, "tries": 2, "last": "", "streak": 2}},
            "blocked": [
                {
                    "kind": "fix_readme_count",
                    "context": "README.md",
                    "failures": 2,
                    "since": "2026-12-29T00:00:00Z",
                    "until": "2026-12-30T00:00:00Z",
                }
            ],
            "history": [],
        }
        active = agent.report_line("Fix README skill count", memory, "2026-12-29T12:00:00Z")
        self.assertIn("1 blocked", active)
        expired = agent.report_line("Fix README skill count", memory, "2026-12-30T01:00:00Z")
        self.assertIn("0 blocked", expired)
        self.assertIn("hit rate 0% (0/2)", expired)

    def test_scan_skips_fingerprint_on_cold_dry_run(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        calls = []
        real = agent._skill_fingerprint

        def counted(root):
            calls.append(root)
            return real(root)

        cache_file = os.path.join(self.root, ".agent", "scan-cache.json")
        with mock.patch.object(agent, "_skill_fingerprint", side_effect=counted):
            dry = agent.observe({"root": self.root, "run_tests": False, "dryRun": True})
            self.assertEqual(calls, [])
            self.assertFalse(dry["metrics"]["timings"]["scan_cached"])
            self.assertFalse(os.path.exists(cache_file))
            cold = agent.observe({"root": self.root, "run_tests": False})
            self.assertEqual(len(calls), 1)
            self.assertFalse(cold["metrics"]["timings"]["scan_cached"])
            self.assertTrue(os.path.isfile(cache_file))
            warm = agent.observe({"root": self.root, "run_tests": False})
            self.assertEqual(len(calls), 2)
            self.assertTrue(warm["metrics"]["timings"]["scan_cached"])
            refreshed = agent.observe({"root": self.root, "run_tests": False, "refresh_scan": True})
            self.assertEqual(len(calls), 3)
            self.assertFalse(refreshed["metrics"]["timings"]["scan_cached"])
            again = agent.observe({"root": self.root, "run_tests": False})
            self.assertEqual(len(calls), 4)
            self.assertTrue(again["metrics"]["timings"]["scan_cached"])

    def test_observe_metrics_include_kinds(self):
        self.make_repo()
        observation = agent.observe({"root": self.root, "run_tests": False})
        skills = observation["metrics"]["skills"]
        self.assertEqual(skills["error_kinds"], {"name does not match folder": 1})
        self.assertEqual(skills["warning_kinds"], {"risk is not lowercase": 1})
        self.assertIn("docs_flags", [check["name"] for check in observation["checks"]])
        check_map = {check["name"]: check for check in observation["checks"]}
        for name in (
            "changelog_history",
            "readme_agent",
            "duplicate_skills",
            "skill_errors_report",
            "skill_warnings_report",
            "skill_names_report",
            "risk_report",
            "description_report",
            "overview_report",
            "skill_tags_report",
            "skill_tools_report",
            "skill_sources_report",
            "skill_dates_report",
            "skill_sizes_report",
            "skill_coverage_report",
            "skill_description_lengths_report",
            "skill_source_risks_report",
            "skill_clean_sources_report",
            "skill_tag_pairs_report",
            "skill_clean_tags_report",
            "skill_clean_tools_report",
            "skill_tool_pairs_report",
            "skill_clean_authors_report",
            "skill_clean_tool_pairs_report",
            "skill_clean_tag_pairs_report",
            "skill_warning_tag_pairs_report",
            "skill_warning_tool_pairs_report",
            "skill_risky_warning_skills_report",
            "skill_risky_warning_sources_report",
            "skill_risky_warning_authors_report",
            "skill_risky_warning_dates_report",
            "skill_clean_dates_report",
            "skill_clean_sizes_report",
            "skill_clean_description_lengths_report",
            "skill_size_risks_report",
            "skill_warning_sizes_report",
            "skill_warning_description_lengths_report",
            "skill_warning_skills_report",
            "skill_warning_tags_report",
            "skill_warning_tools_report",
            "skill_warning_sources_report",
            "skill_warning_authors_report",
            "skill_tag_risks_report",
            "skill_author_risks_report",
            "skill_tool_risks_report",
            "skill_date_risks_report",
            "skill_warning_dates_report",
            "skill_risk_warnings_report",
            "skill_warning_pairs_report",
            "skill_files",
            "skill_bodies",
            "agent_readme",
            "docs_reports",
        ):
            self.assertIn(name, check_map)
        self.assertTrue(check_map["changelog_history"]["ok"])
        self.assertTrue(check_map["duplicate_skills"]["ok"])
        self.assertFalse(check_map["readme_agent"]["ok"])
        self.assertFalse(check_map["skill_errors_report"]["ok"])
        self.assertFalse(check_map["skill_warnings_report"]["ok"])
        self.assertTrue(check_map["skill_names_report"]["ok"])
        self.assertFalse(check_map["risk_report"]["ok"])
        self.assertIn("missing or old", check_map["risk_report"]["detail"])
        self.assertTrue(check_map["description_report"]["ok"])
        self.assertIn("no duplicate skill descriptions", check_map["description_report"]["detail"])
        self.assertTrue(check_map["overview_report"]["ok"])
        self.assertIn("no overview needed yet", check_map["overview_report"]["detail"])
        self.assertTrue(check_map["skill_tags_report"]["ok"])
        self.assertIn("no tag report needed yet", check_map["skill_tags_report"]["detail"])
        self.assertTrue(check_map["skill_tools_report"]["ok"])
        self.assertIn("no tool report needed yet", check_map["skill_tools_report"]["detail"])
        self.assertTrue(check_map["skill_sources_report"]["ok"])
        self.assertIn("no source report needed yet", check_map["skill_sources_report"]["detail"])
        self.assertTrue(check_map["skill_dates_report"]["ok"])
        self.assertIn("no date report needed yet", check_map["skill_dates_report"]["detail"])
        self.assertTrue(check_map["skill_sizes_report"]["ok"])
        self.assertIn("no size report needed yet", check_map["skill_sizes_report"]["detail"])
        self.assertTrue(check_map["skill_coverage_report"]["ok"])
        self.assertIn("no coverage report needed yet", check_map["skill_coverage_report"]["detail"])
        self.assertTrue(check_map["skill_description_lengths_report"]["ok"])
        self.assertIn(
            "no description length report needed yet",
            check_map["skill_description_lengths_report"]["detail"],
        )
        self.assertTrue(check_map["skill_source_risks_report"]["ok"])
        self.assertIn(
            "no source risk report needed yet",
            check_map["skill_source_risks_report"]["detail"],
        )
        self.assertTrue(check_map["skill_clean_sources_report"]["ok"])
        self.assertIn(
            "no clean sources report needed yet",
            check_map["skill_clean_sources_report"]["detail"],
        )
        self.assertTrue(check_map["skill_tag_pairs_report"]["ok"])
        self.assertIn(
            "no tag pairs report needed yet",
            check_map["skill_tag_pairs_report"]["detail"],
        )
        self.assertTrue(check_map["skill_clean_tags_report"]["ok"])
        self.assertIn(
            "no clean tags report needed yet",
            check_map["skill_clean_tags_report"]["detail"],
        )
        self.assertTrue(check_map["skill_clean_tools_report"]["ok"])
        self.assertIn(
            "no clean tools report needed yet",
            check_map["skill_clean_tools_report"]["detail"],
        )
        self.assertTrue(check_map["skill_tool_pairs_report"]["ok"])
        self.assertIn(
            "no tool pairs report needed yet",
            check_map["skill_tool_pairs_report"]["detail"],
        )
        self.assertTrue(check_map["skill_clean_authors_report"]["ok"])
        self.assertIn(
            "no clean authors report needed yet",
            check_map["skill_clean_authors_report"]["detail"],
        )
        self.assertTrue(check_map["skill_clean_tool_pairs_report"]["ok"])
        self.assertIn(
            "no clean tool pairs report needed yet",
            check_map["skill_clean_tool_pairs_report"]["detail"],
        )
        self.assertTrue(check_map["skill_clean_tag_pairs_report"]["ok"])
        self.assertIn(
            "no clean tag pairs report needed yet",
            check_map["skill_clean_tag_pairs_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_tag_pairs_report"]["ok"])
        self.assertIn(
            "no warning tag pairs report needed yet",
            check_map["skill_warning_tag_pairs_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_tool_pairs_report"]["ok"])
        self.assertIn(
            "no warning tool pairs report needed yet",
            check_map["skill_warning_tool_pairs_report"]["detail"],
        )
        self.assertTrue(check_map["skill_risky_warning_skills_report"]["ok"])
        self.assertIn(
            "no risk warning skills report needed yet",
            check_map["skill_risky_warning_skills_report"]["detail"],
        )
        self.assertTrue(check_map["skill_risky_warning_sources_report"]["ok"])
        self.assertIn(
            "no risky warning sources report needed yet",
            check_map["skill_risky_warning_sources_report"]["detail"],
        )
        self.assertTrue(check_map["skill_risky_warning_authors_report"]["ok"])
        self.assertIn(
            "no risky warning authors report needed yet",
            check_map["skill_risky_warning_authors_report"]["detail"],
        )
        self.assertTrue(check_map["skill_risky_warning_dates_report"]["ok"])
        self.assertIn(
            "no risky warning dates report needed yet",
            check_map["skill_risky_warning_dates_report"]["detail"],
        )
        self.assertTrue(check_map["skill_clean_dates_report"]["ok"])
        self.assertIn(
            "no clean dates report needed yet",
            check_map["skill_clean_dates_report"]["detail"],
        )
        self.assertTrue(check_map["skill_clean_sizes_report"]["ok"])
        self.assertIn(
            "no clean sizes report needed yet",
            check_map["skill_clean_sizes_report"]["detail"],
        )
        self.assertTrue(check_map["skill_clean_description_lengths_report"]["ok"])
        self.assertIn(
            "no clean description lengths report needed yet",
            check_map["skill_clean_description_lengths_report"]["detail"],
        )
        self.assertTrue(check_map["skill_size_risks_report"]["ok"])
        self.assertIn(
            "no size risk report needed yet",
            check_map["skill_size_risks_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_sizes_report"]["ok"])
        self.assertIn(
            "no warning sizes report needed yet",
            check_map["skill_warning_sizes_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_description_lengths_report"]["ok"])
        self.assertIn(
            "no warning description lengths report needed yet",
            check_map["skill_warning_description_lengths_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_skills_report"]["ok"])
        self.assertIn(
            "no warning skills report needed yet",
            check_map["skill_warning_skills_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_tags_report"]["ok"])
        self.assertIn(
            "no warning tags report needed yet",
            check_map["skill_warning_tags_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_tools_report"]["ok"])
        self.assertIn(
            "no warning tools report needed yet",
            check_map["skill_warning_tools_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_sources_report"]["ok"])
        self.assertIn(
            "no warning sources report needed yet",
            check_map["skill_warning_sources_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_authors_report"]["ok"])
        self.assertIn(
            "no warning authors report needed yet",
            check_map["skill_warning_authors_report"]["detail"],
        )
        self.assertTrue(check_map["skill_tag_risks_report"]["ok"])
        self.assertIn(
            "no tag risk report needed yet",
            check_map["skill_tag_risks_report"]["detail"],
        )
        self.assertTrue(check_map["skill_author_risks_report"]["ok"])
        self.assertIn(
            "no author risk report needed yet",
            check_map["skill_author_risks_report"]["detail"],
        )
        self.assertTrue(check_map["skill_tool_risks_report"]["ok"])
        self.assertIn(
            "no tool risk report needed yet",
            check_map["skill_tool_risks_report"]["detail"],
        )
        self.assertTrue(check_map["skill_date_risks_report"]["ok"])
        self.assertIn(
            "no date risk report needed yet",
            check_map["skill_date_risks_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_dates_report"]["ok"])
        self.assertIn(
            "no warning dates report needed yet",
            check_map["skill_warning_dates_report"]["detail"],
        )
        self.assertTrue(check_map["skill_risk_warnings_report"]["ok"])
        self.assertIn(
            "no risk warnings report needed yet",
            check_map["skill_risk_warnings_report"]["detail"],
        )
        self.assertTrue(check_map["skill_warning_pairs_report"]["ok"])
        self.assertIn(
            "no warning pairs report needed yet",
            check_map["skill_warning_pairs_report"]["detail"],
        )
        self.assertTrue(check_map["skill_files"]["ok"])
        self.assertIn("every skill folder has a readable SKILL.md", check_map["skill_files"]["detail"])
        self.assertTrue(check_map["skill_bodies"]["ok"])
        self.assertIn("every SKILL.md with front matter has body text", check_map["skill_bodies"]["detail"])
        self.assertTrue(check_map["agent_readme"]["ok"])
        self.assertTrue(check_map["docs_reports"]["ok"])
        self.assertEqual(observation["metrics"]["skill_errors"]["skills"], 1)
        self.assertEqual(observation["metrics"]["warning_report"]["warnings"], 1)
        self.assertEqual(observation["metrics"]["skill_names"]["folders"], 0)
        self.assertEqual(observation["metrics"]["risk_report"]["high_critical"], 1)
        self.assertEqual(observation["metrics"]["risk_report"]["missing"], 0)
        self.assertEqual(observation["metrics"]["risk_report"]["report_current"], False)
        self.assertEqual(
            observation["metrics"]["description_report"],
            {"groups": 0, "skills": 0, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["overview_report"],
            {"reports": 0, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["tag_report"],
            {"tags": 1, "skills": 2, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["tool_report"],
            {"tools": 2, "skills": 2, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["source_report"],
            {"sources": 1, "authors": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["date_report"],
            {"dated": 2, "months": 1, "years": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["size_report"],
            {"sized": 2, "buckets": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["coverage_report"],
            {"total": 2, "fields": 8, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["description_length_report"],
            {"total": 2, "described": 2, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["source_risks_report"],
            {"risky": 1, "sources": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["clean_sources_report"],
            {"total": 2, "clean": 1, "clean_sourced": 1, "sources": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["tag_pairs_report"],
            {"total": 2, "tagged": 2, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["clean_tags_report"],
            {"total": 2, "clean": 1, "clean_tagged": 1, "tags": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["clean_tools_report"],
            {"total": 2, "clean": 1, "clean_tooled": 1, "tools": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["tool_pairs_report"],
            {"total": 2, "tooled": 2, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["clean_authors_report"],
            {"total": 2, "clean": 1, "clean_authored": 1, "authors": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["clean_tool_pairs_report"],
            {"total": 2, "clean": 1, "clean_tooled": 1, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["clean_tag_pairs_report"],
            {"total": 2, "clean": 1, "clean_tagged": 1, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_tag_pairs_report"],
            {"total": 2, "with_warnings": 1, "warning_tagged": 1, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_tool_pairs_report"],
            {"total": 2, "with_warnings": 1, "warning_tooled": 1, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_skills_report"],
            {"total": 2, "risky": 1, "risky_warning": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_sources_report"],
            {"risky_warning": 1, "sourced": 1, "sources": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_authors_report"],
            {"risky_warning": 1, "authored": 1, "authors": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_dates_report"],
            {"risky_warning": 1, "dated": 1, "months": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["clean_dates_report"],
            {"total": 2, "clean": 1, "clean_dated": 1, "months": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["clean_sizes_report"],
            {"total": 2, "clean": 1, "clean_sized": 1, "buckets": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["clean_description_lengths_report"],
            {"total": 2, "clean": 1, "clean_described": 1, "groups": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["size_risks_report"],
            {"total": 2, "sized": 2, "risky": 1, "groups": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_sizes_report"],
            {"total": 2, "with_warnings": 1, "warning_sized": 1, "buckets": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_description_lengths_report"],
            {"total": 2, "with_warnings": 1, "warning_described": 1, "groups": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_skills_report"],
            {"with_warnings": 1, "warnings": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_tags_report"],
            {"with_warnings": 1, "tagged": 1, "tags": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_tools_report"],
            {"with_warnings": 1, "tooled": 1, "tools": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_sources_report"],
            {"with_warnings": 1, "sourced": 1, "sources": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_authors_report"],
            {"with_warnings": 1, "authored": 1, "authors": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["tag_risks_report"],
            {"risky": 1, "tagged": 1, "tags": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["author_risks_report"],
            {"risky": 1, "risky_authored": 1, "authors": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["tool_risks_report"],
            {"risky": 1, "risky_tooled": 1, "tools": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["date_risks_report"],
            {"risky": 1, "risky_dated": 1, "months": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_dates_report"],
            {"with_warnings": 1, "dated": 1, "months": 1, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["risk_warnings_report"],
            {"total": 2, "with_warnings": 1, "risks": 2, "report_current": False},
        )
        self.assertEqual(
            observation["metrics"]["warning_pairs_report"],
            {"total": 2, "with_warnings": 1, "pairs": 0, "report_current": False},
        )
        self.assertEqual(observation["metrics"]["skills"]["missing_files"], 0)
        self.assertEqual(observation["metrics"]["skills"]["empty_bodies"], 0)
        self.assertEqual(observation["metrics"]["agent_readme"], {"ok": True, "reports": 0})
        self.assertEqual(observation["metrics"]["docs_reports"]["reports"], [])
        self.assertIn("tests", observation["metrics"])
        self.assertIn("scan_cache_check", observation["metrics"]["timings"])

    def test_changelog_history_and_order_fix(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(
            self.root,
            "CHANGELOG.md",
            "# Changelog\n\n## 1.2.0 - 2026-12-29\n\n- Two.\n\n"
            "## 1.3.0 - 2026-12-30\n\n- Three.\n\n"
            "## 1.1.0 - 2026-12-28\n\n- One.\n",
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["changelog_history"]["ok"])
        self.assertIn("not newest first", checks["changelog_history"]["detail"])
        self.assertEqual(observation["metrics"]["changelog"]["out_of_order"], ["1.2.0 before 1.3.0"])
        self.assertEqual(observation["metrics"]["changelog"]["entries"], 3)
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["fix_changelog_order"])
        candidate = candidates[0]
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would sort 3 CHANGELOG entries", dry["detail"])
        with open(os.path.join(self.root, "CHANGELOG.md"), encoding="utf-8") as handle:
            self.assertIn("## 1.2.0 - 2026-12-29", handle.read())
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        with open(os.path.join(self.root, "CHANGELOG.md"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertTrue(text.startswith("# Changelog\n\n## 1.3.0 - 2026-12-30\n\n- Three.\n\n"))
        self.assertLess(text.index("## 1.3.0"), text.index("## 1.2.0"))
        self.assertLess(text.index("## 1.2.0"), text.index("## 1.1.0"))
        self.assertTrue(agent.changelog_history_info(self.root)["ok"])
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("already newest first", again["detail"])
        write_file(
            self.root,
            "CHANGELOG.md",
            "# Changelog\n\n## 1.3.0 - 2026-12-30\n\n- A.\n\n## 1.3.0 - 2026-12-29\n\n- B.\n",
        )
        dup = agent.changelog_history_info(self.root)
        self.assertFalse(dup["ok"])
        self.assertEqual(dup["duplicates"], ["1.3.0"])
        self.assertIn("duplicate version 1.3.0", dup["detail"])
        obs = agent.observe({"root": self.root, "run_tests": False})
        self.assertNotIn(
            "fix_changelog_order", [item["kind"] for item in agent.decide(obs, memory=agent.new_memory())]
        )
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.3.0 - 2026-13-40\n\n- A.\n")
        bad = agent.changelog_history_info(self.root)
        self.assertFalse(bad["ok"])
        self.assertIn("date is not valid", bad["detail"])

    def test_readme_agent_check(self):
        good = (
            "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n\n"
            "## Repo agent\n\n"
            "- OBSERVE: read the repo.\n"
            "- DECIDE: pick an action.\n"
            "- ACT: apply one action.\n"
            "- LEARN: save the result in `.agent/memory.json`.\n\n"
            "```bash\npython tools/agent.py run\npython tools/agent.py status\n"
            "python tools/agent.py reset-memory\n```\n\n"
            "```text\nagent: Fix risk words · hit rate 100% (1/1) · 0 blocked\n```\n"
        )
        write_file(self.root, "README.md", good)
        info = agent.readme_agent_info(self.root)
        self.assertTrue(info["ok"])
        self.assertEqual(info["missing"], [])
        write_file(self.root, "README.md", good.replace("\n", "\r\n"))
        info = agent.readme_agent_info(self.root)
        self.assertTrue(info["ok"])
        self.assertEqual(info["missing"], [])
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        info = agent.readme_agent_info(self.root)
        self.assertFalse(info["ok"])
        self.assertIn("Repo agent section", info["missing"])
        self.assertIn("report line example", info["missing"])
        partial = (
            "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n\n"
            "## Repo agent\n\nOBSERVE DECIDE ACT LEARN\n\n"
            "```bash\npython tools/agent.py run\npython tools/agent.py status\n```\n"
        )
        write_file(self.root, "README.md", partial)
        info = agent.readme_agent_info(self.root)
        self.assertFalse(info["ok"])
        self.assertIn("memory file path", info["missing"])
        self.assertIn("agent.py reset-memory command", info["missing"])
        self.assertIn("report line example", info["missing"])
        self.assertNotIn("Repo agent section", info["missing"])
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["readme_agent"]["ok"])
        self.assertTrue(checks["changelog_history"]["ok"])

    def test_duplicate_report_action(self):
        write_skill(self.root, "alpha-skill", skill_text("alpha-skill", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "alpha_skill", skill_text("alpha_skill", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "beta", skill_text("beta", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n3 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        info = agent.duplicates_info(self.root)
        self.assertEqual(info["folders"], 2)
        self.assertEqual(info["groups"], [{"key": "alpha-skill", "folders": ["alpha-skill", "alpha_skill"]}])
        self.assertEqual(info["details"]["alpha-skill"], {"risk": "low", "description": "Does a test job."})
        self.assertEqual(info["details"]["alpha_skill"], {"risk": "low", "description": "Does a test job."})
        self.assertFalse(info["report_current"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["duplicate_skills"]["ok"])
        self.assertIn("1 name groups", checks["duplicate_skills"]["detail"])
        self.assertIn("missing or old", checks["duplicate_skills"]["detail"])
        self.assertEqual(observation["metrics"]["duplicates"]["folders"], 2)
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_duplicate_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/duplicate-skills.md")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 1 duplicate groups", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "duplicate-skills.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 1 duplicate groups", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            report = handle.read()
        self.assertIn("# Duplicate skill names", report)
        self.assertIn("| Name | Folder | Risk | Description |", report)
        self.assertIn("| `alpha-skill` | `alpha-skill` | low | Does a test job. |", report)
        self.assertIn("| `alpha-skill` | `alpha_skill` | low | Does a test job. |", report)
        self.assertIn("never deletes skills", report)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("up to date", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["duplicate_skills"]["ok"])
        self.assertIn("up to date", checks["duplicate_skills"]["detail"])
        self.assertEqual(agent.decide(observation, memory=agent.new_memory()), [])

    def test_stale_blocks_flagged_and_pruned(self):
        now = "2026-12-30T12:00:00Z"
        raw = {
            "version": 1,
            "stats": {
                "fix_readme_count": {
                    "wins": 0, "losses": 2, "tries": 2, "last": "2026-12-19T00:00:00Z", "streak": 2
                },
                "fix_tools_readme": {
                    "wins": 0, "losses": 2, "tries": 2, "last": "2026-12-29T20:00:00Z", "streak": 2
                },
            },
            "contexts": {
                "fix_readme_count": {
                    "README.md": {
                        "wins": 0, "losses": 2, "tries": 2, "last": "2026-12-19T00:00:00Z", "streak": 2
                    }
                },
                "fix_tools_readme": {
                    "tools/README.md": {
                        "wins": 0, "losses": 2, "tries": 2, "last": "2026-12-29T20:00:00Z", "streak": 2
                    }
                },
            },
            "blocked": [
                {
                    "kind": "fix_readme_count",
                    "context": "README.md",
                    "failures": 2,
                    "since": "2026-12-19T00:00:00Z",
                    "until": "2026-12-20T00:00:00Z",
                },
                {
                    "kind": "fix_tools_readme",
                    "context": "tools/README.md",
                    "failures": 2,
                    "since": "2026-12-29T20:00:00Z",
                    "until": "2026-12-30T06:00:00Z",
                },
            ],
            "history": [
                {"ts": "2026-12-19T00:00:00Z", "kind": "fix_readme_count", "context": "README.md",
                 "score": 0.5, "ok": False, "detail": "fail"},
                {"ts": "2026-12-19T00:00:00Z", "kind": "fix_readme_count", "context": "README.md",
                 "score": 0.5, "ok": False, "detail": "fail"},
                {"ts": "2026-12-29T20:00:00Z", "kind": "fix_tools_readme", "context": "tools/README.md",
                 "score": 0.5, "ok": False, "detail": "fail"},
                {"ts": "2026-12-29T20:00:00Z", "kind": "fix_tools_readme", "context": "tools/README.md",
                 "score": 0.5, "ok": False, "detail": "fail"},
            ],
        }
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        write_file(self.root, ".agent/memory.json", json.dumps(raw))
        health = agent.memory_health(memory_file, now=now)
        self.assertFalse(health["ok"])
        self.assertEqual(health["stale_blocks"], 1)
        self.assertEqual(health["active_blocks"], 0)
        self.assertEqual(health["expired_blocks"], 2)
        self.assertTrue(any("cooldown ended long ago" in issue for issue in health["issues"]))
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False, "now": now})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["memory_health"]["ok"])
        self.assertEqual(observation["metrics"]["memory"]["stale_blocks"], 1)
        self.assertEqual(observation["metrics"]["memory"]["expired_blocks"], 2)
        candidates = agent.decide(observation, memory=agent.load_memory(memory_file))
        self.assertIn("compact_memory", [item["kind"] for item in candidates])
        candidate = [item for item in candidates if item["kind"] == "compact_memory"][0]
        dry = agent.act(candidate, {"root": self.root, "dryRun": True, "now": now})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would repair", dry["detail"])
        result = agent.act(candidate, {"root": self.root, "now": now})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        with open(memory_file, encoding="utf-8") as handle:
            cleaned = json.load(handle)
        self.assertEqual([item["kind"] for item in cleaned["blocked"]], ["fix_tools_readme"])
        self.assertTrue(agent.memory_health(memory_file, now=now)["ok"])
        again = agent.act(candidate, {"root": self.root, "now": now})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])

    def test_recent_form_in_status(self):
        candidate = {"kind": "fix_skills_safe", "context": "skills", "score": 0.5}
        for ok in (True, False, True):
            agent.learn(candidate, {"ok": ok, "detail": "x"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertEqual(summary["per_kind"]["fix_skills_safe"]["recent"], "WLW")
        self.assertEqual(summary["contexts"]["fix_skills_safe"]["skills"]["recent"], "WLW")
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("recent WLW", proc.stdout)

    def test_skill_errors_report_action(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "bad", skill_text("wrong", risk="HIGH", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "odd", skill_text("odd", risk="unknown", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n3 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_errors_report"]["ok"])
        self.assertIn("missing or old", checks["skill_errors_report"]["detail"])
        self.assertEqual(observation["metrics"]["skill_errors"]["skills"], 2)
        self.assertEqual(observation["metrics"]["skill_errors"]["errors"], 2)
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("fix_skills_safe", kinds)
        self.assertNotIn("write_skill_errors_report", kinds)
        report = agent.run_cycle({"root": self.root, "run_tests": False})
        self.assertEqual(report["chosen"]["kind"], "fix_skills_safe")
        self.assertTrue(report["result"]["changed"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        self.assertEqual(observation["metrics"]["skill_errors"]["skills"], 1)
        self.assertEqual(observation["metrics"]["skill_errors"]["errors"], 1)
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_skill_errors_report", "write_risk_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-errors.md")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 1 error skills (1 errors)", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-errors.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 1 error skills (1 errors)", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill errors", text)
        self.assertIn("1 skills with errors, 1 errors.", text)
        self.assertIn("| `risk is not low, medium, high or critical` | 1 |", text)
        self.assertIn("| `odd` | `risk is not low, medium, high or critical` |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("up to date", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_errors_report"]["ok"])
        self.assertIn("listed in .agent/skill-errors.md", checks["skill_errors_report"]["detail"])
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_risk_report"],
        )

    def test_explored_outcomes_learned(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n99 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        write_file(self.root, "tools/agent.py", "import json\n")
        blocked_memory = {
            "version": 1,
            "stats": {},
            "blocked": [
                {
                    "kind": "fix_readme_count",
                    "context": "README.md",
                    "failures": 2,
                    "since": "2026-12-29T00:00:00Z",
                    "until": "2099-01-01T00:00:00Z",
                }
            ],
            "history": [],
        }
        write_file(self.root, ".agent/memory.json", json.dumps(blocked_memory))
        report = agent.run_cycle({"root": self.root, "run_tests": False, "now": "2026-12-30T10:00:00Z"})
        self.assertTrue(report["explored"])
        self.assertEqual(report["chosen"]["kind"], "fix_tools_readme")
        self.assertTrue(report["result"]["ok"])
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        self.assertTrue(memory["history"][-1]["explored"])
        status = agent.status({"root": self.root, "now": "2026-12-30T10:05:00Z"})
        self.assertEqual(status["explored"], {"wins": 1, "tries": 1, "rate": round(2 / 3, 4)})
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("explored: 1 wins, 1 tries", proc.stdout)
        self.assertIn("rate 67%", proc.stdout)
        agent.learn(
            {"kind": "fix_readme_count", "context": "README.md", "score": 0.5},
            {"ok": True, "detail": "done"},
            {"root": self.root},
        )
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        self.assertFalse(memory["history"][-1]["explored"])
        status = agent.status({"root": self.root})
        self.assertEqual(status["explored"]["tries"], 1)

    def test_time_decay_fades_old_outcomes(self):
        history = []
        for _ in range(6):
            history.append(
                {
                    "ts": "2026-01-01T00:00:00Z",
                    "kind": "fix_readme_count",
                    "context": "README.md",
                    "score": 0.5,
                    "ok": False,
                    "detail": "fail",
                }
            )
        for _ in range(2):
            history.append(
                {
                    "ts": "2026-12-29T00:00:00Z",
                    "kind": "fix_readme_count",
                    "context": "README.md",
                    "score": 0.5,
                    "ok": True,
                    "detail": "done",
                }
            )
        memory = {
            "stats": {
                "fix_readme_count": {
                    "wins": 2,
                    "losses": 6,
                    "tries": 8,
                    "last": "2026-12-29T00:00:00Z",
                    "streak": 0,
                }
            },
            "blocked": [],
            "history": history,
        }
        early = agent.rate("fix_readme_count", memory, now="2026-01-10T00:00:00Z")
        later = agent.rate("fix_readme_count", memory, now="2026-12-30T00:00:00Z")
        self.assertLess(early, 0.5)
        self.assertGreater(later, 0.65)
        fresh = [
            {
                "ts": "2026-12-20T00:00:00Z",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.5,
                "ok": True,
                "detail": "done",
            },
            {
                "ts": "2026-12-28T00:00:00Z",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.5,
                "ok": True,
                "detail": "done",
            },
            {
                "ts": "2026-12-29T00:00:00Z",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.5,
                "ok": False,
                "detail": "fail",
            },
        ]
        memory["history"] = fresh
        memory["stats"]["fix_tools_readme"] = {
            "wins": 2,
            "losses": 1,
            "tries": 3,
            "last": "2026-12-29T00:00:00Z",
            "streak": 1,
        }
        first = agent.rate("fix_tools_readme", memory, now="2026-12-30T00:00:00Z")
        second = agent.rate("fix_tools_readme", memory, now="2027-01-05T00:00:00Z")
        self.assertAlmostEqual(first, second)
        summary = agent.summarize(memory, now="2027-06-01T00:00:00Z")
        self.assertLess(summary["per_kind"]["fix_tools_readme"]["rate"], first)

    def test_test_cache_uses_code_fingerprint(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        test_script = (
            "import unittest\n\n"
            "class T(unittest.TestCase):\n"
            "    def test_ok(self):\n"
            "        self.assertTrue(True)\n\n"
            "if __name__ == '__main__':\n"
            "    unittest.main()\n"
        )
        write_file(self.root, "tools/test_tools.py", test_script)
        first = agent.observe({"root": self.root})
        self.assertFalse(first["metrics"]["tests"]["cached"])
        self.assertTrue(first["metrics"]["tests"]["ran"])
        self.assertEqual(first["tests"]["total"], 1)
        self.assertEqual(first["tests"]["passed"], 1)
        second = agent.observe({"root": self.root})
        self.assertTrue(second["metrics"]["tests"]["cached"])
        self.assertFalse(second["metrics"]["tests"]["ran"])
        self.assertEqual(second["tests"]["total"], 1)
        write_file(self.root, "tools/test_tools.py", test_script + "# changed\n")
        third = agent.observe({"root": self.root})
        self.assertFalse(third["metrics"]["tests"]["cached"])
        self.assertTrue(third["metrics"]["tests"]["ran"])
        cache_file = os.path.join(self.root, ".agent", "test-results.json")
        with open(cache_file, encoding="utf-8") as handle:
            data = json.load(handle)
        data["timestamp"] = "2020-01-01T00:00:00Z"
        write_file(self.root, ".agent/test-results.json", json.dumps(data))
        fourth = agent.observe({"root": self.root})
        self.assertFalse(fourth["metrics"]["tests"]["cached"])
        self.assertTrue(fourth["metrics"]["tests"]["ran"])

    def test_warning_report_action(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=[], tools=[]))
        write_skill(self.root, "beta", skill_text("wrong", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n2 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warnings_report"]["ok"])
        self.assertIn("missing or old", checks["skill_warnings_report"]["detail"])
        self.assertEqual(observation["metrics"]["warning_report"]["warnings"], 2)
        self.assertEqual(observation["metrics"]["warning_report"]["skills"], 1)
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("fix_skills_safe", kinds)
        self.assertNotIn("write_warning_report", kinds)
        report = agent.run_cycle({"root": self.root, "run_tests": False})
        self.assertEqual(report["chosen"]["kind"], "fix_skills_safe")
        self.assertTrue(report["result"]["changed"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        self.assertEqual(observation["metrics"]["skills"]["errors"], 0)
        self.assertEqual(observation["metrics"]["warning_report"]["warnings"], 2)
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_warning_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["title"], "Write warning report")
        self.assertEqual(candidate["context"], ".agent/skill-warnings.md")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 2 warnings (1 skills)", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-warnings.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 2 warnings (1 skills)", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warnings", text)
        self.assertIn("2 skills checked, 1 with warnings, 2 warnings.", text)
        self.assertIn("| `tags list is empty` | 1 |", text)
        self.assertIn("| `tools list is empty` | 1 |", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("up to date", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warnings_report"]["ok"])
        self.assertIn("listed in .agent/skill-warnings.md", checks["skill_warnings_report"]["detail"])
        self.assertEqual(agent.decide(observation, memory=agent.new_memory()), [])

    def test_history_records_title_changed_and_recent_trend(self):
        candidate = {
            "kind": "fix_readme_count",
            "title": "Fix README skill count",
            "context": "README.md",
            "score": 0.5,
        }
        agent.learn(candidate, {"ok": True, "changed": True, "detail": "fixed"}, {"root": self.root})
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        self.assertEqual(memory["history"][-1]["title"], "Fix README skill count")
        self.assertTrue(memory["history"][-1]["changed"])
        agent.learn(
            candidate,
            {"ok": True, "changed": False, "detail": "nothing to do"},
            {"root": self.root},
        )
        agent.learn(candidate, {"ok": False, "changed": False, "detail": "fail"}, {"root": self.root})
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        self.assertFalse(memory["history"][-1]["changed"])
        self.assertFalse(memory["history"][-2]["changed"])
        summary = agent.status({"root": self.root})
        self.assertEqual(summary["recent"], {"wins": 2, "tries": 3, "rate": round(3 / 5, 4)})
        self.assertFalse(summary["last"]["changed"])
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("recent: 2/3 wins", proc.stdout)
        self.assertIn("rate 60%", proc.stdout)
        self.assertIn("last: fix_readme_count · failed", proc.stdout)
        self.assertIn("agent: Fix README skill count", proc.stdout)
        raw = {
            "version": 1,
            "stats": {
                "fix_readme_count": {
                    "wins": 1,
                    "losses": 0,
                    "tries": 1,
                    "last": "2026-12-29T00:00:00Z",
                    "streak": 0,
                }
            },
            "blocked": [],
            "history": [
                {
                    "ts": "2026-12-29T00:00:00Z",
                    "kind": "fix_readme_count",
                    "context": "README.md",
                    "score": 0.5,
                    "ok": True,
                    "detail": "fixed",
                }
            ],
        }
        write_file(self.root, ".agent/memory.json", json.dumps(raw))
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("last: fix_readme_count · ok · fixed", proc.stdout)
        self.assertIn("agent: fix_readme_count · hit rate 100% (1/1) · 0 blocked", proc.stdout)

    def test_skill_names_report_action(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "-dash-skill", skill_text("-dash-skill", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "Bad_Name", skill_text("Bad_Name", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "ok_name", skill_text("ok_name", tags=["web"], tools=["claude-code"]))
        write_skill(
            self.root, "unity-skills~", skill_text("unity-skills~", tags=["web"], tools=["claude-code"])
        )
        write_skill(self.root, "bad", skill_text("wrong", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n6 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        info = agent.skill_names_info(self.root)
        self.assertEqual([item[0] for item in info["items"]], ["Bad_Name", "ok_name", "unity-skills~"])
        self.assertEqual(info["total"], 6)
        self.assertEqual(info["problems"], {"uppercase": 1, "underscore": 2, "other": 1})
        self.assertFalse(info["report_current"])
        skipped = agent.skill_names_info(self.root, skip_folders={"ok_name"})
        self.assertEqual([item[0] for item in skipped["items"]], ["Bad_Name", "unity-skills~"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_names_report"]["ok"])
        self.assertIn("3 folder names are not lowercase kebab-case", checks["skill_names_report"]["detail"])
        self.assertIn("missing or old", checks["skill_names_report"]["detail"])
        self.assertEqual(observation["metrics"]["skill_names"]["folders"], 3)
        self.assertEqual(observation["metrics"]["skill_names"]["problems"]["underscore"], 2)
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertEqual(kinds[0], "fix_skills_safe")
        self.assertIn("write_skill_names_report", kinds)
        report = agent.run_cycle({"root": self.root, "run_tests": False})
        self.assertEqual(report["chosen"]["kind"], "fix_skills_safe")
        observation = agent.observe({"root": self.root, "run_tests": False})
        self.assertEqual(observation["metrics"]["skills"]["errors"], 0)
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_skill_names_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["title"], "Write skill names report")
        self.assertEqual(candidate["context"], ".agent/skill-names.md")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 3 folder names (of 6 skills)", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-names.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 3 folder names (of 6 skills)", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill folder names", text)
        self.assertIn("3 folders need review, out of 6 skills.", text)
        self.assertIn("| `underscore` | 2 |", text)
        self.assertIn("| `uppercase` | 1 |", text)
        self.assertIn("| `other` | 1 |", text)
        self.assertIn("| `Bad_Name` | `uppercase`, `underscore` |", text)
        self.assertIn("| `ok_name` | `underscore` |", text)
        self.assertIn("| `unity-skills~` | `other` |", text)
        self.assertNotIn("`-dash-skill`", text)
        self.assertIn("never renames or deletes", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("up to date", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_names_report"]["ok"])
        self.assertIn("listed in .agent/skill-names.md", checks["skill_names_report"]["detail"])
        self.assertEqual(agent.decide(observation, memory=agent.new_memory()), [])

    def test_explore_untried_scope_on_near_tie(self):
        candidates = [
            {
                "id": "fix_readme_count:README.md",
                "kind": "fix_readme_count",
                "context": "README.md",
                "score": 0.5,
            },
            {
                "id": "fix_tools_readme:tools/README.md",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.49,
            },
            {
                "id": "fix_changelog_order:CHANGELOG.md",
                "kind": "fix_changelog_order",
                "context": "CHANGELOG.md",
                "score": 0.4,
            },
        ]
        memory = {
            "contexts": {"fix_readme_count": {"README.md": {"wins": 2, "losses": 0, "tries": 2}}},
            "history": [],
        }
        picked = agent._pick_candidate(candidates, memory)
        self.assertEqual(picked["id"], "fix_tools_readme:tools/README.md")
        self.assertEqual(agent._context_tries(memory, "fix_readme_count", "README.md"), 2)
        self.assertEqual(agent._context_tries(memory, "fix_tools_readme", "tools/README.md"), 0)
        candidates[1]["score"] = 0.45
        picked = agent._pick_candidate(candidates, memory)
        self.assertEqual(picked["id"], "fix_readme_count:README.md")
        candidates[1]["score"] = 0.49
        memory["contexts"]["fix_tools_readme"] = {
            "tools/README.md": {"wins": 1, "losses": 2, "tries": 3}
        }
        picked = agent._pick_candidate(candidates, memory)
        self.assertEqual(picked["id"], "fix_readme_count:README.md")
        memory["history"] = [
            {
                "ts": "2026-12-29T00:00:00Z",
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
            },
            {
                "ts": "2026-12-29T00:00:00Z",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "ok": True,
            },
        ]
        memory["contexts"] = {}
        self.assertEqual(agent._context_tries(memory, "fix_readme_count", "README.md"), 1)
        self.assertEqual(agent._pick_candidate(candidates, memory), candidates[0])
        self.assertIsNone(agent._pick_candidate([], memory))

    def test_recent_shows_noop_marker(self):
        candidate = {
            "kind": "fix_skills_safe",
            "title": "Fix safe skill issues",
            "context": "skills",
            "score": 0.5,
        }
        agent.learn(
            candidate,
            {"ok": True, "changed": False, "detail": "nothing to do"},
            {"root": self.root},
        )
        summary = agent.status({"root": self.root})
        self.assertEqual(summary["per_kind"]["fix_skills_safe"]["recent"], "N")
        self.assertEqual(summary["contexts"]["fix_skills_safe"]["skills"]["recent"], "N")
        self.assertEqual(summary["noop_wins"], 1)
        agent.learn(candidate, {"ok": True, "changed": True, "detail": "fixed"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertEqual(summary["per_kind"]["fix_skills_safe"]["recent"], "NW")
        self.assertEqual(summary["noop_wins"], 1)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("recent NW", proc.stdout)
        self.assertIn("no-op wins: 1", proc.stdout)

    def test_agent_index_action(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "odd", skill_text("odd", risk="unknown", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n2 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        write_file(self.root, ".agent/memory.json", json.dumps(agent.new_memory()))
        write_file(self.root, ".agent/duplicate-skills.md", "old\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["agent_readme"]["ok"])
        self.assertIn("no agent index needed yet", checks["agent_readme"]["detail"])
        self.assertEqual(observation["metrics"]["agent_readme"], {"ok": True, "reports": 1})
        self.assertFalse(checks["skill_errors_report"]["ok"])
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_skill_errors_report"])
        write_file(self.root, ".agent/skill-errors.md", "old\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["agent_readme"]["ok"])
        self.assertIn("missing or old", checks["agent_readme"]["detail"])
        self.assertEqual(observation["metrics"]["agent_readme"], {"ok": False, "reports": 2})
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_skill_errors_report"])
        errors_candidate = candidates[0]
        result = agent.act(errors_candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_errors_report"]["ok"])
        self.assertFalse(checks["agent_readme"]["ok"])
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_agent_readme"])
        candidate = candidates[0]
        self.assertEqual(candidate["title"], "Write agent index")
        self.assertEqual(candidate["context"], ".agent/README.md")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write .agent/README.md with 3 files", dry["detail"])
        index_path = os.path.join(self.root, ".agent", "README.md")
        self.assertFalse(os.path.exists(index_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote .agent/README.md with 3 files", result["detail"])
        with open(index_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Agent files", text)
        self.assertIn("- `memory.json`: Learned outcomes", text)
        self.assertIn("- `duplicate-skills.md`: Review list", text)
        self.assertIn("- `skill-errors.md`: Review list", text)
        self.assertNotIn("skill-warnings.md", text)
        self.assertIn("python tools/agent.py run", text)
        self.assertIn("python tools/agent.py status", text)
        self.assertIn("python tools/agent.py reset-memory", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("up to date", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["agent_readme"]["ok"])
        self.assertIn("agent index lists 3 files", checks["agent_readme"]["detail"])
        self.assertEqual(agent.decide(observation, memory=agent.new_memory()), [])
        write_file(self.root, ".agent/skill-warnings.md", "old\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warnings_report"]["ok"])
        self.assertFalse(checks["agent_readme"]["ok"])
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_agent_readme"])
        result = agent.act(candidates[0], {"root": self.root})
        self.assertTrue(result["changed"])
        self.assertIn("wrote .agent/README.md with 4 files", result["detail"])
        with open(index_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("- `skill-warnings.md`: Warning counts by type.", text)
        self.assertTrue(agent.agent_readme_info(self.root)["ok"])

    def test_history_records_action_seconds(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n99 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        report = agent.run_cycle({"root": self.root, "run_tests": False})
        self.assertEqual(report["chosen"]["kind"], "fix_readme_count")
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        entry = memory["history"][-1]
        self.assertIn("seconds", entry)
        self.assertGreaterEqual(entry["seconds"], 0)
        summary = agent.status({"root": self.root})
        kind = summary["per_kind"]["fix_readme_count"]
        self.assertIsNotNone(kind["avg_seconds"])
        self.assertGreaterEqual(kind["avg_seconds"], 0)
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("avg ", proc.stdout)

    def test_docs_reports_check(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        info = agent.docs_reports_info(self.root)
        self.assertTrue(info["ok"])
        self.assertEqual(info["reports"], [])
        write_file(self.root, ".agent/skill-errors.md", "# Skill errors\n")
        info = agent.docs_reports_info(self.root)
        self.assertFalse(info["ok"])
        self.assertEqual(info["reports"], ["skill-errors.md"])
        self.assertEqual(info["missing"]["README.md"], ["skill-errors.md"])
        self.assertEqual(info["missing"]["tools/README.md"], ["skill-errors.md"])
        self.assertIn("skill-errors.md", info["detail"])
        write_file(
            self.root,
            "README.md",
            "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n\n"
            "The agent writes `.agent/skill-errors.md`.\n",
        )
        write_file(self.root, "tools/README.md", "# Tools\n\nThe agent writes `.agent/skill-errors.md`.\n")
        info = agent.docs_reports_info(self.root)
        self.assertTrue(info["ok"])
        self.assertEqual(info["reports"], ["skill-errors.md"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["docs_reports"]["ok"])
        self.assertIn("1 agent reports are mentioned", checks["docs_reports"]["detail"])
        write_file(self.root, ".agent/skill-names.md", "# Skill folder names\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["docs_reports"]["ok"])
        self.assertIn("skill-names.md", checks["docs_reports"]["detail"])

    def test_memory_health_flags_bad_history_fields(self):
        good_old = {
            "ts": "2026-12-29T00:00:00Z",
            "kind": "fix_readme_count",
            "context": "README.md",
            "score": 0.5,
            "ok": True,
            "detail": "fixed",
        }
        good_new = {
            "ts": "2026-12-30T00:00:00Z",
            "kind": "fix_readme_count",
            "title": "Fix README skill count",
            "context": "README.md",
            "score": 0.5,
            "ok": True,
            "changed": True,
            "explored": False,
            "seconds": 0.25,
            "detail": "fixed",
        }
        bad_entries = [
            {"ts": "not-a-date", "kind": "fix_readme_count", "ok": True},
            {"kind": "fix_readme_count", "ok": True, "score": "high"},
            {"kind": "fix_readme_count", "ok": True, "changed": "yes"},
            {"kind": "fix_readme_count", "ok": True, "explored": 1},
            {"kind": "fix_readme_count", "ok": True, "seconds": -1},
            {"kind": "fix_readme_count", "ok": True, "seconds": True},
            {"kind": "fix_readme_count", "ok": True, "title": 5},
            {"kind": "fix_readme_count", "ok": "yes"},
        ]
        raw = {
            "version": 1,
            "stats": {
                "fix_readme_count": {
                    "wins": 2,
                    "losses": 0,
                    "tries": 2,
                    "last": "2026-12-30T00:00:00Z",
                    "streak": 0,
                }
            },
            "blocked": [],
            "history": [good_old, good_new] + bad_entries,
        }
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        write_file(self.root, ".agent/memory.json", json.dumps(raw))
        health = agent.memory_health(memory_file)
        self.assertFalse(health["ok"])
        self.assertTrue(any("history has 8 bad entries" in issue for issue in health["issues"]))
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["memory_health"]["ok"])
        candidates = agent.decide(observation, memory=agent.load_memory(memory_file))
        self.assertIn("compact_memory", [item["kind"] for item in candidates])
        candidate = [item for item in candidates if item["kind"] == "compact_memory"][0]
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        with open(memory_file, encoding="utf-8") as handle:
            cleaned = json.load(handle)
        self.assertEqual(len(cleaned["history"]), 2)
        self.assertEqual(cleaned["history"][0]["kind"], "fix_readme_count")
        self.assertTrue(agent.memory_health(memory_file)["ok"])

    def test_explore_margin_adapts_to_confidence(self):
        candidates = [
            {"id": "a", "kind": "fix_readme_count", "context": "README.md", "score": 0.5},
            {"id": "b", "kind": "fix_tools_readme", "context": "tools/README.md", "score": 0.47},
        ]
        unsure = {
            "contexts": {"fix_readme_count": {"README.md": {"wins": 2, "losses": 0, "tries": 2}}},
            "history": [],
        }
        self.assertAlmostEqual(agent._explore_margin(unsure), 0.04)
        self.assertEqual(agent._pick_candidate(candidates, unsure)["id"], "b")
        sure = {
            "stats": {
                "fix_readme_count": {"wins": 20, "losses": 0, "tries": 20, "last": "", "streak": 0}
            },
            "contexts": {"fix_readme_count": {"README.md": {"wins": 20, "losses": 0, "tries": 20}}},
            "history": [],
        }
        margin = agent._explore_margin(sure)
        self.assertAlmostEqual(margin, 0.02 + 0.02 * (1 - 20 / 24))
        self.assertLess(margin, 0.03)
        self.assertEqual(agent._pick_candidate(candidates, sure)["id"], "a")

    def test_risk_report_action(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_skill(
            self.root,
            "danger",
            skill_text(
                "danger",
                description="Runs system changes.",
                risk="critical",
                tags=["web"],
                tools=["claude-code"],
            ),
        )
        write_skill(
            self.root,
            "missing-risk",
            skill_text("missing-risk", risk=None, tags=["web"], tools=["claude-code"]),
        )
        write_skill(self.root, "odd", skill_text("odd", risk="unknown", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n4 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["risk_report"]["ok"])
        self.assertIn("missing or old", checks["risk_report"]["detail"])
        self.assertIn("1 high or critical skills, 1 missing risk", checks["risk_report"]["detail"])
        self.assertEqual(observation["metrics"]["risk_report"]["high_critical"], 1)
        self.assertEqual(observation["metrics"]["risk_report"]["missing"], 1)
        self.assertEqual(observation["metrics"]["risk_report"]["invalid"], 1)
        self.assertEqual(
            observation["metrics"]["risk_report"]["counts"],
            {"critical": 1, "high": 0, "medium": 0, "low": 1, "missing": 1, "invalid": 1, "no front matter": 0},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("write_risk_report", kinds)
        candidate = [item for item in candidates if item["kind"] == "write_risk_report"][0]
        self.assertEqual(candidate["context"], ".agent/skill-risks.md")
        self.assertEqual(candidate["title"], "Write risk report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 1 high or critical skills and 1 missing risk", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-risks.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 1 high or critical skills and 1 missing risk", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill risks", text)
        self.assertIn("4 skills checked: 1 high or critical, 1 missing risk.", text)
        self.assertIn("| `critical` | 1 |", text)
        self.assertIn("| `low` | 1 |", text)
        self.assertIn("| `missing` | 1 |", text)
        self.assertIn("| `invalid` | 1 |", text)
        self.assertIn("## High and critical skills", text)
        self.assertIn("| `danger` | `critical` | Runs system changes. |", text)
        self.assertNotIn("| `alpha` |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("up to date", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["risk_report"]["ok"])
        self.assertIn("listed in .agent/skill-risks.md", checks["risk_report"]["detail"])
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertNotIn("write_risk_report", [item["kind"] for item in candidates])

    def test_risk_report_waits_for_safe_fixes(self):
        write_skill(
            self.root, "safe-one", skill_text("safe-one", risk="safe", tags=["web"], tools=["claude-code"])
        )
        write_skill(
            self.root, "danger", skill_text("danger", risk="critical", tags=["web"], tools=["claude-code"])
        )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n2 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["fix_risk_words"])
        report = agent.run_cycle({"root": self.root, "run_tests": False})
        self.assertEqual(report["chosen"]["kind"], "fix_risk_words")
        observation = agent.observe({"root": self.root, "run_tests": False})
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_risk_report"])

    def test_failure_probation_prefers_other_scope(self):
        candidates = [
            {
                "id": "fix_readme_count:README.md",
                "kind": "fix_readme_count",
                "context": "README.md",
                "score": 0.5,
            },
            {
                "id": "fix_tools_readme:tools/README.md",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.45,
            },
            {
                "id": "fix_changelog_order:CHANGELOG.md",
                "kind": "fix_changelog_order",
                "context": "CHANGELOG.md",
                "score": 0.3,
            },
        ]
        memory = {
            "stats": {
                "fix_readme_count": {"wins": 5, "losses": 1, "tries": 6, "last": "", "streak": 1},
                "fix_tools_readme": {"wins": 3, "losses": 0, "tries": 3, "last": "", "streak": 0},
            },
            "contexts": {
                "fix_readme_count": {
                    "README.md": {"wins": 5, "losses": 1, "tries": 6, "last": "", "streak": 1}
                },
                "fix_tools_readme": {
                    "tools/README.md": {"wins": 3, "losses": 0, "tries": 3, "last": "", "streak": 0}
                },
            },
            "history": [],
        }
        self.assertEqual(agent._scope_streak(memory, "fix_readme_count", "README.md"), 1)
        self.assertEqual(agent._pick_candidate(candidates, memory)["id"], "fix_tools_readme:tools/README.md")
        memory["contexts"]["fix_readme_count"]["README.md"]["streak"] = 0
        memory["stats"]["fix_readme_count"]["streak"] = 0
        self.assertEqual(agent._pick_candidate(candidates, memory)["id"], "fix_readme_count:README.md")
        candidates[1]["score"] = 0.49
        memory["contexts"]["fix_tools_readme"]["tools/README.md"]["streak"] = 1
        self.assertEqual(agent._pick_candidate(candidates, memory)["id"], "fix_readme_count:README.md")
        history_memory = {
            "contexts": {},
            "history": [
                {
                    "ts": "2026-12-29T00:00:00Z",
                    "kind": "fix_readme_count",
                    "context": "README.md",
                    "ok": False,
                }
            ],
        }
        self.assertEqual(agent._scope_streak(history_memory, "fix_readme_count", "README.md"), 1)
        history_memory["history"].append(
            {
                "ts": "2026-12-29T01:00:00Z",
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
            }
        )
        self.assertEqual(agent._scope_streak(history_memory, "fix_readme_count", "README.md"), 0)

    def test_observation_snapshot_includes_report_state(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.run_cycle({"root": self.root, "run_tests": False})
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        snapshot = memory["last_observation"]
        self.assertEqual(snapshot["docs_reports"], {"ok": True, "reports": 0})
        self.assertEqual(
            snapshot["risk_report"],
            {"high_critical": 0, "missing": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["description_report"],
            {"groups": 0, "skills": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["overview_report"],
            {"reports": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["tag_report"],
            {"tags": 1, "skills": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["tool_report"],
            {"tools": 1, "skills": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["source_report"],
            {"sources": 1, "authors": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["date_report"],
            {"dated": 1, "months": 1, "years": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["size_report"],
            {"sized": 1, "buckets": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["coverage_report"],
            {"total": 1, "fields": 8, "report_current": False},
        )
        self.assertEqual(
            snapshot["description_length_report"],
            {"total": 1, "described": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["source_risks_report"],
            {"risky": 0, "sources": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["clean_sources_report"],
            {"total": 1, "clean": 1, "clean_sourced": 1, "sources": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["tag_pairs_report"],
            {"total": 1, "tagged": 1, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["clean_tags_report"],
            {"total": 1, "clean": 1, "clean_tagged": 1, "tags": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["clean_tools_report"],
            {"total": 1, "clean": 1, "clean_tooled": 1, "tools": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["tool_pairs_report"],
            {"total": 1, "tooled": 1, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["clean_authors_report"],
            {"total": 1, "clean": 1, "clean_authored": 1, "authors": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["clean_tool_pairs_report"],
            {"total": 1, "clean": 1, "clean_tooled": 1, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["clean_tag_pairs_report"],
            {"total": 1, "clean": 1, "clean_tagged": 1, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_tag_pairs_report"],
            {"total": 1, "with_warnings": 0, "warning_tagged": 0, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_tool_pairs_report"],
            {"total": 1, "with_warnings": 0, "warning_tooled": 0, "pairs": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["risky_warning_skills_report"],
            {"total": 1, "risky": 0, "risky_warning": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["risky_warning_sources_report"],
            {"risky_warning": 0, "sourced": 0, "sources": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["risky_warning_authors_report"],
            {"risky_warning": 0, "authored": 0, "authors": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["risky_warning_dates_report"],
            {"risky_warning": 0, "dated": 0, "months": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["clean_dates_report"],
            {"total": 1, "clean": 1, "clean_dated": 1, "months": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["clean_sizes_report"],
            {"total": 1, "clean": 1, "clean_sized": 1, "buckets": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["clean_description_lengths_report"],
            {"total": 1, "clean": 1, "clean_described": 1, "groups": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["size_risks_report"],
            {"total": 1, "sized": 1, "risky": 0, "groups": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_sizes_report"],
            {"total": 1, "with_warnings": 0, "warning_sized": 0, "buckets": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_description_lengths_report"],
            {"total": 1, "with_warnings": 0, "warning_described": 0, "groups": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_skills_report"],
            {"with_warnings": 0, "warnings": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_tags_report"],
            {"with_warnings": 0, "tagged": 0, "tags": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_tools_report"],
            {"with_warnings": 0, "tooled": 0, "tools": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_sources_report"],
            {"with_warnings": 0, "sourced": 0, "sources": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_authors_report"],
            {"with_warnings": 0, "authored": 0, "authors": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["tag_risks_report"],
            {"risky": 0, "tagged": 0, "tags": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["author_risks_report"],
            {"risky": 0, "risky_authored": 0, "authors": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["tool_risks_report"],
            {"risky": 0, "risky_tooled": 0, "tools": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["date_risks_report"],
            {"risky": 0, "risky_dated": 0, "months": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_dates_report"],
            {"with_warnings": 0, "dated": 0, "months": 0, "report_current": False},
        )
        self.assertEqual(
            snapshot["risk_warnings_report"],
            {"total": 1, "with_warnings": 0, "risks": 1, "report_current": False},
        )
        self.assertEqual(
            snapshot["warning_pairs_report"],
            {"total": 1, "with_warnings": 0, "pairs": 0, "report_current": False},
        )
        self.assertEqual(snapshot["skills"]["missing_files"], 0)
        self.assertEqual(snapshot["skills"]["empty_bodies"], 0)
        self.assertGreaterEqual(snapshot["checks_total"], snapshot["checks_ok"])
        self.assertGreater(snapshot["checks_total"], 0)

    def test_description_report_action(self):
        shared = "This is a long shared description for tests."
        write_skill(
            self.root,
            "copy-one",
            skill_text("copy-one", description=shared, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "copy-two",
            skill_text("copy-two", description=shared, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "beta",
            skill_text(
                "beta",
                description="A different long description for the beta skill.",
                tags=["web"],
                tools=["claude-code"],
            ),
        )
        write_skill(self.root, "short-a", skill_text("short-a", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "short-b", skill_text("short-b", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n5 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["description_report"]["ok"])
        self.assertIn("1 description groups (2 skills)", checks["description_report"]["detail"])
        self.assertIn("missing or old", checks["description_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["description_report"],
            {"groups": 1, "skills": 2, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_description_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-descriptions.md")
        self.assertEqual(candidate["title"], "Write duplicate description report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 1 description groups (2 skills)", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-descriptions.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 1 description groups (2 skills)", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Duplicate skill descriptions", text)
        self.assertIn("1 groups, 2 skills.", text)
        self.assertIn("at least 30 characters", text)
        self.assertIn("| Description | Skill | Risk |", text)
        self.assertIn("| " + shared + " | `copy-one` | low |", text)
        self.assertIn("| " + shared + " | `copy-two` | low |", text)
        self.assertNotIn("`beta`", text)
        self.assertNotIn("`short-a`", text)
        self.assertIn("never deletes skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("up to date", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["description_report"]["ok"])
        self.assertIn("listed in .agent/skill-descriptions.md", checks["description_report"]["detail"])
        self.assertEqual(agent.decide(observation, memory=agent.new_memory()), [])

    def test_description_report_waits_for_safe_fixes(self):
        shared = "This is a long shared description for tests."
        write_skill(
            self.root,
            "copy-one",
            skill_text("copy-one", description=shared, tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "copy-two",
            skill_text("wrong-name", description=shared, tags=["web"], tools=["claude-code"]),
        )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n2 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("fix_skills_safe", kinds)
        self.assertNotIn("write_description_report", kinds)
        report = agent.run_cycle({"root": self.root, "run_tests": False})
        self.assertEqual(report["chosen"]["kind"], "fix_skills_safe")
        observation = agent.observe({"root": self.root, "run_tests": False})
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_description_report"])

    def test_noop_wins_count_half_in_rate(self):
        candidate = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        agent.learn(candidate, {"ok": True, "changed": True, "detail": "fixed"}, {"root": self.root})
        agent.learn(
            candidate,
            {"ok": True, "changed": False, "detail": "nothing to do"},
            {"root": self.root},
        )
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        rate_noop = agent.rate("fix_readme_count", memory)
        self.assertGreater(rate_noop, 0.5)
        self.assertLess(rate_noop, 2 / 3)
        self.assertAlmostEqual(rate_noop, (0.5 * 1.0 + 0.75 * 1.0 + 1.0) / (1.0 + 0.75 + 2.0))
        other_memory = os.path.join(self.root, ".agent", "real.json")
        for _ in range(2):
            agent.learn(
                candidate,
                {"ok": True, "changed": True, "detail": "fixed"},
                {"root": self.root, "memory_path": other_memory},
            )
        real = agent.load_memory(other_memory)
        self.assertGreater(agent.rate("fix_readme_count", real), rate_noop)

    def test_noop_wins_count_half_for_confidence(self):
        candidate = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        agent.learn(
            candidate,
            {"ok": True, "changed": True, "detail": "fixed"},
            {"root": self.root},
        )
        agent.learn(
            candidate,
            {"ok": True, "changed": False, "detail": "nothing to do"},
            {"root": self.root},
        )
        summary = agent.status({"root": self.root})
        self.assertAlmostEqual(summary["effective_tries"], 1.5)
        kind = summary["per_kind"]["fix_readme_count"]
        self.assertAlmostEqual(kind["effective_tries"], 1.5)
        ctx = summary["contexts"]["fix_readme_count"]["README.md"]
        self.assertAlmostEqual(ctx["effective_tries"], 1.5)
        self.assertAlmostEqual(summary["explore_confidence"], 0.2)
        self.assertLess(summary["explore_confidence"], summary["confidence"])

    def test_noop_wins_count_half_in_scope_blend(self):
        now = "2026-12-31T00:00:00Z"
        history = [
            {
                "ts": now,
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
                "changed": False,
            },
            {
                "ts": now,
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
                "changed": False,
            },
        ]
        for _ in range(4):
            history.append(
                {
                    "ts": now,
                    "kind": "fix_readme_count",
                    "context": "other",
                    "ok": True,
                    "changed": True,
                }
            )
        raw = {
            "version": 1,
            "stats": {
                "fix_readme_count": {
                    "wins": 6,
                    "losses": 0,
                    "tries": 6,
                    "last": now,
                    "streak": 0,
                }
            },
            "contexts": {},
            "blocked": [],
            "history": history,
        }
        kind_rate = agent.rate("fix_readme_count", raw, now=now)
        ctx_rate = 0.5
        blended = agent.rate("fix_readme_count", raw, "README.md", now=now)
        expected = 0.2 * ctx_rate + 0.8 * kind_rate
        full_weight = (2.0 / 6.0) * ctx_rate + (4.0 / 6.0) * kind_rate
        self.assertAlmostEqual(blended, expected, places=4)
        self.assertNotAlmostEqual(blended, full_weight, places=3)

    def test_confidence_fades_with_old_outcomes(self):
        old_history = [
            {
                "ts": "2020-01-01T00:00:00Z",
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
            }
            for _ in range(20)
        ]
        old = {
            "stats": {
                "fix_readme_count": {"wins": 20, "losses": 0, "tries": 20, "last": "", "streak": 0}
            },
            "contexts": {},
            "blocked": [],
            "history": old_history,
        }
        self.assertLess(agent._effective_tries(old), 0.01)
        self.assertAlmostEqual(agent._explore_margin(old), 0.04)
        recent_history = [
            {
                "ts": agent.utc_now(),
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
            }
            for _ in range(12)
        ]
        recent = {
            "stats": {
                "fix_readme_count": {"wins": 12, "losses": 0, "tries": 12, "last": "", "streak": 0}
            },
            "contexts": {},
            "blocked": [],
            "history": recent_history,
        }
        self.assertAlmostEqual(agent._effective_tries(recent), 12.0)
        margin = agent._explore_margin(recent)
        self.assertAlmostEqual(margin, 0.02 + 0.02 * (1 - 12 / 16))
        self.assertLess(margin, 0.03)
        self.assertGreater(agent._explore_margin(old), margin)
        no_history = {
            "stats": {
                "fix_readme_count": {"wins": 20, "losses": 0, "tries": 20, "last": "", "streak": 0}
            },
            "contexts": {},
            "blocked": [],
            "history": [],
        }
        self.assertEqual(agent._effective_tries(no_history), 20)

    def test_overview_report_action(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "beta", skill_text("beta", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n2 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        write_file(self.root, ".agent/duplicate-skills.md", "old\n")
        write_file(self.root, ".agent/skill-errors.md", "old\n")
        write_file(self.root, ".agent/skill-warnings.md", "old\n")
        write_file(self.root, ".agent/skill-names.md", "old\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["overview_report"]["ok"])
        self.assertIn("2 skills and 4 reports", checks["overview_report"]["detail"])
        self.assertIn("missing or old", checks["overview_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["overview_report"],
            {"reports": 4, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_overview_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/overview.md")
        self.assertEqual(candidate["title"], "Write overview report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write overview of 2 skills", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "overview.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote overview of 2 skills", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skills overview", text)
        self.assertIn("- Skills: 2", text)
        self.assertIn("- Clean: 2", text)
        self.assertIn("- With errors: 0 (0 errors)", text)
        self.assertIn("- With warnings: 0 (0 warnings)", text)
        self.assertIn("- Duplicate names: 0 groups (0 folders)", text)
        self.assertIn("- Duplicate descriptions: 0 groups (0 skills)", text)
        self.assertIn("- Folder names to review: 0", text)
        self.assertIn("## Risks", text)
        self.assertIn("| `low` | 2 |", text)
        self.assertIn("## Errors by type", text)
        self.assertIn("| none | 0 |", text)
        self.assertIn("## Reports", text)
        self.assertIn("- `duplicate-skills.md`: Review list", text)
        self.assertIn("- `skill-errors.md`: Review list", text)
        self.assertIn("- `skill-warnings.md`: Warning counts by type.", text)
        self.assertIn("- `skill-names.md`: Review list", text)
        self.assertNotIn("- `overview.md`", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("up to date", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["overview_report"]["ok"])
        self.assertIn("listed in .agent/overview.md", checks["overview_report"]["detail"])
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertNotIn("write_overview_report", [item["kind"] for item in candidates])

    def test_overview_report_waits_for_safe_fixes(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_skill(self.root, "beta", skill_text("wrong", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n2 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        write_file(self.root, ".agent/duplicate-skills.md", "old\n")
        write_file(self.root, ".agent/skill-errors.md", "old\n")
        write_file(self.root, ".agent/skill-warnings.md", "old\n")
        write_file(self.root, ".agent/skill-names.md", "old\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertEqual(kinds[0], "fix_skills_safe")
        self.assertNotIn("write_overview_report", kinds)
        report = agent.run_cycle({"root": self.root, "run_tests": False})
        self.assertEqual(report["chosen"]["kind"], "fix_skills_safe")
        observation = agent.observe({"root": self.root, "run_tests": False})
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_overview_report"])

    def test_explore_tries_fade_with_old_outcomes(self):
        candidates = [
            {
                "id": "fix_readme_count:README.md",
                "kind": "fix_readme_count",
                "context": "README.md",
                "score": 0.5,
            },
            {
                "id": "fix_tools_readme:tools/README.md",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.49,
            },
        ]
        recent_ts = agent.utc_now()
        recent_history = [
            {
                "ts": recent_ts,
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
            }
            for _ in range(3)
        ]
        old_history = [
            {
                "ts": "2020-01-01T00:00:00Z",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "ok": True,
            }
            for _ in range(3)
        ]
        memory = {
            "stats": {},
            "contexts": {},
            "history": recent_history + old_history,
        }
        self.assertEqual(agent._context_tries(memory, "fix_readme_count", "README.md"), 3)
        self.assertEqual(agent._context_tries(memory, "fix_tools_readme", "tools/README.md"), 3)
        self.assertAlmostEqual(agent._explore_tries(memory, "fix_readme_count", "README.md"), 3.0)
        self.assertLess(agent._explore_tries(memory, "fix_tools_readme", "tools/README.md"), 0.01)
        self.assertEqual(
            agent._pick_candidate(candidates, memory)["id"],
            "fix_tools_readme:tools/README.md",
        )

    def test_tag_report_action(self):
        for index in range(12):
            name = f"tag-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(name, tags=[f"tag-{index:02d}"], tools=["claude-code"]),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n12 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_tags_report"]["ok"])
        self.assertIn("12 tags in 12 skills", checks["skill_tags_report"]["detail"])
        self.assertIn("missing or old", checks["skill_tags_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["tag_report"],
            {"tags": 12, "skills": 12, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_tag_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-tags.md")
        self.assertEqual(candidate["title"], "Write tag report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write top 50 tags (12 tags, 12 skills)", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-tags.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote top 50 tags (12 tags, 12 skills)", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill tags", text)
        self.assertIn("12 skills: 12 with tags, 0 without tags. 12 different tags in 12 uses.", text)
        self.assertIn("Top 50 tags by skill count.", text)
        self.assertIn("| `tag-00` | 1 |", text)
        self.assertIn("| `tag-11` | 1 |", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("tag report is up to date (12 tags)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_tags_report"]["ok"])
        self.assertIn(
            "12 tags in 12 skills listed in .agent/skill-tags.md",
            checks["skill_tags_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["tag_report"],
            {"tags": 12, "skills": 12, "report_current": True},
        )
        self.assertEqual(agent.decide(observation, memory=agent.new_memory()), [])

    def test_tool_report_action(self):
        for index in range(10):
            name = f"tool-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(name, tags=["web"], tools=[f"tool-{index:02d}"]),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n10 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_tags_report"]["ok"])
        self.assertIn("no tag report needed yet", checks["skill_tags_report"]["detail"])
        self.assertFalse(checks["skill_tools_report"]["ok"])
        self.assertIn("10 tools in 10 skills", checks["skill_tools_report"]["detail"])
        self.assertIn("missing or old", checks["skill_tools_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["tool_report"],
            {"tools": 10, "skills": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_tool_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-tools.md")
        self.assertEqual(candidate["title"], "Write tool report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write top 20 tools (10 tools, 10 skills)", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-tools.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote top 20 tools (10 tools, 10 skills)", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill tools", text)
        self.assertIn("Tools from SKILL.md front matter.", text)
        self.assertIn("10 skills: 10 with tools, 0 without tools. 10 different tools in 10 uses.", text)
        self.assertIn("Top 20 tools by skill count.", text)
        self.assertIn("| `tool-00` | 1 |", text)
        self.assertIn("| `tool-09` | 1 |", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("tool report is up to date (10 tools)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_tools_report"]["ok"])
        self.assertIn(
            "10 tools in 10 skills listed in .agent/skill-tools.md",
            checks["skill_tools_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["tool_report"],
            {"tools": 10, "skills": 10, "report_current": True},
        )
        self.assertEqual(agent.decide(observation, memory=agent.new_memory()), [])

    def test_skill_bodies_check(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_skill(
            self.root,
            "empty-body",
            (
                "---\nname: empty-body\ndescription: No body text.\nrisk: low\n"
                "source: community\ndate_added: '2026-03-06'\nauthor: alice\n"
                "tags: [web]\ntools: [claude-code]\n---\n"
            ),
        )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n2 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_bodies"]["ok"])
        self.assertIn(
            "1 skill folders have an empty SKILL.md body: empty-body",
            checks["skill_bodies"]["detail"],
        )
        self.assertEqual(observation["metrics"]["skills"]["empty_bodies"], 1)

    def test_source_report_action(self):
        for index in range(10):
            name = f"source-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    author=f"author-{index:02d}",
                    tags=["web"],
                    tools=["claude-code"],
                ).replace("source: community", f"source: source-{index:02d}"),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n10 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_tags_report"]["ok"])
        self.assertIn("no tag report needed yet", checks["skill_tags_report"]["detail"])
        self.assertTrue(checks["skill_tools_report"]["ok"])
        self.assertIn("no tool report needed yet", checks["skill_tools_report"]["detail"])
        self.assertFalse(checks["skill_sources_report"]["ok"])
        self.assertIn("10 sources, 10 authors", checks["skill_sources_report"]["detail"])
        self.assertIn("missing or old", checks["skill_sources_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["source_report"],
            {"sources": 10, "authors": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_source_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-sources.md")
        self.assertEqual(candidate["title"], "Write source report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write top 20 sources and authors (10 sources, 10 authors)",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-sources.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote top 20 sources and authors (10 sources, 10 authors)", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill sources", text)
        self.assertIn("Source and author from SKILL.md front matter.", text)
        self.assertIn("10 skills: 10 with a source, 0 without a source. 10 different sources.", text)
        self.assertIn("10 skills: 10 with an author, 0 without an author. 10 different authors.", text)
        self.assertIn("Top 20 sources by skill count.", text)
        self.assertIn("| `source-00` | 1 |", text)
        self.assertIn("Top 20 authors by skill count.", text)
        self.assertIn("| `author-09` | 1 |", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("source report is up to date (10 sources, 10 authors)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_sources_report"]["ok"])
        self.assertIn(
            "10 sources, 10 authors listed in .agent/skill-sources.md",
            checks["skill_sources_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["source_report"],
            {"sources": 10, "authors": 10, "report_current": True},
        )
        self.assertEqual(agent.decide(observation, memory=agent.new_memory()), [])

    def test_date_report_action(self):
        dates = ["2025-12-01", "2026-01-15", "2026-02-20", "2026-03-06"]
        for index, date in enumerate(dates):
            name = f"date-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(name, date=date, tags=["web"], tools=["claude-code"]),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n4 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_dates_report"]["ok"])
        self.assertIn("4 dated skills (2 years, 4 months)", checks["skill_dates_report"]["detail"])
        self.assertIn("missing or old", checks["skill_dates_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["date_report"],
            {"dated": 4, "months": 4, "years": 2, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_date_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-dates.md")
        self.assertEqual(candidate["title"], "Write date report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 4 dated skills (2 years, 4 months)", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-dates.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 4 dated skills (2 years, 4 months)", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill dates", text)
        self.assertIn("date_added from SKILL.md front matter.", text)
        self.assertIn("4 skills: 4 with a valid date, 0 without a valid date.", text)
        self.assertIn("2 different years and 4 different months.", text)
        self.assertIn("| `valid` | 4 |", text)
        self.assertIn("| `missing` | 0 |", text)
        self.assertIn("| `invalid` | 0 |", text)
        self.assertIn("| `no front matter` | 0 |", text)
        self.assertIn("| `2026` | 3 |", text)
        self.assertIn("| `2025` | 1 |", text)
        self.assertIn("| `2026-03` | 1 |", text)
        self.assertIn("| `2025-12` | 1 |", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("date report is up to date (4 dated skills)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_dates_report"]["ok"])
        self.assertIn(
            "4 dated skills (2 years, 4 months) listed in .agent/skill-dates.md",
            checks["skill_dates_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["date_report"],
            {"dated": 4, "months": 4, "years": 2, "report_current": True},
        )
        self.assertEqual(agent.decide(observation, memory=agent.new_memory()), [])

    def test_size_report_action(self):
        write_skill(
            self.root,
            "size-small",
            skill_text("size-small", tags=["web"], tools=["claude-code"]),
        )
        write_skill(
            self.root,
            "size-medium",
            skill_text(
                "size-medium",
                tags=["web"],
                tools=["claude-code"],
                extra="# " + ("a" * 2000),
            ),
        )
        write_skill(
            self.root,
            "size-large",
            skill_text(
                "size-large",
                tags=["web"],
                tools=["claude-code"],
                extra="# " + ("b" * 20000),
            ),
        )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n3 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_sizes_report"]["ok"])
        self.assertIn("3 skills in 3 size groups", checks["skill_sizes_report"]["detail"])
        self.assertIn("missing or old", checks["skill_sizes_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["size_report"],
            {"sized": 3, "buckets": 3, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_size_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-sizes.md")
        self.assertEqual(candidate["title"], "Write size report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 3 skills in 3 size groups", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-sizes.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 3 skills in 3 size groups", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill sizes", text)
        self.assertIn("SKILL.md file sizes.", text)
        self.assertIn("3 skills: 3 readable files, 3 size groups", text)
        self.assertIn("| `under 1 KB` | 1 |", text)
        self.assertIn("| `1-4 KB` | 1 |", text)
        self.assertIn("| `16-64 KB` | 1 |", text)
        self.assertIn("## Largest skills", text)
        self.assertLess(text.index("`size-large`"), text.index("`size-medium`"))
        self.assertLess(text.index("`size-medium`"), text.index("`size-small`"))
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("size report is up to date (3 skills)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_sizes_report"]["ok"])
        self.assertIn(
            "3 skills in 3 size groups listed in .agent/skill-sizes.md",
            checks["skill_sizes_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["size_report"],
            {"sized": 3, "buckets": 3, "report_current": True},
        )
        self.assertEqual(agent.decide(observation, memory=agent.new_memory()), [])

    def test_coverage_report_action(self):
        for index in range(100):
            name = f"coverage-skill-{index:03d}"
            text = skill_text(name, tags=["web"], tools=["claude-code"])
            if index < 10:
                text = text.replace("source: community\n", "")
            elif index < 30:
                text = text.replace("author: alice\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_coverage_report"]["ok"])
        self.assertIn("100 skills and 8 fields", checks["skill_coverage_report"]["detail"])
        self.assertIn("missing or old", checks["skill_coverage_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["coverage_report"],
            {"total": 100, "fields": 8, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual(
            [item["kind"] for item in candidates],
            ["write_coverage_report", "write_clean_sources_report"],
        )
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-coverage.md")
        self.assertEqual(candidate["title"], "Write coverage report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 skills and 8 fields", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-coverage.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 skills and 8 fields", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill coverage", text)
        self.assertIn("Front matter field coverage for every skill.", text)
        self.assertIn("100 skills: 8 fields checked.", text)
        self.assertIn("| Field | With field | Missing | Coverage |", text)
        self.assertIn("| Name | 100 | 0 | 100.0% |", text)
        self.assertIn("| Source | 90 | 10 | 90.0% |", text)
        self.assertIn("| Author | 80 | 20 | 80.0% |", text)
        self.assertIn("| Tags | 100 | 0 | 100.0% |", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("coverage report is up to date (100 skills)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_coverage_report"]["ok"])
        self.assertIn(
            "100 skills and 8 fields listed in .agent/skill-coverage.md",
            checks["skill_coverage_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["coverage_report"],
            {"total": 100, "fields": 8, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_clean_sources_report"],
        )

    def test_description_length_report_action(self):
        for index in range(200):
            name = f"length-skill-{index:03d}"
            if index < 5:
                description = ""
            elif index < 15:
                description = "Short."
            elif index < 25:
                description = (f"Medium description for {name}. " + "m" * 60)[:40]
            elif index < 35:
                description = (f"Long description for {name}. " + "l" * 120)[:100]
            else:
                description = (f"Very long description for {name}. " + "h" * 240)[:200]
            write_skill(
                self.root,
                name,
                skill_text(name, description=description, tags=["web"], tools=["claude-code"]),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n200 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.act(
            {"kind": "write_coverage_report", "context": ".agent/skill-coverage.md"},
            {"root": self.root},
        )
        agent.act(
            {"kind": "write_skill_errors_report", "context": ".agent/skill-errors.md"},
            {"root": self.root},
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_description_lengths_report"]["ok"])
        self.assertIn("200 skills, 195 with a description", checks["skill_description_lengths_report"]["detail"])
        self.assertIn("missing or old", checks["skill_description_lengths_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["description_length_report"],
            {"total": 200, "described": 195, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual(
            [item["kind"] for item in candidates],
            [
                "write_description_length_report",
                "write_clean_sources_report",
                "write_clean_description_lengths_report",
            ],
        )
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-description-lengths.md")
        self.assertEqual(candidate["title"], "Write description length report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 200 skills, 195 with a description", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-description-lengths.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 200 skills, 195 with a description", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill description lengths", text)
        self.assertIn("200 skills: 195 with a description, 5 missing.", text)
        self.assertIn("| Missing | 5 |", text)
        self.assertIn("| Under 30 chars | 10 |", text)
        self.assertIn("| 30-79 chars | 10 |", text)
        self.assertIn("| 80-159 chars | 10 |", text)
        self.assertIn("| 160+ chars | 165 |", text)
        self.assertIn("## Shortest descriptions", text)
        self.assertIn("| `length-skill-005` | 6 | Short. |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("description length report is up to date (200 skills)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_description_lengths_report"]["ok"])
        self.assertIn(
            "200 skills, 195 with a description listed in .agent/skill-description-lengths.md",
            checks["skill_description_lengths_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["description_length_report"],
            {"total": 200, "described": 195, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_clean_sources_report", "write_clean_description_lengths_report"],
        )

    def test_source_risk_report_action(self):
        for index in range(100):
            name = f"risk-source-skill-{index:03d}"
            if index < 10:
                source = "risky-source"
                risk = "high"
            elif index < 15:
                source = "critical-source"
                risk = "critical"
            else:
                source = "safe-source"
                risk = "low"
            text = skill_text(name, risk=risk, tags=["web"], tools=["claude-code"]).replace(
                "source: community", f"source: {source}"
            )
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.act(
            {"kind": "write_coverage_report", "context": ".agent/skill-coverage.md"},
            {"root": self.root},
        )
        agent.act(
            {"kind": "write_risk_report", "context": ".agent/skill-risks.md"},
            {"root": self.root},
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_source_risks_report"]["ok"])
        self.assertIn("15 high or critical skills in 2 sources", checks["skill_source_risks_report"]["detail"])
        self.assertIn("missing or old", checks["skill_source_risks_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["source_risks_report"],
            {"risky": 15, "sources": 2, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual(
            [item["kind"] for item in candidates],
            ["write_source_risk_report", "write_clean_sources_report"],
        )
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-source-risks.md")
        self.assertEqual(candidate["title"], "Write source risk report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 15 high or critical skills in 2 sources", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-source-risks.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 15 high or critical skills in 2 sources", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill source risks", text)
        self.assertIn(
            "100 skills: 100 with a source, 15 high or critical skills, 2 sources with high or critical skills.",
            text,
        )
        self.assertIn("| Source | High or critical | Total skills | Risk share |", text)
        self.assertIn("| `risky-source` | 10 | 10 | 100.0% |", text)
        self.assertIn("| `critical-source` | 5 | 5 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("source risk report is up to date (15 high or critical skills)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_source_risks_report"]["ok"])
        self.assertIn(
            "15 high or critical skills in 2 sources listed in .agent/skill-source-risks.md",
            checks["skill_source_risks_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["source_risks_report"],
            {"risky": 15, "sources": 2, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_clean_sources_report"],
        )

    def test_warning_skills_report_action(self):
        for index in range(100):
            name = f"warning-skill-{index:03d}"
            write_skill(self.root, name, skill_text(name, tags=None, tools=None))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.act(
            {"kind": "write_coverage_report", "context": ".agent/skill-coverage.md"},
            {"root": self.root},
        )
        agent.act(
            {"kind": "write_warning_report", "context": ".agent/skill-warnings.md"},
            {"root": self.root},
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_skills_report"]["ok"])
        self.assertIn(
            "100 skills with warnings (200 warnings)",
            checks["skill_warning_skills_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_skills_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_skills_report"],
            {"with_warnings": 100, "warnings": 200, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual(
            [item["kind"] for item in candidates],
            ["write_warning_skills_report", "write_risk_warnings_report"],
        )
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-warning-skills.md")
        self.assertEqual(candidate["title"], "Write warning skills report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 skills with warnings (200 warnings)", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-warning-skills.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 skills with warnings (200 warnings)", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning counts", text)
        self.assertIn("100 skills: 100 with warnings, 200 warnings total.", text)
        self.assertIn("| No warnings | 0 |", text)
        self.assertIn("| 1 warning | 0 |", text)
        self.assertIn("| 2 warnings | 100 |", text)
        self.assertIn("| 3 warnings | 0 |", text)
        self.assertIn("| 4 or more warnings | 0 |", text)
        self.assertIn("## Skills with the most warnings", text)
        self.assertIn("| `warning-skill-000` | 2 | missing tags, missing tools |", text)
        self.assertIn("| `warning-skill-019` | 2 | missing tags, missing tools |", text)
        self.assertNotIn("`warning-skill-020`", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "warning skills report is up to date (100 skills with warnings)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_skills_report"]["ok"])
        self.assertIn(
            "100 skills with warnings (200 warnings) listed in .agent/skill-warning-skills.md",
            checks["skill_warning_skills_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_skills_report"],
            {"with_warnings": 100, "warnings": 200, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_risk_warnings_report"],
        )

    def test_tag_risk_report_action(self):
        for index in range(10):
            name = f"tag-risk-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    risk="high" if index < 5 else "critical",
                    tags=[f"tag-{index:02d}"],
                    tools=["claude-code"],
                ),
            )
            low_name = f"tag-low-skill-{index:02d}"
            write_skill(
                self.root,
                low_name,
                skill_text(
                    low_name,
                    risk="low",
                    tags=[f"tag-{index:02d}"],
                    tools=["claude-code"],
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n20 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.act(
            {"kind": "write_risk_report", "context": ".agent/skill-risks.md"},
            {"root": self.root},
        )
        agent.act(
            {"kind": "write_tag_report", "context": ".agent/skill-tags.md"},
            {"root": self.root},
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_tag_risks_report"]["ok"])
        self.assertIn(
            "10 high or critical skills with tags in 10 tags",
            checks["skill_tag_risks_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_tag_risks_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["tag_risks_report"],
            {"risky": 10, "tagged": 10, "tags": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_tag_risk_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-tag-risks.md")
        self.assertEqual(candidate["title"], "Write tag risk report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 10 high or critical skills with tags in 10 tags",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-tag-risks.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 10 high or critical skills with tags in 10 tags", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill tag risks", text)
        self.assertIn(
            "20 skills: 20 with tags, 10 high or critical skills, 10 with tags, 10 tags with high or critical skills.",
            text,
        )
        self.assertIn("Top 20 tags by high or critical count.", text)
        self.assertIn("| Tag | High or critical | Total skills | Risk share |", text)
        self.assertIn("| `tag-00` | 1 | 2 | 50.0% |", text)
        self.assertIn("| `tag-09` | 1 | 2 | 50.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "tag risk report is up to date (10 high or critical skills with tags)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_tag_risks_report"]["ok"])
        self.assertIn(
            "10 high or critical skills with tags in 10 tags listed in .agent/skill-tag-risks.md",
            checks["skill_tag_risks_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["tag_risks_report"],
            {"risky": 10, "tagged": 10, "tags": 10, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_agent_readme"],
        )

    def test_author_risk_report_action(self):
        for index in range(10):
            name = f"author-risk-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    risk="high" if index < 5 else "critical",
                    author=f"author-{index:02d}",
                    tags=["web"],
                    tools=["claude-code"],
                ),
            )
            low_name = f"author-low-skill-{index:02d}"
            write_skill(
                self.root,
                low_name,
                skill_text(
                    low_name,
                    risk="low",
                    author=f"author-{index:02d}",
                    tags=["web"],
                    tools=["claude-code"],
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n20 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.act(
            {"kind": "write_risk_report", "context": ".agent/skill-risks.md"},
            {"root": self.root},
        )
        agent.act(
            {"kind": "write_source_report", "context": ".agent/skill-sources.md"},
            {"root": self.root},
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_author_risks_report"]["ok"])
        self.assertIn(
            "10 high or critical skills with authors in 10 authors",
            checks["skill_author_risks_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_author_risks_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["author_risks_report"],
            {"risky": 10, "risky_authored": 10, "authors": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_author_risk_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-author-risks.md")
        self.assertEqual(candidate["title"], "Write author risk report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 10 high or critical skills with authors in 10 authors",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-author-risks.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 10 high or critical skills with authors in 10 authors", result["detail"]
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill author risks", text)
        self.assertIn(
            "20 skills: 20 with an author, 10 high or critical skills, 10 with an author, 10 authors with high or critical skills.",
            text,
        )
        self.assertIn("Top 20 authors by high or critical count.", text)
        self.assertIn("| Author | High or critical | Total skills | Risk share |", text)
        self.assertIn("| `author-00` | 1 | 2 | 50.0% |", text)
        self.assertIn("| `author-09` | 1 | 2 | 50.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "author risk report is up to date (10 high or critical skills with authors)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_author_risks_report"]["ok"])
        self.assertIn(
            "10 high or critical skills with authors in 10 authors listed in .agent/skill-author-risks.md",
            checks["skill_author_risks_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["author_risks_report"],
            {"risky": 10, "risky_authored": 10, "authors": 10, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_agent_readme"],
        )

    def test_tool_risk_report_action(self):
        for index in range(10):
            name = f"tool-risk-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    risk="high" if index < 5 else "critical",
                    tags=["web"],
                    tools=[f"tool-{index:02d}"],
                ),
            )
            low_name = f"tool-low-skill-{index:02d}"
            write_skill(
                self.root,
                low_name,
                skill_text(
                    low_name,
                    risk="low",
                    tags=["web"],
                    tools=[f"tool-{index:02d}"],
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n20 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.act(
            {"kind": "write_risk_report", "context": ".agent/skill-risks.md"},
            {"root": self.root},
        )
        agent.act(
            {"kind": "write_tool_report", "context": ".agent/skill-tools.md"},
            {"root": self.root},
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_tool_risks_report"]["ok"])
        self.assertIn(
            "10 high or critical skills with tools in 10 tools",
            checks["skill_tool_risks_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_tool_risks_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["tool_risks_report"],
            {"risky": 10, "risky_tooled": 10, "tools": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_tool_risk_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-tool-risks.md")
        self.assertEqual(candidate["title"], "Write tool risk report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 10 high or critical skills with tools in 10 tools",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-tool-risks.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 10 high or critical skills with tools in 10 tools", result["detail"]
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill tool risks", text)
        self.assertIn(
            "20 skills: 20 with tools, 10 high or critical skills, 10 with tools, 10 tools with high or critical skills.",
            text,
        )
        self.assertIn("Top 20 tools by high or critical count.", text)
        self.assertIn("| Tool | High or critical | Total skills | Risk share |", text)
        self.assertIn("| `tool-00` | 1 | 2 | 50.0% |", text)
        self.assertIn("| `tool-09` | 1 | 2 | 50.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "tool risk report is up to date (10 high or critical skills with tools)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_tool_risks_report"]["ok"])
        self.assertIn(
            "10 high or critical skills with tools in 10 tools listed in .agent/skill-tool-risks.md",
            checks["skill_tool_risks_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["tool_risks_report"],
            {"risky": 10, "risky_tooled": 10, "tools": 10, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_agent_readme"],
        )

    def test_date_risks_report_action(self):
        months = ["2026-01", "2026-02", "2026-03"]
        for index, month in enumerate(months):
            risky_name = f"date-risk-{index:02d}"
            write_skill(
                self.root,
                risky_name,
                skill_text(
                    risky_name,
                    description=f"Risky date skill {index}.",
                    risk="high" if index != 1 else "critical",
                    date=f"{month}-05",
                    tags=["web"],
                    tools=["claude-code"],
                ),
            )
            low_name = f"date-low-{index:02d}"
            write_skill(
                self.root,
                low_name,
                skill_text(
                    low_name,
                    description=f"Low date skill {index}.",
                    risk="low",
                    date=f"{month}-15",
                    tags=["web"],
                    tools=["claude-code"],
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n6 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        risk_written = agent.act(
            {"kind": "write_risk_report", "context": ".agent/skill-risks.md"},
            {"root": self.root},
        )
        self.assertTrue(risk_written["changed"])
        date_written = agent.act(
            {"kind": "write_date_report", "context": ".agent/skill-dates.md"},
            {"root": self.root},
        )
        self.assertTrue(date_written["changed"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_date_risks_report"]["ok"])
        self.assertIn(
            "3 high or critical skills with dates in 3 months",
            checks["skill_date_risks_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_date_risks_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["date_risks_report"],
            {"risky": 3, "risky_dated": 3, "months": 3, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_date_risk_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-date-risks.md")
        self.assertEqual(candidate["title"], "Write date risk report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 3 high or critical skills with dates in 3 months",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-date-risks.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 3 high or critical skills with dates in 3 months", result["detail"]
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill date risks", text)
        self.assertIn(
            "6 skills: 6 with dates, 3 high or critical skills, 3 with dates, 3 months with high or critical skills.",
            text,
        )
        self.assertIn("Top 20 months by high or critical count.", text)
        self.assertIn("| Month | High or critical | Total skills | Risk share |", text)
        self.assertIn("| `2026-01` | 1 | 2 | 50.0% |", text)
        self.assertIn("| `2026-03` | 1 | 2 | 50.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "date risk report is up to date (3 high or critical skills with dates)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_date_risks_report"]["ok"])
        self.assertIn(
            "3 high or critical skills with dates in 3 months listed in .agent/skill-date-risks.md",
            checks["skill_date_risks_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["date_risks_report"],
            {"risky": 3, "risky_dated": 3, "months": 3, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_agent_readme"],
        )

    def test_warning_dates_report_action(self):
        months = ["2026-01", "2026-02", "2026-03"]
        for index, month in enumerate(months):
            warn_name = f"warn-date-{index:02d}"
            write_skill(
                self.root,
                warn_name,
                skill_text(
                    warn_name,
                    description=f"Warning date skill {index}.",
                    date=f"{month}-05",
                    tags=["web"],
                    tools=[],
                ),
            )
            clean_name = f"clean-date-{index:02d}"
            write_skill(
                self.root,
                clean_name,
                skill_text(
                    clean_name,
                    description=f"Clean date skill {index}.",
                    date=f"{month}-15",
                    tags=["web"],
                    tools=["claude-code"],
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n6 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        warning_written = agent.act(
            {"kind": "write_warning_report", "context": ".agent/skill-warnings.md"},
            {"root": self.root},
        )
        self.assertTrue(warning_written["changed"])
        date_written = agent.act(
            {"kind": "write_date_report", "context": ".agent/skill-dates.md"},
            {"root": self.root},
        )
        self.assertTrue(date_written["changed"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_dates_report"]["ok"])
        self.assertIn(
            "3 skills with warnings and dates in 3 months",
            checks["skill_warning_dates_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_dates_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_dates_report"],
            {"with_warnings": 3, "dated": 3, "months": 3, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_warning_dates_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-warning-dates.md")
        self.assertEqual(candidate["title"], "Write warning dates report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 3 skills with warnings and dates in 3 months",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-warning-dates.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 3 skills with warnings and dates in 3 months", result["detail"]
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning dates", text)
        self.assertIn(
            "6 skills: 6 with dates, 3 with warnings, 3 with dates, 3 months with warning skills.",
            text,
        )
        self.assertIn("Top 20 months by warning skill count.", text)
        self.assertIn("| Month | Skills with warnings | Total skills | Warning share |", text)
        self.assertIn("| `2026-01` | 1 | 2 | 50.0% |", text)
        self.assertIn("| `2026-03` | 1 | 2 | 50.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "warning dates report is up to date (3 skills with warnings and dates)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_dates_report"]["ok"])
        self.assertIn(
            "3 skills with warnings and dates in 3 months listed in .agent/skill-warning-dates.md",
            checks["skill_warning_dates_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_dates_report"],
            {"with_warnings": 3, "dated": 3, "months": 3, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_agent_readme"],
        )

    def test_risk_warnings_report_action(self):
        for index in range(100):
            name = f"risk-warn-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    description=f"Risk warning skill {index}.",
                    risk="low",
                    tags=["web"],
                    tools=[] if index >= 60 else ["claude-code"],
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        warning_written = agent.act(
            {"kind": "write_warning_report", "context": ".agent/skill-warnings.md"},
            {"root": self.root},
        )
        self.assertTrue(warning_written["changed"])
        coverage_written = agent.act(
            {"kind": "write_coverage_report", "context": ".agent/skill-coverage.md"},
            {"root": self.root},
        )
        self.assertTrue(coverage_written["changed"])
        warning_skills_written = agent.act(
            {"kind": "write_warning_skills_report", "context": ".agent/skill-warning-skills.md"},
            {"root": self.root},
        )
        self.assertTrue(warning_skills_written["changed"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_risk_warnings_report"]["ok"])
        self.assertIn(
            "40 skills with warnings in 1 risk levels",
            checks["skill_risk_warnings_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_risk_warnings_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["risk_warnings_report"],
            {"total": 100, "with_warnings": 40, "risks": 1, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual(
            [item["kind"] for item in candidates],
            ["write_risk_warnings_report", "write_clean_sources_report"],
        )
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-risk-warnings.md")
        self.assertEqual(candidate["title"], "Write risk warnings report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 40 skills with warnings in 1 risk levels",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-risk-warnings.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 40 skills with warnings in 1 risk levels", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill risk warnings", text)
        self.assertIn("100 skills: 40 with warnings, 1 risk levels.", text)
        self.assertIn("| Risk | Skills with warnings | Total skills | Warning share |", text)
        self.assertIn("| `low` | 40 | 100 | 40.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "risk warnings report is up to date (40 skills with warnings)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_risk_warnings_report"]["ok"])
        self.assertIn(
            "40 skills with warnings in 1 risk levels listed in .agent/skill-risk-warnings.md",
            checks["skill_risk_warnings_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["risk_warnings_report"],
            {"total": 100, "with_warnings": 40, "risks": 1, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertEqual(kinds, ["write_overview_report", "write_clean_sources_report"])
        self.assertNotIn("write_risk_warnings_report", kinds)

    def test_warning_pairs_report_action(self):
        for index in range(100):
            name = f"warning-pair-{index:03d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    description=f"Warning pair skill {index}.",
                    tags=None,
                    tools=None,
                    date=None,
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        for kind, path in (
            ("write_coverage_report", ".agent/skill-coverage.md"),
            ("write_warning_report", ".agent/skill-warnings.md"),
            ("write_warning_skills_report", ".agent/skill-warning-skills.md"),
            ("write_risk_warnings_report", ".agent/skill-risk-warnings.md"),
        ):
            written = agent.act({"kind": kind, "context": path}, {"root": self.root})
            self.assertTrue(written["changed"], kind)
        overview_written = agent.act(
            {"kind": "write_overview_report", "context": ".agent/overview.md"},
            {"root": self.root},
        )
        self.assertTrue(overview_written["changed"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_pairs_report"]["ok"])
        self.assertIn(
            "100 skills with warnings, 3 warning pairs",
            checks["skill_warning_pairs_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_pairs_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_pairs_report"],
            {"total": 100, "with_warnings": 100, "pairs": 3, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_warning_pairs_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-warning-pairs.md")
        self.assertEqual(candidate["title"], "Write warning pairs report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 100 skills with warnings, 3 warning pairs",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-warning-pairs.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 100 skills with warnings, 3 warning pairs", result["detail"]
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning pairs", text)
        self.assertIn("100 skills: 100 with warnings, 3 warning pairs.", text)
        self.assertIn("Top 20 warning pairs by skill count.", text)
        self.assertIn("| Warning pair | Skills | Share of warning skills |", text)
        self.assertIn("| `missing date_added + missing tags` | 100 | 100.0% |", text)
        self.assertIn("| `missing date_added + missing tools` | 100 | 100.0% |", text)
        self.assertIn("| `missing tags + missing tools` | 100 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "warning pairs report is up to date (3 warning pairs)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_pairs_report"]["ok"])
        self.assertIn(
            "100 skills with warnings, 3 warning pairs listed in .agent/skill-warning-pairs.md",
            checks["skill_warning_pairs_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_pairs_report"],
            {"total": 100, "with_warnings": 100, "pairs": 3, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_overview_report"],
        )

    def test_clean_sources_report_action(self):
        for index in range(100):
            name = f"clean-source-{index:03d}"
            text = skill_text(
                name,
                description=f"Clean source skill {index}.",
                tags=None if index >= 60 else ["web"],
                tools=None if index >= 60 else ["claude-code"],
                date=None if index >= 60 else "2026-03-06",
                risk=None if index >= 60 else "low",
            ).replace(
                "source: community",
                "source: clean-source" if index < 60 else "source: warn-source",
            )
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_clean_sources_report"]["ok"])
        self.assertIn(
            "60 clean skills in 1 sources",
            checks["skill_clean_sources_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_clean_sources_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["clean_sources_report"],
            {"total": 100, "clean": 60, "clean_sourced": 60, "sources": 1, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        candidate = next(
            item for item in candidates if item["kind"] == "write_clean_sources_report"
        )
        self.assertEqual(candidate["context"], ".agent/skill-clean-sources.md")
        self.assertEqual(candidate["title"], "Write clean sources report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 60 clean skills in 1 sources", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-clean-sources.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 60 clean skills in 1 sources", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill clean sources", text)
        self.assertIn("100 skills: 60 clean, 60 clean with a source, 1 sources with clean skills.", text)
        self.assertIn("Top 20 sources by clean skill count.", text)
        self.assertIn("| Source | Clean | Total skills | Clean share |", text)
        self.assertIn("| `clean-source` | 60 | 60 | 100.0% |", text)
        self.assertNotIn("warn-source", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("clean sources report is up to date (1 sources)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_clean_sources_report"]["ok"])
        self.assertIn(
            "60 clean skills in 1 sources listed in .agent/skill-clean-sources.md",
            checks["skill_clean_sources_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["clean_sources_report"],
            {"total": 100, "clean": 60, "clean_sourced": 60, "sources": 1, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_clean_sources_report", kinds)

    def test_tool_pairs_report_action(self):
        for index in range(100):
            name = f"tool-pair-{index:03d}"
            if index < 40:
                tools = ["claude-code", "cursor"]
            elif index < 70:
                tools = ["claude-code", "cursor", "codex"]
            else:
                tools = ["claude-code", "cursor", "gemini"]
            text = skill_text(
                name,
                description=f"Tool pair skill {index}.",
                tags=["web"],
                tools=tools,
            ).replace("source: community\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        coverage_written = agent.act(
            {"kind": "write_coverage_report", "context": ".agent/skill-coverage.md"},
            {"root": self.root},
        )
        self.assertTrue(coverage_written["changed"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_tool_pairs_report"]["ok"])
        self.assertIn(
            "100 skills with tools, 5 tool pairs",
            checks["skill_tool_pairs_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_tool_pairs_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["tool_pairs_report"],
            {"total": 100, "tooled": 100, "pairs": 5, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual(
            [item["kind"] for item in candidates],
            ["write_tool_pairs_report", "write_clean_tool_pairs_report"],
        )
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-tool-pairs.md")
        self.assertEqual(candidate["title"], "Write tool pairs report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 skills with tools, 5 tool pairs", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-tool-pairs.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 skills with tools, 5 tool pairs", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill tool pairs", text)
        self.assertIn("100 skills: 100 with tools, 5 tool pairs.", text)
        self.assertIn("Top 20 tool pairs by skill count.", text)
        self.assertIn("| Tool pair | Skills | Share of tooled skills |", text)
        self.assertIn("| `claude-code + cursor` | 100 | 100.0% |", text)
        self.assertIn("| `claude-code + codex` | 30 | 30.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("tool pairs report is up to date (5 tool pairs)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_tool_pairs_report"]["ok"])
        self.assertIn(
            "100 skills with tools, 5 tool pairs listed in .agent/skill-tool-pairs.md",
            checks["skill_tool_pairs_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["tool_pairs_report"],
            {"total": 100, "tooled": 100, "pairs": 5, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_tool_pairs_report", kinds)

    def test_tag_pairs_report_action(self):
        for index in range(100):
            name = f"tag-pair-{index:03d}"
            if index < 40:
                tags = ["web", "api"]
            elif index < 70:
                tags = ["web", "api", "tools"]
            else:
                tags = ["web", "api", "seo"]
            text = skill_text(
                name,
                description=f"Tag pair skill {index}.",
                tags=tags,
                tools=["claude-code"],
            ).replace("source: community\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        coverage_written = agent.act(
            {"kind": "write_coverage_report", "context": ".agent/skill-coverage.md"},
            {"root": self.root},
        )
        self.assertTrue(coverage_written["changed"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_tag_pairs_report"]["ok"])
        self.assertIn(
            "100 skills with tags, 5 tag pairs",
            checks["skill_tag_pairs_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_tag_pairs_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["tag_pairs_report"],
            {"total": 100, "tagged": 100, "pairs": 5, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual(
            [item["kind"] for item in candidates],
            ["write_tag_pairs_report", "write_clean_tag_pairs_report"],
        )
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-tag-pairs.md")
        self.assertEqual(candidate["title"], "Write tag pairs report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 skills with tags, 5 tag pairs", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-tag-pairs.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 skills with tags, 5 tag pairs", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill tag pairs", text)
        self.assertIn("100 skills: 100 with tags, 5 tag pairs.", text)
        self.assertIn("Top 20 tag pairs by skill count.", text)
        self.assertIn("| Tag pair | Skills | Share of tagged skills |", text)
        self.assertIn("| `api + web` | 100 | 100.0% |", text)
        self.assertIn("| `api + seo` | 30 | 30.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("tag pairs report is up to date (5 tag pairs)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_tag_pairs_report"]["ok"])
        self.assertIn(
            "100 skills with tags, 5 tag pairs listed in .agent/skill-tag-pairs.md",
            checks["skill_tag_pairs_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["tag_pairs_report"],
            {"total": 100, "tagged": 100, "pairs": 5, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_tag_pairs_report", kinds)

    def test_clean_tags_report_action(self):
        for index in range(100):
            name = f"clean-tag-{index:03d}"
            tag = f"tag-{index % 10:02d}"
            text = skill_text(
                name,
                description=f"Clean tag skill {index}.",
                tags=[tag],
                tools=["claude-code"],
            ).replace("source: community\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        for kind, path in (
            ("write_coverage_report", ".agent/skill-coverage.md"),
            ("write_tag_report", ".agent/skill-tags.md"),
        ):
            written = agent.act({"kind": kind, "context": path}, {"root": self.root})
            self.assertTrue(written["changed"], kind)
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_clean_tags_report"]["ok"])
        self.assertIn("100 clean skills in 10 tags", checks["skill_clean_tags_report"]["detail"])
        self.assertIn("missing or old", checks["skill_clean_tags_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["clean_tags_report"],
            {"total": 100, "clean": 100, "clean_tagged": 100, "tags": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_clean_tags_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-clean-tags.md")
        self.assertEqual(candidate["title"], "Write clean tags report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 clean skills in 10 tags", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-clean-tags.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 clean skills in 10 tags", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill clean tags", text)
        self.assertIn("100 skills: 100 clean, 100 clean with tags, 10 tags with clean skills.", text)
        self.assertIn("Top 20 tags by clean skill count.", text)
        self.assertIn("| Tag | Clean | Total skills | Clean share |", text)
        self.assertIn("| `tag-00` | 10 | 10 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("clean tags report is up to date (10 tags)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_clean_tags_report"]["ok"])
        self.assertIn(
            "100 clean skills in 10 tags listed in .agent/skill-clean-tags.md",
            checks["skill_clean_tags_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["clean_tags_report"],
            {"total": 100, "clean": 100, "clean_tagged": 100, "tags": 10, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_clean_tags_report", kinds)

    def test_clean_authors_report_action(self):
        for index in range(100):
            name = f"clean-author-{index:03d}"
            author = f"author-{index % 10:02d}"
            text = skill_text(
                name,
                description=f"Clean author skill {index}.",
                tags=["web"],
                tools=["claude-code"],
                author=author,
            ).replace("source: community\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        for kind, path in (
            ("write_coverage_report", ".agent/skill-coverage.md"),
            ("write_source_report", ".agent/skill-sources.md"),
        ):
            written = agent.act({"kind": kind, "context": path}, {"root": self.root})
            self.assertTrue(written["changed"], kind)
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_clean_authors_report"]["ok"])
        self.assertIn(
            "100 clean skills in 10 authors",
            checks["skill_clean_authors_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_clean_authors_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["clean_authors_report"],
            {"total": 100, "clean": 100, "clean_authored": 100, "authors": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_clean_authors_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-clean-authors.md")
        self.assertEqual(candidate["title"], "Write clean authors report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 clean skills in 10 authors", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-clean-authors.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 clean skills in 10 authors", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill clean authors", text)
        self.assertIn("100 skills: 100 clean, 100 clean with authors, 10 authors with clean skills.", text)
        self.assertIn("Top 20 authors by clean skill count.", text)
        self.assertIn("| Author | Clean | Total skills | Clean share |", text)
        self.assertIn("| `author-00` | 10 | 10 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("clean authors report is up to date (10 authors)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_clean_authors_report"]["ok"])
        self.assertIn(
            "100 clean skills in 10 authors listed in .agent/skill-clean-authors.md",
            checks["skill_clean_authors_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["clean_authors_report"],
            {"total": 100, "clean": 100, "clean_authored": 100, "authors": 10, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_clean_authors_report", kinds)

    def test_clean_tool_pairs_report_action(self):
        tool_pairs = [
            ["tool-a", "tool-b"],
            ["tool-a", "tool-c"],
            ["tool-b", "tool-c"],
        ]
        for index in range(100):
            name = f"clean-pair-{index:03d}"
            tools = tool_pairs[index % len(tool_pairs)]
            text = skill_text(
                name,
                description=f"Clean pair skill {index}.",
                tags=["web"],
                tools=tools,
            ).replace("source: community\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        for kind, path in (
            ("write_coverage_report", ".agent/skill-coverage.md"),
            ("write_tool_pairs_report", ".agent/skill-tool-pairs.md"),
        ):
            written = agent.act({"kind": kind, "context": path}, {"root": self.root})
            self.assertTrue(written["changed"], kind)
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_clean_tool_pairs_report"]["ok"])
        self.assertIn(
            "100 clean skills with tools, 3 clean tool pairs",
            checks["skill_clean_tool_pairs_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_clean_tool_pairs_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["clean_tool_pairs_report"],
            {"total": 100, "clean": 100, "clean_tooled": 100, "pairs": 3, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_clean_tool_pairs_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-clean-tool-pairs.md")
        self.assertEqual(candidate["title"], "Write clean tool pairs report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 clean skills with tools, 3 clean tool pairs", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-clean-tool-pairs.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 clean skills with tools, 3 clean tool pairs", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill clean tool pairs", text)
        self.assertIn("100 skills: 100 clean, 100 clean with tools, 3 clean tool pairs.", text)
        self.assertIn("Top 20 tool pairs by clean skill count.", text)
        self.assertIn("| Tool pair | Clean skills | Share of clean tooled skills |", text)
        self.assertIn("| `tool-a + tool-b` | 34 | 34.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("clean tool pairs report is up to date (3 pairs)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_clean_tool_pairs_report"]["ok"])
        self.assertIn(
            "100 clean skills with tools, 3 clean tool pairs listed in .agent/skill-clean-tool-pairs.md",
            checks["skill_clean_tool_pairs_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["clean_tool_pairs_report"],
            {"total": 100, "clean": 100, "clean_tooled": 100, "pairs": 3, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_clean_tool_pairs_report", kinds)

    def test_clean_tag_pairs_report_action(self):
        tag_pairs = [
            ["web", "api"],
            ["web", "tools"],
            ["api", "tools"],
        ]
        for index in range(100):
            name = f"clean-tag-pair-{index:03d}"
            tags = tag_pairs[index % len(tag_pairs)]
            text = skill_text(
                name,
                description=f"Clean tag pair skill {index}.",
                tags=tags,
                tools=["claude-code"],
            ).replace("source: community\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        for kind, path in (
            ("write_coverage_report", ".agent/skill-coverage.md"),
            ("write_tag_pairs_report", ".agent/skill-tag-pairs.md"),
        ):
            written = agent.act({"kind": kind, "context": path}, {"root": self.root})
            self.assertTrue(written["changed"], kind)
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_clean_tag_pairs_report"]["ok"])
        self.assertIn(
            "100 clean skills with tags, 3 clean tag pairs",
            checks["skill_clean_tag_pairs_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_clean_tag_pairs_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["clean_tag_pairs_report"],
            {"total": 100, "clean": 100, "clean_tagged": 100, "pairs": 3, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_clean_tag_pairs_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-clean-tag-pairs.md")
        self.assertEqual(candidate["title"], "Write clean tag pairs report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 clean skills with tags, 3 clean tag pairs", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-clean-tag-pairs.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 clean skills with tags, 3 clean tag pairs", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill clean tag pairs", text)
        self.assertIn("100 skills: 100 clean, 100 clean with tags, 3 clean tag pairs.", text)
        self.assertIn("Top 20 tag pairs by clean skill count.", text)
        self.assertIn("| Tag pair | Clean skills | Share of clean tagged skills |", text)
        self.assertIn("| `api + web` | 34 | 34.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("clean tag pairs report is up to date (3 pairs)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_clean_tag_pairs_report"]["ok"])
        self.assertIn(
            "100 clean skills with tags, 3 clean tag pairs listed in .agent/skill-clean-tag-pairs.md",
            checks["skill_clean_tag_pairs_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["clean_tag_pairs_report"],
            {"total": 100, "clean": 100, "clean_tagged": 100, "pairs": 3, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_clean_tag_pairs_report", kinds)

    def test_warning_tag_pairs_report_action(self):
        tag_pairs = [
            ["web", "api"],
            ["web", "tools"],
            ["api", "tools"],
        ]
        for index in range(100):
            name = f"warning-tag-pair-{index:03d}"
            tags = tag_pairs[index % len(tag_pairs)]
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    description=f"Warning tag pair skill {index}.",
                    tags=tags,
                    tools=None,
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_tag_pairs_report"]["ok"])
        self.assertIn(
            "100 warning skills with tags, 3 warning tag pairs",
            checks["skill_warning_tag_pairs_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_tag_pairs_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_tag_pairs_report"],
            {"total": 100, "with_warnings": 100, "warning_tagged": 100, "pairs": 3, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("write_warning_tag_pairs_report", kinds)
        candidate = next(item for item in candidates if item["kind"] == "write_warning_tag_pairs_report")
        self.assertEqual(candidate["context"], ".agent/skill-warning-tag-pairs.md")
        self.assertEqual(candidate["title"], "Write warning tag pairs report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 100 warning skills with tags, 3 warning tag pairs",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-warning-tag-pairs.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 100 warning skills with tags, 3 warning tag pairs",
            result["detail"],
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning tag pairs", text)
        self.assertIn(
            "100 skills: 100 with warnings, 100 warning skills with tags, 3 warning tag pairs.",
            text,
        )
        self.assertIn("Top 20 tag pairs by warning skill count.", text)
        self.assertIn("| Tag pair | Warning skills | Share of warning tagged skills |", text)
        self.assertIn("| `api + web` | 34 | 34.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("warning tag pairs report is up to date (3 pairs)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_tag_pairs_report"]["ok"])
        self.assertIn(
            "100 warning skills with tags, 3 warning tag pairs listed in .agent/skill-warning-tag-pairs.md",
            checks["skill_warning_tag_pairs_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_tag_pairs_report"],
            {"total": 100, "with_warnings": 100, "warning_tagged": 100, "pairs": 3, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_warning_tag_pairs_report", kinds)

    def test_warning_tool_pairs_report_action(self):
        tool_pairs = [
            ["claude-code", "cursor"],
            ["claude-code", "codex"],
            ["cursor", "codex"],
        ]
        for index in range(100):
            name = f"warning-tool-pair-{index:03d}"
            tools = tool_pairs[index % len(tool_pairs)]
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    description=f"Warning tool pair skill {index}.",
                    date=None,
                    tags=["web"],
                    tools=tools,
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_tool_pairs_report"]["ok"])
        self.assertIn(
            "100 warning skills with tools, 3 warning tool pairs",
            checks["skill_warning_tool_pairs_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_tool_pairs_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_tool_pairs_report"],
            {"total": 100, "with_warnings": 100, "warning_tooled": 100, "pairs": 3, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("write_warning_tool_pairs_report", kinds)
        candidate = next(item for item in candidates if item["kind"] == "write_warning_tool_pairs_report")
        self.assertEqual(candidate["context"], ".agent/skill-warning-tool-pairs.md")
        self.assertEqual(candidate["title"], "Write warning tool pairs report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 100 warning skills with tools, 3 warning tool pairs",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-warning-tool-pairs.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 100 warning skills with tools, 3 warning tool pairs",
            result["detail"],
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning tool pairs", text)
        self.assertIn(
            "100 skills: 100 with warnings, 100 warning skills with tools, 3 warning tool pairs.",
            text,
        )
        self.assertIn("Top 20 tool pairs by warning skill count.", text)
        self.assertIn("| Tool pair | Warning skills | Share of warning tooled skills |", text)
        self.assertIn("| `claude-code + cursor` | 34 | 34.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("warning tool pairs report is up to date (3 pairs)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_tool_pairs_report"]["ok"])
        self.assertIn(
            "100 warning skills with tools, 3 warning tool pairs listed in .agent/skill-warning-tool-pairs.md",
            checks["skill_warning_tool_pairs_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_tool_pairs_report"],
            {"total": 100, "with_warnings": 100, "warning_tooled": 100, "pairs": 3, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_warning_tool_pairs_report", kinds)

    def test_risky_warning_skills_report_action(self):
        for index in range(100):
            name = f"risky-warning-{index:03d}"
            risk = "critical" if index % 3 == 0 else "high"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    description=f"Risky warning skill {index}.",
                    risk=risk,
                    date=None,
                    tags=["web"],
                    tools=["claude-code"],
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_risky_warning_skills_report"]["ok"])
        self.assertIn(
            "100 high or critical skills with warnings",
            checks["skill_risky_warning_skills_report"]["detail"],
        )
        self.assertIn(
            "missing or old", checks["skill_risky_warning_skills_report"]["detail"]
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_skills_report"],
            {"total": 100, "risky": 100, "risky_warning": 100, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("write_risky_warning_skills_report", kinds)
        candidate = next(
            item for item in candidates if item["kind"] == "write_risky_warning_skills_report"
        )
        self.assertEqual(candidate["context"], ".agent/skill-risky-warning-skills.md")
        self.assertEqual(candidate["title"], "Write risk warning skills report")
        self.assertIn(
            "100 high or critical skills with warnings",
            candidate["reason"],
        )
        self.assertEqual(
            candidate["expected"],
            ".agent/skill-risky-warning-skills.md lists high and critical risk skills by warning count",
        )
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 100 high or critical skills with warnings to .agent/skill-risky-warning-skills.md",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-risky-warning-skills.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 100 high or critical skills with warnings to .agent/skill-risky-warning-skills.md",
            result["detail"],
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill risk warning skills", text)
        self.assertIn(
            "100 skills: 100 high or critical, 100 with warnings.", text
        )
        self.assertIn("Top 20 high or critical risk skills by warning count.", text)
        self.assertIn("| Skill | Risk | Warnings | Description |", text)
        self.assertIn(
            "| `risky-warning-000` | critical | 1 | Risky warning skill 0. |", text
        )
        self.assertIn("| `risky-warning-019` | high | 1 |", text)
        self.assertNotIn("risky-warning-020", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "risk warning skills report is up to date (100 skills)", again["detail"]
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_risky_warning_skills_report"]["ok"])
        self.assertIn(
            "100 high or critical skills with warnings listed in .agent/skill-risky-warning-skills.md",
            checks["skill_risky_warning_skills_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_skills_report"],
            {"total": 100, "risky": 100, "risky_warning": 100, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_risky_warning_skills_report", kinds)

    def test_risky_warning_sources_report_action(self):
        for source_index in range(10):
            source = f"source-{source_index}"
            for index in range(10):
                name = f"risky-src-{source_index:02d}-{index:02d}"
                write_skill(
                    self.root,
                    name,
                    skill_text(
                        name,
                        description=f"Risky source skill {source_index}-{index}.",
                        risk="critical" if index % 2 == 0 else "high",
                        date=None,
                        tags=["web"],
                        tools=["claude-code"],
                    ).replace("source: community\n", f"source: {source}\n"),
                )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_risky_warning_sources_report"]["ok"])
        self.assertIn(
            "100 high or critical skills with warnings and sources in 10 sources",
            checks["skill_risky_warning_sources_report"]["detail"],
        )
        self.assertIn(
            "missing or old", checks["skill_risky_warning_sources_report"]["detail"]
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_sources_report"],
            {"risky_warning": 100, "sourced": 100, "sources": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("write_risky_warning_sources_report", kinds)
        candidate = next(
            item for item in candidates if item["kind"] == "write_risky_warning_sources_report"
        )
        self.assertEqual(candidate["context"], ".agent/skill-risky-warning-sources.md")
        self.assertEqual(candidate["title"], "Write risky warning sources report")
        self.assertIn(
            "10 sources with high or critical skills with warnings",
            candidate["reason"],
        )
        self.assertEqual(
            candidate["expected"],
            ".agent/skill-risky-warning-sources.md lists high or critical skills with warnings by skill source",
        )
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 100 high or critical skills with warnings and sources in 10 sources to .agent/skill-risky-warning-sources.md",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-risky-warning-sources.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 100 high or critical skills with warnings and sources in 10 sources to .agent/skill-risky-warning-sources.md",
            result["detail"],
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill risky warning sources", text)
        self.assertIn(
            "100 skills: 100 with a source, 100 high or critical with warnings, 100 with a source, 10 sources with high or critical warning skills.",
            text,
        )
        self.assertIn("Top 20 sources by high or critical warning skill count.", text)
        self.assertIn("| Source | High or critical with warnings | Total skills | Risky warning share |", text)
        self.assertIn("| `source-0` | 10 | 10 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "risky warning sources report is up to date (10 sources)", again["detail"]
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_risky_warning_sources_report"]["ok"])
        self.assertIn(
            "100 high or critical skills with warnings and sources in 10 sources listed in .agent/skill-risky-warning-sources.md",
            checks["skill_risky_warning_sources_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_sources_report"],
            {"risky_warning": 100, "sourced": 100, "sources": 10, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_risky_warning_sources_report", kinds)

    def test_risky_warning_authors_report_action(self):
        for author_index in range(10):
            author = f"author-{author_index}"
            for index in range(10):
                name = f"risky-auth-{author_index:02d}-{index:02d}"
                write_skill(
                    self.root,
                    name,
                    skill_text(
                        name,
                        description=f"Risky author skill {author_index}-{index}.",
                        risk="critical" if index % 2 == 0 else "high",
                        date=None,
                        tags=["web"],
                        tools=["claude-code"],
                        author=author,
                    ),
                )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_risky_warning_authors_report"]["ok"])
        self.assertIn(
            "100 high or critical skills with warnings and authors in 10 authors",
            checks["skill_risky_warning_authors_report"]["detail"],
        )
        self.assertIn(
            "missing or old", checks["skill_risky_warning_authors_report"]["detail"]
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_authors_report"],
            {"risky_warning": 100, "authored": 100, "authors": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("write_risky_warning_authors_report", kinds)
        candidate = next(
            item for item in candidates if item["kind"] == "write_risky_warning_authors_report"
        )
        self.assertEqual(candidate["context"], ".agent/skill-risky-warning-authors.md")
        self.assertEqual(candidate["title"], "Write risky warning authors report")
        self.assertIn(
            "10 authors with high or critical skills with warnings",
            candidate["reason"],
        )
        self.assertEqual(
            candidate["expected"],
            ".agent/skill-risky-warning-authors.md lists high or critical skills with warnings by skill author",
        )
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 100 high or critical skills with warnings and authors in 10 authors to .agent/skill-risky-warning-authors.md",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-risky-warning-authors.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 100 high or critical skills with warnings and authors in 10 authors to .agent/skill-risky-warning-authors.md",
            result["detail"],
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill risky warning authors", text)
        self.assertIn(
            "100 skills: 100 with an author, 100 high or critical with warnings, 100 with an author, 10 authors with high or critical warning skills.",
            text,
        )
        self.assertIn("Top 20 authors by high or critical warning skill count.", text)
        self.assertIn("| Author | High or critical with warnings | Total skills | Risky warning share |", text)
        self.assertIn("| `author-0` | 10 | 10 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "risky warning authors report is up to date (10 authors)", again["detail"]
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_risky_warning_authors_report"]["ok"])
        self.assertIn(
            "100 high or critical skills with warnings and authors in 10 authors listed in .agent/skill-risky-warning-authors.md",
            checks["skill_risky_warning_authors_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_authors_report"],
            {"risky_warning": 100, "authored": 100, "authors": 10, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_risky_warning_authors_report", kinds)

    def test_risky_warning_dates_report_action(self):
        months = ("2026-03", "2026-04", "2026-05")
        for month in months:
            for index in range(4):
                name = f"risky-date-{month[-2:]}-{index:02d}"
                write_skill(
                    self.root,
                    name,
                    skill_text(
                        name,
                        description=f"Risky dated skill {month}-{index}.",
                        risk="critical" if index % 2 == 0 else "high",
                        date=f"{month}-06",
                        tags=None,
                        tools=["claude-code"],
                        author="alice",
                    ),
                )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n12 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_risky_warning_dates_report"]["ok"])
        self.assertIn(
            "12 high or critical skills with warnings and dates in 3 months",
            checks["skill_risky_warning_dates_report"]["detail"],
        )
        self.assertIn(
            "missing or old", checks["skill_risky_warning_dates_report"]["detail"]
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_dates_report"],
            {"risky_warning": 12, "dated": 12, "months": 3, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("write_risky_warning_dates_report", kinds)
        candidate = next(
            item for item in candidates if item["kind"] == "write_risky_warning_dates_report"
        )
        self.assertEqual(candidate["context"], ".agent/skill-risky-warning-dates.md")
        self.assertEqual(candidate["title"], "Write risky warning dates report")
        self.assertIn(
            "3 months with high or critical skills with warnings",
            candidate["reason"],
        )
        self.assertEqual(
            candidate["expected"],
            ".agent/skill-risky-warning-dates.md lists high or critical skills with warnings by skill date month",
        )
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 12 high or critical skills with warnings and dates in 3 months to .agent/skill-risky-warning-dates.md",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-risky-warning-dates.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 12 high or critical skills with warnings and dates in 3 months to .agent/skill-risky-warning-dates.md",
            result["detail"],
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill risky warning dates", text)
        self.assertIn(
            "12 skills: 12 with dates, 12 high or critical with warnings, 12 with dates, 3 months with high or critical warning skills.",
            text,
        )
        self.assertIn("Top 20 months by high or critical warning skill count.", text)
        self.assertIn("| Month | High or critical with warnings | Total skills | Risky warning share |", text)
        self.assertIn("| `2026-03` | 4 | 4 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "risky warning dates report is up to date (3 months)", again["detail"]
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_risky_warning_dates_report"]["ok"])
        self.assertIn(
            "12 high or critical skills with warnings and dates in 3 months listed in .agent/skill-risky-warning-dates.md",
            checks["skill_risky_warning_dates_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["risky_warning_dates_report"],
            {"risky_warning": 12, "dated": 12, "months": 3, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_risky_warning_dates_report", kinds)

    def test_clean_dates_report_action(self):
        dates = ["2026-03-06", "2026-04-06", "2026-05-06"]
        for index in range(100):
            name = f"clean-date-{index:03d}"
            date = dates[index % len(dates)]
            text = skill_text(
                name,
                description=f"Clean date skill {index}.",
                date=date,
                tags=["web"],
                tools=["claude-code"],
            ).replace("source: community\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        for kind, path in (
            ("write_coverage_report", ".agent/skill-coverage.md"),
            ("write_date_report", ".agent/skill-dates.md"),
        ):
            written = agent.act({"kind": kind, "context": path}, {"root": self.root})
            self.assertTrue(written["changed"], kind)
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_clean_dates_report"]["ok"])
        self.assertIn(
            "100 clean skills in 3 months",
            checks["skill_clean_dates_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_clean_dates_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["clean_dates_report"],
            {"total": 100, "clean": 100, "clean_dated": 100, "months": 3, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_clean_dates_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-clean-dates.md")
        self.assertEqual(candidate["title"], "Write clean dates report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 clean skills in 3 months", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-clean-dates.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 clean skills in 3 months", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill clean dates", text)
        self.assertIn("100 skills: 100 clean, 100 clean with dates, 3 months with clean skills.", text)
        self.assertIn("Top 20 months by clean skill count.", text)
        self.assertIn("| Month | Clean | Total skills | Clean share |", text)
        self.assertIn("| `2026-03` | 34 | 34 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("clean dates report is up to date (3 months)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_clean_dates_report"]["ok"])
        self.assertIn(
            "100 clean skills in 3 months listed in .agent/skill-clean-dates.md",
            checks["skill_clean_dates_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["clean_dates_report"],
            {"total": 100, "clean": 100, "clean_dated": 100, "months": 3, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_clean_dates_report", kinds)

    def test_clean_sizes_report_action(self):
        for index in range(100):
            name = f"clean-size-{index:03d}"
            extra = "# " + ("a" * 2000) if index >= 60 else ""
            text = skill_text(
                name,
                description=f"Clean size skill {index}.",
                tags=["web"],
                tools=["claude-code"],
                extra=extra,
            ).replace("source: community\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        for kind, path in (
            ("write_coverage_report", ".agent/skill-coverage.md"),
            ("write_size_report", ".agent/skill-sizes.md"),
        ):
            written = agent.act({"kind": kind, "context": path}, {"root": self.root})
            self.assertTrue(written["changed"], kind)
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_clean_sizes_report"]["ok"])
        self.assertIn(
            "100 clean readable files in 2 size groups",
            checks["skill_clean_sizes_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_clean_sizes_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["clean_sizes_report"],
            {"total": 100, "clean": 100, "clean_sized": 100, "buckets": 2, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_clean_sizes_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-clean-sizes.md")
        self.assertEqual(candidate["title"], "Write clean sizes report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 clean readable files in 2 size groups", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-clean-sizes.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 clean readable files in 2 size groups", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill clean sizes", text)
        self.assertIn("100 skills: 100 clean, 100 clean readable files, 2 size groups.", text)
        self.assertIn("Top 20 size groups by clean skill count.", text)
        self.assertIn("| Size | Clean | Total skills | Clean share |", text)
        self.assertIn("| `under 1 KB` | 60 | 60 | 100.0% |", text)
        self.assertIn("| `1-4 KB` | 40 | 40 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("clean sizes report is up to date (2 groups)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_clean_sizes_report"]["ok"])
        self.assertIn(
            "100 clean readable files in 2 size groups listed in .agent/skill-clean-sizes.md",
            checks["skill_clean_sizes_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["clean_sizes_report"],
            {"total": 100, "clean": 100, "clean_sized": 100, "buckets": 2, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_clean_sizes_report", kinds)

    def test_clean_description_lengths_report_action(self):
        for index in range(100):
            name = f"clean-desc-{index:03d}"
            if index < 60:
                description = f"Tiny job {index}."
            else:
                description = f"Long description {index} " + ("x" * 70)
            text = skill_text(
                name,
                description=description,
                tags=["web"],
                tools=["claude-code"],
            ).replace("source: community\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        written = agent.act(
            {"kind": "write_coverage_report", "context": ".agent/skill-coverage.md"},
            {"root": self.root},
        )
        self.assertTrue(written["changed"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_clean_description_lengths_report"]["ok"])
        self.assertIn(
            "100 clean skills with descriptions in 2 length groups",
            checks["skill_clean_description_lengths_report"]["detail"],
        )
        self.assertIn(
            "missing or old",
            checks["skill_clean_description_lengths_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["clean_description_lengths_report"],
            {"total": 100, "clean": 100, "clean_described": 100, "groups": 2, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual(
            [item["kind"] for item in candidates],
            ["write_clean_description_lengths_report"],
        )
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-clean-description-lengths.md")
        self.assertEqual(candidate["title"], "Write clean description lengths report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 100 clean skills with descriptions in 2 length groups",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-clean-description-lengths.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 100 clean skills with descriptions in 2 length groups",
            result["detail"],
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill clean description lengths", text)
        self.assertIn(
            "100 skills: 100 clean, 100 clean with descriptions, 2 description length groups.",
            text,
        )
        self.assertIn("Top 20 description length groups by clean skill count.", text)
        self.assertIn("| Length | Clean | Total skills | Clean share |", text)
        self.assertIn("| Under 30 chars | 60 | 60 | 100.0% |", text)
        self.assertIn("| 80-159 chars | 40 | 40 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("clean description lengths report is up to date (2 groups)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_clean_description_lengths_report"]["ok"])
        self.assertIn(
            "100 clean skills with descriptions in 2 length groups listed in .agent/skill-clean-description-lengths.md",
            checks["skill_clean_description_lengths_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["clean_description_lengths_report"],
            {"total": 100, "clean": 100, "clean_described": 100, "groups": 2, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_clean_description_lengths_report", kinds)

    def test_size_risk_report_action(self):
        for index in range(100):
            name = f"size-risk-{index:03d}"
            risk = "high" if index < 60 else "critical"
            extra = "" if index < 60 else "# " + ("a" * 2000)
            write_skill(
                self.root,
                name,
                skill_text(name, risk=risk, tags=["web"], tools=["claude-code"], extra=extra),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_size_risks_report"]["ok"])
        self.assertIn(
            "100 high or critical readable files in 2 size groups",
            checks["skill_size_risks_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_size_risks_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["size_risks_report"],
            {"total": 100, "sized": 100, "risky": 100, "groups": 2, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("write_size_risk_report", kinds)
        candidate = next(item for item in candidates if item["kind"] == "write_size_risk_report")
        self.assertEqual(candidate["context"], ".agent/skill-size-risks.md")
        self.assertEqual(candidate["title"], "Write size risk report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 100 high or critical readable files in 2 size groups",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-size-risks.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 100 high or critical readable files in 2 size groups",
            result["detail"],
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill size risks", text)
        self.assertIn(
            "100 skills: 100 readable files, 100 high or critical skills, 2 size groups with high or critical skills.",
            text,
        )
        self.assertIn("Top 20 size groups by high or critical count.", text)
        self.assertIn("| Size | High or critical | Total skills | Risk share |", text)
        self.assertIn("| `under 1 KB` | 60 | 60 | 100.0% |", text)
        self.assertIn("| `1-4 KB` | 40 | 40 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("size risk report is up to date (2 groups)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_size_risks_report"]["ok"])
        self.assertIn(
            "100 high or critical readable files in 2 size groups listed in .agent/skill-size-risks.md",
            checks["skill_size_risks_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["size_risks_report"],
            {"total": 100, "sized": 100, "risky": 100, "groups": 2, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_size_risk_report", kinds)

    def test_warning_sizes_report_action(self):
        for index in range(100):
            name = f"warning-size-{index:03d}"
            extra = "" if index < 60 else "# " + ("a" * 2000)
            write_skill(
                self.root,
                name,
                skill_text(name, tags=None, tools=None, extra=extra),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_sizes_report"]["ok"])
        self.assertIn(
            "100 warning readable files in 2 size groups",
            checks["skill_warning_sizes_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_sizes_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_sizes_report"],
            {"total": 100, "with_warnings": 100, "warning_sized": 100, "buckets": 2, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("write_warning_sizes_report", kinds)
        candidate = next(item for item in candidates if item["kind"] == "write_warning_sizes_report")
        self.assertEqual(candidate["context"], ".agent/skill-warning-sizes.md")
        self.assertEqual(candidate["title"], "Write warning sizes report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 100 warning readable files in 2 size groups",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-warning-sizes.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 100 warning readable files in 2 size groups",
            result["detail"],
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning sizes", text)
        self.assertIn(
            "100 skills: 100 with warnings, 100 warning readable files, 2 size groups.",
            text,
        )
        self.assertIn("Top 20 size groups by warning skill count.", text)
        self.assertIn("| Size | With warnings | Total skills | Warning share |", text)
        self.assertIn("| `under 1 KB` | 60 | 60 | 100.0% |", text)
        self.assertIn("| `1-4 KB` | 40 | 40 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("warning sizes report is up to date (2 groups)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_sizes_report"]["ok"])
        self.assertIn(
            "100 warning readable files in 2 size groups listed in .agent/skill-warning-sizes.md",
            checks["skill_warning_sizes_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_sizes_report"],
            {"total": 100, "with_warnings": 100, "warning_sized": 100, "buckets": 2, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_warning_sizes_report", kinds)

    def test_warning_description_lengths_report_action(self):
        for index in range(100):
            name = f"warning-desc-{index:03d}"
            description = "Does a test job." if index < 60 else "Long description " + ("x" * 70)
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    description=description,
                    tags=None,
                    tools=None,
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_description_lengths_report"]["ok"])
        self.assertIn(
            "100 warning skills with descriptions in 2 length groups",
            checks["skill_warning_description_lengths_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_description_lengths_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_description_lengths_report"],
            {"total": 100, "with_warnings": 100, "warning_described": 100, "groups": 2, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        kinds = [item["kind"] for item in candidates]
        self.assertIn("write_warning_description_lengths_report", kinds)
        candidate = next(item for item in candidates if item["kind"] == "write_warning_description_lengths_report")
        self.assertEqual(candidate["context"], ".agent/skill-warning-description-lengths.md")
        self.assertEqual(candidate["title"], "Write warning description lengths report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 100 warning skills with descriptions in 2 length groups",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-warning-description-lengths.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 100 warning skills with descriptions in 2 length groups",
            result["detail"],
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning description lengths", text)
        self.assertIn(
            "100 skills: 100 with warnings, 100 warning skills with descriptions, 2 description length groups.",
            text,
        )
        self.assertIn("Top 20 description length groups by warning skill count.", text)
        self.assertIn("| Length | With warnings | Total skills | Warning share |", text)
        self.assertIn("| Under 30 chars | 60 | 60 | 100.0% |", text)
        self.assertIn("| 80-159 chars | 40 | 40 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("warning description lengths report is up to date (2 groups)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_description_lengths_report"]["ok"])
        self.assertIn(
            "100 warning skills with descriptions in 2 length groups listed in .agent/skill-warning-description-lengths.md",
            checks["skill_warning_description_lengths_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_description_lengths_report"],
            {"total": 100, "with_warnings": 100, "warning_described": 100, "groups": 2, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_warning_description_lengths_report", kinds)

    def test_clean_tools_report_action(self):
        for index in range(100):
            name = f"clean-tool-{index:03d}"
            tool = f"tool-{index % 10:02d}"
            text = skill_text(
                name,
                description=f"Clean tool skill {index}.",
                tags=["web"],
                tools=[tool],
            ).replace("source: community\n", "")
            write_skill(self.root, name, text)
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n100 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        for kind, path in (
            ("write_coverage_report", ".agent/skill-coverage.md"),
            ("write_tool_report", ".agent/skill-tools.md"),
        ):
            written = agent.act({"kind": kind, "context": path}, {"root": self.root})
            self.assertTrue(written["changed"], kind)
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_clean_tools_report"]["ok"])
        self.assertIn("100 clean skills in 10 tools", checks["skill_clean_tools_report"]["detail"])
        self.assertIn("missing or old", checks["skill_clean_tools_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["clean_tools_report"],
            {"total": 100, "clean": 100, "clean_tooled": 100, "tools": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_clean_tools_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-clean-tools.md")
        self.assertEqual(candidate["title"], "Write clean tools report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn("would write 100 clean skills in 10 tools", dry["detail"])
        report_path = os.path.join(self.root, ".agent", "skill-clean-tools.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 100 clean skills in 10 tools", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill clean tools", text)
        self.assertIn("100 skills: 100 clean, 100 clean with tools, 10 tools with clean skills.", text)
        self.assertIn("Top 20 tools by clean skill count.", text)
        self.assertIn("| Tool | Clean | Total skills | Clean share |", text)
        self.assertIn("| `tool-00` | 10 | 10 | 100.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn("clean tools report is up to date (10 tools)", again["detail"])
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_clean_tools_report"]["ok"])
        self.assertIn(
            "100 clean skills in 10 tools listed in .agent/skill-clean-tools.md",
            checks["skill_clean_tools_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["clean_tools_report"],
            {"total": 100, "clean": 100, "clean_tooled": 100, "tools": 10, "report_current": True},
        )
        kinds = [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())]
        self.assertNotIn("write_clean_tools_report", kinds)

    def test_warning_authors_report_action(self):
        for index in range(10):
            name = f"warning-author-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    date=None,
                    author=f"author-{index:02d}",
                    tags=["web"],
                    tools=["claude-code"],
                ),
            )
            clean_name = f"clean-author-skill-{index:02d}"
            write_skill(
                self.root,
                clean_name,
                skill_text(
                    clean_name,
                    author=f"author-{index:02d}",
                    tags=["web"],
                    tools=["claude-code"],
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n20 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.act(
            {"kind": "write_warning_report", "context": ".agent/skill-warnings.md"},
            {"root": self.root},
        )
        agent.act(
            {"kind": "write_source_report", "context": ".agent/skill-sources.md"},
            {"root": self.root},
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_authors_report"]["ok"])
        self.assertIn(
            "10 skills with warnings and authors in 10 authors",
            checks["skill_warning_authors_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_authors_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_authors_report"],
            {"with_warnings": 10, "authored": 10, "authors": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_warning_authors_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-warning-authors.md")
        self.assertEqual(candidate["title"], "Write warning authors report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 10 skills with warnings and authors in 10 authors",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-warning-authors.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 10 skills with warnings and authors in 10 authors", result["detail"]
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning authors", text)
        self.assertIn(
            "20 skills: 20 with an author, 10 with warnings, 10 with an author, 10 authors with warnings.",
            text,
        )
        self.assertIn("Top 20 authors by warning skill count.", text)
        self.assertIn("| Author | Skills with warnings | Total skills | Warning share |", text)
        self.assertIn("| `author-00` | 1 | 2 | 50.0% |", text)
        self.assertIn("| `author-09` | 1 | 2 | 50.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "warning authors report is up to date (10 skills with warnings and authors)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_authors_report"]["ok"])
        self.assertIn(
            "10 skills with warnings and authors in 10 authors listed in .agent/skill-warning-authors.md",
            checks["skill_warning_authors_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_authors_report"],
            {"with_warnings": 10, "authored": 10, "authors": 10, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_agent_readme"],
        )

    def test_warning_sources_report_action(self):
        for index in range(10):
            name = f"warning-source-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    date=None,
                    tags=["web"],
                    tools=["claude-code"],
                ).replace("source: community", f"source: source-{index:02d}"),
            )
            clean_name = f"clean-source-skill-{index:02d}"
            write_skill(
                self.root,
                clean_name,
                skill_text(
                    clean_name,
                    tags=["web"],
                    tools=["claude-code"],
                ).replace("source: community", f"source: source-{index:02d}"),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n20 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.act(
            {"kind": "write_warning_report", "context": ".agent/skill-warnings.md"},
            {"root": self.root},
        )
        agent.act(
            {"kind": "write_source_report", "context": ".agent/skill-sources.md"},
            {"root": self.root},
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_sources_report"]["ok"])
        self.assertIn(
            "10 skills with warnings and sources in 10 sources",
            checks["skill_warning_sources_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_sources_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_sources_report"],
            {"with_warnings": 10, "sourced": 10, "sources": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_warning_sources_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-warning-sources.md")
        self.assertEqual(candidate["title"], "Write warning sources report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 10 skills with warnings and sources in 10 sources",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-warning-sources.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn(
            "wrote 10 skills with warnings and sources in 10 sources", result["detail"]
        )
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning sources", text)
        self.assertIn(
            "20 skills: 20 with a source, 10 with warnings, 10 with a source, 10 sources with warnings.",
            text,
        )
        self.assertIn("Top 20 sources by warning skill count.", text)
        self.assertIn("| Source | Skills with warnings | Total skills | Warning share |", text)
        self.assertIn("| `source-00` | 1 | 2 | 50.0% |", text)
        self.assertIn("| `source-09` | 1 | 2 | 50.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "warning sources report is up to date (10 skills with warnings and sources)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_sources_report"]["ok"])
        self.assertIn(
            "10 skills with warnings and sources in 10 sources listed in .agent/skill-warning-sources.md",
            checks["skill_warning_sources_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_sources_report"],
            {"with_warnings": 10, "sourced": 10, "sources": 10, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_agent_readme"],
        )

    def test_warning_tools_report_action(self):
        for index in range(10):
            name = f"warning-tool-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    date=None,
                    tags=["web"],
                    tools=[f"tool-{index:02d}"],
                ),
            )
            clean_name = f"clean-tool-skill-{index:02d}"
            write_skill(
                self.root,
                clean_name,
                skill_text(
                    clean_name,
                    tags=["web"],
                    tools=[f"tool-{index:02d}"],
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n20 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.act(
            {"kind": "write_warning_report", "context": ".agent/skill-warnings.md"},
            {"root": self.root},
        )
        agent.act(
            {"kind": "write_tool_report", "context": ".agent/skill-tools.md"},
            {"root": self.root},
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_tools_report"]["ok"])
        self.assertIn(
            "10 skills with warnings and tools in 10 tools",
            checks["skill_warning_tools_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_tools_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_tools_report"],
            {"with_warnings": 10, "tooled": 10, "tools": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_warning_tools_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-warning-tools.md")
        self.assertEqual(candidate["title"], "Write warning tools report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 10 skills with warnings and tools in 10 tools",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-warning-tools.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 10 skills with warnings and tools in 10 tools", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning tools", text)
        self.assertIn(
            "20 skills: 20 with tools, 10 with warnings, 10 with tools, 10 tools with warnings.",
            text,
        )
        self.assertIn("Top 20 tools by warning skill count.", text)
        self.assertIn("| Tool | Skills with warnings | Total skills | Warning share |", text)
        self.assertIn("| `tool-00` | 1 | 2 | 50.0% |", text)
        self.assertIn("| `tool-09` | 1 | 2 | 50.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "warning tools report is up to date (10 skills with warnings and tools)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_tools_report"]["ok"])
        self.assertIn(
            "10 skills with warnings and tools in 10 tools listed in .agent/skill-warning-tools.md",
            checks["skill_warning_tools_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_tools_report"],
            {"with_warnings": 10, "tooled": 10, "tools": 10, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_agent_readme"],
        )

    def test_warning_tags_report_action(self):
        for index in range(10):
            name = f"warning-tag-skill-{index:02d}"
            write_skill(
                self.root,
                name,
                skill_text(
                    name,
                    date=None,
                    tags=[f"tag-{index:02d}"],
                    tools=["claude-code"],
                ),
            )
            clean_name = f"clean-tag-skill-{index:02d}"
            write_skill(
                self.root,
                clean_name,
                skill_text(
                    clean_name,
                    tags=[f"tag-{index:02d}"],
                    tools=["claude-code"],
                ),
            )
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n20 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        agent.act(
            {"kind": "write_warning_report", "context": ".agent/skill-warnings.md"},
            {"root": self.root},
        )
        agent.act(
            {"kind": "write_tag_report", "context": ".agent/skill-tags.md"},
            {"root": self.root},
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_warning_tags_report"]["ok"])
        self.assertIn(
            "10 skills with warnings and tags in 10 tags",
            checks["skill_warning_tags_report"]["detail"],
        )
        self.assertIn("missing or old", checks["skill_warning_tags_report"]["detail"])
        self.assertEqual(
            observation["metrics"]["warning_tags_report"],
            {"with_warnings": 10, "tagged": 10, "tags": 10, "report_current": False},
        )
        candidates = agent.decide(observation, memory=agent.new_memory())
        self.assertEqual([item["kind"] for item in candidates], ["write_warning_tags_report"])
        candidate = candidates[0]
        self.assertEqual(candidate["context"], ".agent/skill-warning-tags.md")
        self.assertEqual(candidate["title"], "Write warning tags report")
        dry = agent.act(candidate, {"root": self.root, "dryRun": True})
        self.assertTrue(dry["ok"])
        self.assertTrue(dry["changed"])
        self.assertIn(
            "would write 10 skills with warnings and tags in 10 tags",
            dry["detail"],
        )
        report_path = os.path.join(self.root, ".agent", "skill-warning-tags.md")
        self.assertFalse(os.path.exists(report_path))
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("wrote 10 skills with warnings and tags in 10 tags", result["detail"])
        with open(report_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("# Skill warning tags", text)
        self.assertIn(
            "20 skills: 20 with tags, 10 with warnings, 10 with tags, 10 tags with warnings.",
            text,
        )
        self.assertIn("Top 20 tags by warning skill count.", text)
        self.assertIn("| Tag | Skills with warnings | Total skills | Warning share |", text)
        self.assertIn("| `tag-00` | 1 | 2 | 50.0% |", text)
        self.assertIn("| `tag-09` | 1 | 2 | 50.0% |", text)
        self.assertIn("never edits skills", text)
        again = agent.act(candidate, {"root": self.root})
        self.assertTrue(again["ok"])
        self.assertFalse(again["changed"])
        self.assertIn(
            "warning tags report is up to date (10 skills with warnings and tags)",
            again["detail"],
        )
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertTrue(checks["skill_warning_tags_report"]["ok"])
        self.assertIn(
            "10 skills with warnings and tags in 10 tags listed in .agent/skill-warning-tags.md",
            checks["skill_warning_tags_report"]["detail"],
        )
        self.assertEqual(
            observation["metrics"]["warning_tags_report"],
            {"with_warnings": 10, "tagged": 10, "tags": 10, "report_current": True},
        )
        self.assertEqual(
            [item["kind"] for item in agent.decide(observation, memory=agent.new_memory())],
            ["write_agent_readme"],
        )

    def test_kind_uncertainty_widens_exploration(self):
        candidates = [
            {
                "id": "fix_readme_count:README.md",
                "kind": "fix_readme_count",
                "context": "README.md",
                "score": 0.5,
            },
            {
                "id": "fix_tools_readme:tools/README.md",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.46,
            },
        ]
        untried = {
            "stats": {},
            "contexts": {
                "fix_readme_count": {
                    "README.md": {"wins": 2, "losses": 0, "tries": 2, "last": "", "streak": 0}
                }
            },
            "history": [],
        }
        self.assertEqual(agent._effective_kind_tries(untried, "fix_readme_count"), 0)
        self.assertEqual(agent._pick_candidate(candidates, untried)["id"], "fix_tools_readme:tools/README.md")
        tried = {
            "stats": {
                "fix_readme_count": {"wins": 12, "losses": 0, "tries": 12, "last": "", "streak": 0},
                "fix_tools_readme": {"wins": 3, "losses": 0, "tries": 3, "last": "", "streak": 0},
            },
            "contexts": {
                "fix_readme_count": {
                    "README.md": {"wins": 12, "losses": 0, "tries": 12, "last": "", "streak": 0}
                },
                "fix_tools_readme": {
                    "tools/README.md": {"wins": 3, "losses": 0, "tries": 3, "last": "", "streak": 0}
                },
            },
            "history": [],
        }
        self.assertEqual(agent._effective_kind_tries(tried, "fix_readme_count"), 12)
        self.assertEqual(agent._pick_candidate(candidates, tried)["id"], "fix_readme_count:README.md")

    def test_kind_failure_streak_widens_probation(self):
        candidates = [
            {
                "id": "fix_readme_count:README.md",
                "kind": "fix_readme_count",
                "context": "README.md",
                "score": 0.5,
            },
            {
                "id": "fix_tools_readme:tools/README.md",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.45,
            },
        ]
        memory = {
            "stats": {
                "fix_readme_count": {"wins": 4, "losses": 2, "tries": 6, "last": "", "streak": 2},
                "fix_tools_readme": {"wins": 3, "losses": 0, "tries": 3, "last": "", "streak": 0},
            },
            "contexts": {
                "fix_readme_count": {
                    "README.md": {"wins": 4, "losses": 0, "tries": 4, "last": "", "streak": 0},
                    "other.md": {"wins": 0, "losses": 2, "tries": 2, "last": "", "streak": 2},
                },
                "fix_tools_readme": {
                    "tools/README.md": {"wins": 3, "losses": 0, "tries": 3, "last": "", "streak": 0},
                },
            },
            "history": [],
        }
        self.assertEqual(agent._scope_streak(memory, "fix_readme_count", "README.md"), 2)
        self.assertEqual(agent._scope_streak(memory, "fix_tools_readme", "tools/README.md"), 0)
        self.assertEqual(
            agent._pick_candidate(candidates, memory)["id"],
            "fix_tools_readme:tools/README.md",
        )

    def test_old_failure_streak_expires(self):
        candidates = [
            {
                "id": "fix_readme_count:README.md",
                "kind": "fix_readme_count",
                "context": "README.md",
                "score": 0.5,
            },
            {
                "id": "fix_tools_readme:tools/README.md",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.45,
            },
        ]
        stale = {
            "stats": {
                "fix_readme_count": {
                    "wins": 0, "losses": 2, "tries": 2, "last": "2020-01-01T00:00:00Z", "streak": 2
                },
            },
            "contexts": {
                "fix_readme_count": {
                    "README.md": {
                        "wins": 0, "losses": 2, "tries": 2, "last": "2020-01-01T00:00:00Z", "streak": 2
                    }
                },
                "fix_tools_readme": {
                    "tools/README.md": {"wins": 3, "losses": 0, "tries": 3, "last": "", "streak": 0}
                },
            },
            "history": [],
        }
        self.assertEqual(agent._scope_streak(stale, "fix_readme_count", "README.md"), 0)
        self.assertEqual(agent._pick_candidate(candidates, stale)["id"], "fix_readme_count:README.md")
        fresh = {
            "stats": {},
            "contexts": {
                "fix_readme_count": {
                    "README.md": {
                        "wins": 0, "losses": 2, "tries": 2, "last": agent.utc_now(), "streak": 2
                    }
                },
                "fix_tools_readme": {
                    "tools/README.md": {"wins": 3, "losses": 0, "tries": 3, "last": "", "streak": 0}
                },
            },
            "history": [],
        }
        self.assertEqual(agent._scope_streak(fresh, "fix_readme_count", "README.md"), 2)
        self.assertEqual(agent._pick_candidate(candidates, fresh)["id"], "fix_tools_readme:tools/README.md")
        old_history = {
            "contexts": {},
            "history": [
                {"ts": "2020-01-01T00:00:00Z", "kind": "fix_readme_count", "context": "README.md", "ok": False},
                {"ts": "2020-01-01T01:00:00Z", "kind": "fix_readme_count", "context": "README.md", "ok": False},
            ],
        }
        self.assertEqual(agent._scope_streak(old_history, "fix_readme_count", "README.md"), 0)

    def test_status_shows_memory_health(self):
        candidate = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        agent.learn(candidate, {"ok": True, "detail": "done"}, {"root": self.root})
        summary = agent.status({"root": self.root})
        self.assertTrue(summary["health"]["ok"])
        self.assertIn("memory is clean", summary["health"]["detail"])
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("memory: memory is clean", proc.stdout)
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        raw = agent.load_memory(memory_file)
        raw["stats"]["fix_readme_count"]["tries"] = 99
        write_file(self.root, ".agent/memory.json", json.dumps(raw))
        summary = agent.status({"root": self.root})
        self.assertFalse(summary["health"]["ok"])
        self.assertTrue(summary["health"]["issues"])

    def test_pick_prefers_faster_scope_on_near_tie(self):
        recent_ts = agent.utc_now()
        history = [
            {
                "ts": recent_ts,
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
                "seconds": 5.0,
            }
            for _ in range(2)
        ] + [
            {
                "ts": recent_ts,
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "ok": True,
                "seconds": 0.1,
            }
            for _ in range(2)
        ]
        memory = {"stats": {}, "contexts": {}, "history": history}
        candidates = [
            {
                "id": "fix_readme_count:README.md",
                "kind": "fix_readme_count",
                "context": "README.md",
                "score": 0.5,
            },
            {
                "id": "fix_tools_readme:tools/README.md",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.49,
            },
        ]
        self.assertEqual(agent._scope_avg_seconds(memory, "fix_readme_count", "README.md"), 5.0)
        self.assertEqual(agent._scope_avg_seconds(memory, "fix_tools_readme", "tools/README.md"), 0.1)
        self.assertEqual(
            agent._pick_candidate(candidates, memory)["id"],
            "fix_tools_readme:tools/README.md",
        )

    def test_pick_prefers_higher_scope_rate_on_equal_tries(self):
        recent_ts = agent.utc_now()
        history = [
            {
                "ts": recent_ts,
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
                "seconds": 0.1,
            },
            {
                "ts": recent_ts,
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": False,
                "seconds": 0.1,
            },
        ] + [
            {
                "ts": recent_ts,
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "ok": True,
                "seconds": 5.0,
            }
            for _ in range(2)
        ]
        memory = {"stats": {}, "contexts": {}, "history": history}
        candidates = [
            {
                "id": "fix_readme_count:README.md",
                "kind": "fix_readme_count",
                "context": "README.md",
                "score": 0.5,
            },
            {
                "id": "fix_tools_readme:tools/README.md",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.49,
            },
        ]
        self.assertEqual(agent._scope_avg_seconds(memory, "fix_readme_count", "README.md"), 0.1)
        self.assertEqual(agent._scope_avg_seconds(memory, "fix_tools_readme", "tools/README.md"), 5.0)
        self.assertGreater(
            agent.rate("fix_tools_readme", memory, "tools/README.md"),
            agent.rate("fix_readme_count", memory, "README.md"),
        )
        self.assertEqual(
            agent._pick_candidate(candidates, memory)["id"],
            "fix_tools_readme:tools/README.md",
        )

    def test_old_slow_runs_fade_from_avg_seconds(self):
        recent_ts = agent.utc_now()
        history = [
            {
                "ts": "2026-01-01T00:00:00Z",
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
                "seconds": 10.0,
            },
            {
                "ts": recent_ts,
                "kind": "fix_readme_count",
                "context": "README.md",
                "ok": True,
                "seconds": 1.0,
            },
        ]
        memory = {
            "stats": {"fix_readme_count": {"wins": 2, "losses": 0, "tries": 2, "last": recent_ts, "streak": 0}},
            "contexts": {},
            "history": history,
        }
        avg = agent._scope_avg_seconds(memory, "fix_readme_count", "README.md")
        self.assertLess(avg, 2.0)
        self.assertGreaterEqual(avg, 1.0)
        summary = agent.summarize(memory, now=recent_ts)
        self.assertLess(summary["per_kind"]["fix_readme_count"]["avg_seconds"], 2.0)

    def test_pick_prefers_lower_failure_streak(self):
        recent_ts = agent.utc_now()
        candidates = [
            {
                "id": "fix_readme_count:README.md",
                "kind": "fix_readme_count",
                "context": "README.md",
                "score": 0.5,
            },
            {
                "id": "fix_tools_readme:tools/README.md",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.45,
            },
        ]
        memory = {
            "stats": {
                "fix_readme_count": {"wins": 5, "losses": 2, "tries": 7, "last": recent_ts, "streak": 2},
                "fix_tools_readme": {"wins": 3, "losses": 1, "tries": 4, "last": recent_ts, "streak": 1},
            },
            "contexts": {
                "fix_readme_count": {
                    "README.md": {"wins": 0, "losses": 0, "tries": 0, "last": recent_ts, "streak": 2}
                },
                "fix_tools_readme": {
                    "tools/README.md": {"wins": 0, "losses": 0, "tries": 0, "last": recent_ts, "streak": 1}
                },
            },
            "history": [],
        }
        self.assertEqual(agent._scope_streak(memory, "fix_readme_count", "README.md"), 2)
        self.assertEqual(agent._scope_streak(memory, "fix_tools_readme", "tools/README.md"), 1)
        self.assertEqual(
            agent._pick_candidate(candidates, memory)["id"],
            "fix_tools_readme:tools/README.md",
        )

    def test_scope_uncertainty_widens_exploration(self):
        recent_ts = agent.utc_now()
        candidates = [
            {
                "id": "fix_readme_count:README.md",
                "kind": "fix_readme_count",
                "context": "README.md",
                "score": 0.5,
            },
            {
                "id": "fix_tools_readme:tools/README.md",
                "kind": "fix_tools_readme",
                "context": "tools/README.md",
                "score": 0.477,
            },
        ]
        memory = {
            "stats": {
                "fix_readme_count": {"wins": 100, "losses": 0, "tries": 100, "last": recent_ts, "streak": 0},
            },
            "contexts": {
                "fix_readme_count": {
                    "README.md": {"wins": 1, "losses": 0, "tries": 1, "last": recent_ts, "streak": 0}
                },
            },
            "history": [],
        }
        self.assertEqual(agent._explore_tries(memory, "fix_readme_count", "README.md"), 1)
        self.assertEqual(agent._explore_tries(memory, "fix_tools_readme", "tools/README.md"), 0)
        self.assertEqual(
            agent._pick_candidate(candidates, memory)["id"],
            "fix_tools_readme:tools/README.md",
        )
        memory["contexts"]["fix_readme_count"]["README.md"] = {
            "wins": 12,
            "losses": 0,
            "tries": 12,
            "last": recent_ts,
            "streak": 0,
        }
        self.assertEqual(agent._explore_tries(memory, "fix_readme_count", "README.md"), 12)
        self.assertEqual(
            agent._pick_candidate(candidates, memory)["id"],
            "fix_readme_count:README.md",
        )

    def test_memory_health_flags_bad_scope_dates_and_streak(self):
        raw = agent.new_memory()
        raw["stats"] = {
            "fix_readme_count": {
                "wins": 1,
                "losses": 1,
                "tries": 2,
                "last": "not-a-date",
                "streak": 2,
            }
        }
        raw["contexts"] = {
            "fix_readme_count": {
                "README.md": {
                    "wins": 1,
                    "losses": 1,
                    "tries": 2,
                    "last": "bad-date",
                    "streak": 2,
                }
            }
        }
        raw["blocked"] = [
            {
                "kind": "fix_readme_count",
                "context": "README.md",
                "failures": 2,
                "since": "bad-date",
                "until": "2099-01-01T00:00:00Z",
            }
        ]
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        write_file(self.root, ".agent/memory.json", json.dumps(raw))
        health = agent.memory_health(memory_file)
        self.assertFalse(health["ok"])
        for text in (
            "stats.fix_readme_count has a bad last date",
            "stats.fix_readme_count streak is larger than losses",
            "contexts.fix_readme_count.README.md has a bad last date",
            "contexts.fix_readme_count.README.md streak is larger than losses",
            "blocked fix_readme_count [README.md] has a bad since date",
        ):
            self.assertIn(text, health["issues"])
        candidate = {"kind": "compact_memory", "context": "memory", "score": 0.4}
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("repaired", result["detail"])
        with open(memory_file, encoding="utf-8") as handle:
            cleaned = json.load(handle)
        self.assertEqual(cleaned["stats"]["fix_readme_count"]["last"], "")
        self.assertEqual(cleaned["stats"]["fix_readme_count"]["streak"], 1)
        self.assertEqual(cleaned["contexts"]["fix_readme_count"]["README.md"]["last"], "")
        self.assertEqual(cleaned["contexts"]["fix_readme_count"]["README.md"]["streak"], 1)
        self.assertNotEqual(cleaned["blocked"][0]["since"], "bad-date")
        self.assertTrue(agent.memory_health(memory_file)["ok"])

    def test_skill_files_check(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        os.makedirs(os.path.join(self.root, "empty-folder"))
        observation = agent.observe({"root": self.root, "run_tests": False})
        checks = {check["name"]: check for check in observation["checks"]}
        self.assertFalse(checks["skill_files"]["ok"])
        self.assertIn("1 skill folders have a missing or unreadable SKILL.md", checks["skill_files"]["detail"])
        self.assertEqual(observation["metrics"]["skills"]["missing_files"], 1)
        self.assertEqual(observation["metrics"]["skills"]["error_kinds"]["missing SKILL.md"], 1)

    def test_old_context_outcomes_fade_in_blend(self):
        recent_ts = agent.utc_now()
        history = [
            {
                "ts": "2020-01-01T00:00:00Z",
                "kind": "fix_tools_readme",
                "context": "tools/a.md",
                "ok": True,
            }
            for _ in range(4)
        ] + [
            {
                "ts": recent_ts,
                "kind": "fix_tools_readme",
                "context": "tools/b.md",
                "ok": False,
            }
            for _ in range(4)
        ]
        memory = {"stats": {}, "contexts": {}, "history": history}
        kind_rate = agent.rate("fix_tools_readme", memory)
        old_scope = agent.rate("fix_tools_readme", memory, "tools/a.md")
        self.assertLess(kind_rate, 0.25)
        self.assertAlmostEqual(old_scope, kind_rate, places=3)

    def test_memory_health_flags_bad_observation(self):
        raw = agent.new_memory()
        raw["last_observation"] = {"timestamp": "not-a-date", "version": 1, "checks_ok": "many"}
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        write_file(self.root, ".agent/memory.json", json.dumps(raw))
        health = agent.memory_health(memory_file)
        self.assertFalse(health["ok"])
        self.assertIn("last_observation has bad fields", health["issues"])
        candidate = {"kind": "compact_memory", "context": "memory", "score": 0.4}
        result = agent.act(candidate, {"root": self.root})
        self.assertTrue(result["ok"])
        self.assertTrue(result["changed"])
        self.assertIn("dropped bad last_observation", result["detail"])
        with open(memory_file, encoding="utf-8") as handle:
            cleaned = json.load(handle)
        self.assertNotIn("last_observation", cleaned)
        self.assertTrue(agent.memory_health(memory_file)["ok"])
        good = {
            "timestamp": agent.utc_now(),
            "version": "1.2.0",
            "checks_ok": 20,
            "checks_total": 23,
            "checks_failed": ["skills_check"],
        }
        cleaned["last_observation"] = good
        write_file(self.root, ".agent/memory.json", json.dumps(cleaned))
        self.assertTrue(agent.memory_health(memory_file)["ok"])
        cleaned["last_observation"] = dict(good, checks_ok=24, checks_total=23)
        write_file(self.root, ".agent/memory.json", json.dumps(cleaned))
        health = agent.memory_health(memory_file)
        self.assertFalse(health["ok"])
        self.assertIn("last_observation has bad fields", health["issues"])

    def test_status_shows_checks_total_and_retry(self):
        write_skill(self.root, "alpha", skill_text("alpha", tags=["web"], tools=["claude-code"]))
        write_file(self.root, "README.md", "# Skills\n\nCurrent version: 1.2.0\n\n1 skills in total.\n")
        write_file(self.root, "CHANGELOG.md", "# Changelog\n\n## 1.2.0 - 2026-12-29\n")
        candidate = {"kind": "fix_readme_count", "context": "README.md", "score": 0.5}
        now = agent.utc_now()
        for _ in range(2):
            agent.learn(
                candidate,
                {"ok": False, "detail": "cannot write"},
                {"root": self.root, "now": now, "cooldown_seconds": 48 * 3600},
            )
        self.assertEqual(agent._cooldown_text(22 * 3600), "22h")
        self.assertEqual(agent._cooldown_text(2 * 3600 + 30 * 60), "2h 30m")
        self.assertEqual(agent._cooldown_text(90), "2m")
        report = agent.run_cycle({"root": self.root, "run_tests": False})
        self.assertIsNone(report["chosen"])
        memory = agent.load_memory(os.path.join(self.root, ".agent", "memory.json"))
        snapshot = memory["last_observation"]
        self.assertEqual(snapshot["checks_total"], 63)
        self.assertEqual(
            snapshot["checks_ok"],
            sum(1 for check in report["observation"]["checks"] if check["ok"]),
        )
        proc = run_tool("agent.py", ["status", "--root", self.root])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertRegex(proc.stdout, r"\d+/63 checks ok")
        self.assertIn("failed: ", proc.stdout)
        self.assertIn("tests_runner", proc.stdout)
        self.assertIn("retry in ", proc.stdout)
        self.assertIn("cooldown until ", proc.stdout)

    def test_old_memory_loads_and_health_flags_missing_streak(self):
        raw = {
            "version": 1,
            "stats": {
                "fix_skills_safe": {
                    "wins": 1,
                    "losses": 0,
                    "tries": 1,
                    "last": "2026-12-29T20:14:44Z",
                }
            },
            "blocked": [],
            "history": [
                {
                    "ts": "2026-12-29T20:14:44Z",
                    "kind": "fix_skills_safe",
                    "context": "skills",
                    "score": 0.5,
                    "ok": True,
                    "detail": "fixed",
                }
            ],
        }
        memory_file = os.path.join(self.root, ".agent", "memory.json")
        write_file(self.root, ".agent/memory.json", json.dumps(raw))
        memory = agent.load_memory(memory_file)
        self.assertEqual(memory["contexts"], {})
        self.assertAlmostEqual(agent.rate("fix_skills_safe", memory), 2 / 3)
        health = agent.memory_health(memory_file)
        self.assertFalse(health["ok"])
        self.assertTrue(any("streak" in issue for issue in health["issues"]))


class SyncTests(TempRootCase):
    def setUp(self):
        super().setUp()
        self.source = os.path.join(self.root, "source")
        self.repo = os.path.join(self.root, "repo")
        os.makedirs(self.source)
        os.makedirs(self.repo)

    def test_copies_missing_skill_and_only_skill_md(self):
        write_skill(self.source, "alpha", skill_text("alpha"))
        write_file(self.source, "alpha/notes.txt", "extra")
        result = sync_skills.sync_skills(self.source, self.repo)
        self.assertEqual(result["missing"], 1)
        self.assertEqual(result["copied"], ["alpha"])
        self.assertEqual(result["remaining"], 0)
        self.assertTrue(os.path.isfile(os.path.join(self.repo, "alpha", "SKILL.md")))
        self.assertEqual(os.listdir(os.path.join(self.repo, "alpha")), ["SKILL.md"])
        with open(os.path.join(self.repo, "alpha", "SKILL.md"), encoding="utf-8") as handle:
            self.assertIn("name: alpha", handle.read())

    def test_keeps_existing_skill(self):
        write_skill(self.repo, "alpha", skill_text("alpha", description="Old text."))
        write_skill(self.source, "alpha", skill_text("alpha", description="New text."))
        result = sync_skills.sync_skills(self.source, self.repo)
        self.assertEqual(result["missing"], 0)
        self.assertEqual(result["copied_count"], 0)
        with open(os.path.join(self.repo, "alpha", "SKILL.md"), encoding="utf-8") as handle:
            self.assertIn("Old text.", handle.read())

    def test_ignores_case_and_folders_without_skill_md(self):
        write_skill(self.repo, "Alpha", skill_text("Alpha"))
        write_skill(self.source, "alpha", skill_text("alpha"))
        os.makedirs(os.path.join(self.source, "empty-folder"))
        write_file(self.source, "notes/readme.txt", "no skill here")
        result = sync_skills.sync_skills(self.source, self.repo)
        self.assertEqual(result["missing"], 0)
        self.assertEqual(result["copied"], [])

    def test_limit_copies_a_batch(self):
        for name in ("one", "two", "three"):
            write_skill(self.source, name, skill_text(name))
        result = sync_skills.sync_skills(self.source, self.repo, limit=2)
        self.assertEqual(result["missing"], 3)
        self.assertEqual(result["copied"], ["one", "three"])
        self.assertEqual(result["copied_count"], 2)
        self.assertEqual(result["remaining"], 1)
        self.assertTrue(os.path.isfile(os.path.join(self.repo, "one", "SKILL.md")))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "two")))

    def test_dry_run_writes_nothing(self):
        write_skill(self.source, "alpha", skill_text("alpha"))
        result = sync_skills.sync_skills(self.source, self.repo, dry_run=True)
        self.assertEqual(result["copied_count"], 1)
        self.assertTrue(result["dry_run"])
        self.assertEqual(os.listdir(self.repo), [])

    def test_main_json_and_text(self):
        write_skill(self.source, "alpha", skill_text("alpha"))
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            code = sync_skills.main(["--source", self.source, "--root", self.repo, "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["missing"], 1)
        self.assertEqual(data["copied_count"], 1)
        self.assertEqual(data["remaining"], 0)
        self.assertFalse(data["dry_run"])
        write_skill(self.source, "beta", skill_text("beta"))
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            code = sync_skills.main(["--source", self.source, "--root", self.repo, "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("Missing: 1", out.getvalue())
        self.assertIn("would copy: 1", out.getvalue())
        self.assertIn("left: 0", out.getvalue())

    def test_missing_source_folder(self):
        err = io.StringIO()
        with mock.patch("sys.stderr", err):
            code = sync_skills.main(
                ["--source", os.path.join(self.root, "nope"), "--root", self.repo]
            )
        self.assertEqual(code, 2)
        self.assertIn("Not a folder", err.getvalue())

    def test_error_when_copy_fails(self):
        write_skill(self.source, "alpha", skill_text("alpha"))
        with mock.patch("shutil.copyfile", side_effect=OSError("disk full")):
            result = sync_skills.sync_skills(self.source, self.repo)
        self.assertEqual(result["copied_count"], 0)
        self.assertEqual(result["errors"][0]["name"], "alpha")
        self.assertEqual(result["remaining"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
