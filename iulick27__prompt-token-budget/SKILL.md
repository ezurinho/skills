---
name: iulick27__prompt-token-budget
description: Estimates prompt token counts and API cost across models without calling any API, and proposes meaning-preserving cuts to fit a budget. Use when the user asks what a prompt costs, whether it fits a context window, or how to shrink it.
---

# Prompt Token Budget

## Overview

Estimate what a prompt costs before you send it: tokens, context-window fit,
USD per call / day / month, and a ranked list of cuts that remove filler
without changing the instruction. No API keys, no network, no dependencies.

## When to use it

- "How many tokens is this prompt?" / "Will it fit in a 128k context?"
- "What does this cost if we run it 10,000 times a day?"
- "Shrink this prompt to under 4,000 tokens without losing meaning."
- "Compare the cost of this prompt on GPT-4o vs Claude vs Gemini."

## Workflow

1. Save the prompt to a file. Plain text becomes one user message; a JSON
   chat (`{"messages": [{"role": ..., "content": ...}]}`) keeps roles.
2. Run the core:

   ```bash
   python scripts/main.py prompt.txt --models gpt-4o,claude-sonnet-4-5 --calls 10000 --budget 4000
   ```

3. Read the report: token estimate, per-model fit, per-call and per-day cost,
   ranked cuts, and the budget plan.
4. To get the shortened prompt, re-run with `--apply`:

   ```bash
   python scripts/main.py prompt.txt --budget 4000 --apply -o prompt.min.txt
   ```

5. Use `--json` for a machine-readable report, `--prices my_prices.json` for
   your own rate table.

## Example

Input (`prompt.txt`):

```text
Please note that you are a helpful assistant for a support team. I would like you to answer customer questions clearly. Thank you in advance.

Rules:
- Be concise.
- Be concise.
---

Keep in mind that you must never invent order numbers.
```

Command:

```bash
python scripts/main.py prompt.txt --budget 60 --calls 10000 --reply-tokens 300
```

Output (excerpt):

```text
Messages: 1   Characters: 238   Estimated tokens: 61
Model                    Fits ctx   In $/call Out $/call        Day $        Month $
gpt-4o                   yes         0.000152   0.003000      31.5200         945.60
claude-sonnet-4-5        yes         0.000183   0.004500      46.8300        1404.90
gemini-2.0-flash         yes         0.000006   0.000120       1.2600          37.80

Cuts (ranked by tokens saved):
  1. remove-filler      saves   18 tokens (29.5%) - Drop politeness and hedge phrases...
  2. drop-duplicates    saves    6 tokens ( 9.8%) - Remove sentences repeated verbatim...
  3. tidy-markdown      saves    3 tokens ( 4.9%) - Remove horizontal rules...
```

## Output contract

- **Text report**: token estimate, tokens by role, a model table
  (`Fits ctx`, input/output cost per call, cost per day and per month), ranked
  cuts with the removed text preview, and the budget plan.
- **JSON report** (`--json`): `input.tokens_estimate`, `input.tokens_by_role`,
  `models[].{model, context_window, fits_context, headroom_tokens,
  cost_per_call_usd, cost_per_day_usd, cost_per_month_usd}`,
  `cuts[].{name, tokens_saved, pct_saved, removed_preview}`,
  `budget_plan.{cuts_to_apply, tokens_after, meets_budget}`,
  `unknown_models[]`, `warnings[]`.
- **`--apply`**: writes the prompt with the budget-plan cuts applied; inline
  code, URLs and markdown links are never touched.

## Honesty rules

- Token counts are a heuristic estimate (usually within ~10-15% for English).
  Say "estimate" in the answer; never present it as an exact bill.
- Prices come from `assets/model_prices.json` (list prices, USD per 1M tokens,
  as of 2025). They are editable data, not a live quote. Unknown model names
  are listed under `unknown_models` and never guessed.
- `cost_per_call_usd` includes `--reply-tokens` (assumed output tokens). Say
  what assumption was used.

## Verification checklist

- [ ] `python -m pytest tests -q` passes.
- [ ] `python scripts/lint_skill.py .` scores 100/100.
- [ ] The report mentions the token estimate, not a guaranteed count.
