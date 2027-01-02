---
name: dosemu2
description: Use this skill to run DOS commands or programs inside dosemu2 from the shell — typing `dir`, executing a `.exe`, mounting a host directory as a DOS drive, or any task where the agent needs DOS output captured back into the terminal. Covers the right invocation flags for headless use, where the C: drive lives on the host, and the noisy-but-harmless errors to ignore.
---

# Running dosemu2 non-interactively

```sh
dosemu -td -E "<DOS COMMAND>"
```

The flags matter:

- **`-t`** selects the terminal (S-Lang) backend — no X server, no SDL window.
- **`d` suffix in `-td`** turns on dumb-video mode. Without it, S-Lang takes the terminal fullscreen and tears it down on exit, **erasing your output before you see it**. With `-td`, output streams to stdout like a normal Unix program.
- **`-E "..."`** runs a single DOS command and exits. Drop it for an interactive `C:\>` prompt (`-t` without `d` is fine for interactive — the fullscreen UI is what you want there).

To capture output into a variable or pipe it, the command above already works:

```sh
out=$(dosemu -td -E "dir" 2>/dev/null)
```

Send stderr to `/dev/null` to drop the harmless warnings (see below).

## Where files live on the host

| DOS path                | Host path                       |
|-------------------------|---------------------------------|
| `C:\`                   | `~/.dosemu/drive_c/`            |
| dosemu config           | `~/.dosemu/dosemurc`            |
| boot logs               | `~/.dosemu/boot.log*`           |
| comcom32 (DOS shell)    | `~/.local/share/comcom32/`      |

To make a host file visible to DOS, drop it into `~/.dosemu/drive_c/`. To grab DOS output, redirect inside DOS to a file there, then read it from Linux:

```sh
dosemu -td -E "myprog.exe > out.txt"
cat ~/.dosemu/drive_c/out.txt
```

To mount an arbitrary host directory as another DOS drive for one run, use `-d`:

```sh
dosemu -td -d /path/to/dir -E "F: && dir"
```

(Letters get assigned in order after C:; check the boot output to see which letter the new mount got.)

## Errors to ignore

These appear on every run and are not failures:

- `KVM: error opening /dev/kvm: Permission denied` — host is a KVM guest and the user isn't in the `kvm` group. dosemu falls back to its JIT (`cpuemu`); execution is fine.
- `kbd: EOF from stdin` — printed when `-E` exits because there's no interactive TTY left to read from. Cosmetic.
- `Screen size is too large: NNNxMM, max is 160x100` — terminal is wider than dosemu's text-mode max (160 cols). It clamps automatically. Resize the terminal or set `$_fixed_term_size = "80x25"` in `~/.dosemu/dosemurc` if it matters.

If you'd rather suppress those, append `2>/dev/null` to the invocation.

## Editing dosemurc

The config file is `~/.dosemu/dosemurc` (note: **no leading dot, no `.rc`** — `~/.dosemurc` is the *old* location and triggers an `outdated config file` warning). Useful keys:

```
$_sound = (off)              # silence ALSA "no audio device" spam
$_cpu_vm = "emulated"        # silence the KVM warning, force JIT
$_cpu_vm_dpmi = "emulated"
$_fixed_term_size = "80x25"  # silence the screen-size clamp
```

## Footguns

- **Don't use `-t` alone with `-E`**: the slang UI clears the screen on exit, so the command runs but you see nothing. Always use `-td` for non-interactive runs.
- **Don't put `command.com` in `~/.dosemu/drive_c/`**: dosemu searches `/usr/share/comcom{32,64}` and `~/.local/share/comcom{32,64}` for the *system* shell. The user's drive_c is for *user* files; a `command.com` there is ignored for boot.
- **comcom64 vs comcom32**: many dosemu2 builds don't include the `dj64` plugin, so comcom64 fails with `Bad or missing Command Interpreter`. Use comcom32 — dosemu searches `/usr/share/comcom32/` and `~/.local/share/comcom32/` automatically.
- **`fdpp` is the kernel, not the shell**: installing fdpp alone is not enough — you also need a `command.com` provider (comcom32 here).
