---
name: promptx-tools
description: Use Promptx CLI, MCP, and bridge tools for prompt generation, fuzzy search, chat helper, and memory context workflows.
---

# Promptx Tools Skill

## When to use
- You need prompt optimization from local encrypted history.
- You need fuzzy retrieval of prior interactions.
- You need natural-language Q&A with optional shared memory context.
- You need containerized coverage verification.

## Preferred commands (Homebrew binary)

Generate/refine:
```bash
promptx generate "<task>" --context "<context>" --skills handoff-style
promptx refine --json < input.txt
```

Search/ask/chat-helper:
```bash
promptx fuzzy-search "<query>" --repo . --limit 8
promptx ask "<question>" --repo . --skills handoff-style --limit 6
promptx chat-helper "<question>" --repo . --skills handoff-style --include-memory --memory-limit 20
promptx graph --repo . --window 200 --json
promptx commits --repo . --limit 20 --pretty --group-by-assistant
promptx commits --repo . --request "show chats-only history and export markdown report"
```

Insights and diagnostics:
```bash
promptx insights --limit 100
promptx insights --verbose --assistant claude-code --model claude-sonnet-4-6
promptx info
promptx doctor
```

Memory and handoff:
```bash
promptx memory-query "<question>" --limit 10
promptx memory-write "<content>" --tags "tag1,tag2"
promptx resume --from claude-code --to github-copilot --repo . --limit 20
promptx switch --from claude-code --to cursor --repo . --prompt "..." --response "..." --model auto
```

Recording control:
```bash
promptx memory-watch --repo . --watch-claude-code   # start
promptx memory-watch --stop                          # stop
```

Bridge:
```bash
echo '{"action":"chat_helper","passkey":"<pass>","repo":".","query":"<question>","skills":"handoff-style","limit":6,"include_memory":true,"memory_limit":20}' | promptx bridge
echo '{"action":"insights","passkey":"<pass>","repo":".","limit":100}' | promptx bridge
echo '{"action":"graph_overview","passkey":"<pass>","repo":".","window":200,"tools":"github-copilot,cursor,claude-code,kiro"}' | promptx bridge
echo '{"action":"commit_history","passkey":"<pass>","repo":".","request":"show chats-only history and export markdown report"}' | promptx bridge
echo '{"action":"fuzzy_search","passkey":"<pass>","repo":".","query":"<query>","limit":8}' | promptx bridge
echo '{"action":"ask","passkey":"<pass>","repo":".","query":"<question>","skills":"handoff-style","limit":6}' | promptx bridge
echo '{"action":"memory_write","passkey":"<pass>","content":"<content>","tags":"tag1,tag2"}' | promptx bridge
echo '{"action":"memory_query","passkey":"<pass>","query":"<question>","limit":10}' | promptx bridge
echo '{"action":"resume","passkey":"<pass>","repo":".","from_tool":"claude-code","to_tool":"github-copilot","limit":20}' | promptx bridge
echo '{"action":"record_start","repo":"."}' | promptx bridge
echo '{"action":"record_stop"}' | promptx bridge
```

MCP:
```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"chat_helper","arguments":{"passkey":"<pass>","repo_path":".","question":"<question>","skills":"handoff-style","limit":6,"include_memory":"true","memory_limit":20}}}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"insights","arguments":{"passkey":"<pass>","repo_path":".","limit":100}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"graph_overview","arguments":{"passkey":"<pass>","repo_path":".","window":200,"tools":"github-copilot,cursor,claude-code,kiro"}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"commit_history","arguments":{"passkey":"<pass>","repo_path":".","request":"show pretty commit+chat history grouped by assistant and export markdown report for last 25 commits"}}}
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"fuzzy_search","arguments":{"passkey":"<pass>","repo_path":".","query":"<query>","limit":8}}}
{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"ask","arguments":{"passkey":"<pass>","repo_path":".","question":"<question>","skills":"handoff-style","limit":6}}}
{"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"name":"memory_write","arguments":{"passkey":"<pass>","content":"<content>","tags":"tag1,tag2"}}}
{"jsonrpc":"2.0","id":8,"method":"tools/call","params":{"name":"memory_query","arguments":{"passkey":"<pass>","query":"<question>","limit":10}}}
{"jsonrpc":"2.0","id":9,"method":"tools/call","params":{"name":"resume","arguments":{"passkey":"<pass>","repo_path":".","from_tool":"claude-code","to_tool":"github-copilot","limit":20}}}
{"jsonrpc":"2.0","id":10,"method":"tools/call","params":{"name":"record_start","arguments":{"repo_path":"."}}}
{"jsonrpc":"2.0","id":11,"method":"tools/call","params":{"name":"record_stop","arguments":{}}}
{"jsonrpc":"2.0","id":12,"method":"tools/call","params":{"name":"service_status","arguments":{}}}
{"jsonrpc":"2.0","id":13,"method":"tools/call","params":{"name":"context_pack","arguments":{"passkey":"<pass>","repo_path":".","format":"markdown"}}}
{"jsonrpc":"2.0","id":14,"method":"tools/call","params":{"name":"doctor","arguments":{}}}
{"jsonrpc":"2.0","id":15,"method":"tools/call","params":{"name":"protocol_status","arguments":{}}}
```

Container coverage:
```bash
bash ./scripts/test-container-coverage.sh
```

## Output expectations
- Prefer JSON output (`--json`) for automation.
- Include top fuzzy matches and memory session information when available.
- Preserve local-first behavior: never rely on cloud storage for history.
- `record_start` and `record_stop` require no passkey — they only control the daemon.
- `protocol_status`, `doctor`, and `service_status` require no passkey.
