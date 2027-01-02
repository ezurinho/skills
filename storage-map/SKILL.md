---
name: storage-map
description: Precise phone storage navigation. Use when the user needs to find, locate, search, or browse files on their device — especially screenshots, camera photos, work documents, WhatsApp media, identity documents, bank statements, insurance policies, flight bookings, notes, e-books, APKs, screen recordings, or received files. Also use for "where is", "find my", "look for", "search my phone", or "show me my". Generates a live storage index at load time — always consult it before scanning the filesystem.
allowed-tools: Bash
---

# Storage Map

**Always consult the live index below before scanning the filesystem.** It is generated fresh every time this skill loads and reflects the current state of your phone's storage — file counts, recent files, and directory structure. Use it to jump directly to the right path instead of guessing.

## Quick reference (stable paths)

| Need | Path |
|------|------|
| Screenshots | `~/storage/pictures/Screenshots/` |
| Camera photos/videos | `~/storage/dcim/Camera/` |
| WhatsApp media | `~/storage/shared/Android/media/com.whatsapp/WhatsApp/Media/` |
| Work files (engineering) | `~/storage/downloads/` + `~/storage/downloads/Zoho WorkDrive/` |
| Identity docs (Aadhaar, DL, RC) | `~/storage/shared/Documents/DigiLocker/Issued/` |
| Personal notes | `~/storage/shared/Documents/Random ideas/` |
| Therapy/finance notes | `~/storage/shared/Documents/Therapy/` |
| Screen recordings | `~/storage/shared/Movies/` |
| E-books | `~/storage/downloads/Librera/` |
| APK files | `~/storage/downloads/*.apk` |
| Code projects | `~/storage/code/` |
| Agent skills/config | `~/.pi/` |
| Custom scripts | `~/bin/` |

## Live index

!`bash storage-map.sh`

## Naming conventions (stable)

- **Screenshots**: `Screenshot_YYYYMMDD-HHMMSS.png`
- **Camera photos**: `YYYYMMDD_HHMMSS.jpg` · Videos: `VID_YYYYMMDD_HHMMSS.mp4`
- **WhatsApp images**: `IMG-YYYYMMDD-WA####.jpg`
- **WhatsApp documents**: original filename (no date prefix)
- **Screen recordings**: `screen-YYYYMMDD-HHMMSS.mp4`
- **DigiLocker**: `in.gov.uidai-ADHAR-*.pdf` · `in.gov.transport-DRVLC-*.pdf` (DL) · `in.gov.transport-RVCER-*.pdf` (RC) · `in.gov.transport-VHINSC-*.pdf` (insurance)

## Search tips

- **Keyword in Download**: `ls ~/storage/downloads/ | grep -i "keyword"`
- **Date in WhatsApp**: filenames contain `YYYYMMDD` — filter with grep
- **Bank statements**: `ls ~/storage/downloads/ | grep -iE "kotak|statement|4027"`
- **Insurance**: `ls ~/storage/downloads/ | grep -iE "star health|policy"`
- **Flights**: `ls ~/storage/downloads/ | grep -iE "flight|makemytrip|booking"`
- **Recent screenshots**: `ls -t ~/storage/pictures/Screenshots/ | head -20`
