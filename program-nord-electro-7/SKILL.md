---
name: program-nord-electro-7
description: Manages program presets on a Nord Electro 7 keyboard over USB with the `nord` CLI. Use when the user wants to list, copy, move, swap, rename, delete, export, or import programs on their Nord, or arrange programs for a setlist. Triggers on "nord", "electro 7", "program list", "setlist", "arrange programs", or any request to manage keyboard presets. This is Charlie's current keyboard; use program-nord-electro-6 only when he names the Electro 6.
---

# Nord Electro 7 Program Manager

Run every command from this skill's directory. `cd` there once and stay. Build the CLI with `make`. `make test` runs the unit tests (no hardware). `make test-integration` needs the keyboard on USB and uses empty banks as scratch.

The CLI opens only an Electro 7 (USB VID `0x0FFC`, PID `0x003B`). It refuses an Electro 6: the partition IDs and bank layout differ, and on an E6 partition 6 is Settings.

## Memory layout

- 20 banks (A-T) x 25 slots = 500 programs. A bank has 5 pages x 5 programs.
- Addresses: `A` = `A:1:1`; `A:2:3` = bank A, page 2, prog 3; `A:23` is the same slot in the form the E7 manual and display use. `nord list` always prints `A:2:3`.
- Fill order: `:1:1 :1:2 ... :1:5 :2:1 ... :5:5`, then the next bank's `:1:1`.
- Do not carry E6 addresses over (E6: 26 banks A-Z, 4 x 4 slots). `A:1:5` exists on the E7; banks `U` to `Z` do not.

## Partitions

The E7 reports 10 partitions (`nord status` lists them). Two hold programs:

| ID | Name | Layout |
|----|------|--------|
| 6 | Program | 20 banks x 25 slots (default) |
| 7 | Live | 1 bank x 5 slots (Live Mode buttons 1-5) |

Use `-p N` for another partition, e.g. `nord list -p 7 A`. The E6 IDs were 4 and 5.

## Commands

```bash
nord status                     # firmware, memory layout, partitions
nord list                       # one line per populated bank
nord list --all                 # every slot of every populated bank, one call
nord list -a                    # include empty banks
nord list -d                    # sample dependencies
nord list -v                    # per-slot sizes and metadata
nord list A                     # the 25 slots of bank A; ">" marks the active slot
nord copy A:1:3 M:2:1           # also "nord copy A M" (A:1:1 -> M:1:1) or "A:13 M:21"
nord move A:1:3 M:2:1           # source becomes empty
nord swap A:1:5 A:2:1           # works across a page boundary
nord rename M:1:1 "My Piano"
nord delete M:2:1               # idempotent on an empty slot
nord export A:1:1 prog.ne7p
nord import prog.ne7p M:1:1     # destination must be empty
```

Gotchas:
- `copy` fails with status=4 if the destination is not empty. Delete first or pick an empty slot. `import` also needs an empty slot. If the source name is taken, the firmware names the copy `<name> 2` (e.g. `NE7 Palette 2`).
- Names: 16 characters max (the firmware cuts a longer name without a warning, so the CLI rejects it). Only `A-Z a-z 0-9 space hyphen`; the firmware rejects `#`, `_`, `.` with status=4.
- Names must be unique across all 500 slots. The CLI reads every populated slot before a rename and suggests an alternative if the name is taken.

## Plan: offline rearrangement

```bash
nord plan --before before.txt --after after.txt          # one shell command per line, ready for bash
nord plan --before before.txt --after after.txt --json
```

The planner computes the fewest `move` and `swap` ops that turn one slot snapshot into another. It needs no keyboard. A state file has one `ADDR  Name` per line; `#` lines and blank lines are ignored, and double quotes from `nord list` are stripped:

```
A:1:1  Come Together
A:1:5  Moondance
B:1:1  AintNoSunshine
```

The set of names in `before` must equal the set in `after`. Do creates (copy a default preset, then rename) and deletes before or after the planner. It splits the slot permutation into paths and cycles: `len-1` moves per path (from the empty end backward) and `len-1` anchor swaps per cycle, which is optimal for {move, swap}.

## Setlist workflow

1. `nord list --all` for the current layout, and `nord list -d` for sample dependencies.
2. Put the programs in contiguous slots in setlist order; `nord plan` gives the moves.
3. `nord rename` each program to its song, then `nord list --all` to verify.

The `nord-setlist` skill builds on this CLI for real gigs.

## Troubleshooting

- "No Nord Electro 7 found": the keyboard is off, not on USB, or another app holds it (Nord Sound Manager, a browser tab with WebUSB). Quit that app and retry.
- A killed `nord` process can leave a partition session open. The CLI ends a stale session and retries by itself; no power cycle is needed.

## Files

- `PROTOCOL.md`: the reverse-engineered USB protocol. Section 0 has the Electro 7 differences; the rest is the shared Zevs protocol from the Electro 6. Read it only to change the CLI.
- `source/`: `nord_cli.c` (commands), `nord_usb.{h,c}` (protocol), `nord_addr.h` (addresses), `nord_names.h` (name rules), `nord_planner.h` (planner).
- `tests/`: unit tests for addresses, names, and the planner; `tests/integration/` needs hardware.
