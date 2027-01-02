---
name: gen-shell-script-helper
description: Trigger this Skill whenever a user describes an automation task and needs a cross-platform shell script generated — Bash for Linux/macOS, PowerShell for Windows, or both. Use it for phrases such as “write a script to,” “automate this,” “generate a shell script that,” “batch script for,” “bash script to,” “PowerShell command for,” “cron job script,” “automated backup script,” or “devops script for.” The Skill analyzes the automation requirement, identifies the target platform, recommends the appropriate scripting language, handles cross-platform concerns like path separators, signal handling, error codes, logging, and idempotency, then produces a complete, well-commented script with usage instructions, error handling, and dry-run support where applicable. Not used for writing application code, generating configuration files, or building CI/CD pipelines. Do not use it when the user only wants to run a single command or needs interactive shell guidance.
---

# Shell Script Helper

Users describe an automation task in natural language — such as "traverse a directory and compress old logs" or "create a backup script with rotation." This Skill generates a complete, well-structured, cross-platform Shell or PowerShell script with error handling, logging, dry-run support, and usage documentation.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Write a script to compress old logs"
- "Generate a bash script that backs up the database"
- "Automate this with a shell script"
- "Create a PowerShell script for user account cleanup"
- "Batch script to process files in a directory"
- "Cron job script for rotating backups"
- "Script to monitor disk usage and alert"
- "Shell script to deploy the application"

Do not use this Skill when the user only wants a single command, a CI/CD pipeline YAML, application code, or interactive shell guidance.

## Core Workflow

### 1. Analyze the Automation Requirement

Extract key requirements from the user's description:

| Question | Example |
|----------|---------|
| What is the core task? | "Find log files older than 30 days and gzip them" |
| What are the inputs? | "A directory path as an argument" |
| What are the outputs? | "Compressed .gz files next to the originals" |
| What platform? | "Linux server" / "Windows" / "Cross-platform" |
| Should it be idempotent? | "Yes — skip files already compressed" |
| Should it support dry-run? | "Yes — preview without executing" |
| Error handling? | "Exit with non-zero on failure, log errors to stderr" |
| Scheduling? | "Runs as a daily cron job" |
| Root privileges needed? | "No" / "Yes — validate with sudo check" |
| Logging? | "Log actions to a file with timestamps" |
| Configurable parameters? | "Directory, age threshold, compression level" |

### 2. Choose the Scripting Language

| Target Platform | Language | Shebang / Invocation |
|----------------|----------|---------------------|
| Linux (bash) | Bash | `#!/usr/bin/env bash` |
| Linux/macOS (POSIX) | sh | `#!/bin/sh` |
| macOS (modern) | zsh | `#!/usr/bin/env zsh` |
| Windows | PowerShell | `.ps1` file, `#Requires -Version 5.1` |
| Cross-platform (Git Bash, WSL) | Bash + PowerShell | Provide both |
| Python available | Python | `#!/usr/bin/env python3` (recommend if complexity is high) |

Decision tree:

```
What platforms does this run on?
├── Linux only -> Bash
├── macOS only -> Bash or zsh
├── Windows only -> PowerShell (.ps1)
├── Both (separate scripts needed) -> Provide Bash + PowerShell
│   └── Can use Python? -> Python for true cross-platform
└── Embedded / BusyBox -> POSIX sh (#!/bin/sh)
```

### 3. Apply Script Structure Template

Every generated script should follow this structure:

```bash
#!/usr/bin/env bash
set -euo pipefail

# --- Configuration ---
SCRIPT_NAME="$(basename "$0")"
readonly SCRIPT_NAME

# --- Logging ---
log_info() { echo "[INFO] $(date '+%Y-%m-%d %H:%M:%S') $*"; }
log_error() { echo "[ERROR] $(date '+%Y-%m-%d %H:%M:%S') $*" >&2; }
log_warn() { echo "[WARN] $(date '+%Y-%m-%d %H:%M:%S') $*" >&2; }

# --- Usage ---
usage() {
  cat <<EOF
Usage: $SCRIPT_NAME [OPTIONS] <directory>

Description of what the script does.

Options:
  -h, --help      Show this help message
  -d, --dry-run   Preview actions without executing
  -v, --verbose   Enable verbose output
  -a, --age DAYS  Only process files older than DAYS (default: 30)

Examples:
  $SCRIPT_NAME /var/log
  $SCRIPT_NAME --dry-run --age 7 /var/log
EOF
  exit 0
}

# --- Argument Parsing ---
DRY_RUN=false
VERBOSE=false
AGE=30

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)    usage ;;
    -d|--dry-run) DRY_RUN=true; shift ;;
    -v|--verbose) VERBOSE=true; shift ;;
    -a|--age)     AGE="$2"; shift 2 ;;
    --)           shift; break ;;
    -*)           log_error "Unknown option: $1"; usage ;;
    *)            break ;;
  esac
done

TARGET_DIR="${1:-}"
if [[ -z "$TARGET_DIR" ]]; then
  log_error "Directory path is required."
  usage
fi

# --- Validation ---
if [[ ! -d "$TARGET_DIR" ]]; then
  log_error "Directory does not exist: $TARGET_DIR"
  exit 1
fi

# --- Main Logic ---
main() {
  log_info "Starting: processing files older than $AGE days in $TARGET_DIR"

  local count=0
  while IFS= read -r -d '' file; do
    if $DRY_RUN; then
      log_info "[DRY-RUN] Would process: $file"
    else
      log_info "Processing: $file"
      # Actual logic here
    fi
    ((count++))
  done < <(find "$TARGET_DIR" -type f -mtime +"$AGE" -print0)

  log_info "Done: processed $count file(s)."
}

main "$@"
```

PowerShell equivalent:

```powershell
#Requires -Version 5.1
[CmdletBinding()]
param(
  [Parameter(Mandatory=$true, Position=0)]
  [string]$TargetDir,

  [Parameter()]
  [int]$Age = 30,

  [Parameter()]
  [switch]$DryRun,

  [Parameter()]
  [switch]$Verbose
)

$ScriptName = $MyInvocation.MyCommand.Name

function Write-Log {
  param([string]$Message, [string]$Level = "INFO")
  $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
  if ($Level -eq "ERROR") {
    Write-Error "[$Level] $timestamp $Message"
  } else {
    Write-Host "[$Level] $timestamp $Message"
  }
}

if (-not (Test-Path -LiteralPath $TargetDir -PathType Container)) {
  Write-Log "Directory does not exist: $TargetDir" -Level ERROR
  exit 1
}

$files = Get-ChildItem -LiteralPath $TargetDir -File |
  Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-$Age) }

foreach ($file in $files) {
  if ($DryRun) {
    Write-Log "[DRY-RUN] Would process: $($file.FullName)"
  } else {
    Write-Log "Processing: $($file.FullName)"
    # Actual logic here
  }
}

Write-Log "Done: processed $($files.Count) file(s)."
```

### 4. Add Cross-Platform Safety

| Concern | Bash Solution | PowerShell Solution |
|---------|--------------|-------------------|
| Path separators | Use `/` consistently | Use `[System.IO.Path]::Combine()` |
| Line endings | Set with `\n` | Use `` `n `` or `[Environment]::NewLine` |
| Signal handling | `trap` for SIGINT, SIGTERM | `try/finally` with `$PID` |
| Temp files | `mktemp` or `/tmp/$$` | `[System.IO.Path]::GetTempFileName()` |
| Environment vars | `${VAR:-default}` | `$env:VAR ?? "default"` |
| Exit codes | `exit 0` / `exit 1` | `exit 0` / `exit 1` |
| Running commands | Check `$?` after each | Check `$LASTEXITCODE` |
| Null / empty checks | `[[ -z "$var" ]]` | `[string]::IsNullOrEmpty($var)` |
| File iteration with spaces | `while IFS= read -r` with `-print0` | `Get-ChildItem` native |
| Shebang | `#!/usr/bin/env bash` | `#Requires -Version 5.1` |
| Strict mode | `set -euo pipefail` | `$ErrorActionPreference = "Stop"` |

### 5. Include Common Patterns

| Pattern | Bash | PowerShell |
|---------|------|-----------|
| **Lock file** | `flock` or `mkdir` | `New-Item -Type File` with `-Force` check |
| **Retry** | `for i in {1..3}` with `sleep` | `Retry-Command` or `for` loop |
| **Parallel** | `&` and `wait` | `ForEach-Object -Parallel` (PS 7+) |
| **Config file** | `source config.sh` | `Import-LocalizedData` or JSON |
| **Email alert** | `mail` or `sendmail` | `Send-MailMessage` |
| **Log rotation** | `logrotate` or manual | Manual truncation |
| **Progress bar** | Not native | `Write-Progress` |
| **JSON parsing** | `jq` (install separately) | `ConvertFrom-Json` native |
| **Web request** | `curl` | `Invoke-WebRequest` |
| **Cron / Schedule** | `crontab` comment | `Register-ScheduledTask` or notes for Task Scheduler |

## Output Template

```markdown
## Generated Script: `<script-name>`

### Description

<What the script does in 2-3 sentences.>

### Platform

<Bash (Linux/macOS) / PowerShell (Windows) / Both>

### Script

```<bash or powershell>
#!/usr/bin/env bash
...
```

### Usage

```bash
# Basic usage
./<script-name>.sh /path/to/directory

# Dry-run mode
./<script-name>.sh --dry-run /path/to/directory

# Custom age threshold
./<script-name>.sh --age 7 /path/to/directory
```

### Options / Parameters

| Option | Description | Default |
|--------|-------------|---------|
| `-d, --dry-run` | Preview without executing | `false` |
| `-a, --age DAYS` | Process files older than DAYS | `30` |
| `-v, --verbose` | Enable verbose logging | `false` |
| `-h, --help` | Show help | — |

### Safety

- **Idempotent**: <yes/no — explanation>
- **Dry-run support**: <yes/no>
- **Error handling**: <set -euo pipefail / try-catch>
- **Exit codes**: 0 on success, 1 on error

### Scheduling (if applicable)

```cron
# Run daily at 2 AM
0 2 * * * /usr/local/bin/<script-name>.sh /var/log/app >> /var/log/<script-name>.log 2>&1
```

### Notes

- **Dependencies**: <list any external tools needed — jq, curl, git, etc.>
- **Assumptions**: <directory structure, permissions, available disk space>
- **Limitations**: <any known constraints>
```

## Common Pitfalls

### Pitfall 1: Not Quoting Variables

Bad:

```bash
if [ -f $file ]; then
```

Good:

```bash
if [[ -f "$file" ]]; then
```

### Pitfall 2: No Strict Mode in Bash

Bad:

```bash
#!/usr/bin/env bash
cd /nonexistent
echo "Still running"  # executes despite error
```

Good:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd /nonexistent || exit 1
echo "Will not reach here"
```

### Pitfall 3: Not Handling Paths with Spaces

Bad:

```bash
for file in $(ls *.log); do
```

Good:

```bash
find . -name "*.log" -print0 | while IFS= read -r -d '' file; do
```

### Pitfall 4: Platform-Specific Commands in Cross-Platform Script

Bad:

```bash
# Won't work on macOS
date --date="30 days ago"
```

Good:

```bash
# POSIX-compatible or OS-detect
if [[ "$OSTYPE" == "darwin"* ]]; then
  date -v-30d "+%Y-%m-%d"
else
  date --date="30 days ago" "+%Y-%m-%d"
fi
```

## Quick Reference

| Automation Goal | Script Pattern |
|----------------|---------------|
| Compress old logs | `find` by mtime + `gzip` + optional delete originals |
| Backup directory with rotation | `tar` + timestamped filename + `find` old backups to delete |
| Database backup | `pg_dump` / `mysqldump` + gzip + S3/scp upload |
| Monitor disk usage | `df` + threshold check + email alert |
| Clean up temp files | `find` by atime/mtime + `rm` |
| Batch rename files | `for` loop with `mv` + `sed` pattern replacement |
| Git repo health check | `git fsck` + `git gc` across all repos in a directory |
| SSL cert expiry check | `openssl s_client` + date comparison |
| Process watchdog | `pgrep` + restart if not running |
| Rotate application logs | `mv` + `touch` + `kill -HUP` for reopen |

## References

| Reference | When to Read |
|-----------|--------------|
| `references/bash-patterns.md` | When you need idiomatic Bash patterns for error handling, input parsing, signal trapping, and common operations. |
| `references/powershell-patterns.md` | When you need idiomatic PowerShell patterns for parameters, pipelines, error handling, and Windows-specific operations. |
| `references/examples.md` | When you need worked examples of generated scripts for log rotation, backups, monitoring, cleanup, and deployment. |