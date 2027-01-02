---
name: gen-env-template
description: Trigger this Skill whenever a user needs an .env.example file generated from environment variable references found in source code, configuration files, or deployment scripts. Use it for phrases such as “generate an env example,” “create .env.example,” “scan code for env vars,” “what environment variables does this project need,” “generate a .env template from process.env,” “list all env vars used in this codebase,” or “sync env file with actual usage.” The Skill scans the codebase for references like process.env.X, os.environ["X"], import.meta.env.X, context.getenv("X"), or framework-specific config patterns, identifies each variable's type, default value, whether it is required or optional, and whether it contains a secret, then produces a complete .env.example file with descriptive comments, sensible defaults for non-secret values, group annotations for related variables, and a validation summary listing any code references without corresponding environment variables. Not used for setting actual environment variables, managing .env in production, or writing implementation code. Do not use it when the user only wants to view or edit an existing .env file.
---

# Environment Variable Template Generator

Users need a `.env.example` file that documents every environment variable their project actually uses. This Skill scans source code, configuration files, and deployment scripts for references to environment variables, then produces a complete, commented `.env.example` template with types, defaults, required/optional markers, and secret warnings.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Generate a .env.example for this project"
- "Scan the codebase for env vars"
- "What environment variables does this app need?"
- "Create a .env template from process.env references"
- "List all env vars used in this project"
- "Sync .env.example with actual code usage"
- "Find missing env vars in the .env file"

Do not use this Skill when the user only wants to view or edit an existing `.env` file, set environment values in production, or configure CI/CD secrets.

## Core Workflow

### 1. Scan the Codebase

Search for environment variable access patterns across the codebase:

| Language / Framework | Pattern to Search |
|---------------------|-------------------|
| Node.js / TypeScript | `process.env.VAR_NAME`, `process.env["VAR_NAME"]` |
| Python | `os.environ["VAR_NAME"]`, `os.getenv("VAR_NAME")`, `environ["VAR_NAME"]` |
| Go | `os.Getenv("VAR_NAME")`, `os.LookupEnv("VAR_NAME")` |
| Rust | `std::env::var("VAR_NAME")`, `env!("VAR_NAME")` |
| Java | `System.getenv("VAR_NAME")`, `System.getProperty("VAR_NAME")` |
| Ruby | `ENV["VAR_NAME"]`, `ENV.fetch("VAR_NAME")` |
| PHP | `getenv("VAR_NAME")`, `$_ENV["VAR_NAME"]`, `$_SERVER["VAR_NAME"]` |
| Vite / Astro / SvelteKit | `import.meta.env.VITE_VAR_NAME` |
| Next.js | `process.env.NEXT_PUBLIC_VAR_NAME` (client), `process.env.VAR_NAME` (server) |
| React (CRA) | `process.env.REACT_APP_VAR_NAME` |
| Docker Compose | `environment:` section, `${VAR_NAME}` references |
| GitHub Actions | `${{ secrets.VAR_NAME }}`, `${{ env.VAR_NAME }}`, `${{ vars.VAR_NAME }}` |
| Terraform | `var.VAR_NAME` (look for `variable` blocks) |
| Helm / K8s | `{{ .Values.VAR_NAME }}`, `env:` in container specs |
| dotenv files | `.env`, `.env.local`, `.env.production` references in code |

Prioritize scanning directories: `src/`, `app/`, `lib/`, `config/`, `scripts/`, project root.

### 2. Extract Variable Information

For each discovered variable, collect:

| Field | How to Determine |
|-------|-----------------|
| **Name** | The literal variable name from the code reference |
| **Fallback / default** | Value after `\|\|`, `??`, `getenv("X", "default")`, or ternary |
| **Type** | Inferred from usage — string, number, boolean, URL, comma-separated list |
| **Required?** | Yes if no default is provided and the code would crash without it |
| **Secret?** | Yes if the name contains `SECRET`, `KEY`, `TOKEN`, `PASSWORD`, `PRIVATE`, `CREDENTIAL` |
| **Purpose** | Inferred from the variable name and surrounding code context |
| **Source files** | List of files that reference this variable |
| **Example value** | Realistic placeholder for the target environment |

### 3. Classify and Group

Group variables into logical sections:

| Category | Example Variables |
|----------|------------------|
| **Core / App** | `PORT`, `NODE_ENV`, `APP_NAME`, `LOG_LEVEL` |
| **Database** | `DATABASE_URL`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` |
| **Auth / Security** | `JWT_SECRET`, `SESSION_SECRET`, `API_KEY`, `ENCRYPTION_KEY` |
| **Third-Party APIs** | `STRIPE_API_KEY`, `SENDGRID_API_KEY`, `AWS_ACCESS_KEY_ID`, `OPENAI_API_KEY` |
| **Redis / Cache** | `REDIS_URL`, `CACHE_TTL`, `CACHE_DRIVER` |
| **Email** | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `MAIL_FROM` |
| **Storage** | `S3_BUCKET`, `S3_REGION`, `CDN_URL` |
| **Feature Flags** | `ENABLE_NEW_DASHBOARD`, `BETA_FEATURES`, `MAINTENANCE_MODE` |
| **URLs / Domains** | `API_BASE_URL`, `FRONTEND_URL`, `WEBHOOK_URL` |
| **Observability** | `SENTRY_DSN`, `DATADOG_API_KEY`, `LOGDNA_KEY` |
| **Deployment** | `DOCKER_REGISTRY`, `K8S_NAMESPACE`, `RELEASE_VERSION` |

### 4. Generate the .env.example File

Follow these style rules:

- Each variable on its own line as `KEY=value` (or `KEY=` for required secrets with no safe default).
- A descriptive comment block above each group.
- Required variables marked with `# REQUIRED` on the comment line above.
- Secret variables use placeholder values like `your-secret-here` or `<CHANGE_ME>`.
- Non-secret variables provide a sensible default.
- Boolean-ish variables use `true` or `false`.
- Use blank lines to separate groups.

Template structure:

```env
# =============================================================================
# App Configuration
# =============================================================================

# REQUIRED — Application environment: development, staging, production
NODE_ENV=development

# Port the server listens on
PORT=3000

# =============================================================================
# Database (PostgreSQL)
# =============================================================================

# REQUIRED — PostgreSQL connection string
# Format: postgresql://user:password@host:port/database
DATABASE_URL=postgresql://localhost:5432/myapp_dev

# =============================================================================
# Authentication
# =============================================================================

# REQUIRED — Secret key for signing JWT tokens. Generate with: openssl rand -hex 64
JWT_SECRET=<CHANGE_ME>

# =============================================================================
# Third-Party Services
# =============================================================================

# Stripe secret API key. Get it from https://dashboard.stripe.com/apikeys
STRIPE_API_KEY=sk_test_<YOUR_STRIPE_TEST_KEY>
```

### 5. Validate and Report

After generating, produce a validation report:

```markdown
## Environment Variable Report

### Total Variables Found: N

| Variable | Type | Required | Secret | Default | Files |
|----------|------|----------|--------|---------|-------|
| DATABASE_URL | string | Yes | No | — | src/db.ts |
| JWT_SECRET | string | Yes | Yes | — | src/auth.ts |
| PORT | number | No | No | 3000 | src/index.ts |
| REDIS_URL | string | No | No | redis://localhost:6379 | src/cache.ts |

### Variables with Defaults (Optional)

- PORT — defaults to 3000
- LOG_LEVEL — defaults to "info"

### Variables Requiring Manual Configuration (No Default)

- DATABASE_URL
- JWT_SECRET
- STRIPE_API_KEY

### Missing from Code but Found in Existing .env

(If an existing .env or .env.example was provided, list variables present in the file but not referenced in code — these may be obsolete or used only in deployment.)

### Warnings

- `API_KEY` is referenced but has no default and could crash at startup.
- `REDIS_URL` is optional but the cache module will silently degrade.
```

## Output Template

```markdown
## Generated .env.example

### Variables Found: N across M files

```env
# =============================================================================
# <Group Name>
# =============================================================================

# REQUIRED — <description>
<VAR_NAME>=<value | CHANGE_ME>

# <description> (default: <default>)
<VAR_NAME>=<value>
```

### Validation Report

| Variable | Type | Required | Secret | Default | Source Files |
|----------|------|----------|--------|---------|--------------|
| ... | ... | ... | ... | ... | ... |

### Next Steps

1. Copy `.env.example` to `.env`: `cp .env.example .env`
2. Replace `<CHANGE_ME>` placeholders with real values.
3. Generate secrets with: `openssl rand -hex 32`
4. Add `.env` to `.gitignore` if not already present.
```

## Common Pitfalls

### Pitfall 1: Missing Client-Prefixed Variables

In Next.js, Vite, and CRA, only variables with specific prefixes are exposed to the client. If a variable is used in client code but lacks the prefix, it will be `undefined` at runtime.

Bad:

```env
# In .env.example
API_URL=https://api.example.com
```

```typescript
// In client code — will be undefined
const apiUrl = import.meta.env.API_URL; // undefined!
```

Good:

```env
# In .env.example
VITE_API_URL=https://api.example.com
```

```typescript
// Works
const apiUrl = import.meta.env.VITE_API_URL; // "https://api.example.com"
```

### Pitfall 2: Committing Real Secrets to .env.example

Bad:

```env
DATABASE_URL=postgresql://user:realpassword@prod-db.example.com:5432/production
```

Good:

```env
# Format: postgresql://user:password@host:port/database
DATABASE_URL=postgresql://user:password@localhost:5432/myapp
```

### Pitfall 3: Not Marking Required Variables

Bad:

```env
# Some key
JWT_SECRET=
```

Good:

```env
# REQUIRED — Generate with: openssl rand -hex 64
JWT_SECRET=<CHANGE_ME>
```

### Pitfall 4: Variables Referenced Only in Shell Scripts

Shell scripts and deployment configs may also reference env vars. Scan `scripts/`, `bin/`, `docker-compose.yml`, `Makefile`, and CI config files.

## Quick Reference

| Pattern | Language | Example |
|---------|----------|---------|
| `process.env.X` | Node.js, Next.js | `const port = process.env.PORT` |
| `process.env["X"]` | Node.js | `const key = process.env["API_KEY"]` |
| `import.meta.env.VITE_X` | Vite, Astro, SvelteKit | `const url = import.meta.env.VITE_API_URL` |
| `os.getenv("X")` | Python | `os.getenv("DATABASE_URL", "localhost")` |
| `os.environ["X"]` | Python | `os.environ["SECRET_KEY"]` |
| `os.Getenv("X")` | Go | `os.Getenv("PORT")` |
| `System.getenv("X")` | Java | `System.getenv("DATABASE_URL")` |
| `ENV["X"]` | Ruby | `ENV["REDIS_URL"]` |
| `getenv("X")` | PHP | `getenv("MAIL_DRIVER")` |
| `std::env::var("X")` | Rust | `std::env::var("DATABASE_URL")` |

## Automation

Use the included script to scan a directory and generate an env template:

```bash
python3 scripts/scan-env-vars.py /path/to/project
```

Or scan specific patterns:

```bash
python3 scripts/scan-env-vars.py /path/to/project --lang node --output .env.example
```

The script has no external dependencies and runs by default on Ubuntu 24 aarch64 with Python 3.

## References

| Reference | When to Read |
|-----------|--------------|
| `references/framework-specific.md` | When scanning Next.js, Vite, Django, Rails, Laravel, or other framework-specific env patterns. |
| `references/examples.md` | When you need worked examples of generated .env.example files for different project types. |