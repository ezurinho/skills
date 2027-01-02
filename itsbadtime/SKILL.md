---
name: itsbadtime
description: Bedtime mode for Francesco's Omarchy laptop. Mutes every audio output (speakers, headphone jack, Bluetooth headphones), sets the keyboard backlight to 0 and turns all screens off, including the TV on HDMI, without turning the PC off. Use when asked for /itsbadtime, "it's bedtime", "bad time", or to mute the PC and turn the screens and keyboard light off. Also runs every day at 21:30 from a systemd user timer, and is undone every day at 09:00. Use `wake` to bring everything back by hand ("good morning", "turn everything back on").
---

# Itsbadtime

Run the script:

```bash
~/.agents/skills/itsbadtime/scripts/itsbadtime.sh
```

It mutes every audio sink, sets `kbd_backlight` to 0, then turns every screen off with Hyprland DPMS. The PC stays on. Any key press or mouse move wakes the screens.

`ITSBADTIME_DRY=1` prints what it would do without changing anything.

To bring everything back:

```bash
~/.agents/skills/itsbadtime/scripts/itsbadtime.sh wake
```

It turns the screens on, unmutes every audio output and puts the keyboard backlight back to the level saved at bedtime (full if it was already off).

The TV on HDMI only loses signal; the script can't power it off (no HDMI-CEC on this Mac).

## Daily schedule

Two systemd user timers in `~/.config/systemd/user/`:

- `itsbadtime.timer` runs bedtime every day at 21:30.
- `itsbadtime-wake.timer` runs `wake` every day at 09:00.

Neither catches up after the laptop was asleep or off at that time.

- Next runs: `systemctl --user list-timers 'itsbadtime*'`
- Pause both: `systemctl --user disable --now itsbadtime.timer itsbadtime-wake.timer`
- Resume both: `systemctl --user enable --now itsbadtime.timer itsbadtime-wake.timer`
- Change a time: edit `OnCalendar=` in the timer, then `systemctl --user daemon-reload`
