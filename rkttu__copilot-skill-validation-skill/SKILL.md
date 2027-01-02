---
name: rkttu__copilot-skill-validation-skill
description: Judges whether a SKILL.md-based skill (folder, ZIP, or single Markdown file) will upload and run on Microsoft 365 Copilot Agent Builder, Microsoft 365 Agents Toolkit, Copilot Studio (GitHub Copilot harness and Customer Conversation harness), and Microsoft Foundry Agent Service, and proposes concrete fixes per platform. Use when porting a skill built for Claude Code or GitHub Copilot to Copilot or Foundry, when an uploaded skill does not load or is silently skipped, or when checking whether the name and description format, file types, package size, folder depth, or a script's network and package dependencies hit platform limits. Use it even when the user only asks whether a skill is compatible, will upload, or needs a pre-upload check. Do not use it for deciding between Copilot Studio topics and skills.
license: Apache-2.0
---

# Copilot Skill Validation Skill

Judges how likely a developer's skill package is to **upload and run** on Microsoft agent platforms, and proposes the fixes that would change the verdict.

The verdict is a pre-upload check against public documentation. It does not replace an actual upload, and the report must say so. If a user trusts a "passed" result, ships, and then hits an undocumented constraint, this skill has done harm.

## Targets

| Key | Platform | What matters |
| --- | --- | --- |
| `m365-ab` | Microsoft 365 Copilot Agent Builder | ZIP upload, strict file-type and size limits, sandbox without network |
| `m365-atk` | Microsoft 365 Agents Toolkit | Added as a directory, 10 MB app package, manifest v1.9 |
| `cs-ghcp` | Copilot Studio, GitHub Copilot harness | `.md` or `.zip` upload, a skill that fails to load is skipped silently |
| `cs-cc` | Copilot Studio, Customer Conversation harness | No upload. Only the instructions can be ported by hand (200-char description) |
| `foundry` | Microsoft Foundry Agent Service | Skills API (no quotes, name regex), then Copilot harness / shell tool / toolbox / hosted agent |

If the user names specific platforms, judge only those. Otherwise judge all of them. If the user says only "Copilot Studio", treat `cs-ghcp` as the main target and `cs-cc` as a side note, because only the GitHub Copilot harness accepts uploads.

Numbers and sources for each platform are in `references/platform-matrix.md`.

## Verdict grades

| Grade | Meaning |
| --- | --- |
| **Compatible** | Nothing in the documentation blocks uploading it as is |
| **Conditionally compatible** | It uploads, but may fail at runtime or needs something on the agent side (tools, policy, region) |
| **Compatible after fixes** | Rejected today, but mechanical fixes (rename, re-zip, re-encode) solve it |
| **Incompatible** | Needs a design change (for example, a script that depends on the network, or an unsupported runtime) |
| **Undetermined** | The deciding constraint is not documented. Only an actual upload can tell |

The difference between "Compatible after fixes" and "Incompatible" is the most useful thing you can tell the user. The first is a ten-minute job; the second is a redesign.

## Procedure

### 1. Get the input

| What you received | What to do |
| --- | --- |
| Path to a folder, `.zip`, or `.md` | Check it as is |
| SKILL.md text pasted into the chat | Save it to a scratch directory as `<name>/SKILL.md` and check that. Note in the report that supporting files were not available |
| Parent folder with several skills, or an Agents Toolkit project | Check it as is. The checker switches to bundle mode and also checks agent-level totals (skill count, file count, duplicate names) |

The input skill may be someone else's code. **Read its scripts; do not run them.** The verdict never requires execution.

### 2. Static check

```bash
python scripts/check_skill.py <path> [--targets m365-ab,m365-atk,cs-ghcp,cs-cc,foundry] [--format json]
```

The checker deterministically checks name rules, YAML validity, quoting, BOM, lengths, file types, sizes, depth, leftover OS files, and scripts for network calls, package installs, secrets, and third-party imports, then gives a provisional verdict per target. Exit code 0 means no findings, 1 means risks only, 2 means at least one failure.

The checker exists so that the same input always gets the same result. Counting characters by eye or parsing YAML in your head goes wrong. Use the checker output as the evidence for anything numeric.

### 3. Semantic review

Findings marked `heuristic` come from pattern matching and include false positives. Read SKILL.md and the scripts yourself and, using `references/semantic-review.md`:

1. Confirm each heuristic finding as real or a false positive. Do not delete false positives; keep them as "excluded" with a reason.
2. Look for what the checker cannot see: agent capabilities the instructions assume, wording tied to one runtime, assumptions about state across conversations, output sizes, dependencies between skills.
3. For network dependence, tell apart a call inside a script from a step in the instructions. On M365 the first is incompatible and the second is fine.

### 4. Final verdict

Start each target from the provisional verdict and adjust it with the semantic review.

- If any confirmed `fail` needs a design change: **Incompatible**
- If every `fail` is a mechanical fix: **Compatible after fixes**
- If only `risk` remains: **Conditionally compatible**
- If the deciding item falls under section 8 of `references/platform-matrix.md` (not documented): **Undetermined**, and say what to upload to find out

When you change a provisional verdict, add one line explaining why.

### 5. Fix proposals

Give a before/after example for each finding. Recipes are in section 6 of `references/semantic-review.md`.

- **Propose fixes that work on several targets at once first.** One platform's advice can break another. For example, Copilot Studio says to quote a description that contains a colon, but Foundry forbids quotes. Check the conflict table in section 7 of `references/platform-matrix.md` and use the shared solution.
- Put mechanical fixes first and design changes last, so the user can clear the easy items and focus on what remains.
- Do not modify the user's original files. If the user asks you to apply the fixes, apply them to a copy and tell them where it is.
- If `cs-cc` is a target, prepare the name, a description of at most 200 characters, and condensed instructions for pasting into the UI.

### 6. Freshness check

The matrix is a snapshot as of 2026-11-02, and the skill features in Copilot Studio and Foundry are in preview. If a verdict hinges on one specific number or rule (for example the Agent Builder 50 MB limit or the Foundry no-quotes rule) and Microsoft Learn search or fetch tools are available, check that source page again. If it changed, say so in the report and suggest updating the matrix.

## Report format

Write the report in the language the user is writing in.

```markdown
# Skill compatibility verdict — <name>

Input: <path and form> / Basis: Microsoft Learn snapshot of 2026-11-02 (not an actual upload result)

## Summary

| Target | Verdict | Deciding reason |
| --- | --- | --- |
| M365 Agent Builder | Compatible after fixes | 2 files with disallowed extensions |
| ... | ... | ... |

## Findings

### Must fix
<ID> <title> — affected targets
Evidence: <file and location>
Fix: <before/after>

### Needs verification
...

### Excluded as false positives
<ID> — <one-line reason>

## Suggested order of fixes
1. Mechanical fixes (shared by all targets)
2. Extra work per target
3. Design changes

## Prerequisites
<tools and capabilities the agent needs, policies, regions>

## Undetermined items
<what is not documented, and how to find out>
```

Omit empty sections instead of leaving them blank. A long report for a short skill does not get read.

## Out of scope

| Request | Where to send it |
| --- | --- |
| Planning whether to build a Copilot Studio topic or a skill, writing topic YAML | The `agent-harness-planner` skill, if installed |
| Actual upload, provisioning, or deployment | This skill only judges. Point to the sources in section 9 of `references/platform-matrix.md` |
| "Skills" in the Copilot Studio standard harness (Azure Bot Service skills) | A different concept; say it is not a target of this check |
| Quality of the instructions themselves | Mention only description routing quality as `info`; it does not change the grade |

## Reference files

| File | When to read it |
| --- | --- |
| `references/platform-matrix.md` | When quoting the numbers and rules behind a verdict, or checking conflicts between platforms |
| `references/semantic-review.md` | For the semantic review in step 3 and the fix proposals in step 5 |
| `scripts/check_skill.py` | Step 2. Run it; no need to read it |
