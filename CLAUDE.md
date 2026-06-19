# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Stack

- Python 3.12+, Sanic (async web framework), SQLAlchemy 2.x async, aiosqlite (SQLite), Pydantic v2
- Testing: pytest + pytest-asyncio
- Linting: ruff

## Commands

```powershell
# Activate virtual environment
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run the app
python -m app.main

# Lint
ruff check .
ruff format .

# Run all tests
pytest

# Run a single test
pytest tests/test_todo.py::test_name -v
```

## Architecture

The codebase follows a strict 4-layer architecture. A request flows top-to-bottom; layers only call the one directly below:

```
app/api/        → Sanic route handlers (HTTP in/out, calls service)
app/services/   → Business logic (orchestration, no DB access)
app/repositories/ → All DB queries (SQLAlchemy async sessions)
app/models/     → SQLAlchemy ORM models
app/schemas/    → Pydantic v2 request/response validation
app/core/       → Shared config, error types, response helpers
```

- `app/core/config.py` — settings loaded from env (via python-dotenv)
- `app/core/errors.py` — custom exception types raised in services, caught in API layer
- `app/core/response.py` — standardised JSON response wrappers

## Key Constraints

- **All DB calls must use async/await** — no synchronous SQLAlchemy operations anywhere.
- **Soft delete only** — records get a `deleted_at` timestamp; never use hard `DELETE`. The `restore` operation clears `deleted_at`.
- **Ask before assuming business logic** — when requirements are unclear, ask rather than guessing.
- Implement one module at a time; plan before writing code.

## Todo Model Fields

`title` (required), `description`, `completed` (bool), `priority` (low|medium|high), `due_date`, `tags` (list[str]), `created_at`, `updated_at`, `deleted_at`

## API Endpoints (planned)

`POST /todos`, `GET /todos` (paginated), `GET /todos/{id}`, `PUT /todos/{id}`, `DELETE /todos/{id}` (soft), `POST /todos/{id}/restore`
