---
name: markdown-tools
description: >
  Use local CLI tools for all markdown operations instead of writing custom scripts.
  Applies whenever working with markdown files — linting, querying, extracting, transforming,
  restructuring, converting formats, or generating documents from templates.
  Trigger on: markdown linting, fixing markdown, extracting sections/headings/links/tables,
  restructuring markdown, converting markdown to/from HTML/DOCX/PDF/RST/LaTeX,
  querying markdown structure, generating documents from templates, TOC generation,
  frontmatter extraction, markdown table manipulation, checking markdown style.
  Even if the user doesn't say "markdown" explicitly, use this skill when the task involves
  .md files, document conversion, or structured text processing that these tools handle.
allowed-tools: Bash(markdownlint-cli2 *), Bash(mq *), Bash(jinja2 *), Bash(pandoc *), Bash(git rev-parse *)
---

# Markdown Tools

Three CLI tools and one Python library handle markdown operations. Use them instead of
writing custom Python scripts, shell pipelines with sed/awk, or regex-based processing.

## Tool Selection

| Task | Tool |
| --- | --- |
| Lint or fix markdown style | `markdownlint-cli2` |
| Query, extract, filter, or transform markdown content | `mq` |
| Convert between formats (md, html, docx, pdf, rst, latex, etc.) | `pandoc` |
| Generate documents from templates with variable substitution | `jinja2` (command line) |

When a task spans multiple tools, chain them. For example: extract a section with `mq`,
convert it with `pandoc`, lint the result with `markdownlint-cli2`.

---

## markdownlint-cli2

Lints and auto-fixes markdown files. Every invocation must pass an explicit
`--config` pointing at a `.markdownlint-cli2.jsonc` file.

### Config resolution

Resolve the config path before running the tool, in this order:

1. **Repository root** — `$(git rev-parse --show-toplevel)/.markdownlint-cli2.jsonc`
   of the repo that owns the target files, if that file exists.
2. **Legacy config at the repository root** — if there is no `.markdownlint-cli2.jsonc`
   but a legacy `.markdownlint.{jsonc,json,yaml,yml}` exists, check the decline record:
   `${XDG_STATE_HOME:-$HOME/.local/state}/markdown-tools/declined-upgrades` (one repo
   root per line). If this repo's root is already listed, use the legacy file as-is via
   `--config` without asking. Otherwise ask the user whether to upgrade to the
   company-standard `.markdownlint-cli2.jsonc`. Make clear in the question that
   upgrading **replaces** the legacy rules with the standard — it does not migrate them.
   - **Upgrade**: copy this skill's `.markdownlint-cli2.jsonc` (the company standard)
     to the repo root verbatim. Do not carry the legacy rules forward — adopting the
     standard is the point of the upgrade. Delete the legacy file — a leftover
     `.markdownlint.*` in the same tree overrides `--config` per-rule, silently
     defeating the new file. Then show the user the discarded legacy rules so they
     can confirm no repo-specific requirement depended on them.
   - **Decline**: append the repo root to the decline record so the question is never
     repeated for this repo, then use the legacy file as-is via `--config`:

     ```bash
     mkdir -p "$(dirname "$declines")" && echo "$root" >> "$declines"
     ```

3. **Skill fallback** — otherwise, the `.markdownlint-cli2.jsonc` that ships in
   this skill's directory (next to this SKILL.md; installed at
   `~/.claude/skills/skill-markdown-tools/.markdownlint-cli2.jsonc`).

```bash
# Resolve once per invocation, then pass explicitly
root="$(git rev-parse --show-toplevel)"
declines="${XDG_STATE_HOME:-$HOME/.local/state}/markdown-tools/declined-upgrades"
config="$root/.markdownlint-cli2.jsonc"
if [[ ! -f "$config" ]]; then
  legacy="$(ls "$root"/.markdownlint.{jsonc,json,yaml,yml} 2>/dev/null | head -1)"
  if [[ -n "$legacy" ]]; then
    rg -qxF "$root" "$declines" 2>/dev/null  # no match → ask about upgrading first
    config="$legacy"
  else
    config=~/.claude/skills/skill-markdown-tools/.markdownlint-cli2.jsonc  # no config at all
  fi
fi

markdownlint-cli2 --config "$config" "**/*.md"
```

Never upgrade a legacy config without asking; the file may be shared with other
tooling or edited by teammates.

### Common patterns

```bash
# Lint all markdown in a directory
markdownlint-cli2 --config "$config" "**/*.md"

# Lint specific files
markdownlint-cli2 --config "$config" README.md docs/DESIGN.md

# Auto-fix fixable issues
markdownlint-cli2 --config "$config" --fix "**/*.md"

# Exclude directories with # prefix
markdownlint-cli2 --config "$config" "**/*.md" "#node_modules" "#.venv"

# Lint stdin, apply fixes, write stdout (editor integration)
markdownlint-cli2 --config "$config" --format < input.md > output.md
```

### Inline suppression

<!-- markdownlint-capture -->
```markdown
<!-- markdownlint-disable MD013 -->
Long line that's OK here
<!-- markdownlint-enable MD013 -->

<!-- markdownlint-disable-next-line MD033 -->
<div>Allowed HTML</div>
```
<!-- markdownlint-restore -->

### Exit codes

- `0` — no errors
- `1` — lint errors found
- `2` — tool failure

---

## mq — Markdown Query

A jq-like query language for markdown. This is a powerful tool — prefer it over writing
Python or shell scripts for any markdown content manipulation.

Read `references/mq-reference.md` for the full syntax and function catalog.
Below are the most common patterns.

### Selectors

```bash
mq '.h' doc.md              # All headings
mq '.h1' doc.md             # Only h1 headings
mq '.h2' doc.md             # Only h2 headings
mq '.link' doc.md           # All links
mq '.link.url' doc.md       # Just the URLs
mq '.code' doc.md           # Code blocks
mq '.list' doc.md           # Lists
mq '.table' doc.md          # Tables
mq '.yaml' doc.md           # YAML frontmatter
mq '.image' doc.md          # Images
```

### Filtering

```bash
# Code blocks in a specific language
mq 'select(.code.lang == "python")' doc.md

# Everything except code blocks
mq 'select(!.code)' doc.md

# Headings containing a word
mq '.h | select(to_text(self) | contains("API"))' doc.md
```

### Sections

```bash
# Extract a named section (heading + content until next same-level heading)
mq 'include "section" | nodes | section("Installation")' doc.md

# Generate a table of contents
mq 'include "section" | nodes | sections() | toc()' doc.md

# List all section titles
mq 'include "section" | nodes | sections() | titles()' doc.md
```

### Transformations

```bash
# Promote all headings by 1 level (h2 → h1, h3 → h2, etc.)
mq -U 'nodes | map(decrease_header_depth(1))' doc.md

# Demote all headings by 1 level
mq -U 'nodes | map(increase_header_depth(1))' doc.md

# Convert heading to link
mq '.h | to_link("#" + slugify(to_text(self)), to_text(self), "")' doc.md

# In-place update (replaces file content with query output)
mq -U '<query>' doc.md
```

### Tables

```bash
# Parse and manipulate tables
mq 'include "table" | nodes | tables() | sort_rows(.[0])' doc.md

# CSV to markdown table
mq -I text 'include "csv" | csv_parse(true) | csv_to_markdown_table()' data.csv

# JSON to markdown table
mq -I text 'include "json" | json_parse() | json_to_markdown_table()' data.json
```

### Output formats

```bash
mq -F json '.h' doc.md      # JSON output
mq -F html '.code' doc.md   # HTML output
mq -F text '.h' doc.md      # Plain text (no markup)
```

### Frontmatter

```bash
# Extract frontmatter as parsed dict
mq 'import "yaml" | if (.yaml): yaml::yaml_parse()' doc.md

# Get a specific frontmatter field
mq 'import "yaml" | if (.yaml): yaml::yaml_parse() | get(:title)' doc.md
```

### Key concepts

- **`nodes`** flattens the document into a node array — required for most structural operations
- **`select(condition)`** filters nodes; use `!` to negate
- **`self` / `.`** refers to the current piped value (implicit first argument)
- **`-U` (in-place)** replaces the entire file with query output — no surgical edits
- **`@` operator** converts values: `"text" @ :h1` → `# text`, `"text" @ ">"` → blockquote
- **Modules** (`section`, `table`, `csv`, `json`, `yaml`) must be imported before use

---

## pandoc

Format conversion tool. Use for converting between document formats — not for querying
or transforming markdown content (use `mq` for that).

### Common patterns

```bash
# Markdown to HTML
pandoc -f markdown -t html -o output.html input.md

# Markdown to DOCX
pandoc -o output.docx input.md

# Markdown to PDF (requires LaTeX)
pandoc -o output.pdf input.md

# HTML to Markdown
pandoc -f html -t markdown -o output.md input.html

# RST to Markdown
pandoc -f rst -t markdown -o output.md input.rst

# With table of contents
pandoc --toc -o output.html input.md

# Standalone HTML (with head/body)
pandoc -s -o output.html input.md

# Multiple input files
pandoc -o output.pdf ch1.md ch2.md ch3.md

# Custom template
pandoc --template=mytemplate.html -o output.html input.md

# With metadata
pandoc --metadata title="My Doc" -o output.html input.md
```

Pandoc auto-detects formats from file extensions. Use `-f` and `-t` to override.

---

## jinja2 (CLI)

A command-line wrapper around the
[Jinja2](https://jinja.palletsprojects.com/en/stable/) Python
library. Use for template-based document generation where you need
variable substitution, loops, or conditionals to produce markdown
or other text documents.

### Common patterns

```bash
# Render a template with data from a JSON file
jinja2 template.md.j2 data.json -o output.md

# Render with YAML data
jinja2 template.md.j2 data.yaml -o output.md

# Define variables inline
jinja2 template.md.j2 -D title="Q4 Report" -D author="Alice"

# Read template from stdin
echo '# {{ title }}' | jinja2 -S -D title="Hello"

# Explicitly set data format (auto-detected by default)
jinja2 template.md.j2 data.toml -f toml -o output.md

# Use a specific section from the data file
jinja2 template.md.j2 config.ini -s production -o output.md

# Add a directory to the template search path (for {% include %} / {% extends %})
jinja2 -I templates/ report.md.j2 data.json

# Strict mode — error on undefined variables instead of silently rendering empty
jinja2 --strict template.md.j2 data.json

# Clean whitespace around block tags
jinja2 --trim-blocks --lstrip-blocks template.md.j2 data.json
```

### Supported data formats

`json`, `yaml`/`yml`, `toml`, `ini`, `xml`, `env`, `querystring` — auto-detected
from file extension, or set explicitly with `-f`.

Prefer `jinja2` CLI over writing Python scripts when you need to render a
template with data. Use Python directly only when you need programmatic control
beyond what the CLI offers (custom filters, multi-file generation loops, etc.).

---

## Decision guide

Before writing code, ask: can one of these tools do it?

- "Extract all links from a markdown file" → `mq '.link.url' file.md`
- "Fix trailing whitespace in markdown" → `markdownlint-cli2 --config "$config" --fix file.md`
- "Convert this markdown to a Word doc" → `pandoc -o file.docx file.md`
- "Generate a report from data" → jinja2 template + pandoc for final format
- "Restructure headings" → `mq -U` with heading transforms
- "Get the Introduction section" → `mq` with section module
- "Check markdown style" → `markdownlint-cli2`
- "Build a table from CSV" → `mq` with csv module

Only write custom Python/shell when none of these tools can handle the task.
