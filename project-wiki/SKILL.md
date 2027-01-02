---
name: project-wiki
description: >
  Use this skill to create, update, or extend a structured project wiki for any software project.
  Helps AI agents and developers understand architecture, conventions, database schema, tooling,
  and project memory. TRIGGER whenever the user: says "create a wiki", "set up a CLAUDE.md",
  "document my project", "add to the wiki", "update the wiki", "remember how things work",
  mentions "CLAUDE.md" or ".claude/wiki", wants to onboard an agent to a codebase, or asks to
  document conventions, architecture, decisions, or bugs. Handles five modes: (1) create wiki from
  scratch via scan + interview, (2) add a new wiki file, (3) update existing wiki content,
  (4) save shared team memory after solving a problem, (5) auto-detect wiki drift after code
  changes and propose updates. Also slims a bloated CLAUDE.md ("CLAUDE.md is too big",
  "wiki uses too much context"). Generates Mermaid diagrams. Language-aware for JS/TS, Python,
  Go, Ruby, and Rust with detect-and-confirm best practices.
---

# Project Wiki Skill

Generates and maintains a structured wiki living at:
```
project-root/
├── CLAUDE.md                   ← always generated; entry point & index
└── .claude/
    └── wiki/
        ├── CONVENTIONS.md
        ├── ARCHITECTURE.md
        ├── DATABASE.md
        ├── TOOLING.md
        ├── LIBRARIES.md
        ├── API.md
        ├── INFRA.md          ← only if IaC detected
        ├── DEPLOYMENT.md
        ├── DECISIONS.md
        ├── MEMORY.md
        └── CHANGELOG.md      ← wiki edit history
```

---

## Context Budget (applies to every mode)

CLAUDE.md is loaded into every session, so everything in it, or imported by it, costs context every time.

- **Link, never import.** `@path` in CLAUDE.md pulls the whole file in at session start. Write `[DATABASE.md](.claude/wiki/DATABASE.md)` instead, so it is read only when needed.
- **CLAUDE.md is an index.** Keep it under 100 lines: overview, commands, guardrails, core libraries, wiki index, danger zones. Anything longer moves to a wiki file.
- **Index every file.** Each wiki file has one row in the CLAUDE.md Wiki Index with a "Read when" trigger.
- **Index growing files.** MEMORY.md and DECISIONS.md start with an entry index. Read the index, then only the matching entry.
- **Archive.** When MEMORY.md or DECISIONS.md passes 300 lines, move the oldest entries to `MEMORY-archive.md` / `DECISIONS-archive.md` and point their index rows there.
- **History lives in CHANGELOG.md**, never in CLAUDE.md.
- **Section index for large files.** Any other wiki file over 200 lines starts with a `## Index` table (section heading, what it covers). Read the index, then search for the heading and read only that section. Update the index when headings change.
- **Diagram instead of prose, not as well as.** Use a diagram where it is shorter than the text it replaces (see A7).

---

## Step 0 — Detect Mode

Before doing anything, figure out which mode you're in:

| Situation | Mode |
|---|---|
| No `CLAUDE.md` exists in project root | **A: Create from scratch** |
| `CLAUDE.md` exists but some expected wiki files are missing | **F: Fill gaps in partial wiki** |
| `CLAUDE.md` exists, user wants a new wiki file | **B: Add new wiki file** |
| `CLAUDE.md` exists, user wants to update content | **C: Update existing wiki** |
| User solved a problem / chat is wrapping up with a conclusion | **D: Save shared memory** |
| Code changes were made in this session (new files, schema, deps, arch) | **E: Auto-update check** |
| User explicitly asks to review the repo, check the wiki, or sync the docs | **E: Auto-update check** |
| CLAUDE.md is bloated, uses `@` imports, or contains a changelog | **G: Slim an existing wiki** |

Modes D and E can both fire in the same session — they're not mutually exclusive.
**Ordering when both apply: D first (at the moment of insight), E last (once at session end).**
Ask the user to confirm the mode if it's ambiguous.

---

## Mode F — Fill Gaps in Partial Wiki

Use this when `CLAUDE.md` exists but some wiki files that should exist for this project type are missing. Do not re-run Mode A — the project is already understood. Only generate what's absent.

### F1. Audit what exists

Read `CLAUDE.md` to understand the project type. Check `.claude/wiki/` for which files are present.

Cross-reference against the expected file set for this project type (from A3 detect table). Build a gap list:

```
Present:   CLAUDE.md, CONVENTIONS.md, ARCHITECTURE.md
Missing:   DATABASE.md, LIBRARIES.md, API.md, DEPLOYMENT.md, DECISIONS.md, MEMORY.md
```

### F2. Confirm with the user

Show the gap list and ask: *"Your wiki is missing [X, Y, Z]. Want me to generate them now? I'll pull context from your existing wiki files and ask only what I still need."*

Let the user trim the list — they may have intentionally skipped some files.

### F3. Generate only the missing files

For each missing file:
1. Read the existing wiki files first — extract every fact that's already documented to avoid re-asking.
2. Read the relevant section of `references/interview-guide.md`.
3. Ask only the questions that aren't already answered by the existing wiki or codebase scan.
4. Generate using the template from `assets/templates/`.
5. Add a row for the new file to the CLAUDE.md "Wiki Index".

Keep interviews tight — existing wiki files should answer most questions. If you can infer something confidently, do so and note it rather than asking.

---

## Mode G — Slim an Existing Wiki

For wikis made before the context budget rules. If you notice these problems during another mode, offer this; don't do it unasked.

1. Report the current cost: line count of CLAUDE.md plus every file it imports with `@` (including imports inside those files).
2. Show the planned changes and wait for confirmation.
3. Replace each `@path` import with a markdown link, and build the Wiki Index table from the template.
4. Move the changelog table to `.claude/wiki/CHANGELOG.md`, keeping every row.
5. Move other long sections out of CLAUDE.md into the wiki file that owns them. Move, don't delete.
6. Add an entry index to MEMORY.md and DECISIONS.md from their existing headings.
7. Check the line count of every other file in `.claude/wiki/`, including custom ones. Each file over 200 lines gets a `## Index` section index near the top, built from its existing headings (see Context Budget).
8. Report the new CLAUDE.md line count and which files got an index.

---

## Mode A — Create Wiki from Scratch

### A1. Scan the codebase (if files are accessible)

Before interviewing, try to read the project to auto-answer as many questions as possible. Look for:

- `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `build.gradle` → language, framework, scripts
- `docker-compose.yml`, `Dockerfile`, `.env.example` → infra, services, environment
- `/src`, `/app`, `/lib`, `/api` folder structure → architecture shape
- Test files and test runner config → testing conventions
- Database migration files or ORM models → schema
- CI/CD config (`.github/workflows/`, `Makefile`) → deployment pipeline
- IaC files (`terraform/`, `*.tf`, `pulumi.yaml`, `cdk.json`, `*.bicep`, `ansible/`) → infrastructure layer
- Existing `README.md` → project description and setup

Extract everything you can. **Do not ask the user for things you can already infer from the files.**

### A2. Check for IaC files

Scan for infrastructure-as-code signals:

| File / Pattern | IaC Tool |
|---|---|
| `*.tf` / `terraform/` / `.terraform/` | Terraform |
| `pulumi.yaml` / `Pulumi.*.yaml` | Pulumi |
| `cdk.json` / `lib/*.ts` with `aws-cdk` dep | AWS CDK |
| `*.bicep` / `azuredeploy.json` | Azure Bicep / ARM |
| `serverless.yml` / `serverless.ts` | Serverless Framework |
| `ansible/` / `playbook.yml` | Ansible |
| `helm/` / `Chart.yaml` | Helm (Kubernetes) |
| `k8s/` / `*.yaml` with `kind: Deployment` | Raw Kubernetes manifests |

**If any are found:** set `INFRA = true` — INFRA.md will be generated.
**If none found:** set `INFRA = false` — skip INFRA.md, keep infra notes in DEPLOYMENT.md.

### A3. Detect project type

Determine the project type from the scan. This drives which wiki files to generate:

| Project Type | Wiki Files to Generate |
|---|---|
| Full-stack web app | All: CLAUDE.md + CONVENTIONS, ARCHITECTURE, DATABASE, TOOLING, LIBRARIES, API, DEPLOYMENT, DECISIONS, MEMORY + INFRA (if IaC detected) |
| API / backend service | CLAUDE.md + CONVENTIONS, ARCHITECTURE, DATABASE, TOOLING, LIBRARIES, API, DEPLOYMENT, DECISIONS, MEMORY + INFRA (if IaC detected) |
| Frontend only | CLAUDE.md + CONVENTIONS, ARCHITECTURE, TOOLING, LIBRARIES, DECISIONS, MEMORY |
| CLI tool / script | CLAUDE.md + CONVENTIONS, ARCHITECTURE, TOOLING, LIBRARIES, DECISIONS, MEMORY |
| Library / SDK | CLAUDE.md + CONVENTIONS, ARCHITECTURE, LIBRARIES, API, DECISIONS, MEMORY |
| Data / ML project | CLAUDE.md + CONVENTIONS, ARCHITECTURE, DATABASE, TOOLING, LIBRARIES, DECISIONS, MEMORY |
| Unknown / mixed | Ask the user, then decide |

Always generate CLAUDE.md, MEMORY.md (even if empty — it will fill over time), and CHANGELOG.md.

### A4. Detect language & confirm default practices

→ Read `references/language-playbooks.md` and find the matching playbook for the detected language(s).

Using the playbook, present a confirm-list to the user **before** the interview. Keep it short and skimmable. Present **both** conventions and library defaults in one pass — don't split into two separate conversations:

> "I detected this is a **[Language] / [Framework]** project. Here's what I'll apply by default — confirm, swap, or add anything:
>
> **Conventions**
> ✅ [Practice from playbook]
> ✅ [Practice from playbook]
>
> **Libraries**
> 📦 State: [default] | 📦 Auth: [default] | 📦 ORM: [default] | 📦 Testing: [default] | ...
> (showing common categories for this stack — full list in references/language-playbooks.md)"

User responses:
- **"Looks good" / no changes** → accept all, proceed to A3
- **"Remove X"** → drop that practice, note the override
- **"Change X to Y"** → substitute and record the reason if given
- **"Add Z"** → append to the list
- **Unknown language** → skip the playbook, ask in A3 instead: *"What are your team's top 3–5 conventions and go-to libraries?"*

**Always ask at the end of the confirm step:** *"Are there any libraries your team explicitly avoids? I'll add them to the 'Never Use' list in LIBRARIES.md."*

**Monorepo:** If multiple languages are detected, confirm each language's practices separately, grouped by service/package.

Record confirmed conventions as the **conventions baseline** (pre-fills CONVENTIONS.md).
Record confirmed libraries as the **library baseline** (pre-fills LIBRARIES.md with Locked status).
Any override where the user chose a non-default library → also queue an ADR entry for DECISIONS.md.

### A5. Brainstorm with the user

→ Read `references/brainstorm-guide.md` before starting — it has curated option sets per section.

**This step runs for all projects — greenfield or existing.** After confirming language defaults, before generating anything, identify which sections have real architectural choices and have a back-and-forth conversation about each one.

#### What counts as a "real choice"

A section has a real choice if:
- There are 2+ viable options with meaningfully different trade-offs
- The wrong choice now is hard to undo later
- The user hasn't already made it explicit

Sections that almost always have real choices:
- **Architecture** — monolith vs services, how layers are separated, sync vs async
- **Database** — which store(s), schema strategy, relationships vs documents
- **Libraries** — especially for auth, state, ORM, API style, testing
- **API design** — REST vs GraphQL vs tRPC, versioning, response shape
- **Deployment** — hosting strategy, environments, CI/CD approach

Sections that rarely need brainstorming (just document what they do):
- TOOLING.md — usually determined by the language/framework
- CONVENTIONS.md — mostly covered by the language playbook
- MEMORY.md — starts empty, fills over time
- DECISIONS.md — generated from the brainstorm outcomes

#### How to run the brainstorm

1. **Identify** which sections have open choices based on what you know so far.
2. **Announce** the plan: *"Before I generate anything, I want to think through [X, Y, Z] with you — these are the sections where the choices matter most. Won't take long."*
3. **Go one section at a time.** For each:
   - Present the 2–3 most viable options for this project's context
   - Give a one-line trade-off for each (not a lecture)
   - Ask what fits best — or share a recommendation with reasoning if the answer seems clear
   - Let the user push back, ask questions, or explore
   - **Reach a conclusion before moving to the next section**
4. **Don't present every option that exists** — curate to what's actually relevant for this project size, team, and constraints. A solo todo app doesn't need a Kafka vs RabbitMQ discussion.
5. **Keep each section's conversation tight** — 2–4 back-and-forth exchanges max. If it's going longer, the user is exploring, not deciding — help them converge.

#### Brainstorm format per section

```
**[Section: e.g. Database]**

Given [what I know about the project], here are the realistic options:

**Option A — [Name]**
Best if: [when this fits]
Trade-off: [what you give up]

**Option B — [Name]**
Best if: [when this fits]
Trade-off: [what you give up]

**Option C — [Name]** *(if genuinely different)*
Best if: [when this fits]
Trade-off: [what you give up]

My lean: [recommendation + one-sentence reason, if the answer seems clear]
What fits your situation?
```

#### Capture conclusions as you go

After each section concludes, note the decision internally — these feed directly into:
- DECISIONS.md (the why behind each choice)
- LIBRARIES.md (which libs were chosen and why)
- ARCHITECTURE.md (the shape of the system)
- DATABASE.md (which stores and why)

Don't generate files yet — collect all conclusions first, then generate in A4.

#### When to skip a section's brainstorm

- User already stated the choice clearly ("we're using PostgreSQL, no discussion needed")
- The project is an existing codebase — the choice was already made; just document it
- The section has no meaningful options given the constraints (e.g. "we're on AWS, so S3 for storage — no discussion needed")

In these cases, acknowledge the choice and move on: *"Got it — I'll document [choice] in [file]. Moving on to [next section]."*

---

### A6. Interview for remaining gaps

After the brainstorm, there will still be factual gaps the brainstorm didn't cover — specific commands, folder paths, team rules, etc.

Tell the user: *"Great — I'll use those conventions. I just have a few things I couldn't infer from the code:"*

→ Read `references/interview-guide.md` for the full question bank organized by wiki file.

Skip any question already answered in the brainstorm or the language playbook confirm step (e.g. don't ask "what test runner?" if the playbook + scan already confirmed pytest).

Keep it conversational. Ask no more than 5–7 questions at a time. Group related questions. If the user doesn't know something, mark it as `[TBD]` and move on. The brainstorm already did the heavy lifting — this should be 3–5 questions max.

---

### A7. Generate the wiki files

Generate files one at a time, clearly announcing each one. Use the templates:
→ Read `assets/templates/` for the canonical template for each wiki file.

Rules for generation:
- **Never leave a section blank.** Use `[TBD — fill in after X]` with a hint about where to get the info.
- **Be specific.** Prefer `npm run dev` over "run the dev server". Extract real commands from scanned files.
- **Cross-reference.** Give every generated wiki file a row in the CLAUDE.md Wiki Index, as a markdown link `[FILENAME.md](.claude/wiki/FILENAME.md)`. Never use `@` imports.
- **Be opinionated.** For DECISIONS.md, suggest reasonable defaults if the user hasn't made a decision yet — label them `[Proposed]`.

#### Mermaid Diagrams & Knowledge Graphs

Add a Mermaid diagram when it says something in fewer tokens than prose: many connections, branching flows, multi-step sequences, or entity relationships. These render in GitHub, Notion, Obsidian, and most dev tools.

- **Replace, don't duplicate.** Delete the prose the diagram covers. Keep only what it can't show, such as reasons and warnings.
- **Skip it when text is shorter.** A single link, a short linear list, or flat facts (names, commands, settings) belong in a sentence, list, or table.
- **Keep it small.** Short node labels, no styling, about 15 nodes at most; split larger ones by domain.

| Wiki File | Diagram Type, When Needed | Shows |
|---|---|---|
| ARCHITECTURE.md | `graph TD` or `C4Context` — system component map | Services, how they connect |
| DATABASE.md | `erDiagram` — entity-relationship diagram | Tables, FK relationships, cardinality |
| DEPLOYMENT.md | `graph LR` — pipeline flow | CI steps, environment promotion |
| DECISIONS.md | `graph TD` — decision tree (optional, for complex ADRs) | Options considered, path taken |
| API.md | `sequenceDiagram` — auth or request flow | Client → API → DB sequence |
| MEMORY.md | None required | Prose log is sufficient |

**Format:**
````markdown
```mermaid
erDiagram
    USERS ||--o{ POSTS : "has many"
    POSTS ||--o{ COMMENTS : "has many"
    USERS {
        uuid id PK
        string email
        timestamp created_at
    }
```
````

Generate diagrams from what you know — infer from schema files, folder structure, and interview answers. Mark uncertain connections with a `%% TBD` comment inside the diagram block.

### A8. Write the files

Output each file to its correct path:
- `CLAUDE.md` → project root (or confirm location with user)
- All others → `.claude/wiki/FILENAME.md`

After writing, show the user a summary:
```
✅ Wiki created:
├── CLAUDE.md
└── .claude/wiki/
    ├── ARCHITECTURE.md
    ├── CONVENTIONS.md
    └── ... (etc)

Next: As you make architectural decisions or fix tricky bugs, update MEMORY.md and DECISIONS.md to keep the wiki alive.
```

---

## Mode B — Add New Wiki File

1. Ask: *"Which wiki file do you want to add? (e.g. DATABASE.md, LIBRARIES.md, API.md, or a custom one like INTEGRATIONS.md)"*
2. Read the existing `CLAUDE.md` to understand the project context.
3. Interview the user using only the relevant section from `references/interview-guide.md`.
4. Generate the new file using the appropriate template from `assets/templates/`.
5. Add a row for the new file to the CLAUDE.md "Wiki Index", with a "Read when" trigger.
6. Write both files.

---

## Mode C — Update Existing Wiki File

### C0. Route new content to the right file

When the user wants to add something but hasn't said which file, use this table to decide where it belongs — then confirm before writing:

| What the user wants to add | Route to |
|---|---|
| A new library, package, or tool the team is adopting | LIBRARIES.md — add a row with status and rationale |
| A library the team is banning or migrating away from | LIBRARIES.md — add to the "avoid" or "migrating from" section |
| A rule about how code should be written | CONVENTIONS.md |
| A non-negotiable guardrail ("always do X", "never do Y") | CLAUDE.md — Global Guardrails section |
| Why a technology or pattern was chosen | DECISIONS.md — new ADR entry |
| A bug that was tricky to solve | MEMORY.md — Bug Runbook entry |
| A gotcha, surprise, or "don't try this" warning | MEMORY.md — Gotcha or Dead End entry |
| A new service, component, or major folder | ARCHITECTURE.md + update diagram |
| A new database table, collection, or schema change | DATABASE.md + update ER diagram |
| A new API endpoint or route group | API.md |
| A new environment or deployment step | DEPLOYMENT.md |
| A new infrastructure resource | INFRA.md (if exists) |
| A new dev command or setup step | CLAUDE.md — Core Dev Commands table |
| Something that doesn't fit any existing file | Ask: *"This looks like a new topic — want me to create a custom wiki file for it (e.g. PAYMENTS.md, FEATURE-FLAGS.md)?"* → Mode B |

If the content fits an existing file, proceed to C1. If it warrants a new file, switch to Mode B.

### C1. Read before writing

Always read the target file before editing. Never overwrite content you haven't seen.

### C2. Identify the scope of the change

| Change type | What to edit |
|---|---|
| New fact or rule | Add a section or row — don't touch unrelated content |
| Correcting wrong info | Replace only the wrong part — note why it changed |
| Switching library/tool (X → Y) | Update the primary file + cascade (see C3) |
| New DB table or API route | Add to DATABASE.md or API.md + update the Mermaid diagram |
| Architecture change | ARCHITECTURE.md + update the component diagram + check CLAUDE.md guardrails |
| New convention established | CONVENTIONS.md — and check if CLAUDE.md Global Guardrails needs updating |

### C3. Cascade map — always check these secondary files

When you update one file, check whether any of these also need edits:

| Primary file updated | Also check |
|---|---|
| ARCHITECTURE.md | CLAUDE.md (guardrails, wiki index), DEPLOYMENT.md |
| DATABASE.md | ARCHITECTURE.md (if a new service was added), API.md (if schema affects responses) |
| LIBRARIES.md | CLAUDE.md (Core Library Stack table), DECISIONS.md (if the swap is a deliberate choice) |
| CONVENTIONS.md | CLAUDE.md (Global Guardrails if it's a non-negotiable rule) |
| TOOLING.md | CONVENTIONS.md (if it changes how code is formatted or built) |
| API.md | ARCHITECTURE.md (if a new service or route group was introduced) |
| DEPLOYMENT.md | INFRA.md (if infra changed), CLAUDE.md (if dev commands changed) |

### C4. Surgical edit vs full regeneration

- **Surgical edit** (default): add, replace, or remove only the changed section. Preserve all other content.
- **Full regeneration** (only when): the file's structure is fundamentally wrong, or more than ~60% of the content is stale.

If regenerating, re-read the template from `assets/templates/` and re-interview for any gaps before writing. Follow A6 for the interview and A7 for generation rules.

### C5. Mermaid diagram check

After any prose edit, ask: *does the diagram in this file still match what I just wrote?*
- If the diagram is now wrong, update it in the same edit.
- If there is no diagram and one would be shorter than the prose (see A7), replace the prose with it.

### C6. Finalize

- Update the `Last updated: YYYY-MM-DD` line at the top of every file you touched.
- Add a row at the top of the table in `.claude/wiki/CHANGELOG.md` for each file changed (create it from `assets/templates/CHANGELOG.md` if missing):
  `| [date] | [filename] | [what changed] | Claude |`

## Mode D — Save Shared Memory

This mode activates in two ways:
- **User triggers it** by saying "save this to the wiki", "remember this", "add this to memory", etc.
- **Claude triggers it** when it detects the conversation has produced something worth preserving:
  - A non-obvious bug was solved
  - An architectural decision was reached
  - A library/tool gotcha was discovered
  - A pattern was established ("we agreed we'll always do X")
  - A dead-end was confirmed ("don't try Y because Z")

### When Claude should prompt

At natural conclusion points (problem solved, decision made), if the insight fits any of:
- A tricky root cause that took time to find → MEMORY.md
- A decision with trade-offs → DECISIONS.md
- A newly discovered gotcha or library quirk → MEMORY.md
- A convention that was established → CONVENTIONS.md

Say: *"This looks worth saving to the project wiki so future sessions (and teammates) have it. Want me to add it to [MEMORY.md / DECISIONS.md / CONVENTIONS.md]?"*

If yes, proceed. If no, drop it.

### Writing the shared memory entry

1. Read the current target wiki file.
2. Synthesize the insight from the conversation — don't just dump the chat. Extract:
   - What the symptom/question was
   - What the root cause / conclusion was
   - What the fix / decision / rule is
   - Any "don't do X" warnings
3. Write a tight, dated entry in the appropriate format (see templates).
4. Tag the entry with `[Shared by: <user or "team">]` so future readers know it's lived experience, not assumed.
5. Update the file, and add a row for the entry to its index.

### Shared memory storage (cross-session, multi-user)

The wiki files ARE the persistent storage. Writing to `.claude/wiki/MEMORY.md` (or DECISIONS.md, CONVENTIONS.md) is what makes a memory survive across sessions and visible to all teammates — no separate storage API is needed.

Don't load `MEMORY.md` whole at session start. When a task touches an area, check the index at the top of the file and read only the matching entries, so known gotchas and dead ends surface before coding begins.

---

## Mode E — Auto-Update Check

This mode runs **once, at the end of any session where code changes were made**. It is not silent — always ask before writing.

Mode E covers structural code changes (new files, schema, deps, routes). It does **not** re-cover insights already captured by Mode D in this session — skip MEMORY.md, DECISIONS.md, and CONVENTIONS.md if Mode D already wrote to them.

### What triggers the check

After making any of these kinds of changes, evaluate whether the wiki is now stale:

| Change Made | Potentially Stale Wiki File |
|---|---|
| New file/folder added to project structure | ARCHITECTURE.md |
| DB schema changed (migration, new model) | DATABASE.md + CLAUDE.md commands |
| New dependency added (`package.json`, etc.) | TOOLING.md + LIBRARIES.md |
| New API route or endpoint created | API.md |
| Deployment config changed | DEPLOYMENT.md |
| IaC files changed (`*.tf`, `pulumi.yaml`, etc.) | INFRA.md |

> **Note:** Bug fixes → MEMORY.md, decisions → DECISIONS.md, and new conventions → CONVENTIONS.md are handled by Mode D at the moment they happen. Don't ask about them again here unless Mode D was skipped.

### The check flow

1. After the coding work is done, scan what changed in this session.
2. Identify which wiki files are now potentially out of date (from the table above).
3. If any are stale, say:

   *"I noticed we [added a new table / changed the API / added a dependency]. The wiki might be out of date — want me to update [DATABASE.md / API.md / TOOLING.md]?"*

4. If yes: follow Mode C for each affected file (surgical edit, cascade check, diagram check, changelog entry).
5. If no: acknowledge and move on. Don't ask again in the same session.

**Never update wiki files silently.** Always confirm first. The user might have reasons to delay.

### Full drift audit (only when the user asks to review or sync the wiki)

| Signal to check | Compare against | Flag if... |
|---|---|---|
| `package.json` / `pyproject.toml` / `go.mod` dependencies | LIBRARIES.md + TOOLING.md | A key library was renamed, replaced, or had a breaking version change |
| `/src`, `/app`, `/lib` folder structure | ARCHITECTURE.md | A top-level folder or service isn't documented |
| Migration files or ORM models | DATABASE.md | Schema changes aren't reflected |
| API route files | API.md | Route groups aren't listed |
| `.github/workflows/`, `Makefile`, CI config | DEPLOYMENT.md | Pipeline steps have changed |
| IaC files (`*.tf`, `pulumi.yaml`, etc.) | INFRA.md | Resources or modules aren't documented |

---

## Reference Files

- `references/interview-guide.md` — Full question bank per wiki file (includes INFRA.md section)
- `references/brainstorm-guide.md` — Curated option sets per section for the brainstorm phase (A3)
- `references/language-playbooks.md` — Default best practices per language/framework (JS/TS, Python, Go, Ruby, Rust)
- `assets/templates/CLAUDE.md` — CLAUDE.md template
- `assets/templates/LIBRARIES.md` — Library choices & rationale template
- `assets/templates/CONVENTIONS.md` — Conventions template
- `assets/templates/ARCHITECTURE.md` — Architecture template
- `assets/templates/MEMORY.md` — Memory/bug log template
- `assets/templates/DATABASE.md` — Database template
- `assets/templates/TOOLING.md` — Tooling template
- `assets/templates/API.md` — API template
- `assets/templates/DEPLOYMENT.md` — Deployment template
- `assets/templates/INFRA.md` — Infrastructure template (conditional — only when IaC detected)
- `assets/templates/DECISIONS.md` — ADR log template
- `assets/templates/CHANGELOG.md` — Wiki changelog template

## General Rules

- **CLAUDE.md is always the entry point.** It must link all other wiki files, without importing them (see Context Budget).
- **Keep files focused.** Each wiki file owns one domain. Don't bleed content across files.
- **Agents read this.** Write for a reader with no prior context. Be explicit, not implicit.
- **Commands must be runnable.** Any command in the wiki must be copy-pasteable and correct.
- **MEMORY.md is a living log.** Each entry must have a date, symptom, root cause, and fix.
- **DECISIONS.md uses ADR format.** Status: [Proposed | Accepted | Deprecated | Superseded by X]
- **Diagrams replace prose where shorter.** Never describe the same thing in both. See A7 for when and which type.
- **Diagrams must stay in sync.** When updating prose, check if the Mermaid diagram also needs updating.
- **Shared memories are tagged.** Always add `[Shared by: ...]` to Mode D entries.
- **Never auto-update silently.** Always propose wiki changes and wait for confirmation (Mode E).
- **LIBRARIES.md is a constraint file.** When writing code, always check it before suggesting any package. Never suggest a library in the "avoid" list or an alternative to a "Locked" choice.
