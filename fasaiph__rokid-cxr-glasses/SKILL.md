---
name: fasaiph__rokid-cxr-glasses
description: Build iOS companion apps and on-glasses Android apps for Rokid Glasses (CXR-L SDK). Use when integrating RGCxrClient, cxr-service-bridge, Custom Views, APK install/launch, touchpad input, or phone↔glasses data sync. Contains field-validated channel reliability data that contradicts naive readings of the official docs.
---

# Rokid CXR-L glasses development

Read `reference.md` in this skill's directory before writing any code — it is a
field-validated map (Aug 2026, global Rokid × Bolon unit, iOS phone) of what
each SDK channel actually does, which differs sharply from what the API surface
implies.

## Non-negotiable architecture rules

1. **Never build critical flows on the BLE data channels.** On validated
   hardware: bulk channels (`sendCustomViewIcons`, `sendCustomCmdStream`) fail
   outright; `sendCustomCmd` works only while the glasses app is freshly
   launched; glasses→phone messages arrive with **payloads stripped**.
2. **Deliver critical phone→glasses triggers via `openApp(activityName:url:)`**
   with base64url-encoded query params. It has a 100% delivery record and
   wakes an idle/killed app as a side effect.
3. **Move all bulk data and all return signals through a server over HTTPS.**
   The glasses have standalone Wi-Fi internet. Pattern: phone uploads → phone
   launches `yourscheme://fetch?...` → glasses GET the bundle → glasses POST a
   confirm → phone polls status. Serving the file is the delivery receipt.
4. **Interactive on-glasses experiences require an on-glasses APK** (standard
   Android, minSdk/targetSdk 28, portrait orientation). Custom View is
   display-only: touch input never reaches the phone.
5. **iOS: pods have no simulator slice** — use a device-only twin target and
   keep the primary target pod-free; always build the workspace.

## Key recipes in reference.md

- §2 exact Podfile / Info.plist / init-mode setup and the mode-gating trap
- §3 the full channel matrix (what works / what doesn't, with directions)
- §4 touchpad keycode grammar + dedupe, portrait/additive display rules,
  on-air APK install/update loop, `CXRServiceBridge` API with return codes
- §5 debug playbook — on-HUD diagnostics (the channel can't debug itself)
  and a failure-signature table

## When something fails

Match the symptom against §5's signature table first. If it's a new failure,
instrument on the HUD (bridge status, call return codes, HTTP self-test) —
never assume a send succeeded because the API returned success.
