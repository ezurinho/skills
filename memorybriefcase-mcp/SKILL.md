---
name: memorybriefcase-mcp
description: Use MemoryBriefcase MCP tools to load and update portable user briefcases (structured memory). Use when the user wants persistent context, identity, project facts, or cross-tool memory.
---

# MemoryBriefcase (MCP)

## Prerequisites

- The MCP server is declared in this plugin’s root `mcp.json`.
- Set `MEMORYBRIEFCASE_MCP_TOKEN` in your environment to a valid MemoryBriefcase MCP token (from **Dashboard → MCP setup** on [memorybriefcase.com](https://memorybriefcase.com)). Restart Cursor after changing env vars.

## When to use

- User asks to remember, recall, or sync durable preferences and facts across sessions or tools.
- User references “briefcase”, “MemoryBriefcase”, or portable memory.

## Tools (summary)

| Tool | Use |
|------|-----|
| `get_memory` | Read all memory or one dot-notation key |
| `set_memory` | Set a key |
| `delete_memory` | Remove a key |
| `list_memory_keys` | List keys |
| `merge_memory` | Deep-merge JSON |
| `summarize_memory` | Markdown summary |
| `resolve_context` | Semantic retrieval for a prompt |
| `get_history` | Snapshot history |

Optional parameter: `briefcase_id` (defaults to `"default"`).

## Practices

- Prefer `merge_memory` for structured updates; use `set_memory` for single keys.
- Do not print the raw token. Use masked or no token in logs.
