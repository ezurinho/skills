---
name: tech-tools
description: Use when selecting or evaluating technologies, frameworks, libraries, APIs, services, developer tools, design systems, or implementation approaches. Research current options and recommend a fit-for-purpose stack with concrete trade-offs.
---

# Tech Tools

## Mission

Find the right technology for the task, not the trendiest technology or the largest stack.

Recommend tools based on the actual requirements, the user's environment, project constraints, long-term maintenance, and implementation effort.

## Workflow

### 1. Define the technical need

Extract:
- What must be built or achieved.
- Runtime and platform requirements.
- Existing codebase, language, framework, and deployment environment.
- Expected scale and performance needs.
- Security, privacy, accessibility, and compliance needs.
- Budget, licence, and maintenance constraints.
- The user's likely ability to operate the solution.

Inspect the existing project before proposing a replacement stack.

### 2. Search the available options

Use authoritative and current sources:
- Official documentation and release notes.
- Official package registries.
- GitHub repositories and issue trackers.
- Compatibility matrices and migration guides.
- Vendor pricing, limits, and service status pages.
- Relevant technical benchmarks, with methodology checked.

Useful directories:
- GitHub: https://github.com/
- npm: https://www.npmjs.com/
- PyPI: https://pypi.org/
- crates.io: https://crates.io/
- Libraries.io: https://libraries.io/
- OpenSSF Scorecard: https://scorecard.dev/
- State of JS: https://stateofjs.com/

Do not assume a tool is current because it appears in a known list. Check its present maintenance and compatibility.

### 3. Evaluate candidates

Compare the few strongest candidates against:

| Dimension | What to check |
|---|---|
| Fit | Does it solve the actual problem directly? |
| Maturity | Is it established, maintained, and documented? |
| Adoption | Is there meaningful usage and an ecosystem? |
| Maintenance | Recent releases, issue response, bus factor, roadmap |
| Compatibility | Runtime, framework, platform, versions |
| Developer experience | Setup, debugging, learning curve |
| Performance | Relevant measured performance, not marketing claims |
| Security | Advisories, permissions, supply-chain posture |
| Licence | Commercial use, attribution, copyleft, restrictions |
| Cost | Free-tier limits, paid thresholds, usage charges |
| Lock-in | Portability, data export, migration effort |

Popularity is one signal. It does not outweigh a poor fit, abandoned maintenance, unsafe dependencies, or unsuitable licensing.

### 4. Recommend the smallest suitable stack

- Prefer existing project technology unless there is a compelling reason to change.
- Prefer platform-native features before adding a dependency.
- Prefer one well-maintained library over several overlapping packages.
- Avoid introducing a framework for a tiny static task unless it provides clear value.
- Avoid choosing infrastructure for hypothetical scale.
- Identify when a managed service saves meaningful effort and when it creates unnecessary cost or lock-in.

### 5. Explain the recommendation

Provide:
- The recommended tool or stack.
- Why it fits this task.
- The most relevant alternative.
- Important trade-offs and limitations.
- Licence and cost considerations.
- Setup or migration steps.
- Official documentation links.

Keep the comparison proportional. Do not produce a long technology survey when one obvious choice is sufficient.

### 6. Validate during implementation

- Check versions and compatibility.
- Use official installation instructions.
- Pin or lock dependencies appropriately.
- Run tests, builds, linters, and type checks available in the project.
- Check for deprecated APIs and known vulnerabilities.
- Record important setup decisions.

## Decision rules

- If the project already works, do not replace its stack for fashion.
- If a dependency is unmaintained or has unresolved critical issues, look for an alternative.
- If a free tier is central to the recommendation, inspect its current limits and pricing.
- If licensing is unclear, do not assume unrestricted use.
- If the task is small, optimise for simplicity and ease of maintenance.
- If the choice has substantial migration cost, make the trade-off explicit before proceeding.

## Deliverable standard

The user should understand what to use, why it is appropriate, what it costs, what the alternatives are, and how to get started. When implementation is requested, do not stop at recommendations: integrate and verify the chosen tools where authorised.
