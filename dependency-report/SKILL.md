---
name: dependency-report
description: Report outdated and vulnerable npm dependencies with recommended upgrade order. Use when the user asks about outdated packages, npm audit results or dependency health.
allowed-tools: Bash(npm outdated *) Bash(npm audit *) Bash(npm ls *) Read
---

# Dependency report

1. Run `npm outdated --json` and `npm audit --json`. (Both exit non-zero when they find something; that is expected.)
2. Group results:
   - **Security:** packages with advisories, highest severity first, with the smallest version that fixes each.
   - **Major updates:** list with a link to each package's changelog if `npm view <pkg> repository.url` is available - ask before running other commands.
   - **Minor/patch updates:** one line per package.
3. For each major update, check which of our files import the package (`grep` is fine via Read/search tools) to estimate effort.
4. Recommend an order: security fixes, then patch/minor batch, then majors one at a time.

Do not install or upgrade anything. This skill only reports.
