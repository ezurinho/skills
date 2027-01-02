---
name: pr-checklist
description: Check a branch against the team's pull request checklist before opening a PR. Use when the user is about to open a pull request or asks if a branch is ready.
---

Check the branch against main and report each item as pass / fail / not applicable:

- [ ] Tests added or updated for changed behavior
- [ ] No new lint or type errors (`npm run lint`, `npx tsc --noEmit`)
- [ ] Migrations reviewed for locking operations
- [ ] Feature flag added for risky changes
- [ ] Docs or changelog updated for user-visible changes
- [ ] No secrets, debug logging or commented-out code
