---
name: remote-tmux
description: >
  Use this skill whenever the agent needs to run commands on a remote server over SSH,
  especially when: the session needs to survive disconnects, sudo or other
  interactive credentials are needed, the user wants to observe commands executing
  in real time, or a persistent shell environment (activated virtualenvs, loaded
  SSH agents, aws-vault sessions, etc.) must be shared with the agent.
  Trigger when the user says things like "work on the remote server", "SSH into X
  and do Y", "run this on the server", "use my tmux session", or any task that
  involves executing commands on a remote host rather than locally.
---

# Remote tmux Skill

## Why tmux on the remote

When an agent operates on a remote server via SSH, a plain `ssh host "cmd"` invocation
has three problems:

1. **Disconnect kills the command** — if the SSH connection drops mid-execution,
   the remote process dies.
2. **No interactive auth state** — fresh SSH subprocesses get a clean non-interactive
   shell: no sudo credential cache, no loaded SSH agent, no active credential
   sessions (aws-vault, gcloud auth, etc.).
3. **No observability** — the user cannot see what is happening on the remote.

Running inside a tmux session on the remote solves all three:
the session persists across disconnects, it inherits whatever auth state the user
has set up interactively, and the user can attach at any time to watch.

SSH ControlMaster is recommended for connection reuse (see SSH ControlMaster Setup
below). The skill works without it, but each `ssh` invocation will open a new
connection, adding latency.

---

## Session Setup

If the user needs interactive authentication (sudo, ssh-add, aws-vault, etc.)
before the agent starts, they should set up the session manually:

```bash
ssh user@host
tmux new-session -s agent          # or attach: tmux attach -t agent
sudo -v                             # cache sudo credentials if needed
# load any other auth: ssh-add, aws-vault exec ..., etc.
```

Then tell the agent the session name (default: `agent`) and the host alias.

If no special auth is needed, the agent can create the session itself (see
Discovering the Session below).

---

## SSH ControlMaster Setup

If not already configured, add to `~/.ssh/config` on the local machine:

```
Host *
    ControlMaster auto
    ControlPath ~/.ssh/ctrl-%r@%h:%p
    ControlPersist 10m
```

This makes every `ssh host "cmd"` reuse an existing connection, amortizing
latency and avoiding repeated auth.

---

## Discovering the Session

When the agent starts working, check whether the session exists:

```bash
ssh host "tmux has-session -t agent 2>/dev/null && echo exists || echo missing"
```

If the session exists, list panes to identify the right one:

```bash
ssh host "tmux list-panes -t agent -F '#{pane_index} #{pane_current_command} #{pane_current_path}'"
```

If the session is **missing** (user hasn't created it, or it was accidentally
closed), the agent should create it:

```bash
ssh host "tmux new-session -d -s agent"
```

After creating or recreating a session, **alert the user** — any previously
loaded auth state (sudo cache, SSH agent, aws-vault, etc.) will have been lost.
The user may need to re-authenticate before the agent continues.

Default target: `agent:0.0` (session `agent`, window 0, pane 0).
If the user has a multi-pane layout, ask which pane the agent should use — never
assume and never use the pane the user is actively working in.

Store the target as `PANE="agent:0.0"` and `HOST="user@host"` for the session.

---

## Working Directory

The pane starts in `$HOME`. Before running commands, `cd` to the appropriate
directory. Either prepend `cd /path/to/project &&` to the first command, or
send a standalone `cd` as the first action after discovering the session.

---

## Sending Commands

### Pre-flight: verify the pane is idle

Before sending a command, check that the pane is not already running something:

```bash
ssh "$HOST" "tmux list-panes -t $PANE -F '#{pane_current_command}'"
```

If the result is the user's shell (`bash`, `zsh`, `fish`, etc.), the pane is
idle and ready. If it is anything else (e.g., `python`, `make`, `apt`), a
command is still running — do **not** paste a new command. Wait or ask the user.

### The load-buffer pattern

**Always use the load-buffer pattern.** Never embed complex commands inside
`send-keys` arguments — shell escaping becomes intractable.

```bash
# Write the command to a temp file locally, copy to remote buffer, execute
REMOTE_CMD='your command here; including "quotes" and $variables safely'
printf '%s' "$REMOTE_CMD" | ssh "$HOST" "tmux load-buffer -"
ssh "$HOST" "tmux paste-buffer -t $PANE && tmux send-keys -t $PANE '' Enter"
```

The `send-keys` call only ever sends `Enter` — a string you fully control.
The actual command content goes through the buffer and is never shell-escaped.

### Multi-line scripts

For multi-line scripts, write them to a remote temp file and execute that:

```bash
CMD_ID="${RANDOM}"
cat <<'EOF' | ssh "$HOST" "cat > /tmp/agent_script.${CMD_ID}.sh && chmod +x /tmp/agent_script.${CMD_ID}.sh"
#!/usr/bin/env bash
set -euo pipefail
# ... your script ...
EOF
printf '%s' "bash /tmp/agent_script.${CMD_ID}.sh" | ssh "$HOST" "tmux load-buffer -"
ssh "$HOST" "tmux paste-buffer -t $PANE && tmux send-keys -t $PANE '' Enter"
```

---

## Capturing Output

Use the **sentinel + tempfile** pattern. Use `tee` so output is written to a
file **and** displayed in the pane — this lets the user see command output live
if they are attached to the tmux session.

### Generate a unique command ID

Use a per-command ID to avoid collisions when running multiple commands or if
a previous cleanup was missed:

```bash
CMD_ID="${RANDOM}"
OUT="/tmp/agent_out.${CMD_ID}"
RC="/tmp/agent_rc.${CMD_ID}"
SENTINEL="__AGENT_DONE_${CMD_ID}__"
```

### Wrap the command before sending

```bash
REMOTE_CMD="{ your_actual_command; } 2>&1 | tee ${OUT}; echo \${PIPESTATUS[0]} > ${RC}; echo $SENTINEL"
```

`PIPESTATUS[0]` captures the exit code of the actual command, not `tee`.

### Poll for completion

Poll by checking whether the exit-code file exists on the remote — this is
more reliable than grepping `capture-pane` output, which can miss the sentinel
if enough output scrolls it off the visible pane area:

```bash
TIMEOUT=60
for i in $(seq "$TIMEOUT"); do
    ssh "$HOST" "test -f ${RC}" && break
    sleep 1
done
if [ "$i" = "$TIMEOUT" ]; then
    echo "ERROR: command timed out after ${TIMEOUT}s" >&2
    # Optionally tail the output so far for context:
    ssh "$HOST" "tail -30 ${OUT} 2>/dev/null"
    # Decide whether to keep waiting, kill, or ask the user.
fi
```

Adjust `TIMEOUT` to the expected command duration.

### Read output

Before reading, check the output size to avoid flooding the agent's context
with very large results:

```bash
size=$(ssh "$HOST" "wc -l < ${OUT}")
if [ "$size" -gt 500 ]; then
    # Read first and last portions
    output_head=$(ssh "$HOST" "head -100 ${OUT}")
    output_tail=$(ssh "$HOST" "tail -100 ${OUT}")
    echo "Output is $size lines. Showing first 100 and last 100."
else
    output=$(ssh "$HOST" "cat ${OUT}")
fi
rc=$(ssh "$HOST" "cat ${RC}")
```

### Cleanup

```bash
ssh "$HOST" "rm -f ${OUT} ${RC} /tmp/agent_script.${CMD_ID}.sh"
```

---

## Handling Disconnects and Reconnection

If a command is in progress and the SSH connection drops, the remote tmux pane
continues running. On reconnection:

1. Check if the exit-code file appeared: `ssh $HOST "test -f ${RC} && echo done"`
2. If done: read output normally.
3. If still running: resume polling.
4. If the pane state is unclear: `ssh $HOST "tmux capture-pane -t $PANE -p -S -50"` to
   see the last 50 lines.

Do not re-send the command without verifying it isn't already running —
check `pane_current_command` or look for the exit-code file.

---

## sudo Usage

The user should run `sudo -v` in the tmux session before handing off to the agent.
This refreshes the credential cache (typically 15 minutes). The agent can then run
`sudo ...` commands normally via the pane.

If sudo prompts appear unexpectedly (cache expired), the agent should stop and ask
the user to run `sudo -v` in their terminal connected to the same session.

The agent should **never** attempt to supply a password or interact with sudo prompts.

---

## Conventions

- The agent works in a **dedicated pane** agreed upon at the start, never in the
  user's active pane.
- Before starting a potentially destructive operation, display the command and
  ask for confirmation: "I'm about to run: `rm -rf /var/cache/apt` — proceed?"
- Keep `/tmp/agent_*` files cleaned up after each command.
- For long-running commands (builds, migrations, etc.), periodically tail output:
  `ssh $HOST "tail -20 ${OUT}"` and report progress to the user.
- At the end of a session, note any persistent state left on the remote
  (installed packages, modified config files, etc.).

---

## Quick Reference

```bash
# Create session (if missing)
ssh $HOST "tmux new-session -d -s agent"

# Verify session
ssh $HOST "tmux list-panes -t agent -F '#{pane_index} #{pane_current_command}'"

# Check pane is idle
ssh $HOST "tmux list-panes -t $PANE -F '#{pane_current_command}'"

# Send a command
printf '%s' "CMD" | ssh $HOST "tmux load-buffer -"
ssh $HOST "tmux paste-buffer -t $PANE && tmux send-keys -t $PANE '' Enter"

# Capture current pane state
ssh $HOST "tmux capture-pane -t $PANE -p -S -100"

# Check if command finished
ssh $HOST "test -f ${RC} && cat ${RC}"
```
