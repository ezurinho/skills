---
name: clean-technical-writing
description: Rewrite English repository documentation, comments, and docstrings for clarity and brevity. Use for Simplified Technical English, comment cleanup, concise documentation, generated-prose reduction, or technical-writing audits. Do not use for general code refactoring.
---

# Clean Technical Writing

Improve existing technical prose without changing executable code.

Read [the software writing profile](references/software-ste-profile.md) before you edit files. Apply it to all prose that remains after cleanup.

## Workflow

1. Confirm the target repository and requested scope.
2. Inspect tracked, user-authored documentation and source files in that scope.
3. Exclude generated, vendored, third-party, license, and build files unless the user includes them.
4. Classify each relevant passage as keep, shorten, rewrite, or remove.
5. Edit only documentation, comments, and docstrings.
6. Review the diff for lost meaning and accidental code changes.
7. Run applicable documentation tests, doctests, linters, or project tests.
8. Summarize the edits and report text whose meaning remains unclear.

## Selection Rules

Remove or shorten prose that:

- Narrates visible control flow or individual statements.
- Restates a name, type, signature, or heading.
- Repeats nearby code or another document section.
- Adds generic introductions, conclusions, or filler.
- Documents a trivial private symbol without adding a contract.

Keep concise prose that explains:

- A public contract that types and names do not show.
- Intent, rationale, or a rejected obvious alternative.
- An invariant, precondition, unit, range, or ownership rule.
- A security, safety, correctness, or performance constraint.
- An external protocol, compatibility issue, or tool directive.
- A useful example or doctest that adds information.

Preserve copyright notices, license headers, generated-file markers, lint directives, and required API documentation.

## Boundaries

- Do not change executable code, identifiers, public names, or behavior.
- Do not create broad documentation merely because a repository has little documentation.
- Do not rewrite code blocks, commands, paths, API names, literal output, or quoted external text.
- Do not guess when prose conflicts with code or has unclear technical meaning. Report the conflict.
- Do not edit unrelated files to make the style uniform.
- Follow narrower repository instructions when they require a specific documentation format.
