---
name: windows-pwsh
description: >-
  Run shell commands on Windows 11 with PowerShell 7 (pwsh) without bash-isms:
  quoting paths with spaces, translating bash commands, UTF-8 and JSON handling,
  exit codes, process and port management, and file operations. Use whenever
  executing commands on Windows, debugging pwsh errors, handling Windows paths or
  encoding issues, finding or killing a process, freeing a port, running npm or
  node or python CLIs, or when a command that works in bash fails in PowerShell.
---

# Windows + PowerShell 7

Windows-first execution rules. The shell is `pwsh` 7, not bash. Apply this before writing or debugging any shell command on this host. This skill does not apply inside WSL or on non-Windows hosts.

## 0. Prefer dedicated tools

Use `read`, `write`, `edit`, `glob`, and `grep` before shell equivalents. Reach for the shell only for processes, installs, builds, tests, git, and commands that have no dedicated tool.

## 1. Bash → PowerShell translation

Project convention: separate commands with `;`. PowerShell 7 accepts `&&` and `||`, but do not depend on them in anything that may run under Windows PowerShell 5.1.

| Bash | PowerShell 7 |
|---|---|
| `export FOO=bar` | `$env:FOO = "bar"` |
| `FOO=bar cmd` | `$env:FOO = "bar"; cmd` |
| `which x` / `command -v x` | `Get-Command x -ErrorAction SilentlyContinue` |
| `rm -rf dir` | `Remove-Item -LiteralPath "dir" -Recurse -Force` |
| `cp -r src dst` | `Copy-Item -LiteralPath "src" -Destination "dst" -Recurse` |
| `mv src dst` | `Move-Item -LiteralPath "src" -Destination "dst"` |
| `mkdir -p a/b` | `New-Item -ItemType Directory -Path "a/b" -Force` |
| `ls -la` | `Get-ChildItem -Force` |
| `cat file` | `Get-Content -Raw -LiteralPath "file"` |
| `head -n 20` | `Get-Content -TotalCount 20` |
| `tail -n 20` | `Get-Content -Tail 20` |
| `grep -r pattern .` | `rg pattern .` if available, else `Get-ChildItem -Recurse -File \| Select-String pattern` |
| `ps aux` | `Get-Process` |
| `kill -9 PID` | `Stop-Process -Id PID -Force` |
| `lsof -i :3000` | `Get-NetTCPConnection -LocalPort 3000` |
| `curl ...` | `curl.exe ...` |
| `wget ...` | `curl.exe -O ...` or `Invoke-WebRequest` |
| `open file` | `Invoke-Item "file"` or `Start-Process "file"` |
| `time cmd` | `Measure-Command { cmd }` |
| `cmd1 \| tee out` | `cmd1 \| Tee-Object -FilePath "out"` |
| `echo $?` | `$LASTEXITCODE` for native, `$?` for cmdlets |
| `2>/dev/null` | `2>$null` |
| `<<EOF` heredoc | here-string: `@"` newline body newline `"@` with the closing marker at column 0 |
| `python3` | `python` or `py -3` |
| `npx ...` | `npx.cmd ...` if `npm.ps1` is blocked |

`curl` and `wget` may resolve to aliases in Windows PowerShell 5.1. Call `curl.exe` explicitly to get the real binary.

## 2. Quoting and paths

- Quote every path: `"C:\Program Files\nodejs\node.exe"`.
- Use `-LiteralPath` when a path contains `[`, `]`, `*`, or `?`.
- Build paths with `Join-Path`; do not concatenate strings.
- Pass absolute paths to native tools. `~` expands in PowerShell, not necessarily in the target program.
- Resolve before use: `(Resolve-Path -LiteralPath ".\src").Path`.
- Backslash is literal inside double quotes. Backtick is the escape character, so `` "`n" `` is a newline and `"C:\new"` is a literal path.
- Paths over 260 characters need the `\\?\` prefix and an absolute path.
- Windows is case-insensitive and forbids trailing dots or spaces and names like `CON`, `PRN`, `AUX`, `NUL`.

## 3. Encoding and JSON

- Read: `Get-Content -Raw -Encoding utf8`.
- Write config or JSON: `Set-Content -LiteralPath "file" -Value $text -Encoding utf8NoBOM`.
- `>` under Windows PowerShell 5.1 writes UTF-16LE and breaks parsers. Under pwsh 7 it is UTF-8. Use `Out-File -Encoding utf8` when in doubt.
- Before piping to native tools, normalize: `$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new()`.
- Build JSON with objects and `ConvertTo-Json -Depth 20`; never concatenate strings.
- Parse JSON with `ConvertFrom-Json`, not regex. Strip a BOM if a parser rejects the file.
- Mojibake (`Ã©`) means a decoding mismatch, not corrupted data. Fix the encoding; do not rewrite the text.

## 4. Exit codes and errors

- Native commands: check `$LASTEXITCODE`. Zero means success.
- Cmdlets: set `$ErrorActionPreference = 'Stop'` and use `try/catch` for fail-fast behavior.
- Keep streams separate when parsing: `2>&1` merges stderr into stdout and can corrupt JSON.
- After a build or test, branch on the code explicitly:

```powershell
npm test
if ($LASTEXITCODE -ne 0) { throw "tests failed: $LASTEXITCODE" }
```

- `$?` reflects the last operation, not the last native process.

## 5. Processes, ports, background work

- Find the owner of a port:

```powershell
Get-NetTCPConnection -LocalPort 3000 -State Listen |
  Select-Object -ExpandProperty OwningProcess |
  ForEach-Object { Get-Process -Id $_ }
```

- Stop only processes you started during this task. Never close applications the user has open.
- Start a program with an argument array and keep the handle:

```powershell
$proc = Start-Process -FilePath "node" -ArgumentList @("script.js", "--flag") -PassThru
```

- Prefer the harness background mode over `Start-Job` for dev servers and watchers.
- Wait with `Wait-Process -Id $proc.Id -Timeout 30`; a timeout is an error, not a pass. Do not use `$pid`, which is the current shell's process ID.

## 6. File operations

- Prefer `write` and `edit` over shell redirection for text files.
- Copy and move with `-LiteralPath`; verify with `Test-Path -LiteralPath`.
- Replace a config atomically: write `file.tmp`, validate it, then `Move-Item -Force`.
- Preserve line endings. `.ps1` and `.bat` use CRLF; JSON, YAML, and cross-platform configs use LF. The edit tool preserves existing endings.
- Verify content, not just existence: `Get-Item`, `Get-Content -TotalCount 5`, `Get-FileHash`.
- Archives: `Expand-Archive -LiteralPath "x.zip" -DestinationPath "out"`.

## 7. Failure → fix

| Symptom | Cause | Fix |
|---|---|---|
| `npm.ps1 cannot be loaded because running scripts is disabled` | ExecutionPolicy | Use `npm.cmd`, or `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` for the session |
| `The term 'x' is not recognized` after an install | PATH not refreshed | Reload machine and user PATH into `$env:Path` |
| Accents or JSON characters garbled | Encoding mismatch | UTF-8 everywhere; `-Encoding utf8NoBOM` |
| `ConvertFrom-Json` fails | BOM or warnings on stdout | Strip BOM; keep stderr separate |
| `Access denied` or file locked | Open handle, antivirus, ACL | Close the handle, retry, check the owner |
| Command works in bash, fails here | Bash-ism | Translate with section 1 |
| Native arguments split incorrectly | Quoting | `--%` stop-parsing token, or `-ArgumentList` array |
| `Path too long` | MAX_PATH | `\\?\` prefix or enable long paths |
| `curl` flags behave differently | Alias in 5.1 | `curl.exe` |

PATH reload:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' +
            [Environment]::GetEnvironmentVariable('Path','User')
```

## 8. Destructive operations

- Back up or create a rollback point first, and say where it is.
- Preview bulk deletes and moves with `-WhatIf`.
- Do not touch files outside the project unless the task requires it.
- Never kill user applications or browser profiles outside the controlled instance.

## 9. Verify before reporting success

- [ ] Exit code checked (`$LASTEXITCODE` or `$?`).
- [ ] Output file exists and starts with expected content.
- [ ] Encoding is UTF-8 without BOM where parsers read it.
- [ ] No unrelated process was stopped.
- [ ] Command uses absolute paths and does not depend on session-only state.

Report the command and its result, not the intention.

## 10. Short recipes

```powershell
# JSON round-trip
$data = Get-Content -Raw -LiteralPath "config.json" | ConvertFrom-Json
$data | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath "config.json" -Encoding utf8NoBOM

# HTTP JSON
Invoke-RestMethod -Uri "https://api.example.com/items" -Method Get |
  ConvertTo-Json -Depth 10

# Hash
Get-FileHash -Algorithm SHA256 -LiteralPath "file.bin"

# Hidden files
Get-ChildItem -Force -LiteralPath "."

# Native command with literal arguments
& "C:\Program Files\Git\bin\git.exe" --% status --porcelain
```
