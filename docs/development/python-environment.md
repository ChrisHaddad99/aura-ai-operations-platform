# AURA — Python Development Environment

**Document:** Python Development Environment  
**Project:** AURA — AI Unified Response & Automation  
**Version:** 1.0  
**Status:** Initial Implementation Baseline  
**Roadmap:** M03 — Development Environment and Infrastructure  
**Task:** TASK 15 — Configure Python Development Environment

**Related documents:**
- `docs/development/repository-structure.md`
- `docs/architecture/decisions/ADR-001-backend-and-tooling.md`
- `docs/architecture/decisions/ADR-002-data-platform.md`
- `docs/architecture/decisions/ADR-004-ai-platform-and-observability.md`

---

## 1. Selected Environment

- **Python:** 3.13, selected from the current bug-fix-supported release line; exact patch releases are selected by uv. Python 3.13 is supported through October 2029.
- **Environment and package management:** uv with the repository's `pyproject.toml` and committed `uv.lock`.
- **Application package:** `src/aura`, installed into the project environment for development.
- **Runtime dependencies:** FastAPI/Uvicorn, Pydantic settings, SQLAlchemy/Psycopg/Alembic, Jinja2, HTTPX, and the accepted OpenAI Agents SDK/Langfuse stack.
- **Development dependencies:** pytest, pytest-cov, and Ruff, maintained in the `dev` dependency group.

The Python version and dependency constraints are declared in `pyproject.toml` and `.python-version`. The lockfile records exact resolved dependency versions for reproducible installs across the Windows development machine and Linux deployment host. Pin the deployment image's Python patch release when Docker is configured in Task 16.

## 2. First-Time Setup

Install uv using an approved package manager or the [official installation instructions](https://docs.astral.sh/uv/getting-started/installation/). Then, from the repository root:

```shell
uv python install 3.13
uv sync
```

uv creates `.venv`, installs the project and its dependencies from `uv.lock`, and includes the `dev` group by default. The project `.venv` is ignored by Git.

Use the managed environment directly:

```shell
uv run python --version
uv run ruff check .
uv run ruff format --check .
```

The FastAPI application entry point is `aura.main:app`. After creating `.env` as described in the environment and secrets guide, run the development server with:

```shell
uv run uvicorn aura.main:app --reload
```

The test layout is reserved by Task 14; pytest checks become runnable as test files are added in Tasks 56–58.

### Optional shell activation

Commands run through `uv run` do not require manual activation. To activate `.venv` in a shell instead:

**PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS shell:**

```shell
source .venv/bin/activate
```

## 3. Dependency Management

- Add runtime dependencies with `uv add <package>`; add development tools with `uv add --dev <package>`.
- uv updates `pyproject.toml` and `uv.lock` together. Commit both files when dependency changes are intentional.
- Re-resolve to newer compatible releases with `uv lock --upgrade`, review the diff, and run the project's checks before committing.
- Recreate the environment from committed files with `uv sync --locked`.
- Do not edit `uv.lock` by hand or commit an unreviewed lockfile update.
- Dependency versions use bounded compatibility ranges in `pyproject.toml`; exact resolved versions live in `uv.lock`.

## 4. Tool Configuration

- Ruff checks common Python errors, import order, and formatting. The configured target is Python 3.13 and the line length is 100 characters.
- pytest discovers tests under `tests/`, adds `src/` to the import path, and defines `unit`, `integration`, and `e2e` markers.
- Coverage configuration enables branch measurement for the `aura` package. Coverage thresholds will be set with the test strategy and CI tasks rather than guessed before tests exist.
- PostgreSQL, credentials, Docker, and CI setup are handled by Tasks 16–20; this environment definition does not embed secrets or local service addresses.

## 5. Task 15 Acceptance Criteria

- The project declares a supported Python minor version and package metadata.
- Runtime and development dependencies are separated in project metadata.
- A committed uv lockfile makes dependency resolution reproducible across supported operating systems.
- The source package is installable from the `src` layout.
- pytest and Ruff have consistent project-level configuration.
- Setup and common dependency workflows are documented for Windows and Linux.

---

**Deliverable:** Python Development Environment Configuration  
**Roadmap Task:** M03 — TASK 15
