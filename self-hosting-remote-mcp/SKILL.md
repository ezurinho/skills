---
name: self-hosting-remote-mcp
description: Use when packaging or hosting an MCP server that agents reach over the network rather than stdio - transport choice, containerising a server published only to npm, health probing without an HTTP health path, edge access control, and verifying with a real handshake
---

# Self-hosting a remote MCP server

Making an MCP server reachable over the network, for agents that cannot spawn a
local process.

## Remote transport, not stdio

stdio suits a server the client launches itself. For a shared, always-on server
you want streamable HTTP — commonly `HTTP_STREAMABLE_SERVER=true` plus `PORT`.
Check whether your server refuses to start without either a credential or an
upstream URL; supplying the upstream is often enough for an unauthenticated
internal deployment.

## Containerise at build time, never `npx` at start

Many MCP servers ship only to a package registry. Installing at container start
(`npx -y some-mcp`) puts unpinned third-party code and a network dependency in
your startup path, and leaves nothing to scan or attest.

Install at **build** time into a digest-pinned base and pin the package
version. Use a multi-stage build so the package manager stays in the build
stage — the runtime needs the interpreter, not a way to fetch more code.

## Probing without an HTTP health path

MCP endpoints expect `POST` with session negotiation; many expose no
unauthenticated `GET` health path. Don't invent one — a probe against a guessed
path either fails permanently or, worse, passes for the wrong reason.

Use a TCP probe. Accept that it proves only that something is listening, and
put the real verification in your deployment test (below).

## Access control belongs at the edge

If the upstream API has no authentication, neither does anything proxying it.
The MCP server makes that capability one tool call away, so decide deliberately:

- Restrict by source at the reverse proxy — the floor, not a ceiling. Remember
  that traffic egressing via a node is usually source-NAT'd to that node's
  address, so a subnet allowlist can admit far more than you intend.
- Add an auth layer at the proxy if you need per-caller identity or an audit
  trail. Some servers also accept per-request credentials via header, which
  becomes useful once the upstream supports real auth.

Write down what you accepted and why. An undocumented "it's on the LAN" is a
decision nobody can review later.

## Verify with a real handshake

A listening port is not a working server. In your deployment test, do the
protocol:

    # initialize — capture the session id from the response headers
    curl -s -D - -o /dev/null -XPOST "$MCP_URL" \
      -H 'content-type: application/json' \
      -H 'accept: application/json, text/event-stream' \
      -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{
             "protocolVersion":"2024-11-05","capabilities":{},
             "clientInfo":{"name":"probe","version":"1"}}}'

    # tools/list — assert a NON-EMPTY tool list
    curl -s -XPOST "$MCP_URL" \
      -H 'content-type: application/json' \
      -H 'accept: application/json, text/event-stream' \
      -H "mcp-session-id: $SID" \
      -d '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'

Assert on the payload, not the status code. A server that binds its port and
returns an empty tool list is broken, and a status-only check calls it healthy.
