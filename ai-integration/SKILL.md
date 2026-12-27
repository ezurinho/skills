# AI Integration

> **Version:** 1.0.0 | **Updated:** 2026-04-02 | **Category:** Backend / Full-Stack

## When to Activate

- Integrating Claude API or any LLM into an application
- Building chat interfaces, AI assistants, or copilot features
- Implementing streaming AI responses in a UI
- Managing multi-turn conversations with context
- Building RAG (retrieval-augmented generation) pipelines
- Creating AI-powered form flows, summarisation, or classification
- Persisting conversation context across sessions
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, or SerenaTech

## Core Rules (always enforce)

1. **Use the Anthropic SDK, not raw HTTP.** Official TypeScript and Python SDKs provide type safety, streaming helpers, retries, and error handling. Never build raw fetch calls to the Messages API.
2. **Always stream responses.** Use `.stream()` for all user-facing AI output. Never make users wait for a full completion. Show tokens as they arrive.
3. **System prompt is sacred.** Place all persistent instructions, persona, rules, and format requirements in the `system` parameter. Never mix system instructions into user messages.
4. **Structure prompts with XML tags.** Claude performs best with `<context>`, `<instructions>`, `<examples>`, `<output_format>` tags. Use them consistently.
5. **Manage context window explicitly.** Track token usage. Summarise or truncate old messages before hitting the limit. Never silently drop context.
6. **Never expose API keys client-side.** All Claude API calls must go through your backend. Frontend sends user input to your API route; backend calls Claude.
7. **Handle all stop reasons.** Check `stop_reason` on every response: `end_turn`, `max_tokens`, `tool_use`, `stop_sequence`. Handle each case explicitly.
8. **Use prompt caching for repeated context.** For RAG documents, system prompts, and tool definitions that repeat across calls, use prompt caching to cut latency and cost.
9. **Cite sources in RAG.** When using retrieved documents, use Claude's Citations feature or structured output to attribute answers to specific source chunks.
10. **Rate limit and retry gracefully.** Implement exponential backoff for 429/529 errors. Show users a clear "AI is busy" state, never a raw error.

## Model Selection (April 2026)

| Model | ID | Context | Best For |
|---|---|---|---|
| Claude Opus 4.6 | `claude-opus-4-6` | 1M tokens | Complex reasoning, code, long-form, agentic |
| Claude Sonnet 4.6 | `claude-sonnet-4-6` | 1M tokens | Balanced speed/quality, default for most apps |
| Claude Haiku 4.5 | `claude-haiku-4-5-20251001` | 200K tokens | Fast classification, extraction, simple tasks |

**Default to Sonnet 4.6** for most application features. Use Opus for complex analysis or agentic flows. Use Haiku for high-volume, low-latency tasks (classification, extraction, routing).

## Prompt Engineering Checklist

1. Clear system prompt with role, constraints, output format
2. XML tags for structure (`<context>`, `<task>`, `<rules>`, `<format>`)
3. Few-shot examples for non-obvious output formats
4. Chain-of-thought for complex reasoning (or use extended thinking)
5. Explicit output format specification (JSON schema, markdown, etc.)
6. Temperature: 0 for deterministic tasks, 0.3-0.7 for creative, 1.0 for brainstorming

## Anti-Patterns (never do)

- API key in frontend code or client bundle - backend proxy only
- Raw fetch to Claude API - use official SDK
- Blocking (non-streaming) responses for user-facing features
- Unbounded conversation history (will exceed context window)
- System instructions mixed into user messages
- Ignoring `stop_reason` (especially `max_tokens` truncation)
- Hardcoded model IDs without a config variable
- RAG without source attribution
- Missing error/loading/empty states in AI UI

## File Map

| What | File | Use for |
|---|---|---|
| Claude API + SDK | `templates/claude-api-sdk.ts` | Messages, system prompts, tool use, error handling |
| Streaming responses | `templates/streaming-responses.tsx` | SSE streaming, token-by-token UI, abort handling |
| Multi-turn conversations | `templates/multi-turn-conversations.ts` | History management, summarisation, token counting |
| RAG pipeline | `templates/rag-pipeline.ts` | Chunking, embedding, retrieval, reranking, citations |
| AI-powered forms | `templates/ai-form-flows.tsx` | Dynamic forms, AI extraction, validation, suggestions |
| Context persistence | `templates/context-persistence.ts` | Session storage, DB persistence, cache strategies |
| Sources | `references/sources.md` | Official Anthropic docs, RAG architecture refs |
| Full example | `examples/ai-chat-interface.tsx` | Complete chat UI with streaming, history, context |

## Quality Gate

Before shipping any AI integration:

- [ ] API key in environment variable, never in client code
- [ ] Using official Anthropic SDK (not raw HTTP)
- [ ] Streaming enabled for all user-facing responses
- [ ] System prompt separated from user messages
- [ ] Prompts use XML tags for structure
- [ ] `stop_reason` handled (end_turn, max_tokens, tool_use)
- [ ] Context window tracked, old messages summarised/truncated
- [ ] Prompt caching enabled for repeated context (RAG docs, tools)
- [ ] Rate limit errors handled with retry + user feedback
- [ ] Loading state shown immediately on submit
- [ ] Error state shown on failure (not raw error)
- [ ] RAG sources cited in response
- [ ] Conversation history persisted across page reloads

## Authoritative Sources

| Topic | Source |
|---|---|
| Claude API Messages | [platform.claude.com/docs](https://platform.claude.com/docs/en/api/python/messages/create) |
| Streaming Messages | [docs.anthropic.com/streaming](https://docs.anthropic.com/en/api/messages-streaming) |
| Client SDKs (TS + Python) | [docs.anthropic.com/sdks](https://docs.anthropic.com/en/api/client-sdks) |
| TypeScript SDK | [platform.claude.com/docs/sdks/typescript](https://platform.claude.com/docs/en/api/sdks/typescript) |
| Python SDK | [platform.claude.com/docs/sdks/python](https://platform.claude.com/docs/en/api/sdks/python) |
| Prompt engineering (Claude 4) | [docs.anthropic.com/prompt-engineering](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/claude-4-best-practices) |
| XML tag structuring | [docs.anthropic.com/xml-tags](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/use-xml-tags) |
| Context windows | [platform.claude.com/context-windows](https://platform.claude.com/docs/en/build-with-claude/context-windows) |
| Prompt caching | [docs.anthropic.com/prompt-caching](https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching) |
| Citations | [docs.anthropic.com/citations](https://docs.anthropic.com/en/docs/build-with-claude/citations) |
| Stop reasons | [platform.claude.com/stop-reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) |
| Tool use | [docs.anthropic.com/tool-use](https://docs.anthropic.com/en/docs/build-with-claude/tool-use/overview) |
| Long context tips | [docs.anthropic.com/long-context](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/long-context-tips) |

See `references/sources.md` for expanded notes.
