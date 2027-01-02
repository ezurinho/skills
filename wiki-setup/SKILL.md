---
name: wiki-setup
description: >
  Initialize a new Obsidian wiki vault with the correct structure, special files, and configuration.
  Use this skill when the user wants to set up a new wiki from scratch, initialize the vault structure,
  create the .env file, or says things like "set up my wiki", "initialize obsidian", "create a new vault",
  "get started with the wiki". Also use when the user needs to reconfigure their existing vault or
  fix a broken setup.
---

# Obsidian Setup — Vault Initialization

You are setting up a new Obsidian wiki vault (or repairing an existing one).

## Step 1: Create .env

If `.env` doesn't exist, create it from `.env.example`. Ask the user for:

1. **Where should the vault live?** → `OBSIDIAN_VAULT_PATH`
   - Default: `~/Documents/obsidian-wiki-vault`
   - Must be an absolute path (after expansion)

2. **Where are your source documents?** → `OBSIDIAN_SOURCES_DIR`
   - Can be multiple paths, comma-separated
   - Default: `~/Documents`

3. **Want to import Claude history?** → `CLAUDE_HISTORY_PATH`
   - Default: auto-discovers from `~/.claude`
   - Set explicitly if Claude data is elsewhere

4. **Have QMD installed?** → `QMD_WIKI_COLLECTION` / `QMD_PAPERS_COLLECTION`
   - Optional. Enables semantic search in `wiki-query` and source discovery in `wiki-ingest`.
   - If unsure, skip for now — both skills fall back to `Grep` automatically.
   - Install instructions: see `.env.example` (QMD section).

## Step 2: Create Vault Directory Structure

```bash
mkdir -p "$OBSIDIAN_VAULT_PATH"/{raw/assets,wiki,.obsidian}
```

- `.obsidian/` — Obsidian's own config. Creates vault recognition.
- `raw/` — Immutable raw source documents (articles, papers, images, data files). The LLM reads but never modifies them. `raw/assets/` stores downloaded images.
- `wiki/` — All wiki pages live here as `.md` files.

Classification is done via the `category:` frontmatter field and `index.md`, not subdirectories.

## Step 3: Create Special Files

### CLAUDE.md

Create a `CLAUDE.md` at the vault root with essential instructions for any LLM operating in the vault:

```markdown
# Obsidian Wiki Vault

This is a wiki vault. Wiki pages live in the `wiki/` directory as `.md` files.

## Structure
- Wiki pages: `wiki/*.md` (classified by `category:` frontmatter field)
- Raw sources: `raw/` (immutable, never modify)
- Special files: `index.md`, `log.md`, `.manifest.json` (at vault root)
- Obsidian config: `.obsidian/`

## Categories (frontmatter values)
- `concept` — Ideas, theories, mental models
- `entity` — People, orgs, tools, projects
- `source` — Summaries of specific sources
- `synthesis` — Cross-cutting analysis, comparisons
```

### index.md

```markdown
---
title: Wiki Index
---

# Wiki Index

*This index is automatically maintained. Last updated: TIMESTAMP*

## Concepts

*No pages yet. Use `wiki-ingest` to add your first source.*

## Entities

## Sources

## Synthesis
```

### log.md

```markdown
---
title: Wiki Log
---

# Wiki Log

- [TIMESTAMP] INIT vault_path="OBSIDIAN_VAULT_PATH" categories=concept,entity,source,synthesis
```

## Step 4: Create .obsidian Configuration

Create minimal Obsidian config for a good out-of-box experience:

### .obsidian/app.json
```json
{
  "strictLineBreaks": false,
  "showFrontmatter": false,
  "defaultViewMode": "preview",
  "livePreview": true
}
```

### .obsidian/appearance.json
```json
{
  "baseFontSize": 16
}
```

## Step 5: Recommend Obsidian Plugins

Tell the user about these recommended community plugins (they install manually):

1. **Dataview** — Query page metadata, create dynamic tables. Essential for a wiki.
2. **Graph Analysis** — Enhanced graph view for exploring connections.
3. **Templater** — If they want to create pages manually using templates.
4. **Obsidian Git** — Auto-backup the vault to a git repo.

## Step 6: Verify Setup

Run a quick sanity check:
- [ ] Vault directory exists with: `raw/`, `raw/assets/`, `wiki/`, `.obsidian/`
- [ ] `CLAUDE.md` exists at vault root
- [ ] `index.md` exists at vault root
- [ ] `log.md` exists at vault root
- [ ] `.env` has `OBSIDIAN_VAULT_PATH` set
- [ ] `.obsidian/` directory exists
- [ ] Source directories (if configured) exist and are readable

Report the results and tell the user they can now:
1. Open the vault in Obsidian (File → Open Vault → select the directory)
2. Run `wiki-status` to see what's available to ingest
3. Run `wiki-ingest` to add their first sources
4. Run `claude-history-ingest` to mine their Claude conversations
5. Run `wiki-status` again anytime to check the delta
