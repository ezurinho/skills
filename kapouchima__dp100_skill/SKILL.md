---
name: kapouchima__dp100_skill
description: Control an ALIENTEK DP100 / ATK-MDP100 USB bench power supply from the command line - read voltage/current/power, set the output level, enable or disable the output, configure OVP/OCP protection, capture V/I/power traces, power-cycle a device under test, and sweep voltage for brownout and margin testing. Use when the user asks to power a board, change bench supply voltage or current limit, measure current draw or power consumption, power-cycle hardware, brown out a device, or automate power control in a hardware test workflow.
---

# DP100 bench power supply control

Drives an ALIENTEK DP100 over raw USB HID via `scripts/dp100.py`. No vendor
software, DLL, or .NET runtime needed.

Invoke it with `uv run`, which installs the one dependency (`hidapi`)
automatically on first use and needs no other setup:

```bash
uv run ~/.claude/skills/dp100/scripts/dp100.py <command> [options]
```

**The examples below abbreviate that whole invocation to `dp100`.** Expand it to
the full `uv run ~/.claude/skills/dp100/scripts/dp100.py ...` form when actually
running a command, or define `alias dp100=...` first in the same shell call.

Add `--json` to any command for machine-readable output.

## Safety rules - follow these

This tool applies real voltage to real hardware. Mistakes destroy boards.

1. **Never enable the output or raise the voltage without explicit user
   confirmation.** Before the first `on` of a session, confirm both the target
   voltage and what is connected. Do not infer a safe voltage from context.
2. **Set protections before powering a new device.** `on` and `set` do *not*
   change OVP/OCP; a factory DP100 ships wide open at 30.5 V / 5.05 A, so a
   fault can put 30 V into a 3.3 V board. Use `protect` or `--auto-protect`
   first.
3. **Use `--dry-run`** to preview any write when you are unsure.
4. **Prefer `off` over lowering the voltage** to de-energise a device.
5. **Assume there is no safety ceiling unless you have checked.** No limits are
   configured by default and none are hard-coded, so the full hardware range is
   available to you and *you* are the last safeguard. Run `dp100 limits` early
   in a session; if it reports `(none)`, say so and offer
   `dp100 limits --max-volts N --max-amps N` matched to what is attached. Never
   raise or clear a limit on your own initiative - that is the user's decision.
6. Report measured values, never assume the setpoint was reached. A supply in
   current-limit (CC) delivers less voltage than requested.

## Critical behaviour: volatile setpoint vs stored presets

The DP100 has two separate pieces of state. Confusing them is the most common
source of silent failure:

| | Voltage / current | OVP / OCP | Persists across power cycle |
|---|---|---|---|
| **Live setpoint** (`set`, `on`, `off`) | yes | **ignored by device** | no |
| **Stored presets 0-9** (`preset set`, `protect`) | yes | yes | yes |

The device silently discards OVP/OCP sent with a live write. So changing
protections *requires* overwriting a stored preset and activating it - which is
persistent device state the user may care about. `protect` and `--auto-protect`
do this for you and tell you which preset they overwrote; pass `--preset N` to
redirect the write.

## Commands

Read-only (always safe):

```bash
dp100 list        # connected DP100s
dp100 info        # model, firmware, serial
dp100 status      # measured V/I/W + setpoint + protections
dp100 get         # active setpoint only
dp100 preset list # all 10 stored presets
dp100 selftest    # verify comms, never touches the output
```

Output control:

```bash
dp100 set -v 3.3 -i 0.5     # change level, keep on/off state
dp100 on -v 3.3 -i 0.5      # set values and enable
dp100 on                    # enable at existing setpoint
dp100 off                   # disable, preserving setpoint
```

`-v/--volts` and `-i/--amps` take volts/amps. Use `--mv`/`--ma` for exact
integers. `-i` sets the *current limit* (CC threshold), not a demand.

Protection:

```bash
dp100 protect --ovp 3.9 --ocp 0.7   # overwrites active preset
dp100 on -v 3.3 -i 0.5 --auto-protect
```

`--auto-protect` derives OVP = setpoint +10% +300 mV and OCP = limit +25% +50 mA.
Use `--ovp -1` / `--ocp -1` to disable protection (device maximum).

Measurement and test sequences:

```bash
# 10 s trace at 20 Hz as CSV
dp100 monitor -d 10 --interval 0.05 --format csv

# just the aggregate (min/avg/max V, I, W and energy in mWh)
dp100 monitor -d 5 --summary-only --json

# power-cycle a DUT 5 times: 1 s off, 3 s on
dp100 cycle -c 5 --off-time 1 --on-time 3 --end-off

# brownout sweep: 3.3 V down to 2.4 V in 50 mV steps
dp100 ramp --start 3.3 --stop 2.4 --step 0.05 --dwell 0.5 --end-off
```

Presets and limits:

```bash
dp100 preset set 2 -v 3.3 -i 0.5 --ovp 3.9 --ocp 0.7
dp100 preset use 2
dp100 limits --max-volts 5 --max-amps 1   # hard ceiling
dp100 limits --clear
```

Limits persist in `~/.config/dp100/config.json` and can be overridden per-shell
with `DP100_MAX_VOLTS` / `DP100_MAX_AMPS`.

## Exit codes

Check these rather than parsing stderr:

| Code | Meaning |
|---|---|
| 0 | success |
| 1 | protocol or device error |
| 2 | bad usage |
| 3 | **refused by a safety limit** |
| 4 | DP100 not found |
| 130 | interrupted |

## Typical workflow

Powering an unfamiliar board:

1. `selftest` - confirm the link.
2. `status` - note `max out`, which is capped by the DP100's *input* voltage.
   A 12 V input allows only ~12.16 V out; the user must feed it a
   higher-voltage PD source to exceed that.
3. Confirm the target voltage with the user.
4. `protect --ovp <target+10%> --ocp <limit+25%>`.
5. `on -v <target> -i <limit>`.
6. `status` or `monitor` to confirm the board actually draws what you expect.
   0.000 A usually means nothing is connected or the board is not powered.
7. `off` when finished.

## Troubleshooting

If `list` finds nothing:

1. The DP100's USB-A port must be in **USBD** (device) mode - **double-tap the
   left arrow button** to toggle USBD/USBH. This is the usual cause.
2. Use a real USB **A-to-A data cable**, not charge-only.
3. Plug into a direct port rather than a deep hub or dock chain.
4. Close the vendor GUI or any other tool holding the device open.

Other symptoms:

- **`SAFETY: ... exceeds the supply's present maximum`** - the DP100 is a buck
  converter; output is limited by its input. Check `status` for `input`.
- **Timeout waiting for response** - usually another process owns the HID
  handle. Only one program can talk to the DP100 at a time.
- **Voltage set but output reads ~0 V** - the output is off. `get` shows the
  authoritative on/off state.
- **Output is OFF but `status` still shows the old voltage** - this is normal.
  With no load attached, the output capacitor holds its charge and keeps
  reading, e.g. 3.297 V after switching off at 3.3 V. Trust the `output` field,
  not the measured voltage. It decays as soon as a load is connected.
- **Measured current is 0.000 A** - expected with nothing attached. If a board
  *is* connected and draws 0 A, check the terminals and polarity.

## Reference

`references/PROTOCOL.md` documents the wire protocol, including which fields the
device ignores, for anyone extending the driver.
