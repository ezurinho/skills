---
name: phone-link
description: Give Francesco a link that opens a local build (web app, landing page, dev server) on his phone, through a timed Cloudflare quick tunnel, checked as a phone before he gets it. Use when he asks for a link to test something himself, on his phone, on the Fold, "a tailscale link", "a tunnel", "send me a link", or when he says a shared local link doesn't open, only loads, or the animations don't work.
---

# Phone link

Francesco tests on his phone (Galaxy Z Fold, Android). The link must open there, fast, with the page alive. That means
a production build behind a Cloudflare quick tunnel, checked as a phone before the link goes out.

## Steps

1. **Serve a production build, not the dev server.** A Vite dev server sends hundreds of separate modules. Over a
   tunnel a phone takes 20 s to a minute to load them, and until then the page is frozen: no animations, taps do
   nothing. It looks broken. Build and serve the bundle instead:
   - Vite projects: `bun run build`, then `bun run preview -- --port <port> --strictPort`.
   - Linux box: wrap big builds in `heavy <label> …` (systemd-oomd kills the whole agent scope otherwise).
   - Pick a free port that isn't the project's usual dev port, so it doesn't clash with other sessions.
2. **Let the server accept the tunnel's host.** Vite (dev and preview) refuses unknown hosts with 403. Start it with
   `__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS=.trycloudflare.com`.
3. **Keep the app's own URL on loopback.** Apps that redirect to a canonical `PUBLIC_URL` (http to https
   when it is https) need it to be `http://localhost:<port>` in the worktree's gitignored `.dev.vars` / `.env`. Don't
   point it at the tunnel's http host if OAuth metadata requires https for non-loopback hosts. Sign-in won't work through the tunnel; the public pages do.
4. **Open the tunnel:** `~/.agents/skills/phone-link/scripts/tunnel.sh <port> [minutes]` (default 15). It installs
   `cloudflared` to `~/.local/bin` if missing, starts a quick tunnel (no Cloudflare account) that stops by itself after
   the time is up, and prints `url=` and `status=`. Stop it early by killing the `timeout`/`cloudflared` processes for
   that port. Never kill other `cloudflared` processes: T3 Code runs its own.
5. **Check it as a phone:** `bun ~/.agents/skills/phone-link/scripts/check.mjs <url> /tmp/phone-check.png`. Want
   `status: 200`, `loadedMs` a few seconds at most, `moving: true` on a page with motion, and no `problems`. Then look
   at the screenshot. For a specific interaction (a button, an animation step), drive it with Playwright in the
   `Pixel 7` device profile through the tunnel URL, not localhost.
6. **Send the link** on Telegram with BuddyTG (`buddytg_send` to his own id, from `buddytg_whoami`): the URL, what to
   try, and when it closes. Say in the reply that the link is public while it is up.
7. When he's done, or the time is up, close the tunnel and stop the server you started.

## Before sharing

- A quick-tunnel URL is public: anyone with it reaches the server. Behind a dev server that includes the source files,
  and with the Cloudflare Vite plugin also `/cdn-cgi/local/explorer` (local KV, D1, R2 and the scheduled handler).
  Keep it timed (step 4) and closed after. Never tunnel a server that has production secrets or real customer data
  loaded; ask first if unsure.
- Ask first the first time in a conversation; once he's said yes to tunnels for this task, go ahead.

## Why not Tailscale

Tried first, and it fails here three ways:
- The tailnet ACL lets the phone (`tagged-devices`) reach the dev box only on port 22. Any other port hangs
  forever, which looks like "it's just loading". Check with `sudo tailscale debug netmap` → `PacketFilterRules`.
- `ufw` is active on the box and drops inbound ports. A curl from the box itself still succeeds, so it proves nothing.
- `tailscale serve` needs sudo (no operator set).
If he asks for Tailscale anyway: an SSH tunnel from Termux works with the current ACL
(`ssh -L <port>:localhost:<port> <user>@<host>`, then open `http://localhost:<port>` on the phone).

## Other traps

- **The local resolver caches "no such host."** Resolving the new `trycloudflare.com` name before it exists makes
  this machine's DNS cache NXDOMAIN for minutes, though the link works everywhere else. `tunnel.sh` looks the name up
  over DNS-over-HTTPS and pins it with `--resolve`; do the same in your own checks (`curl --resolve host:443:<ip>`).
- **A worktree without its own `node_modules`** resolves the main checkout's. On Linux arm64 those can hold another
  platform's native bindings (rolldown, oxlint): run `bun install --frozen-lockfile` in the worktree.
- **Reduced motion.** If he says nothing animates and the check says `moving: true`, ask whether Android's
  "Remove animations" is on (Settings → Accessibility): pages that honor `prefers-reduced-motion` stay still on purpose.
- **T3 preview** may not produce frames when the T3 window is hidden. Record and check with Playwright instead.
