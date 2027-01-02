---
name: env-blueprint
description: Generate and verify a working environment.yaml for this repo. Use when setting up Devin snapshot environments or when environment.yaml fails validation.
argument-hint: "[path to repo]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
permissions:
  allow:
    - Exec(git)
    - Exec(node)
    - Exec(npm)
    - Exec(python)
    - Exec(pip)
    - Exec(cargo)
    - Exec(go)
---

Produce a working `environment.yaml` for the repository at the given path
(default: current directory).

1. **Detect the stack.** Read the manifests: `package.json`, `pyproject.toml`
   / `requirements.txt` / `Pipfile`, `Cargo.toml`, `go.mod`, `Gemfile`,
   `Dockerfile`, `docker-compose.yml`, `.nvmrc` / `.tool-versions`,
   `Makefile`. Note the package manager, runtime versions, and any
   system-level deps (e.g. `libpq`, `ffmpeg`).

2. **Draft `environment.yaml`.** Write the minimal config: base snapshot,
   setup commands in dependency order (install → env → migrations),
   secret names referenced but never values, and the verification command
   the environment must pass (test, lint, or build — pick the cheapest
   meaningful one).

3. **Verify locally.** Dry-run the setup commands in the repo to confirm
   they succeed in order and the verification command exits 0. Fix the
   yaml until it does. Do not commit secrets or read `.env` files into
   the conversation — reference them by name only.

4. **Report.** Show the final `environment.yaml` and the output of the
   verification run. Flag anything you had to guess.
