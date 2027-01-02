---
name: project-env-config
description: This skill should be used when the user asks to "configure environment", "setup project", "install dependencies", "prepare dev environment", "run this project", clones a new project and needs environment setup, or asks to check what dependencies are needed for a project.
version: 0.1.0
---

# Project Environment Configuration

This skill configures development environments for cloned projects. It analyzes project structure, detects dependency files, and helps set up the development environment step by step with user confirmation at each stage.

## Workflow

### Step 1: Scan Project Structure

To understand what kind of project this is, scan the root directory:

```bash
ls -la
find . -maxdepth 2 -name "*.py" -o -name "*.js" -o -name "*.ts" -o -name "package.json" -o -name "requirements.txt" -o -name "pyproject.toml" -o -name "environment.yml" -o -name "go.mod" -o -name "Cargo.toml" 2>/dev/null | head -50
```

Identify project type:
- **Python**: `requirements.txt`, `pyproject.toml`, `setup.py`, `environment.yml`, `conda.yml`
- **Node.js**: `package.json`, `package-lock.json`
- **Go**: `go.mod`
- **Rust**: `Cargo.toml`
- **Mixed**: Combination of above (common for web projects with backend + frontend)

### Step 2: Analyze Dependency Files

For each detected dependency file, read and analyze:

**Python dependencies:**
- `requirements.txt` - pip packages (one per line, `#` for comments)
- `pyproject.toml` - modern Python packaging (check `[project.dependencies]`)
- `environment.yml` / `conda.yml` - Conda environment specifications
- `setup.py` - legacy but still used

**Node.js dependencies:**
- `package.json` - check `dependencies` and `devDependencies`

**For mixed projects**, identify both backend and frontend components.

### Step 3: Check Current Environment

Check what tools are available and their versions:

```bash
# Python
python3 --version
which python3
pip3 --version 2>/dev/null || echo "pip not found"
uv --version 2>/dev/null || echo "uv not found"
conda info --envs 2>/dev/null || echo "conda not found"
# Check for existing virtual environment
ls -la | grep -E "venv|env|\.venv" 2>/dev/null

# Node.js
node --version 2>/dev/null || echo "node not found"
npm --version 2>/dev/null || echo "npm not found"
yarn --version 2>/dev/null || echo "yarn not found"

# Go
go version 2>/dev/null || echo "go not found"

# Rust
rustc --version 2>/dev/null || echo "rust not found"
```

### Step 4: Choose Python Environment Type

If Python project detected, ask user which environment type to use:

```
Python Environment Options:
1. venv (built-in, simple) - python3 -m venv venv
2. uv (fast, modern) - uv venv && uv pip install -r requirements.txt
3. conda (if conda project or user prefers) - conda env create -f environment.yml

Detected: [requirements.txt / pyproject.toml / environment.yml]
Available on your system: [pip / uv / conda]

Which would you like to use?
```

**If `environment.yml` exists**: Default suggestion is conda, but offer venv/uv as alternatives.

**If only `requirements.txt`**: Default to user preference or venv if no preference stated.

**If `pyproject.toml` only**: Recommend uv for better poetry/pyproject support.

### Step 5: Propose Environment Setup (with confirmation)

Based on analysis, present the plan:

**Example output format:**
```
Project Analysis:
- Type: Python + Node.js (mixed web project)
- Backend: Python 3.x with requirements.txt (15 packages)
- Frontend: Node.js with package.json (8 dependencies, 5 devDependencies)
- Existing venv: No

Proposed Setup (using venv):
1. Create Python virtual environment: python3 -m venv venv
2. Activate environment: source venv/bin/activate
3. Install Python deps: pip install -r requirements.txt
4. Install Node deps: npm install
5. Create .env from .env.example (if exists)

Ready to proceed? Which steps would you like to skip?
```

Ask user which steps to execute, or modify the plan.

### Step 6: Execute Each Step

After user confirmation, execute steps one by one. Report results after each step.

**Creating Python environment (based on user choice):**

*venv:*
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

*uv:*
```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
# or for pyproject.toml
uv pip install -e .
```

*conda:*
```bash
conda env create -f environment.yml
conda activate <env_name>
```

**Installing Node dependencies:**
```bash
npm install
# or with yarn
yarn install
# or with pnpm
pnpm install
```

### Step 7: Interactive .env Configuration

If `.env.example`, `.env.template`, or `.env.sample` exists and `.env` does not, offer to create `.env` interactively.

**To create .env interactively:**

1. Read the template file to extract variable names and comments:
```bash
cat .env.example
```

2. For each variable, prompt the user with the variable name and any comment/hint:
```
Variable: DATABASE_URL
# Database connection string (e.g., postgresql://user:pass@localhost:5432/db)
Enter value: [user types or press Enter to skip]
```

3. For sensitive values (passwords, keys, secrets), mask input:
```
Variable: SECRET_KEY
Enter value: [hidden input]
```

4. Handle these cases:
- **Empty value**: Skip the variable (leave it blank or commented out)
- **Default value**: Provide sensible defaults when available (e.g., `localhost` for DB_HOST, `5432` for DB_PORT)
- **URLs/paths**: Offer smart defaults based on project type
- **Boolean flags**: Ask yes/no for common patterns like `DEBUG=true`

5. Generate the `.env` file:
```
# Generated .env file
DATABASE_URL=postgresql://user:pass@localhost:5432/db
SECRET_KEY=[hidden]
DEBUG=false
# API_KEY=  # skipped
```

6. Confirm before writing:
```
Created .env with 3 variables. Write to file? (y/n)
```

**Variable type detection:**
- `*_URL`, `*_URI`: Ask for URL format values
- `*_PORT`: Default to common ports (3306, 5432, 6379, 8080)
- `*_HOST`: Default to localhost
- `*_KEY`, `*_SECRET`, `*_PASSWORD`: Mask input, can skip
- `DEBUG`, `*_ENABLED`: Yes/No prompt
- `*_PATH`, `*_DIR`: Ask for directory path

### Step 8: Additional Configuration Checks

After dependencies are installed and .env is configured, check for:

**Database setup:**
```bash
ls -la | grep -E "init\.sql|migrations/|alembic/|db/|prisma/|migrations/"
```
If found, inform user about database initialization steps.

**Entry point detection:**
```bash
# Python
ls -la | grep -E "main\.py|app\.py|server\.py|manage\.py|__main__\.py"
# Node.js
grep -A2 '"main"\|"scripts"' package.json
```

### Step 9: Final Summary

Provide a summary of what was configured and how to run the project:

```
Environment Configuration Complete!

Python:
- Virtual environment: venv/
- Activate: source venv/bin/activate
- Run: python main.py

Node.js:
- Dependencies: node_modules/
- Run dev: npm run dev
- Build: npm run build

.env:
- Created from .env.example with [N] variables configured

Next steps:
1. Set up database: [specific command if applicable]
2. Run: [specific command]
```

## Reference

### Common Dependency File Locations

| Type | File | Manager | Install Command |
|------|------|---------|----------------|
| Python | `requirements.txt` | pip | `pip install -r requirements.txt` |
| Python | `pyproject.toml` | pip | `pip install -e .` |
| Python | `environment.yml` | conda | `conda env create -f environment.yml` |
| Node | `package.json` | npm | `npm install` |
| Node | `package.json` | yarn | `yarn install` |
| Go | `go.mod` | go | `go mod download` |
| Rust | `Cargo.toml` | cargo | `cargo build` |

### Project Type Detection Heuristics

- **Pure Python**: `.py` files + `requirements.txt` / `pyproject.toml`, no `package.json`
- **Pure Node**: `package.json`, no `.py` files
- **Mixed (Web)**: Both Python + Node, often has `frontend/` or `client/` subdirectory
- **Django**: `manage.py`, `settings.py`, `urls.py`
- **Flask**: `app.py` or `main.py`, often `requirements.txt`
- **FastAPI**: `main.py`, `requirements.txt` with `fastapi`, `uvicorn`
- **React/Vue**: `package.json` with `react`/`vue` in dependencies
- **Next.js**: `package.json` with `next` in dependencies
