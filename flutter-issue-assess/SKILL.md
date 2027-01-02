---
name: flutter-issue-assess
description: Evaluates a Flutter GitHub issue's validity, gathers code and contributor context, reproduces and refines the reported steps locally, determines affected platforms, compares native platform and peer framework behavior, and produces a decision report on what Flutter should do. Use when assessing, investigating, triaging in depth, or deciding how to act on a single GitHub issue in flutter/flutter, flutter/packages, or related Flutter repositories. Don't use for reviewing pull requests (use flutter-pr-review) or batch team triage queues (use flutter-triage).
---

# Flutter Issue Assessment

This skill guides the agent in investigating a single Flutter GitHub issue and
writing an evidence-backed assessment report (`output/<org>_<repo>_<number>_assessment.md`).
The goal is to give a maintainer everything needed to decide whether the issue
is valid, why the behavior happens today, whether the provided reproduction
steps hold up, which platforms are affected, how native platforms and other
frameworks handle the same case, and what concrete action Flutter should take.

Never post comments, apply or remove labels, close or reopen issues, or
otherwise act on GitHub. Only write the local report.

## Prerequisites

1. Python 3 (standard library only; no `pip` packages required).
2. Either `$GITHUB_TOKEN` or an authenticated `gh` CLI (`gh auth status` —
   `fetch_issue_context.py` automatically falls back to `gh auth token`).
3. Recommended for local reproduction and git history: a local checkout of
   `flutter/flutter` (or `flutter/packages`) with a runnable `<checkout>/bin/flutter`
   target (Dart VM `flutter test`, Chrome, or Linux desktop).

## Files in this skill

| File | Purpose |
| --- | --- |
| [scripts/fetch_issue_context.py](scripts/fetch_issue_context.py) | Fetches the issue, comments, timeline, reporter history, linked/cross-referenced issues and PRs (including open fix PR diffs/CI/reviews), triage anomalies, and recent commit history of candidate files. |
| [resources/report_template.md](resources/report_template.md) | Structure and required sections of the final assessment report. |
| [../flutter-pr-review/resources/flutter_best_practices.md](../flutter-pr-review/resources/flutter_best_practices.md) | Flutter framework team best practices (API design, Material spec scope, platform parity, breaking changes, and testing). |

## Workflow

### 1. Get the issue URL and fetch context

Confirm you have a GitHub issue URL (`https://github.com/<org>/<repo>/issues/<number>`).
If the user gave a pull request URL instead, stop and use `flutter-pr-review`.

Run the context fetcher (pass `-P` if your current working directory may contain
modules like `calendar/` that shadow Python's standard library):

```bash
python3 -P <skill_dir>/scripts/fetch_issue_context.py <ISSUE_URL>
```

This prints `<skill_dir>/tmp/<org>.<repo>.<number>`, containing:

* `digest.md`: condensed summary of metadata, reporter history, comments,
  timeline label/reference events, triage anomalies, cross-referenced PRs, and
  candidate file history. **Read this in full first.**
* `context.json`: complete raw API data when `digest.md` truncates long bodies
  or patches.

Once you identify additional affected files in step 2, you can re-run with
`--file packages/flutter/lib/...` (repeatable) or inspect `git log` / `git blame`
directly in a local checkout.

### 2. Gather background: people, triage state, and code history

Establish the full picture before judging validity:

* **Issue type**: Classify early — bug report, regression, performance/memory
  issue, feature/API request, documentation/diagnostics gap, test-framework or
  tooling defect, CI flake, or tracking/umbrella issue. Steps 3–5 adapt based on
  this type (for example, feature requests have no bug to reproduce, and test
  runner bugs compare against peer test harnesses rather than UI widgets).
* **People involved**: Check who filed the issue (`author_association`, employer
  if public, and prior Flutter issues/PRs in `digest.md`), who triaged or
  commented, who authored the affected code recently, and who opened any
  cross-referenced PRs.
* **Triage and duplicate state**: Check priority (`P0`–`P3`), `team-*` routing,
  `workaround available`, `found in release`, reactions, and duplicates. Flag
  anomalies (such as simultaneous `P1` and `P2` labels, multiple `team-*`
  labels, or Material/Cupertino issues still carrying `framework` instead of
  `team-design` + `package` + `p: material_ui` / `p: cupertino_ui`).
* **Affected code and git history**:
  * Prefer a local checkout (e.g. `~/Projects/flutter` or `~/Projects/packages`)
    when available. **Never modify the user's working tree, current branch, or
    stash.**
  * Remotes configured with `git@github.com:...` can hang waiting for an SSH
    key passphrase in non-interactive shells. Fetch over HTTPS instead:
    `git -C <checkout> fetch https://github.com/flutter/flutter.git master --quiet`
    and inspect `FETCH_HEAD` (`git show FETCH_HEAD:<path>`,
    `git log FETCH_HEAD -- <path>`, `git log -S "<symbol>" FETCH_HEAD`).
  * Trace *why* the code looks the way it does today (original PRs, design
    constraints, prior reverts). Check whether Material/Cupertino decoupling
    (`#188444` code freeze in `flutter/flutter` vs. active development in
    `flutter/packages`) affects where a fix belongs.
  * **Existing fix PRs or master fixes**: Check whether the issue was already
    fixed on `master`/`main` since the reporter's version, or whether an open PR
    already targets it. Read any open PR's diff critically — do not assume an
    open PR's approach is complete or safe.

### 3. Evaluate validity skeptically

Separate **whether the underlying problem is real** from **whether the
reporter's explanation or proposed solution is right**:

* **Valid bug**: Unintended crash, wrong rendering/layout/input/semantics,
  state or memory leak, regression, or spec violation in Flutter.
* **Valid feature request / enhancement**: Intentional current gap that fits
  Flutter's scope. Check [flutter_best_practices.md](../flutter-pr-review/resources/flutter_best_practices.md)
  and the [Flutter style guide](https://github.com/flutter/flutter/blob/master/docs/contributing/Style-guide-for-Flutter-repo.md):
  features outside the Material/Cupertino spec default to rejection unless user
  pain is high and maintenance cost is small; APIs must compose cleanly and
  avoid breaking changes.
* **Valid docs / assertion / diagnostics issue**: Runtime behavior is working as
  designed, but documentation or error reporting misleads developers.
* **Partially valid**: Real symptom, but misattributed cause, overstated scope,
  or a proposed fix that breaks other invariants (for example, changing message
  channel replies in a way that triggers `MissingPluginException` elsewhere).
* **Invalid**: User code bug (lifecycle misuse, invalid constraints, unawaited
  async, missing mock in user test), intentional documented behavior where
  changing it would be an unjustified breaking change, third-party package bug
  not caused by Flutter, or unactionable report lacking critical information.
* **Duplicate / Obsolete**: Already tracked in an older canonical issue or
  already fixed at HEAD.

Poke holes in every claim — both the reporter's and any linked PR's:

* What assumptions does the reporter make? Did they leave part of the mechanism
  untraced (e.g. "observed on VM too, didn't trace why")? Trace it yourself.
* Would fixing this break existing apps, golden tests, or `flutter_test`
  invariants?
* Does a proposed fix address only one symptom while leaving adjacent leak paths,
  race conditions, or platforms broken?

### 4. Attempt local reproduction and validate steps

Whenever the issue describes observable runtime, compiler, analyzer, or test
behavior and a local checkout is available, attempt to reproduce it on `master`
(`FETCH_HEAD`):

* **Safety first**: Read every line of the reporter's sample code before running
  it. Never clone arbitrary third-party repos with native build hooks, FFI
  binaries, or suspicious scripts, and never run untrusted executables without
  asking the user.
* **Isolated execution**:
  * Create a temporary detached worktree at `FETCH_HEAD` under
    `<skill_dir>/tmp/<org>.<repo>.<number>/worktree` (so `bin/flutter` and
    `bin/internal/engine.version` match `master` without touching the user's
    branch), and put any scratch app or test under
    `<skill_dir>/tmp/<org>.<repo>.<number>/repro/`.
  * Invoke `<worktree>/bin/flutter` directly (`flutter` and `depot_tools` are
    often not on default non-login `$PATH`; prepend `PATH="$HOME/Projects/depot_tools:$PATH"`
    if `bin/flutter` fails with `vpython3: No such file or directory`).
  * Always remove temporary worktrees (`git worktree remove --force ...`) and
    terminate any background `flutter run` tasks before finishing.
* **Test the reporter's exact steps first**, then probe deeper:
  * Check whether the steps are **accurate**, **incomplete** (missing flags,
    imports, `pubspec.yaml` setup, timing/pump calls, or platform setup),
    **over-complicated** (e.g. requiring `flutter create` + full app when a
    15-line `flutter test` reproduces it), or **inaccurate** (already fixed on
    `master`, or caused by a mistake in the sample itself).
  * Beware of `flutter_test` vs. real-app differences: `FakeAsync` zones,
    `TestPlatformDispatcher`, `ignorePlatformMessages` on web, mocked
    `SystemChannels.navigation` on IO (`_binding_io.dart`), and the Ahem font
    can either mask real-app bugs or create test-only behaviors. Test the
    distinction explicitly when relevant.
  * When the issue alleges a memory leak, performance cliff, or cross-test
    contamination, measure it directly (e.g. `WeakReference` + GC / `runAsync` /
    channel instrumentation) rather than relying only on indirect counters.
  * If you also test a candidate fix or an open PR's patch inside the temporary
    worktree, verify both that the repro passes *and* that existing tests in the
    touched package still pass.
* **When local reproduction is impossible** (requires iOS/macOS/Windows hardware,
  physical mobile peripherals/IME, or is a pure feature request/RFC), state
  clearly what was verified by code inspection vs. runtime execution, and still
  provide a clean, minimal reproduction script or test for someone on that
  platform.

### 5. Determine affected platforms

Do not trust the issue's `platform-*` labels blindly — reporters usually label
only the platform they happened to run on.

* Trace the architectural layer of the root cause:
  * Cross-platform Dart (`packages/flutter/`, `packages/flutter_test/`) —
    typically affects all platforms unless gated by `kIsWeb` or
    `defaultTargetPlatform` / `ThemeData.platform`.
  * Conditional Dart imports (`_binding_io.dart` vs. `_binding_web.dart`,
    `_platform_io.dart` vs. `_platform_web.dart`).
  * Web engine (`engine/src/flutter/lib/web_ui/` — check HTML/CanvasKit/Skwasm
    differences if rendering-related).
  * Shared C++ engine / tester (`engine/src/flutter/shell/common/`,
    `shell/testing/tester_main.cc`, `lib/ui/`).
  * Platform embedders (`shell/platform/{android,darwin,linux,windows,fuchsia}`).
* Run the reproduction across every locally available target that matters (e.g.
  `flutter test` on Dart VM, `flutter test --platform chrome`, or `-d linux` /
  `-d chrome` for live apps).
* Document a clear per-platform breakdown separating **empirically verified**
  from **code-path traced**, and explain *why* mechanisms or symptoms differ
  across platforms (for example, why both VM and Web leak a counter for
  different underlying engine reasons).

### 6. Compare native platforms and other app frameworks

Contextualize the behavior against industry and native standards when
applicable:

* **UI, widgets, input, text, gestures, accessibility, navigation**: Compare
  against native **iOS** (UIKit / SwiftUI), **Android** (Views / Jetpack
  Compose), **Web** (HTML/CSS/DOM standards), and peer frameworks (such as React
  Native or React). Per Flutter's style guide, Flutter generally matches the
  latest native OS behavior for platform mechanics (`defaultTargetPlatform`) and
  design specs for Material/Cupertino.
* **Testing, tooling, lifecycle, or framework infrastructure**: When there is no
  end-user UI widget counterpart, compare how native and peer test/application
  harnesses handle the equivalent boundary — e.g. **XCTest / Swift Testing** on
  iOS, **Espresso / Jetpack Compose `ComposeTestRule`** (`Robolectric` vs.
  instrumented tests) on Android, and **Jest / Vitest + React Testing Library /
  Playwright** on Web (isolation between tests, mock resets, pending async/IPC
  handling, DOM `cleanup()`).
* **Not applicable**: If the issue is strictly internal to Flutter's repo
  plumbing (e.g. a roll script or Blaze/GN build rule), state in 1–2 sentences
  why external comparison does not apply instead of forcing one.

### 7. Write the final report

Write the report to `<skill_dir>/output/<org>_<repo>_<number>_assessment.md`
(for example, `output/flutter_flutter_196291_assessment.md`), following
[resources/report_template.md](resources/report_template.md):

* Pin every source-code citation to the verified commit SHA on GitHub
  (`https://github.com/<org>/<repo>/blob/<sha>/<path>#L10-L20`).
* Distinguish verified facts and measurements from inference.
* End with a decisive, concrete **Recommendation and Next Steps**:
  * **Action**: Fix in `<package/repo>`, revise & land existing PR `#<num>`,
    fix docs only, close as duplicate of `#<num>`, close as working as intended
    (`r: invalid` / `r: solved`), or request repro (`needs repro info`).
  * **Priority & labels**: Calibrate `P0`–`P3` against
    [Flutter's priority definitions](https://github.com/flutter/flutter/blob/master/docs/contributing/issue_hygiene/README.md#priorities)
    (`P0`: build break / shipping blocker / top-tier customer blocker; `P1`: top
    of work list, actively worked; `P2`: important backlog default; `P3`: nice
    to have) and list specific label cleanups.
  * **Technical direction**: Outline the cleanest fix and call out specific traps
    or edge cases any implementation must handle.

Finally, tell the user where the report was written and present a concise
summary of the findings and recommendation.
