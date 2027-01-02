---
name: proper-code-and-docs
description: Use when writing or editing a README, setup guide, architecture note, API or CLI doc, docstring, code comment, changelog, PR description, or other prose. Keeps docs accurate, runnable, and in plain language. Do not use for code edits that leave the docs correct.
---

# Proper Code and Docs

Agent-written docs often contain invented flags, wrong setup commands, unbuilt features, and marketing filler, or go stale after a code change.

## Accuracy

- Document only what is built. Read the real entry points, routes, CLI parsers, and config before writing. Label planned work as planned.
- Check every command, flag, path, port, and environment variable against the source. Run the commands when it is safe to, and say which ones you did not run.
- When a change alters endpoints, options, environment variables, or setup steps, update the matching docs and `.env.example` in the same task. Put placeholders in `.env.example`, never real values.
- Keep existing notes that are still correct. Change only what is stale or what you were asked to change.

## Plain Writing

- State what the project does, what it needs, its inputs and outputs, and its known limits.
- Use direct verbs (`is`, `has`, `returns`) instead of `serves as`, `stands as`, `boasts`, or `features`.
- Cut filler: "In order to" becomes "To", "Due to the fact that" becomes "Because", and "It is important to note that" goes away.
- Avoid inflated words such as `delve`, `pivotal`, `testament`, `tapestry`, `seamless`, `robust`, `vibrant`, `groundbreaking`, `underscore`, `evolving landscape`, and `enterprise-grade`. Keep a word when it is the correct technical term, such as "robust regression".
- Go easy on em dashes, bold text, and forced groups of three. Use no emojis or decorative dividers unless asked.
- Leave out chat phrases such as "Great question!", "Certainly!", and "I hope this helps!".
- Do not end on a generic positive line such as "The future looks bright". Stop when the facts are done.
- Vary sentence length so the text sounds like a person wrote it.
- Match the tone and format of the project's existing docs.

## Example

Bad:
A `README.md` says the app "seamlessly leverages distributed caching", lists `python run_prod.py`, which does not exist, and omits two required keys from `.env.example`.

Good:
After reading `pyproject.toml` and `app/main.py`, the README says "This service validates API tokens and returns order data", gives the working `uvicorn app.main:app` command, lists the real `/api/orders` endpoint, and matches `.env.example`.
