---
name: web-context
description: Search the web and read pages as Markdown with Context.dev through the `ctx` command. Use for public-web research, pricing pages, docs and competitor checks, and when WebSearch or WebFetch return thin or blocked results.
---

# Web context

`ctx` lives at `~/.local/bin/ctx`. It reads the API key from `CONTEXT_DEV_API_KEY` or `~/.config/contextdev/key`. Keep the key in Doppler under `CONTEXT_DEV_API_KEY` and never print it.

```bash
ctx search "lemlist pricing 2026" 10      # titles, URLs, snippets
ctx read https://www.lemlist.com/pricing   # full page as Markdown (JS rendered)
ctx read <url> "what does the Pro plan cost monthly?"   # only the relevant passages
```

- Search first, then `ctx read` the pages that matter. Ask a question as the second argument to get passages instead of a whole page, which saves context.
- A search or read costs 1 credit. The free plan has 1,000 credits a month.
- Requests without a key are refused from this machine, so always go through `ctx` or the signed-in `context` MCP server.
- The `context` MCP server (`https://mcp.context.dev/mcp`) gives the same tools plus crawl, map, people and company search, and news. It needs a one-time OAuth sign-in.
- Docs: https://docs.context.dev/llms.txt
