---
name: aegis-watch
description: "Complete end-to-end watch app development factory and workflow skill for Huawei Watch Fit 4 / Fit 4 Pro, Lite Wearable (SportWatch), and Smart Wearable projects. Use whenever the user wants to start, scaffold, structure, build, audit, sign, verify, sideload, debug, or document a smartwatch app, automate DevEco Assistant via ADB, handle Error 40 / 46 / 103 / 00401014 or haptobin_tool.jar bugs, set up a watch workspace, or orchestrate aegis-devecostudio together with all installed HarmonyOS skills, MCP servers, and companion tools."
version: 1.1.0
author: aegis
---

# Aegis Watch — End-to-End Watch App Factory & Playbook

Single operational blueprint for taking any smartwatch project — especially **Huawei Watch Fit 4 / Fit 4 Pro (Lite Wearable / SportWatch)** — from **empty folder → real-device-verified, signed, documented app** cleanly, fast, and with **zero hardcoded machine paths or secrets**.

> **Relationship with `aegis-devecostudio`**:
> - **`aegis-devecostudio`** owns the DevEco Studio toolchain, SDK API / SysCap declarations, hardware profile, and MCP/skill routing table.
> - **`aegis-watch`** owns the **complete project lifecycle**: workspace layout, golden FA/Lite scaffolding, automated build/verify/sideload scripts, AGC/signing operations, real-device verification, dark-mode/ADB workarounds, error playbook, and cross-domain tool orchestration.
> - Always load both when building Watch Fit 4 / HarmonyOS watch apps.

## 0. Hard Invariants (Never Break)
1. **Zero hardcoding**: Never embed drive letters, usernames, install paths, ADB serials, device UDIDs, bundle prefixes, or passwords in skills, scripts, or templates. Resolve everything dynamically (`$env:DEVECO_HOME`, `$env:DEVECO_SDK_HOME`, `$env:USERPROFILE`, `Get-Command`, `adb devices`, script parameters).
2. **Secrets & UDID hygiene**:
   - Real watch **Developer UDID**, serial, MAC, `.p12`, `.csr`, `.cer`, `.p7b`, and keystore passwords **never** enter git, `README.md`, `AGENTS.md`, `docs/`, or chat output.
   - Store local device records outside repos (e.g., `$env:USERPROFILE\.huawei\devices.local.json`, ACL-locked to current user / SYSTEM / Administrators).
   - Store project signing files in a gitignored, ACL-locked `<WorkspaceRoot>\.signing\` folder.
3. **Never confuse Lite Wearable with Smart Wearable**:
   - **Watch Fit 4 / Fit 4 Pro, Fit 3, Watch GT / D / Ultimate** → **Lite Wearable (FA model)**: `config.json` (`"deviceType": ["liteWearable"]`), JS/HML/CSS (`ArkUI.Lite`), manual signing, sideload via **HUAWEI DevEco Assistant**.
   - **Watch 4 / Watch 5** → **Smart Wearable (Stage model)**: `module.json5` (`"deviceTypes": ["wearable"]`), ArkTS `.ets`, wireless `hdc` debugging.
4. **Never trust preview or build alone**: Sensors, vibrator, battery, barometer, crown, Wear Engine, permissions, and firmware API acceptance require **real watch verification**.
5. **One root = one app**: Always open the project root containing `build-profile.json5` in DevEco Studio — never open `entry/` alone.
6. **Zero clutter**: Clean temporary files, unused assets, old build logs, and stale dumps after every task.

## 1. End-to-End Watch App Pipeline (7 Stages)

```text
[1] Pre-flight  →  aegis-devecostudio/scripts/doctor.ps1
[2] Scaffold    →  scripts/new_watch_project.ps1  (golden FA/Lite template, zero errors)
[3] Design/Code →  ArkUI.Lite rules + hmos-wearable-samples + installed SDK *.d.ts
[4] Audit       →  huawei-lite-watch-development/scripts/audit_lite_watch_project.ps1
[5] Sign Setup  →  Manual .p12/.csr → AGC App ID + Developer UDID + .cer/.p7b
                   → scripts/verify_signing_set.ps1  (expiry, bundle, UDID, ACL — zero leaks)
[6] Build+Verify→  scripts/build_and_verify.ps1   (guardrails + auto TargetApi + scoped JBR/Node + verify-app)
[7] Sideload    →  scripts/deploy_to_phone.ps1    (adb push + Dark Mode check + BT + SHA-256 + -ReadDialog)
```

### Quick Command Reference
```powershell
# 1. Environment health check
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\aegis-devecostudio\scripts\doctor.ps1"

# 2. Scaffold a new real-device-verified Watch Fit 4 project (no hardcoded paths!)
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\aegis-watch\scripts\new_watch_project.ps1" `
  -WorkspaceRoot "<path-to-watch-workspace>\Projeler" `
  -Name "fit4-my-app" `
  -AppLabel "My Watch App" `
  -BundleName "com.example.mywatchapp"

# 3. Audit JS/HML/CSS/heap/API before building
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\huawei-lite-watch-development\scripts\audit_lite_watch_project.ps1" `
  -ProjectPath "<project-dir>" -TargetHeapKB 64 -TargetApi 13 `
  -SdkApiPath "$env:DEVECO_SDK_HOME\default\openharmony\js\api"

# 4. Verify manual signing set BEFORE building (checks expiry, bundle, UDID, ACL — never prints secrets)
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\aegis-watch\scripts\verify_signing_set.ps1" `
  -ProjectPath "<project-dir>"

# 5. Guardrails (Error 40/46/haptobin) + doctor + audit + signing check + scoped build + verify-app
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\aegis-watch\scripts\build_and_verify.ps1" `
  -ProjectPath "<project-dir>"

# 6. Push signed HAP to connected Android phone, warn on Dark Mode, check BT, & inspect DevEco Assistant state
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\aegis-watch\scripts\deploy_to_phone.ps1" `
  -ProjectPath "<project-dir>" -CheckBluetooth -ReadDialog
```
*(If multiple ADB devices are connected, pass `-Serial <id>` explicitly — the script refuses to guess.)*

## 2. Quick Router — Where to Look Inside `aegis-watch`

| Need | Read |
|---|---|
| Workspace folder tree, project naming, golden template anatomy, `AGENTS.md`/`README.md`/`docs/`/`.gitignore` rules | [project-factory-and-layout.md](references/project-factory-and-layout.md) |
| Manual signing (`.p12`/`.csr`/`.cer`/`.p7b`), HarmonyOS 6+ dual-UDID trap, AGC steps, DevEco Assistant install, Wear Engine companion | [signing-agc-and-sideload.md](references/signing-agc-and-sideload.md) |
| **Error 40, Error 46, Error 103, Error 00401014**, `haptobin_tool.jar` bug, CLI JDK/Node conflict, Android `emulator.exe` collision, `tsx` ESM bug, MagicOS dark mode, encrypted logcat, silent success | [error-and-gotcha-playbook.md](references/error-and-gotcha-playbook.md) |
| Full map of `aegis-devecostudio`, 8 HarmonyOS skills, 3 HarmonyOS MCPs (55 tools), and cross-domain helpers (`aseprite`, icon MCPs, `artemis`, `adb`, `tavily`, `ast-grep`, `git`) | [ecosystem-matrix.md](references/ecosystem-matrix.md) |

## 3. Golden Lite Wearable Rules (Memorize Before Coding)
1. **Explicit geometry**: Portrait Watch Fit 4 is **`408 × 480 px`**. Never use `height: auto`, negative margins, or unbounded `<text>`.
2. **Allowed controls**: Use `<input type="button">`, `<list>`/`<list-item>` for scrolling, `router.replace` (not `push`/`back`). Avoid `<button>`, `<span>`, `<div>` overflow scrolling.
3. **ES5-safe JS & tight heap**: Target **64 KB** JS heap; use `var that = this;` in callbacks; clear all timers/subscriptions in `onHide` and `onDestroy`.
4. **Never end any file under `resources/` with `config.json`**: DevEco 6.1.1's `haptobin_tool.jar` uses `.endsWith("config.json")`. Name the screen filter **`distribution_filter.json`**.
5. **Every `reqPermissions` entry needs `reason` + `usedScene`**: Bare `{"name": "ohos.permission.VIBRATE"}` fails on physical Watch Fit 4 with **Error 46**.
6. **Ability label key ≤ 22 chars**: e.g., `MainAbility_label` (17 chars). Exceeding 22 chars risks **Error 40**.
7. **Icons required**: `icon.png` (**114×114**) and `icon_small.png` (**80×80**) in `resources/base/media/` using English ASCII filenames only.
8. **Network reality**: `@system.fetch` is restricted in Europe / certain iPhone pairings (≤ 2 KB header / ≤ 7 KB packet). Use **Wear Engine P2P** through a phone companion app for internet access.

## 4. Definition of Done (Every Watch App Release / Milestone)
- [ ] `verify_signing_set.ps1` reports `issues=0` (valid expiry, `debug` profile, `bundle-name` + Developer UDID match, locked ACL).
- [ ] `build_and_verify.ps1` passes static guardrails, `doctor.ps1`, Lite audit, **`BUILD SUCCESSFUL`**, `icon*.bin` check, and **`verify-app success`** (when signed).
- [ ] `deploy_to_phone.ps1` verifies matching remote **SHA-256** and watch Bluetooth link.
- [ ] Physical watch verified: app appears in drawer, UI unclipped, buttons/taps responsive, vibration/sensors/battery real, clean exit without hangs.
- [ ] `README.md`, `AGENTS.md`, `docs/testing.md`, and workspace `STATUS.md` updated — **zero secrets, zero real UDIDs, zero leftover scratch files**.

## 5. Script Inventory
- [new_watch_project.ps1](scripts/new_watch_project.ps1) — Scaffolds a clean, golden `liteWearable` project with real-device-verified defaults.
- [verify_signing_set.ps1](scripts/verify_signing_set.ps1) — Checks `.p12`/`.cer`/`.p7b` existence, ACLs, expiry window, `debug` type, `bundle-name`, and Developer UDID match (zero secret/UDID leaks).
- [build_and_verify.ps1](scripts/build_and_verify.ps1) — Runs Error 40/46/`haptobin_tool.jar` guardrails, auto-detects `compatibleSdkVersion`, calls `doctor.ps1` + Lite audit + `verify_signing_set.ps1`, builds with scoped DevEco JBR/Node, checks `icon*.bin`, and verifies signatures via `hap-sign-tool verify-app`.
- [deploy_to_phone.ps1](scripts/deploy_to_phone.ps1) — Pushes signed `.hap` over ADB with Dark Mode warning, Bluetooth link check, SHA-256 verification, uninstall package hint, and optional `uiautomator` dialog readout.
