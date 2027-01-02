---
name: mps-local-testing
description: Run an existing MATLAB Production Server (MPS) CTF locally with `muserve`. Use this skill whenever the user mentions muserve, local MPS testing, running a CTF locally, debugging a MATLAB Production Server archive without a deployed server, or locating the `muserve` executable inside a MATLAB installation.
disable-model-invocation: true
argument-hint: "<archive.ctf> <routes.json> [port]"
allowed-tools: Read Bash(*) Glob Grep
---

# MATLAB Production Server Local Testing With `muserve`

This skill helps you run an existing MATLAB Production Server CTF locally with
`muserve`.

Use it when the user already has a built `.ctf` archive and wants to test
routes or handlers without deploying to a full MPS instance.

## Workflow

1. Confirm the archive path passed to `--archive` exists.
2. Confirm the routes file passed to `--routes-file` exists. This is the route
   table JSON for the archive, not source config such as `htaccess.config.json`.
3. Resolve the `muserve` executable. Do not assume it is on `PATH`.
   - If the user provides the full executable path, use it directly.
   - If the user provides a MATLAB install root, derive the executable from
     that root.
   - Otherwise check the standard platform-specific locations:
     - Windows: `<MATLAB>\bin\win64\muserve.exe`
     - Linux: `<MATLAB>/bin/glnxa64/muserve`
     - Intel Mac: `/Applications/MATLAB_<version>.app/bin/maci64/muserve`
     - Apple Silicon Mac:
       `/Applications/MATLAB_<version>.app/bin/maca64/muserve`
   - On macOS, check `/Applications/MATLAB_*.app/bin/*/muserve` before asking
     the user for the executable path.
4. If the user gives only a project directory, look for common build outputs
   such as `*.ctf`, `routes.json`, or `webroutes.json`. Ask only if multiple
   plausible matches exist.
5. Choose an HTTP port. Default to `9000` if the user does not specify one.
6. Build and run the command with quoted paths. Prefer invoking `muserve` by
   absolute path instead of asking the user to modify `PATH`.

## Command Templates

Use this command shape on macOS and Linux:

```sh
"<muserve>" --archive "<archive.ctf>" --routes-file "<routes.json>" --http 9000 --cors-allowed-origins "*"
```

Apple Silicon Mac example:

```sh
"/Applications/MATLAB_<version>.app/bin/maca64/muserve" --archive ".build/hello.ctf" --routes-file "config/webroutes.json" --http 9000 --cors-allowed-origins "*"
```

Windows PowerShell example:

```powershell
& "C:\Program Files\MATLAB\R<version>\bin\win64\muserve.exe" --archive ".build\hello.ctf" --routes-file "config\webroutes.json" --http 9000 --cors-allowed-origins "*"
```

Use `--cors-allowed-origins "*"` only for local development unless the user
asks for a more restrictive value.

## Gotchas

- `muserve` is usually not on `PATH`; locate it inside the MATLAB installation
  and run it by full path.
- Quote archive, routes, and executable paths because MATLAB install locations
  often include spaces.
- If `muserve` fails during startup on macOS with
  `File name too long [system:63]` before it begins listening, retry with
  `TMPDIR=/private/var/tmp`:

```sh
TMPDIR=/private/var/tmp "/Applications/MATLAB_<version>.app/bin/maca64/muserve" --archive ".build/hello.ctf" --routes-file "config/webroutes.json" --http 9000 --cors-allowed-origins "*"
```

- `muserve` normally stays in the foreground. Stop it with `Ctrl+C` when
  testing is complete.

## Response Guidance

When helping a user:

- prefer concrete commands over general advice
- keep the archive path, routes file, port, and CORS value explicit
- if the executable or input files cannot be found, say exactly which path is
  missing
- if startup fails with `File name too long [system:63]` on macOS, suggest
  retrying with `TMPDIR=/private/var/tmp`
- if the user wants to build the archive first, hand off to the workflow that
  creates the `.ctf` and routes file
