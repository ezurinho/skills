---
name: python-modern
description: Writes and reviews Python using modern practices such as type hints, dataclasses or Pydantic, pathlib, async correctness, pytest, and ruff/uv tooling. Use when writing or reviewing Python code, setting up a Python project, or modernizing legacy Python.
---

# Modern Python

Write clear, typed, well-tooled Python, targeting the version the project declares.

## Before writing

- Find the target version in `pyproject.toml` (`requires-python`) or `.python-version`, and don't use newer syntax than it allows.
- Find the tooling in use (uv, poetry, pip-tools; ruff, black, mypy, pyright; pytest) and use the same. For new projects suggest `uv` + `ruff` + `pytest` + a type checker, all configured in `pyproject.toml`.
- Run the project's formatter, linter, and type checker on what you change.

## Style

- Type hints on all public functions and methods; builtin generics and unions (`list[str]`, `dict[str, int]`, `str | None`) on 3.10+.
- `dataclass(slots=True, frozen=True)` for plain data; Pydantic models at trust boundaries (API input, config, external JSON) where validation is needed.
- `pathlib.Path` instead of `os.path` string juggling; always pass `encoding="utf-8"` when opening text files.
- f-strings for formatting, but lazy `%` formatting in logging calls: `logger.info("loaded %d rows", n)`.
- `enum.Enum`/`StrEnum` instead of magic strings; `typing.Protocol` for structural interfaces.
- Comprehensions for simple transforms; plain loops once they need more than one condition.
- Module-level `logger = logging.getLogger(__name__)`; no `print` in library code.

## Correctness traps

- Mutable default arguments (`def f(x=[])`) → use `None` and create inside.
- Bare `except:` or `except Exception: pass` → catch specific exceptions and re-raise with `raise ... from err`.
- Resources without context managers (`with open(...)`, `with session:`).
- Naive datetimes → use timezone-aware `datetime.now(tz=UTC)`.
- Floats for money → `decimal.Decimal`.
- `is` for value comparison (only use `is` for `None`, `True`, `False`, sentinels).
- `subprocess` with `shell=True` or unvalidated input; `pickle`/`yaml.load` on untrusted data.

## Async

- Never call blocking I/O (`requests`, `time.sleep`, sync DB drivers) inside `async def`; use async libraries (`httpx.AsyncClient`, `asyncio.sleep`) or `asyncio.to_thread`.
- Keep references to created tasks; prefer `asyncio.TaskGroup` (3.11+) for structured concurrency.
- Bound concurrency with `asyncio.Semaphore` when fanning out requests.

## Testing

pytest with plain `assert`, fixtures in `conftest.py`, `@pytest.mark.parametrize` for case tables, `tmp_path` for files, `monkeypatch` for env vars, and `freezegun`/injected clocks for time. Mock at the boundary (HTTP, DB), not internal functions.

## Project layout

`src/<package>/` layout, dependencies declared in `pyproject.toml`, a lockfile committed for applications, `__init__.py` kept light, and an entry point in `[project.scripts]` for CLIs.
