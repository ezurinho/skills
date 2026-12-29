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

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS_DIR)

import check_skills  # noqa: E402
import find_skill  # noqa: E402
import list_by_tag  # noqa: E402
import skill_meta  # noqa: E402


def write_skill(root, folder, text):
    path = os.path.join(root, folder)
    os.makedirs(path, exist_ok=True)
    with open(os.path.join(path, "SKILL.md"), "w", encoding="utf-8", newline="") as handle:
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
            "list-string": (
                "---\nname: list-string\ndescription: x\nrisk: low\n"
                "date_added: '2026-03-06'\ntags: web, api\ntools: [b]\n---\n"
            ),
        }
        for folder, text in cases.items():
            write_skill(self.root, folder, text)
        before = {folder: self.read_bytes(folder) for folder in cases}
        result = check_skills.check_root(self.root, fix=True)
        self.assertEqual(result["fixed"], 0)
        self.assertEqual(result["fixes"], 0)
        self.assertEqual(result["errors"], 6)
        self.assertEqual(result["warnings"], 0)
        for folder in cases:
            self.assertEqual(self.read_bytes(folder), before[folder], folder)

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


if __name__ == "__main__":
    unittest.main(verbosity=2)
