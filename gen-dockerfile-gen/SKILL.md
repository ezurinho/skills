---
name: gen-dockerfile-gen
description: Trigger this Skill whenever a user needs a Dockerfile generated for their project based on language, framework, dependencies, and build requirements. Use it for phrases such as “generate a Dockerfile,” “create a Docker image,” “dockerize this project,” “multi-stage build for,” “containerize this app,” “Dockerfile for a Node.js app,” “optimized Docker image,” or “production Dockerfile for.” The Skill analyzes the project structure, detects the language and framework from package.json, requirements.txt, go.mod, Cargo.toml, or pom.xml, infers the build process, and generates a multi-stage Dockerfile with a minimal production image using distroless or Alpine, proper layer caching, non-root user, health checks, and sensible defaults for ports and signals. Not used for writing docker-compose files, Kubernetes manifests, or CI/CD pipelines. Do not use it when the user only wants to run an existing Docker image or debug a container.
---

# Dockerfile Generator

Users need a production-ready Dockerfile for their project. This Skill detects the language, framework, dependencies, and build process, then generates an optimized multi-stage Dockerfile with minimal image size, proper layer caching, security hardening, and runtime best practices.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Generate a Dockerfile for this project"
- "Dockerize this Node.js app"
- "Create a multi-stage Docker build"
- "Optimize my Docker image"
- "Production Dockerfile for a Python API"
- "Containerize this Go application"
- "Dockerfile with caching and small image"

Do not use this Skill when the user wants a docker-compose.yml, Kubernetes manifest, CI/CD pipeline, or to run/debug an existing container.

## Core Workflow

### 1. Detect the Project Type

Scan the project root for these files in priority order:

| File Found | Language | Framework Hints |
|-----------|----------|----------------|
| `package.json` | Node.js / TypeScript | Next.js, Express, React, Vue, NestJS, SvelteKit, Remix |
| `requirements.txt` / `pyproject.toml` / `setup.py` | Python | Django, Flask, FastAPI, Streamlit |
| `go.mod` | Go | Standard Go binary |
| `Cargo.toml` | Rust | Standard Rust binary |
| `pom.xml` / `build.gradle` | Java (Maven/Gradle) | Spring Boot, Quarkus |
| `Gemfile` | Ruby | Rails, Sinatra |
| `composer.json` | PHP | Laravel, Symfony |
| `mix.exs` | Elixir | Phoenix |
| `*.csproj` | .NET | ASP.NET |
| `CMakeLists.txt` / `Makefile` | C / C++ | — |

Also check for:

- `tsconfig.json` → TypeScript (build step needed)
- `next.config.*` → Next.js (standalone output mode)
- `.nvmrc` / `.node-version` → Specific Node version
- `.python-version` → Specific Python version
- `Dockerfile*` → Existing Dockerfiles to check for project conventions
- `.dockerignore` → Existing ignore file

### 2. Determine the Build Process

| Language | Build Step | Output |
|----------|-----------|--------|
| **Node.js (plain)** | `npm ci --omit=dev` | Copy source, run with node |
| **Node.js (TypeScript)** | `npm ci`, `npm run build` | Compiled JS in `dist/` or `build/` |
| **Next.js** | `npm ci`, `npm run build` | `.next/standalone` or `.next/` + `node_modules` |
| **Node.js (React/Vite)** | `npm ci`, `npm run build` | Static files in `dist/` (serve with nginx) |
| **Node.js (Express/NestJS)** | `npm ci`, `npm run build` | Compiled JS + production deps |
| **Python (Flask/FastAPI)** | `pip install -r requirements.txt` | Source + venv |
| **Python (Django)** | `pip install`, `manage.py collectstatic` | Source + static files + venv |
| **Go** | `go build -o /app` | Single static binary |
| **Rust** | `cargo build --release` | Single static binary |
| **Java (Maven)** | `mvn package -DskipTests` | JAR in `target/` |
| **Java (Gradle)** | `gradle build -x test` | JAR in `build/libs/` |
| **Ruby on Rails** | `bundle install`, `assets:precompile` | Source + gems + assets |

### 3. Choose the Base Image Strategy

| Strategy | Base Images | Image Size | Use When |
|----------|------------|------------|----------|
| **Distroless** | `gcr.io/distroless/nodejs18` | Minimal (~120MB) | Go, Rust, compiled Node.js — no shell, no package manager |
| **Alpine** | `node:20-alpine` / `python:3.12-alpine` | Small (~150MB) | Node.js, Python — needs shell access for debugging |
| **Slim** | `node:20-slim` / `python:3.12-slim` | Medium (~250MB) | Needs libc compatibility (some native modules) |
| **Scratch** | `scratch` + static binary | Tiny (~5MB) | Go, Rust with fully static binaries — no shell, no libs |
| **Nginx + Static** | `nginx:alpine` | Small | Frontend SPAs (React, Vue, Svelte, Astro static output) |

For production: prefer Distroless > Alpine > Slim.

### 4. Apply Optimization Rules

| Rule | Why |
|------|-----|
| Multi-stage build | Separate build deps from runtime image |
| `.dockerignore` | Keep secrets and node_modules out of the build context |
| `COPY package.json` before `COPY .` | Layer caching — only reinstall on dep changes |
| Combine `RUN` commands | Reduce layers |
| `RUN` with `&& \` chains | Clean up package manager caches in the same layer |
| Non-root user | Security — `USER 1000:1000` or `USER node` |
| `EXPOSE` | Document the port |
| `HEALTHCHECK` | Orchestrators can monitor container health |
| `CMD` over `ENTRYPOINT` | Easier to override |
| `ENV NODE_ENV=production` | Framework optimizations for production |
| `tini` or `dumb-init` | Proper signal handling for Node.js/Python |
| `--chown` on COPY | Set correct ownership in one layer |
| Multi-arch build args | `FROM --platform=$BUILDPLATFORM` for cross-compilation |

### 5. Generate .dockerignore

Always suggest a `.dockerignore` to keep the build context small and prevent leaking secrets:

```
node_modules
.git
.env
.env.*
*.log
dist
coverage
.cache
.nyc_output
Dockerfile*
docker-compose*
.vscode
.idea
*.md
!README.md
```

## Output Template

```markdown
## Generated Dockerfile

**Project type**: Node.js / TypeScript / Express
**Base image**: node:20-alpine (build) → gcr.io/distroless/nodejs20 (runtime)
**Approximate image size**: ~150MB

### Dockerfile

```dockerfile
# =============================================================================
# Stage 1 — Build
# =============================================================================
FROM node:20-alpine AS builder
WORKDIR /app

COPY package*.json ./
RUN npm ci --ignore-scripts

COPY tsconfig.json ./
COPY src/ ./src/
RUN npm run build && npm prune --production

# =============================================================================
# Stage 2 — Runtime
# =============================================================================
FROM gcr.io/distroless/nodejs20
WORKDIR /app

COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/package.json ./

ENV NODE_ENV=production
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s \
  CMD ["/nodejs/bin/node", "-e", "require('http').get('http://localhost:3000/health', r => process.exit(r.statusCode === 200 ? 0 : 1))"]

USER 1000:1000
CMD ["dist/index.js"]
```

### .dockerignore

```
node_modules
.git
.env
.env.*
*.log
dist
coverage
Dockerfile*
docker-compose*
.vscode
.idea
```

### Build and Run

```bash
docker build -t myapp:latest .
docker run -p 3000:3000 --env-file .env myapp:latest
```

### Notes

- **Port**: The app listens on port 3000. Change EXPOSE and the `-p` flag if different.
- **Health check**: Update the `/health` path to match your app's health endpoint.
- **Secrets**: Use `--env-file .env` or Docker secrets for sensitive values.
- **Multi-arch**: Add `--platform linux/amd64,linux/arm64` to `docker build` for multi-architecture support.
- **Distroless**: This base image has no shell. Debug with `docker run --entrypoint /nodejs/bin/node myapp:latest`.
```

## Language-Specific Templates

### Node.js / Express / Fastify (TypeScript)

```dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY tsconfig.json ./
COPY src/ ./src/
RUN npm run build && npm prune --production

FROM gcr.io/distroless/nodejs20
WORKDIR /app
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/package.json ./
ENV NODE_ENV=production
EXPOSE 3000
USER 1000:1000
CMD ["dist/index.js"]
```

### Node.js / Express (JavaScript, no build step)

```dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev

FROM gcr.io/distroless/nodejs20
WORKDIR /app
COPY --from=builder /app/node_modules ./node_modules
COPY src/ ./src/
COPY package.json ./
ENV NODE_ENV=production
EXPOSE 3000
USER 1000:1000
CMD ["src/index.js"]
```

### Next.js (standalone output)

```dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine AS runner
WORKDIR /app
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
COPY --from=builder /app/public ./public
ENV NODE_ENV=production
EXPOSE 3000
USER node
CMD ["node", "server.js"]
```

### Python / FastAPI

```dockerfile
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY . .
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
USER 1000:1000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Go (static binary, scratch)

```dockerfile
FROM golang:1.22-alpine AS builder
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -ldflags="-s -w" -o /app/server .

FROM scratch
COPY --from=builder /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=builder /app/server /server
EXPOSE 8080
USER 1000:1000
CMD ["/server"]
```

### Rust (static binary, distroless)

```dockerfile
FROM rust:1.78-alpine AS builder
WORKDIR /app
RUN apk add --no-cache musl-dev
COPY Cargo.toml Cargo.lock ./
RUN mkdir src && echo "fn main() {}" > src/main.rs
RUN cargo build --release && rm -rf src
COPY . .
RUN cargo build --release

FROM gcr.io/distroless/cc
COPY --from=builder /app/target/release/app /app
EXPOSE 8080
USER 1000:1000
CMD ["/app"]
```

## Common Pitfalls

### Pitfall 1: Not Using Multi-Stage

Bad:

```dockerfile
FROM node:20
COPY . .
RUN npm ci && npm run build
CMD ["node", "dist/index.js"]
```

This ships devDependencies and the full source in the image (~500MB+).

Good: Use a multi-stage build to only ship production artifacts.

### Pitfall 2: Running as Root

Bad:

```dockerfile
FROM node:20-alpine
CMD ["node", "index.js"]
```

Good:

```dockerfile
FROM node:20-alpine
USER node
CMD ["node", "index.js"]
```

### Pitfall 3: No .dockerignore

Without `.dockerignore`, the entire project directory (including `node_modules`, `.git`, `.env`) is sent to the Docker daemon as build context. This slows builds and risks leaking secrets.

### Pitfall 4: Distroless Debugging

Distroless images have no shell. If a user needs to debug, they must use a debug variant or override the entrypoint:

```bash
# For Node.js distroless
docker run --entrypoint /nodejs/bin/node myapp:latest -e "console.log('debug')"
```

Always mention this in the notes section.

## Quick Reference

| Project Type | Runtime Base | Approx Size | Key Tip |
|-------------|-------------|-------------|---------|
| Node.js (TS, Express) | distroless/nodejs20 | ~150MB | `npm prune --production` after build |
| Node.js (JS, no build) | distroless/nodejs20 | ~140MB | Only copy `node_modules` and `src/` |
| Next.js | node:20-alpine | ~200MB | Enable `output: "standalone"` in next.config |
| React / Vite / Astro (SPA) | nginx:alpine | ~50MB | Copy `dist/` to `/usr/share/nginx/html` |
| Python (FastAPI / Flask) | python:3.12-slim | ~200MB | Use `pip install --user` and copy `/root/.local` |
| Django | python:3.12-slim | ~250MB | Run `collectstatic` during build |
| Go | scratch | ~5-10MB | `CGO_ENABLED=0` for pure Go; copy CA certs for HTTPS |
| Rust | distroless/cc | ~15MB | Cargo chef for caching; `--target x86_64-unknown-linux-musl` |
| Java (Spring Boot) | eclipse-temurin:21-jre-alpine | ~250MB | Layer JAR extraction for caching |
| Ruby on Rails | ruby:3.3-alpine | ~200MB | `bundle install --without development test` |

## References

| Reference | When to Read |
|-----------|--------------|
| `references/image-strategies.md` | When choosing between distroless, Alpine, slim, or scratch base images. |
| `references/examples.md` | When you need full worked examples of Dockerfiles for each major language and framework. |