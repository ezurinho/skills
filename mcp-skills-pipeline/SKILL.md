---
name: mcp-skills-pipeline
description: Ingest MCP skill resources into tools ChromaDB and run retrieval-based MCP tool calling. Use when working on mcp_skills, mcp_server, or tool routing.
---

# MCP Skills Pipeline

## Layout

- `mcp_server/server.py` — FastMCP server (`mcp-test-tools`) with test tools + multiple skill resources
- `mcp_server/skills_registry.py` — canonical skill registry (`math`, `text`, `utility`)
- `mcp_server/skills/*.md` — per-skill tool catalogs exposed as MCP Resources
- `mcp_skills/` — client, ingest, chat

## Commands

```zsh
# 1) all skill resources via MCP → vectorize into tools ChromaDB
python -m mcp_skills ingest

# 2) one-turn chat: retrieve tools → call MCP tool → answer
python -m mcp_skills chat "12 加 30 等于多少？"

# 3) built-in demo dialog
python -m mcp_skills demo

# Observability
python -m mcp_skills chat "12 加 30 等于多少？" --debug   # stderr step logs
python -m mcp_skills chat "12 加 30 等于多少？" --otel    # OTLP traces
```

## Observability (debug stage)

Prefer **trace JSONL file** over `--debug` stderr dumps — same pipeline steps are
already span events/attributes, plus duration and parent/child structure.

```zsh
python -m mcp_skills chat "12 加 30 等于多少？" --otel
# writes ./data/otel/traces.jsonl

python -m mcp_skills chat "..." --otel --otel-file data/otel/run.jsonl
```

Inspect:
```zsh
# last span names in one trace
tail -n 20 data/otel/traces.jsonl

# filter one trace_id (jq)
jq -r 'select(.trace_id=="...") | "\(.name)\t\(.duration_ms)ms"' data/otel/traces.jsonl
```

`--debug` is optional (quick stderr glance only). OTLP/Jaeger later: set
`OTEL_EXPORTER_OTLP_ENDPOINT` — file export still works alongside.

## Flow

1. Agent/client connects to MCP server over stdio
2. `list_resources()` / `read_resource(skill://mcp-test-tools/<skill>.md)`
3. Parse each skill's `## Tool:` sections → upsert collection `mcp_tools` under `./data/chroma_tools`
4. On user question: similarity search tools collection → LLM plans tool call → `call_tool` → answer
