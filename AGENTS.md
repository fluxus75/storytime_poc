# Repository Guidelines

## Project Structure & Modules
- `backend/app`: FastAPI service code (`main.py`, `models.py`, `config.py`).
- `tests`: Pytest suite (`test_*.py`, async supported).
- `data`: Local example assets and fixtures.
- `.env`: Local environment variables (never commit secrets).
- `pyproject.toml`: Project metadata, deps, and pytest config.

## Build, Test, and Dev Commands
- Install (uv): `uv sync` — creates/updates `.venv` from `pyproject.toml`/`uv.lock`.
- Install (pip alt): `python -m venv .venv && .venv\\Scripts\\activate && pip install -e .`.
- Run API: `uv run uvicorn backend.app.main:app --reload` (or `uvicorn ...` in an activated venv).
- Test: `uv run pytest -q` — runs unit/integration tests with asyncio support.

## Coding Style & Naming
- Indentation: 4 spaces; follow PEP 8; add type hints.
- Names: `snake_case` for modules/functions/vars, `PascalCase` for classes (Pydantic models),
  tests in `tests/test_*.py`.
- Structure: Route handlers in `backend/app/main.py`; configuration via `pydantic-settings` in `config.py`.

## Testing Guidelines
- Frameworks: `pytest`, `pytest-asyncio`; test paths defined in `pyproject.toml`.
- Conventions: Mirror module names, e.g., `tests/test_story.py` for `backend/app/.../story.py`.
- HTTP tests: Prefer `httpx.AsyncClient` against the FastAPI app.
- Run locally: `uv run pytest -q`; keep fast, deterministic tests. Add tests with new code.

## Commit & Pull Requests
- Commits: Use Conventional Commits where possible, e.g., `feat: add story session API`,
  `fix: handle empty transcript`, `test: cover session timeout`.
- PRs: Include scope/summary, linked issues, test evidence (output or curl examples), and
  note any config/env changes. Keep diffs focused and small.

## Security & Configuration
- Secrets: Store in `.env` (not committed). Example: `API_KEY=...`, `ENV=dev`.
- Validation: Use Pydantic settings for typed, defaulted config; document new vars in PRs.
- Data: Keep large files out of repo; use `data/` only for small, shareable samples.

