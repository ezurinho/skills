---
name: dockerfile-optimize
description: Writes or optimizes a Dockerfile for small, secure, fast-building images using multi-stage builds, layer caching, non-root users, and pinned bases. Use when the user asks to containerize an app, write a Dockerfile, shrink an image, or speed up Docker builds.
---

# Dockerfile Optimize

Aim for small images, fast rebuilds, and a minimal attack surface, without breaking how the app runs.

## 1. Understand the app

- Language, build tool, and the exact build and start commands (from Makefile, package scripts, CI).
- What the runtime needs: the binary or bundle, static assets, CA certificates, time zone data, native libraries (e.g. `libpq`, `glibc` vs `musl`).
- Port, environment variables, volumes, health endpoint.

If a Dockerfile exists, measure first: `docker build` time, `docker images` size, and `docker history <image>` for the biggest layers.

## 2. Checklist

**Build structure**
- Multi-stage: build in a full SDK image, copy only artifacts into a slim runtime image.
- Order layers from least to most frequently changing: copy dependency manifests (`go.mod`/`go.sum`, `requirements.txt`/`uv.lock`, `package*.json`) and install dependencies **before** copying the source.
- Use BuildKit cache mounts for package caches: `RUN --mount=type=cache,target=/root/.cache/go-build ...`, `/root/.cache/pip`, `/root/.npm`.
- Add a `.dockerignore` (`.git`, `node_modules`, build output, `.env*`, test data, IDE files).

**Base image**
- Pin a specific version tag (`python:3.13-slim`, `golang:1.25`), never `latest`. For reproducibility, pin the digest too.
- Runtime base by language: static Go binary → `gcr.io/distroless/static` or `scratch` (add CA certs and tzdata if needed); Python → `-slim`; Node → `-slim` or distroless node. Use Alpine only if the app is known to work with musl.

**Security**
- Run as a non-root user (`USER 65532:65532` on distroless, or create one).
- No secrets in `ARG`/`ENV` or copied files; use `RUN --mount=type=secret`.
- Remove package manager caches in the same `RUN` layer (`apt-get install --no-install-recommends ... && rm -rf /var/lib/apt/lists/*`).

**Runtime**
- Exec-form `ENTRYPOINT ["/app/server"]` so signals reach the process; for Python set `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUNBUFFERED=1`.
- `EXPOSE` the port; add a `HEALTHCHECK` only if the orchestrator doesn't do health checks already (Kubernetes ignores it).

## 3. Example (Go)

```dockerfile
# syntax=docker/dockerfile:1
FROM golang:1.25 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY . .
RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/app ./cmd/app

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/app /app
USER nonroot:nonroot
EXPOSE 8080
ENTRYPOINT ["/app"]
```

## 4. Verify

Build it, run it, and hit the health endpoint or run `--version`. Report the before/after image size and rebuild time after a source-only change, and list anything you couldn't verify.
