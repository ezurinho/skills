---
name: verify-stack
description: Runs Granite lint/build checks and probes the health endpoint to confirm the demo stack works. Use before demo handoff or after multi-file changes.
---

# Verify Granite stack

## Steps

1. From repo root, run:
   - `npm run lint`
   - `npm run build`
2. Start the API if needed and probe health:
   - `npm run dev --prefix server` (background) OR assume dev server running
   - `curl -s http://localhost:4000/api/health`
3. Report results in three sections:
   - **Lint** — pass/fail with key errors
   - **Build** — pass/fail
   - **Health** — response body or why it could not be checked

Do not modify product code unless fixing a verification failure the user asked you to resolve.
