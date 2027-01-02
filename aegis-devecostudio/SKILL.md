---
name: aegis-devecostudio
description: "Master router and authoritative guide for HarmonyOS and Huawei Watch Fit 4 / Fit 4 Pro development with DevEco Studio. Use whenever the user mentions DevEco Studio, HarmonyOS, OpenHarmony, ArkTS, ArkUI, ArkUI.Lite, Lite Wearable, SportWatch, Smart Wearable, Huawei Watch Fit 4, Fit 4 Pro, Watch GT, hdc, hvigorw, ohpm, hilogtool, DevEco Assistant, Wear Engine, .hap signing, UDID, Error 40, Error 46, Error 103, Error 00401014, or wants to route between installed HarmonyOS skills and MCP servers (harmonyos-mcp, harmony-tools, harmony-mcp)."
version: 1.1.0
author: aegis
---

# Aegis DevEco Studio Master Router & Watch Fit 4 Guide

Single canonical entry point for **DevEco Studio**, **HarmonyOS**, and **Huawei Watch Fit 4 / Fit 4 Pro** app development. Routes every request to the exact installed skill, MCP server, and reference document — with **zero hardcoded machine paths**.

## 0. Hard Invariants (Always Enforce)
1. **Resolve every tool path at runtime.** Read `$env:DEVECO_HOME`, `$env:DEVECO_STUDIO_HOME`, `$env:DEVECO_SDK_HOME`, `$env:OHPM_HOME`, `$env:USERPROFILE`, `$env:LOCALAPPDATA`, `Get-Command`, and `npm root -g`. Never hardcode drive letters, usernames, or install directories.
2. **Never confuse Lite Wearable with Smart Wearable.**
   - **Watch Fit 4 / Fit 4 Pro, Fit 3, Watch GT / D / Ultimate** = **Lite Wearable (SportWatch)** → **FA model**, **JavaScript + HML + CSS (ArkUI.Lite)**, `config.json` with `"deviceType": ["liteWearable"]`, manual signing + **DevEco Assistant** sideload.
   - **Watch 4 / Watch 5** = **Smart Wearable** → **Stage model**, **ArkTS `.ets` + ArkUI**, `module.json5` with `"deviceTypes": ["wearable"]`, wireless `hdc` debugging.
3. **Never trust desktop preview or compilation alone.** Sensors, wearing state, crown, barometer, Wear Engine, permissions, and firmware API checks require real hardware testing.
4. **Never copy-paste deprecated or non-Lite APIs into `liteWearable`.** Check the target project's installed SDK `*.d.ts` declarations (`@reserved ["liteWearable"]` / `SystemCapability.*.Lite`) before writing code.
5. **Run pre-flight before blaming code.** Execute `scripts/doctor.ps1` (from this skill directory) to verify env vars, CLIs, SDK, MCP entries, and optionally audit a project's `config.json`, icons, label key length, and SDK versions.

## 1. Evidence Priority (Conflict Resolution)
When documentation, AI memory, and tools disagree, resolve in this exact order:
1. **Target physical watch behavior**, firmware build, and observed install/runtime errors.
2. **Project's own config** (`build-profile.json5`, `config.json` or `module.json5`, `oh-package.json5`) and the **installed SDK** (`$env:DEVECO_SDK_HOME/default/**/*.d.ts` and `syscap-version.json`).
3. **Live official Huawei documentation** queried through `harmony-tools` (`search_hmos_doc` → `fetch_hmos_doc` / `read_hmos_doc`).
4. **Verified open-source reference projects** via `hmos-wearable-samples` (`sportwatch-*` for Lite Wearable).
5. **Community guides and skills** (always cross-checked against 1–4).

## 2. Quick Router — Which Reference / Skill / MCP to Use

| User Intent | Read Reference (in this skill) | Activate Companion Skill(s) | Primary MCP Server & Tools |
|---|---|---|---|
| **Watch Fit 4 / Fit 4 Pro UI, layout, sensors, crown** | `references/watch-fit4-profile.md` | `huawei-lite-watch-development`, `hmos-wearable-samples` | `harmony-tools`: `search_hmos_doc` |
| **Checking which JS / `@system.*` / `@ohos.*` / HMS Lite API works** | `references/lite-wearable-apis.md` | `huawei-lite-watch-development` | `harmony-tools`: `search_hmos_doc`, `fetch_hmos_doc`, `read_hmos_doc` |
| **Signing `.p12`/`.csr`/`.cer`/`.p7b`, dual UDID, DevEco Assistant, Error `40` / `46` / `103` / `00401014`** | `references/signing-deploy-debug.md` | `huawei-lite-watch-development` | `harmonyos-mcp`: `build`, `parse_app_meta` |
| **Phone ↔ Watch internet/data sync (Wear Engine P2P)** | `references/lite-wearable-apis.md` | `hmos-wearable-samples` (`sportwatch-wear-engine-*`) | `harmony-tools`: `search_hmos_doc` |
| **DevEco env vars, PATH, Android `emulator.exe` collision, `tsx` ESM, CLI** | `references/toolchain-resolution.md` | `harmonyos-build-deploy` | `harmonyos-mcp`: `session_show_defaults` |
| **Building / running / automating on Simulator or Smart Wearable / Phone** | `references/mcp-and-skills-routing.md` | `harmonyos-build-deploy`, `harmonyos-app-lifecycle` | `harmonyos-mcp`: `emu_list`, `emu_start`, `build_install_launch`, `screenshot`, `ui_dump`, `tap_text_and_wait`, `logs_start` |
| **ArkTS / ArkUI Stage model app, companion app, or Watch 4/5** | `references/mcp-and-skills-routing.md` | `arkts-development`, `harmonyos-dev`, `harmonyos-development`, `harmonyos-app-lifecycle` | `harmony-mcp`: `arkts_check`, `build_project` |
| **Code review / pre-release audit / memory & heap check** | `references/watch-fit4-profile.md` | `harmonyos-review`, `huawei-lite-watch-development` | `harmony-mcp`: `arkts_check`; `harmony-tools`: `hmos_jscrash_report` |
| **Crash / build / install triage** | `references/signing-deploy-debug.md` | `harmonyos-app-lifecycle`, `huawei-lite-watch-development` | `harmony-tools`: `hmos_jscrash_report`; `harmonyos-mcp`: `logs_dump`, `wait_for_log` |
| **Finding real working watch samples before writing code** | `references/mcp-and-skills-routing.md` | `hmos-wearable-samples` | — |

## 3. Watch Fit 4 Fast Fact Card
- **Form factor**: Lite Wearable (SportWatch), rectangular portrait **1.82" AMOLED, 408 × 480 px**, ~347 PPI, up to 2000 nits peak.
- **Physical inputs**: Rotating crown (Home) + Side button + touch screen.
- **Sensors**: Accelerometer, Gyroscope, Magnetometer, Optical PPG (Heart Rate), Ambient Light, Barometer.
- **OS line**: HarmonyOS 5.x → 6.0 → 6.1 (Lite Wearable runtime).
- **Config files**: `config.json` (`"deviceType": ["liteWearable"]`), `resources/base/profile/distribution_filter.json` (`screenShape: "rect"`, `screenWindow: ["408*480", "480*408"]` — **never** end any file under `resources/` with `config.json`!).
- **Key install traps**:
  - **Error `40`** → SDK API too high for watch firmware, `label` string key > 22 chars, missing/wrong-size `icon.png`/`icon_small.png` (`80×80` & `114×114`), or missing `"liteWearable"` in `deviceType`.
  - **Error `46`** → `reqPermissions` entries in `config.json` missing `reason` and/or `usedScene` (`ability: [".MainAbility"]`, `when: "inuse"`). Verified on physical Watch Fit 4!
  - **Error `103` at 10%** → HarmonyOS 6+ watches validate the **Developer UDID shown in HUAWEI DevEco Assistant** (`SHA-256(serial + pairing MAC)`), which can differ from the legacy Watch UDID.
  - **Error `00401014`** → Running a Stage/ArkTS (`module.json5`) project on Huawei Lite Wearable Simulator (which only runs FA/JS `liteWearable`).
- **Networking rule**: Direct `@system.fetch` is restricted in Europe and on certain iPhone pairings, and capped at **≤ 2 KB headers / ≤ 7 KB transport packet**. Use **Wear Engine P2P** via a companion phone app for reliable internet access.

## 4. Standard Workflow (End-to-End)
1. **Diagnose**: Run `powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\aegis-devecostudio\scripts\doctor.ps1"` (append `-ProjectPath <dir>` when inside a project).
2. **Route & Reference**: Open the matching `references/*.md` file and companion skill(s) from Section 2.
3. **Check Samples First**: Query `hmos-wearable-samples` for `sportwatch-*` references before writing non-trivial UI/sensor code.
4. **Verify APIs Against Installed SDK**: Confirm `@system.*` / `@ohos.*` / HMS Lite declarations in `$env:DEVECO_SDK_HOME\default` (or use `harmony-tools:search_hmos_doc`).
5. **Audit Before Build**: Run `huawei-lite-watch-development\scripts\audit_lite_watch_project.ps1` for Lite Wearable JS/HML/heap checks.
6. **Build & Verify**:
   - Simulator / Smart Wearable: use `harmonyos-mcp` (`emu_list` → `emu_start` → `build_install_launch` → `screenshot` / `ui_dump`).
   - Physical Watch Fit 4: manual sign → `hvigorw assembleHap --no-daemon` → copy signed `.hap` to phone `/sdcard/haps` → install via **HUAWEI DevEco Assistant**.

## 5. Skill Conflict Resolution Hierarchy
1. **Hardware/Firmware reality & security** (real device constraints, signing/secret hygiene — never put `.p12` passwords, `.cer`, or `.p7b` keys in git).
2. **Lite Wearable platform boundaries** (`huawei-lite-watch-development` beats general ArkTS/Web/React rules on `liteWearable`).
3. **Official SDK declarations & docs** (installed `*.d.ts` + `harmony-tools:search_hmos_doc` beat cached summaries).
4. **Code quality & architecture** (`harmonyos-review` / `arkts-development` for Stage/ArkTS modules).
5. **Speed / convenience** (never skip API or signing verification to save a step).

## 6. Reference Index
- [watch-fit4-profile.md](references/watch-fit4-profile.md) — Hardware, display, controls, sensors, ArkUI.Lite layout & memory rules.
- [lite-wearable-apis.md](references/lite-wearable-apis.md) — SDK-verified `@system.*`, `@ohos.*`, HMS `*.Lite` SysCaps, and Wear Engine P2P architecture.
- [signing-deploy-debug.md](references/signing-deploy-debug.md) — Manual signing, dual-UDID HarmonyOS 6+ workflow, DevEco Assistant, and Error `40`/`46`/`103`/`00401014` matrix.
- [mcp-and-skills-routing.md](references/mcp-and-skills-routing.md) — Complete verified 55-tool MCP catalog + all 8 companion HarmonyOS skills.
- [toolchain-resolution.md](references/toolchain-resolution.md) — Zero-hardcode runtime discovery, Android `emulator.exe` collision prevention, `tsx` ESM launcher note, and CLI cheatsheet.
- [doctor.ps1](scripts/doctor.ps1) — Zero-hardcode diagnostic & Lite Wearable project pre-flight script.
