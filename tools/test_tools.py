#!/usr/bin/env python3
"""Tests for find_skill.py and check_skills.py with small temp fixtures."""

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


class CheckTests(TempRootCase):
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
        result = check_skills.check_root(self.root)
        self.assertEqual(result["error_kinds"]["risk is not low, medium, high or critical"], 1)
        self.assertEqual(result["warning_kinds"]["missing risk"], 1)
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
