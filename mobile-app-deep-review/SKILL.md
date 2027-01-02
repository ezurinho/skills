---
name: mobile-app-deep-review
description: "Use when a mobile app (iOS or Android) must be verified end to end before real people use it daily: persona-driven simulator QA, a prioritised bug list, a fix loop, a re-verification and a ship gate."
---
# Mobile app deep review

The goal is to find the bugs a real user would hit in week one before they hit them. Unit tests passing is not enough. Drive the app like a person would, as several kinds of people, on the lowest and newest supported devices.

## 0. Ground rules (set these first)
- **Environment.** Test against a dev or staging backend, never prod. Use throwaway test accounts. Never use the owner's real photos, contacts or health data. Use stock or generated fixtures instead.
- **Separate tree.** Run QA in its own git worktree, pinned to the commit under test. Testers report bugs and do not commit. A separate builder fixes them, so testing and fixing don't trample each other.
- **Constrained machines.** One simulator at a time. Never run parallel builds. Use limited build jobs. Check the load average before heavy steps.
- **Survive interruptions.** Write results to a report file (for example `qa-<build>.md`) after every item. A resumed tester continues from the first item with no result.
- **Secrets.** Never print keys or tokens. No prod deploys, store uploads or emails from the QA pass.

## 1. Map the surface
Read the repo's agent docs, the feature list, recent commits and earlier QA reports. List every user-facing feature, every permission prompt, every background job (sync, scans, notifications, widgets, intents, Live Activities) and every backend endpoint the app calls. Note what changed since the last verified build. New code gets the most scrutiny.

## 2. Write the checklist
For each area, write concrete checks with expected results. Always include:
1. **Sign-in and onboarding.** Cover every path. Kill and relaunch mid-onboarding: it should resume. Check that the copy matches the buttons actually shown.
2. **Goals and settings.** Look for internally consistent numbers across every screen, and no preselected choices the user didn't pick.
3. **Core logging and creation flows.** Time them. Check retries, undo and edit. Check offline queuing, then sync exactly once with no duplicates.
4. **AI features.** Check speed, that streaming completes with no hangs, low-confidence flags and the user's saved data being preferred.
5. **Background and passive features.** Check what leaves the device, and whether it matches the privacy copy. Never auto-act on uncertain matches. Stop and Cancel must actually stop.
6. **Maps and location.** Cover the live screen, controls, panning and recenter, collapsible panels, lock mode and recovery after the app is killed.
7. **Platform integrations.** Cover the Health or Fit permission sheets, widgets, intents, notifications and deep links. Each must work when the permission is declined, with manual fallbacks.
8. **Auth over time.** Check token refresh, then relaunch more than a few minutes later. The user must still be signed in, and the refreshed tokens must actually be persisted. Keep in mind that a short test session never exercises this.
9. **Account boundaries.** Check sign-out, then a new account on the same device: nothing may be inherited. Check export, delete account, and server-side isolation between two users.
10. **Accessibility and appearance.** Check light and dark mode, the largest Dynamic Type size, VoiceOver labels and duplicate hidden elements, and floating bars that steal taps.
11. **Stability.** Check cold relaunch state and crash logs.
12. **Agent or integration connectors (MCP, share sheets).** Check every platform option and complete one real auth round trip.

## 3. Run as personas
Run at least two personas, for example a brand-new user who follows every prompt and a messy returning user who declines permissions, goes offline and switches accounts. Run on the lowest supported device and the newest one. Use the UI test driver or XCUITest/Espresso to tap, swipe and handle system alerts. Take a screenshot at each checkpoint. When something fails, dig to a root cause using logs, the network response shape and keychain or storage writes, not just the symptom.

## 4. Report
For each bug, give its severity (blocker, major, minor or polish), repro steps, expected vs actual, the suspected file or line, and a screenshot. Also report:
- A PASS, FAIL or UNTESTABLE checklist.
- A separate list of things only a real device can verify, such as on-device ML, real GPS, the camera, real push delivery and long-running auth.
- Whether a blocker also affects the live or prod build, so it can be hotfixed now.

## 5. Fix loop
Hand the full list to the builder, one commit per fix, with a regression test where possible. Fix prod-affecting blockers first. Hotfix prod from a tree that matches what's live, with the minimal change, and record the rollback version. Then re-run the full unit, UI and backend suites cleanly.

## 6. Re-verify and ship gate
Re-test every fixed item and anything that couldn't be confirmed, such as hangs and auth round trips, on the dev backend. Ship only when:
- There are no open blockers or majors.
- The suites are green.
- The owner has the list of real-device checks to do on their own phone in their first session.

## 7. Hand-off to the owner
Send a short summary: what was tested, what was found, what was fixed, what's live, and the exact real-device checks for them. Keep the report file and screenshots where the owner and other agents can find them.
