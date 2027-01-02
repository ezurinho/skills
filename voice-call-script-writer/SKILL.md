---
name: voice-call-script-writer
description: Writes a short 2 to 3 question AI voice call script for leadloop as a JSON file. It sets the greeting, questions, branch phrases, do-not-call handling and the hang-up line.
summary: Turn a company name, offer and goal into a ready-to-load leadloop call script JSON.
version: 1.0.0
tags: [sales, voice-ai, call-script, leadloop, automation]
keywords: [ai voice call, cold call script, lead qualification, call script json, leadloop]
use_cases: [write a short qualification call script, create a leadloop call script file, plan a follow-up call flow]
---

# Voice call script writer

Use this skill when the user wants a short phone script for an AI voice agent, in the leadloop `call_script.json` shape.

## What it does

The script builds a JSON file with:

- `greeting`: a short opening that names the company and says why it is calling.
- `questions`: 2 or 3 questions. Each has an `id`, the `text`, the `type` (`open`, `yes_no` or `choice`), and an optional `choices` list.
- `branches`: what the agent says when the answer is positive, negative, or unclear.
- `do_not_call`: the phrase used when the person asks not to be called again.
- `closing`: a short thank-you and next step.

## Rules

- Keep the call under 90 seconds. That means 2 or 3 questions with short text.
- Never claim the agent is a human. The greeting says it is an assistant or virtual agent.
- Never use pressure, false deadlines or made-up claims about the offer.
- Always include the do-not-call phrase and the opt-out step.
- Do not invent facts about the company. Use only what the user gives. If a field is missing, ask before running.

## Steps

1. Collect from the user: company name, offer in one line, the goal of the call, and the tone (friendly, formal or brief). Ask for the questions if the user has their own.
2. Run the script:

```bash
python make_call_script.py --company "Acme Agency" --offer "lead follow-up service" --goal "book a 15 minute call" --tone friendly --output call_script.json
```

3. Show the user the JSON and a plain-English summary of the flow.
4. Remind the user: only call people who agreed to be called, keep the do-not-call list, and follow local call rules.

## Options

| Option | Meaning |
|--------|---------|
| `--company` | Your or the client's company name (required) |
| `--offer` | The offer in one short line (required) |
| `--goal` | What a good call ends with (required) |
| `--agent-name` | Name the assistant uses (default "the assistant") |
| `--tone` | `friendly`, `formal` or `brief` (default `friendly`) |
| `--question` | Add your own question. Repeat the flag for up to 3 questions. |
| `--output` | JSON file to write (required) |

## Output shape

```json
{
  "version": 1,
  "meta": {"company": "...", "goal": "...", "tone": "friendly", "max_seconds": 90},
  "greeting": "...",
  "questions": [{"id": "q1", "text": "...", "type": "open"}],
  "branches": {"positive": "...", "negative": "...", "unclear": "..."},
  "do_not_call": "...",
  "closing": "..."
}
```

## Limits

- This skill writes a script only. It does not place calls and does not need any API key.
- Check the script with the person who owns the offer before a live call.
