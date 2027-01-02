---
name: gen-makefile-wizard
description: Trigger this Skill whenever a user needs a Makefile generated for a project with common development commands such as build, test, clean, run, deploy, lint, format, or install. Use it for phrases such as "generate a Makefile," "create build commands," "add a Makefile to this project," "standard task runner for this repo," "Makefile with clean build test deploy," or "automate common dev tasks." The Skill detects the project language and framework from existing files (package.json, requirements.txt, Cargo.toml, go.mod, pom.xml, CMakeLists.txt, etc.), identifies the natural build and test workflows, and generates a Makefile with well-organized, self-documenting targets following GNU Make best practices. It includes phony targets, dependency ordering, colorized output, help generation, and sensible defaults for common tasks. Not used for writing shell scripts directly, managing CI/CD pipelines, or generating Dockerfiles. Do not use it when the user only wants to run a one-off command or needs a task runner for a non-Make environment like npm scripts or Just.
---

# Makefile Wizard

Users need a standardized, self-documenting Makefile for their project. This Skill detects the project type, infers natural build/test/run workflows, and generates a Makefile with organized targets, colorized output, help text, and sensible defaults.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Generate a Makefile for this project"
- "Create a Makefile with build, test, clean"
- "Add standard dev commands to this repo"
- "Makefile with deploy and lint targets"
- "Generate a build system for this project"
- "What targets should my Makefile have?"

Do not use this Skill when the user wants a shell script, CI/CD pipeline, Dockerfile, npm scripts, or Justfile.

## Core Workflow

### 1. Detect the Project Type

Scan the project root for these files in priority order:

| File Found | Language / Build Tool | Key Commands |
|-----------|----------------------|--------------|
| `package.json` | Node.js / TypeScript | `npm install`, `npm run build`, `npm test`, `npm run lint` |
| `requirements.txt` / `pyproject.toml` | Python | `pip install`, `pytest`, `ruff`, `black` |
| `go.mod` | Go | `go build`, `go test`, `go fmt`, `go vet` |
| `Cargo.toml` | Rust | `cargo build`, `cargo test`, `cargo fmt`, `cargo clippy` |
| `pom.xml` | Java (Maven) | `mvn compile`, `mvn test`, `mvn package`, `mvn deploy` |
| `build.gradle` | Java (Gradle) | `./gradlew build`, `./gradlew test`, `./gradlew deploy` |
| `CMakeLists.txt` | C / C++ (CMake) | `cmake`, `make`, `ctest` |
| `Makefile` (existing) | Any | Check for project-specific conventions |
| `docker-compose.yml` | Docker | `docker compose up`, `docker compose build` |
| `.pre-commit-config.yaml` | Pre-commit hooks | `pre-commit run --all-files` |

Also check for:

- `tsconfig.json` → TypeScript project (add `tsc` target)
- `vite.config.*` → Vite project (add `vite build` / `vite preview` targets)
- `pytest.ini` / `setup.cfg` → pytest configuration
- `.ruff.toml` / `pyproject.toml[tool.ruff]` → Ruff linter/formatter
- `.golangci.yml` → golangci-lint configuration
- `.dockerignore` / `Dockerfile` → Docker build targets

### 2. Determine Standard Targets

For each detected language/framework, generate these standard targets if applicable:

| Target | Purpose | Typical Command |
|--------|---------|----------------|
| `help` | Display available targets | Self-generated from target comments |
| `install` / `deps` | Install dependencies | `npm ci`, `pip install`, `go mod download`, etc. |
| `build` | Compile the project | `npm run build`, `go build`, `cargo build`, `mvn package`, `cmake --build` |
| `test` | Run tests | `npm test`, `pytest`, `go test`, `cargo test`, `mvn test` |
| `clean` | Remove build artifacts | `rm -rf dist/`, `cargo clean`, `mvn clean` |
| `lint` | Run static analysis | `npm run lint`, `ruff check .`, `go vet`, `cargo clippy` |
| `format` | Format code | `npm run format`, `black .`, `go fmt`, `cargo fmt` |
| `run` / `start` | Start the application | `npm start`, `go run main.go`, `python app.py` |
| `test-watch` | Run tests in watch mode | `jest --watch`, `pytest-watch`, `cargo test -- --watch` |
| `test-coverage` | Run tests with coverage | `jest --coverage`, `pytest --cov`, `go test -cover` |
| `deploy` / `ship` | Deploy the application | Custom scripts, Docker push, cloud CLI commands |
| `docker-build` | Build Docker image | `docker build -t myapp:latest .` |
| `docker-run` | Run Docker container | `docker run -p 3000:3000 myapp:latest` |
| `check` | Run all quality checks | `make lint && make test && make build` |
| `pre-commit` | Run pre-commit hooks | `pre-commit run --all-files` |
| `docs` | Generate documentation | `mkdocs build`, `pdoc`, `cargo doc` |

### 3. Apply Makefile Best Practices

| Rule | Why |
|------|-----|
| `.PHONY:` before target list | Prevents filename conflicts with actual files |
| `SHELL := /bin/bash` | Ensures consistent shell behavior |
| `set -euo pipefail` | Fails fast, treats unset variables as errors, catches pipe errors |
| `@` before commands | Suppresses echo for cleaner output |
| `$(info ...)` / `$(error ...)` | User-friendly messages without raw shell output |
| Self-documenting `help` target | Extracts comments from target definitions |
| Colorized output | Improves readability (`\033[0;32m` for green, etc.) |
| Variables for paths/tools | Makes the Makefile maintainable |
| Target chaining (`all: install build test`) | Single command runs a full pipeline |
| `clean` removes all generated artifacts | Ensures reproducible builds |

### 4. Output Template

```makefile
# =============================================================================
# Project Makefile
# Detected: Node.js / TypeScript / Express
# =============================================================================

SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c

# Colors
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

# Paths
DIST_DIR := dist
SRC_DIR := src
TEST_DIR := tests

# Tools
NODE := node
NPM := npm

# ---------------------------------------------------------------------------
# Default target
# ---------------------------------------------------------------------------
.PHONY: all
all: deps build test  ## Install dependencies, build, and test

# ---------------------------------------------------------------------------
# Dependency management
# ---------------------------------------------------------------------------
.PHONY: deps
deps:  ## Install project dependencies
	@echo "$(BLUE)Installing dependencies...$(NC)"
	$(NPM) ci

# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
.PHONY: build
build:  ## Compile the project
	@echo "$(GREEN)Building project...$(NC)"
	$(NPM) run build

# ---------------------------------------------------------------------------
# Test
# ---------------------------------------------------------------------------
.PHONY: test
test:  ## Run all tests
	@echo "$(GREEN)Running tests...$(NC)"
	$(NPM) test

.PHONY: test-watch
test-watch:  ## Run tests in watch mode
	@echo "$(YELLOW)Running tests in watch mode...$(NC)"
	$(NPM) run test:watch

.PHONY: test-coverage
test-coverage:  ## Run tests with coverage report
	@echo "$(YELLOW)Running tests with coverage...$(NC)"
	$(NPM) run test:coverage

# ---------------------------------------------------------------------------
# Code quality
# ---------------------------------------------------------------------------
.PHONY: lint
lint:  ## Run linter
	@echo "$(BLUE)Running linter...$(NC)"
	$(NPM) run lint

.PHONY: format
format:  ## Format code
	@echo "$(BLUE)Formatting code...$(NC)"
	$(NPM) run format

# ---------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------
.PHONY: start
start:  ## Start the application in production mode
	@echo "$(GREEN)Starting application...$(NC)"
	$(NPM) start

.PHONY: dev
dev:  ## Start the application in development mode
	@echo "$(GREEN)Starting development server...$(NC)"
	$(NPM) run dev

# ---------------------------------------------------------------------------
# Docker
# ---------------------------------------------------------------------------
.PHONY: docker-build
docker-build:  ## Build the Docker image
	@echo "$(BLUE)Building Docker image...$(NC)"
	docker build -t myapp:latest .

.PHONY: docker-run
docker-run:  ## Run the Docker container
	@echo "$(BLUE)Running Docker container...$(NC)"
	docker run -p 3000:3000 --env-file .env myapp:latest

# ---------------------------------------------------------------------------
# Deployment
# ---------------------------------------------------------------------------
.PHONY: deploy
deploy: build  ## Deploy the application
	@echo "$(GREEN)Deploying application...$(NC)"
	$(NPM) run deploy

# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------
.PHONY: clean
clean:  ## Remove build artifacts
	@echo "$(RED)Cleaning build artifacts...$(NC)"
	rm -rf $(DIST_DIR)
	rm -rf node_modules/.cache
	$(NPM) run clean || true

.PHONY: check
check: lint test build  ## Run all quality checks (lint, test, build)
	@echo "$(GREEN)All checks passed!$(NC)"

# ---------------------------------------------------------------------------
# Help
# ---------------------------------------------------------------------------
.PHONY: help
help:  ## Display this help message
	@echo ""  
	@echo "$(GREEN)Available targets:$(NC)"  
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  $(BLUE)%-20s$(NC) %s\n", $$1, $$2}' $(MAKEFILE_LIST)  
	@echo ""  
```

## Language-Specific Templates

### Node.js / TypeScript (npm)

```makefile
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c

NPM := npm
NODE := node

.PHONY: all
all: deps build test

.PHONY: deps
deps:
	$(NPM) ci

.PHONY: build
build:
	$(NPM) run build

.PHONY: test
test:
	$(NPM) test

.PHONY: test-watch
test-watch:
	$(NPM) run test:watch

.PHONY: test-coverage
test-coverage:
	$(NPM) run test:coverage

.PHONY: lint
lint:
	$(NPM) run lint

.PHONY: format
format:
	$(NPM) run format

.PHONY: start
start:
	$(NPM) start

.PHONY: dev
dev:
	$(NPM) run dev

.PHONY: clean
clean:
	rm -rf dist build
	$(NPM) run clean || true

.PHONY: check
check: lint test build

.PHONY: help
help:
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)
```

### Python (pip / pytest / ruff / black)

```makefile
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c

PYTHON := python3
PIP := pip3
VENV := .venv

.PHONY: all
all: deps lint test

.PHONY: deps
deps:
	$(PIP) install -r requirements.txt

.PHONY: lint
lint:
	ruff check .

.PHONY: format
format:
	black .
	ruff check --fix .

.PHONY: test
test:
	pytest

.PHONY: test-coverage
test-coverage:
	pytest --cov=src --cov-report=html

.PHONY: run
run:
	$(PYTHON) src/main.py

.PHONY: clean
clean:
	rm -rf __pycache__ .pytest_cache htmlcov dist build *.egg-info

.PHONY: check
check: lint test

.PHONY: help
help:
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)
```

### Go (go modules)

```makefile
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c

GO := go

.PHONY: all
all: deps build test

.PHONY: deps
deps:
	$(GO) mod download
	$(GO) mod tidy

.PHONY: build
build:
	$(GO) build -o bin/app ./cmd/app

.PHONY: test
test:
	$(GO) test ./...

.PHONY: test-coverage
test-coverage:
	$(GO) test -coverprofile=coverage.out ./...
	$(GO) tool cover -html=coverage.out -o coverage.html

.PHONY: lint
lint:
	$(GO) vet ./...
	which golangci-lint && golangci-lint run || echo "golangci-lint not installed"

.PHONY: format
format:
	$(GO) fmt ./...

.PHONY: run
run:
	$(GO) run ./cmd/app

.PHONY: clean
clean:
	rm -rf bin/ coverage.out coverage.html

.PHONY: check
check: lint test build

.PHONY: help
help:
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)
```

### Rust (Cargo)

```makefile
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c

CARGO := cargo

.PHONY: all
all: build test

.PHONY: build
build:
	$(CARGO) build --release

.PHONY: test
test:
	$(CARGO) test

.PHONY: lint
lint:
	$(CARGO) clippy --all-targets --all-features

.PHONY: format
format:
	$(CARGO) fmt

.PHONY: run
run:
	$(CARGO) run

.PHONY: clean
clean:
	$(CARGO) clean

.PHONY: check
check: fmt lint test build

.PHONY: help
help:
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)
```

### Java (Maven)

```makefile
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c

MVN := mvn

.PHONY: all
all: build test

.PHONY: build
build:
	$(MVN) compile

.PHONY: test
test:
	$(MVN) test

.PHONY: package
package:
	$(MVN) package

.PHONY: clean
clean:
	$(MVN) clean

.PHONY: deploy
deploy:
	$(MVN) deploy

.PHONY: check
check: test package

.PHONY: help
help:
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)
```

### Java (Gradle)

```makefile
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c

GRADLE := ./gradlew

.PHONY: all
all: build test

.PHONY: build
build:
	$(GRADLE) build

.PHONY: test
test:
	$(GRADLE) test

.PHONY: clean
clean:
	$(GRADLE) clean

.PHONY: deploy
deploy:
	$(GRADLE) deploy

.PHONY: check
check: test build

.PHONY: help
help:
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)
```

### C / C++ (CMake)

```makefile
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c

BUILD_DIR := build
CMAKE := cmake

.PHONY: all
all: build test

.PHONY: deps
deps:
	# Install system dependencies (platform-specific)

.PHONY: build
build:
	$(CMAKE) -B $(BUILD_DIR) -S .
	$(CMAKE) --build $(BUILD_DIR)

.PHONY: test
test: build
	cd $(BUILD_DIR) && ctest --output-on-failure

.PHONY: clean
clean:
	rm -rf $(BUILD_DIR)

.PHONY: check
check: build test

.PHONY: help
help:
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)
```

## Common Pitfalls

### Pitfall 1: Missing `.PHONY` Declaration

Bad:

```makefile
clean:
	rm -rf dist
```

If a file named `clean` exists, Make thinks the target is up to date and skips it.

Good:

```makefile
.PHONY: clean
clean:
	rm -rf dist
```

### Pitfall 2: Commands Not Failing on Error

Bad:

```makefile
test:
	pytest
coverage:
	pytest --cov
```

If `pytest` fails, Make does not always stop. Use `set -euo pipefail`:

Good:

```makefile
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c
```

### Pitfall 3: Hidden Command Echo

Bad:

```makefile
build:
	npm run build
```

The `npm run build` command echoes to the terminal, cluttering output.

Good:

```makefile
build:
	@echo "Building project..."
	@npm run build
```

Or use `$(info ...)` / `$(error ...)` for Make-native messages.

### Pitfall 4: Hardcoded Paths

Bad:

```makefile
build:
	cd /home/user/project && npm run build
```

Good:

```makefile
BUILD_DIR ?= build
build:
	cd $(BUILD_DIR) && npm run build
```

Use variables with `?=` for overridable defaults.

## Quick Reference

| Project Type | Key Targets | Typical Entry Command |
|-------------|-------------|----------------------|
| Node.js (npm) | `deps`, `build`, `test`, `lint`, `format`, `start`, `dev`, `clean` | `make all` or `make check` |
| Python (pip) | `deps`, `lint`, `format`, `test`, `run`, `clean`, `test-coverage` | `make all` or `make check` |
| Go | `deps`, `build`, `test`, `lint`, `format`, `run`, `clean` | `make check` |
| Rust | `build`, `test`, `lint`, `format`, `run`, `clean` | `make check` |
| Java (Maven) | `build`, `test`, `package`, `clean`, `deploy` | `make all` |
| Java (Gradle) | `build`, `test`, `clean`, `deploy` | `make all` |
| C / C++ (CMake) | `build`, `test`, `clean` | `make all` |

## References

| Reference | When to Read |
|-----------|--------------|
| `references/makefile-patterns.md` | When you need advanced Makefile patterns, variables, conditionals, or multi-target rules. |
| `references/language-recipes.md` | When you need full worked Makefile examples for a specific language or framework. |
