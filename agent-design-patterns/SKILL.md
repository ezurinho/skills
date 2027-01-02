---
name: agent-design-patterns
description: Use when designing LLM agents — tool use, planning, ReAct, reflection, multi-agent, memory
---

# Agent Design Patterns

## When to Use
- Building an LLM feature that needs to call tools, APIs, or databases based on user intent
- A task requires multiple reasoning steps that cannot be collapsed into one prompt
- You need long-running workflows with external state or human approval gates
- Designing memory, planning, or self-correction for a conversational product
- Deciding between a single agent, a pipeline, or a multi-agent system
- Converting a brittle prompt-chain prototype into a reliable production flow

## When NOT to Use
- A single prompt reliably solves the task — agents add latency and failure modes
- Deterministic workflows with no branching — use a regular job or state machine
- Tasks where tool errors are catastrophic and no human-in-the-loop is acceptable
- Latency-critical paths where multiple LLM hops blow the budget

## Core Principles
1. **Start with the simplest pattern:** most "agents" should be a pipeline with one LLM call and validation.
2. **Tools are the surface area:** every tool is a contract the agent can misuse, so validate strictly.
3. **Plans beat ad-hoc loops:** an explicit plan is easier to debug than a free-form ReAct trace.
4. **Reflection adds cost and quality:** use it when stakes are high, not as a default.
5. **Memory is a dependency:** design it explicitly — short-term (context), long-term (store), task-scoped.
6. **Bound the loop:** max steps, max tokens, max wall clock, or the agent will run forever.
7. **Observability over cleverness:** traces with tool calls and intermediate outputs are non-negotiable.

## Step-by-Step Execution
1. Write the user goal and success criteria in one paragraph; define what "done" looks like.
2. List required tools with typed inputs, outputs, side effects, and failure modes.
3. Choose a pattern: single-shot, pipeline, ReAct, plan-and-execute, or multi-agent.
4. Define the agent's system prompt: role, available tools, decision rules, stop conditions.
5. Implement a safe tool-calling layer: schema validation, timeouts, rate limits, auth scoping.
6. Add a step budget and a wall-clock deadline; abort cleanly when exceeded.
7. Persist intermediate state (plan, tool results, reflections) in a store keyed by session/task id.
8. Add a reflection or verification pass only where measurable quality gains justify the cost.
9. Instrument: one span per step, tool, and model call; log inputs, outputs, errors, decisions.
10. Evaluate end-to-end on a task set; track success rate, steps per task, cost per task, and failure modes.

## Key Patterns / Examples

```text
# Pattern: Pipeline (preferred default)
classify → extract → validate → respond     # each step is one LLM or code call

# Pattern: ReAct loop
loop:
  thought: what should I do next?
  action: call tool X with Y
  observation: result
  until: answer_ready or step >= MAX_STEPS

# Pattern: Plan-and-execute
plan = planner_llm(goal)            # list of typed sub-tasks
for step in plan:
  result = executor(step)           # small model or code
answer = synthesizer_llm(results)

# Pattern: Multi-agent (use sparingly)
supervisor → [researcher, coder, reviewer] → supervisor → result
```

```typescript
// Typed tool contract
export interface Tool<I, O> {
  readonly name: string;
  readonly description: string;
  readonly inputSchema: ZodType<I>;
  readonly outputSchema: ZodType<O>;
  run(input: I, ctx: ToolContext): Promise<O>;
}

// Bounded agent loop
async function runAgent(goal: string, tools: Tool<unknown, unknown>[], ctx: AgentContext) {
  for (let step = 0; step < ctx.maxSteps; step++) {
    const decision = await llm.chooseToolOrAnswer(goal, ctx.history, tools);
    if (decision.type === "answer") return decision.text;
    const tool = tools.find(t => t.name === decision.tool);
    if (!tool) throw new UnknownToolError(decision.tool);
    const input = tool.inputSchema.parse(decision.args);
    const output = await withTimeout(tool.run(input, ctx), ctx.toolTimeoutMs);
    ctx.history.push({ step, tool: tool.name, input, output });
  }
  throw new StepBudgetExceededError(ctx.maxSteps);
}
```

## Anti-Patterns

**Bad:**
```python
while True:
    response = llm(history)
    if "FINAL" in response: break
    history.append(response)  # no step limit, no validation, no tool schema
```

**Good:**
```python
for step in range(MAX_STEPS):
    decision = parse_decision(llm(history))
    if decision.is_answer: return decision.text
    output = run_tool(decision.tool, validate(decision.args))
    history.append((decision, output))
raise StepBudgetExceeded
```

**Bad:** Three-agent conversation for a task one prompt solves — triples cost, adds drift.
**Good:** Start single-agent; upgrade to multi-agent only when evaluation shows real gains.

## Checklist
- [ ] Goal and success criteria written in one paragraph
- [ ] Every tool has typed input, output, timeout, and auth scope
- [ ] Chosen pattern justified by evaluation, not fashion
- [ ] Step budget, token budget, and wall-clock deadline enforced
- [ ] Intermediate state persisted for resumability and debugging
- [ ] Tool errors handled without crashing the loop
- [ ] Reflection/verification added only where it pays off
- [ ] Observability: span per step and tool call
- [ ] End-to-end success rate and cost tracked on a task set
- [ ] Human-in-the-loop gates for irreversible actions
- [ ] Prompt-injection defences on tool-returned content
- [ ] Agent prompts and tool schemas versioned in source control

## Common Pitfalls
- **Infinite loops** — missing or mis-parsed stop conditions; always bound with step and time.
- **Tool hallucination** — agent invents nonexistent tools; enforce a strict allowlist and strict parsing.
- **Over-trusting tool output** — treat returned content as untrusted data; re-validate.
- **State amnesia** — losing context across steps; persist and pass a compact summary.
- **Too many tools** — beyond a dozen, the model confuses them; group or route.
- **Cascading retries** — each layer retries, multiplying cost; set retries at one place.

## Further Reading
- "ReAct: Synergizing Reasoning and Acting in Language Models" (Yao et al.) — original ReAct paper
- Anthropic "Building Effective Agents" post — practical single-agent patterns
- "Toolformer" and "Gorilla" papers — tool-calling research background
- LangGraph and OpenAI Assistants documentation — reference implementations of agent state
- Simon Willison's notes on prompt injection via tool output — current mitigation patterns
