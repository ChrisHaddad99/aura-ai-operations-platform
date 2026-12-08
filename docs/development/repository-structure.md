# AURA — Repository Structure

**Document:** Repository Structure  
**Project:** AURA — AI Unified Response & Automation  
**Version:** 1.0  
**Status:** Initial Implementation Baseline  
**Roadmap:** M03 — Development Environment and Infrastructure  
**Task:** TASK 14 — Define Repository Structure

**Related documents:**
- `docs/architecture/component-design.md`
- `docs/architecture/system-architecture.md`
- `docs/architecture/data-architecture.md`
- `docs/architecture/decisions/ADR-001-backend-and-tooling.md`
- `docs/architecture/decisions/ADR-002-data-platform.md`
- `docs/architecture/decisions/ADR-003-background-processing.md`
- `docs/architecture/decisions/ADR-006-operations-dashboard.md`
- `docs/architecture/decisions/ADR-007-runtime-and-deployment.md`

---

## 1. Purpose

This document defines the target source-control layout for the AURA MVP. It gives each kind of code and project artifact a predictable home while preserving the modular-monolith boundaries. It is a structure definition; the environment, containers, database, CI, and application scaffold are created in their corresponding roadmap tasks.

## 2. Layout Principles

1. Use a Python `src` layout so application imports resolve from the installed package rather than accidentally from the repository root.
2. Keep application capabilities in `src/aura/modules/`; the API is an entry point, not the owner of business rules.
3. Keep provider implementations and technical adapters behind application-owned interfaces.
4. Put tests and documentation at the repository root so they are discoverable and independently organized.
5. Commit source, configuration templates, migrations, and the `uv` lockfile. Exclude credentials, local state, generated output, and customer data.
6. Add folders when the corresponding task implements them; do not check in empty placeholder files just to reserve space.

## 3. Target Repository Tree

```text
aura-ai-operations-platform/
├── .github/
│   └── workflows/
│       └── ci.yml                 # TASK 20
├── alembic/
│   ├── env.py                      # TASK 22 Alembic metadata/configuration
│   ├── script.py.mako              # TASK 22 migration template
│   └── versions/                   # Reviewed schema migrations
│       ├── 20261208_0001_initial_schema.py # TASK 22 initial schema
│       ├── 20261208_0002_unique_customer_email.py # TASK 23 email identity
│       └── 20261208_0003_task_idempotency.py # TASK 24 task deduplication
├── docs/
│   ├── architecture/
│   ├── development/               # Environment and contributor guides
│   ├── requirements/
│   └── deployment/                # Runbooks added with deployment work
├── docker/
│   └── postgres/
│       └── init/
│           └── 01-enable-pgvector.sql # TASK 17 first-database initialization
├── scripts/                       # Repeatable local/admin commands
├── src/
│   └── aura/
│       ├── __init__.py            # TASK 15 package metadata
│       ├── main.py                # TASK 21 FastAPI app factory and ASGI entry point
│       ├── api/
│       │   ├── __init__.py
│       │   ├── router.py          # API router aggregation
│       │   └── routes/
│       │       ├── __init__.py
│       │       ├── health.py      # Process liveness endpoint
│       │       ├── dashboard.py   # Same-origin dashboard endpoints (later task)
│       │       └── v1/            # Versioned JSON API and webhooks
│       │           ├── __init__.py
│       │           ├── router.py
│       │           ├── customers.py # TASK 23 customer endpoints
│       │           ├── requests.py  # TASK 24 request endpoints
│       │           └── tickets.py   # TASK 24 ticket and task endpoints
│       ├── core/
│       │   ├── __init__.py
│       │   └── config.py          # TASK 21 typed environment settings
│       ├── modules/
│       │   ├── customers/          # TASK 23 customer schemas and service
│       │   ├── requests/             # TASK 24 request service and schemas
│       │   ├── tickets/              # TASK 24 ticket and task service and schemas
│       │   ├── tasks/
│       │   ├── approvals/
│       │   ├── workflows/
│       │   ├── ai/
│       │   ├── knowledge/
│       │   ├── communications/
│       │   └── integrations/      # Email, Calendly, n8n provider adapters
│       ├── infrastructure/
│       │   ├── database/
│       │   │   ├── models/         # TASK 22 SQLAlchemy ORM models
│       │   │   └── session.py      # TASK 22 engine and session dependency
│       │   ├── jobs/               # PostgreSQL outbox/worker implementation
│       │   ├── storage/            # Persistent file-storage adapter
│       │   └── observability/
│       └── web/
│           ├── templates/          # Jinja2 dashboard templates
│           └── static/             # CSS and browser assets
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   ├── fixtures/
│   └── conftest.py
├── .dockerignore                   # TASK 16
├── .env.example                    # Safe variable names/placeholders only
├── .gitignore
├── Dockerfile                      # TASK 16
├── LICENSE
├── README.md
├── alembic.ini
├── compose.yaml                    # TASK 16
├── compose.dev.yaml                # TASK 16 local source-mount override
├── compose.staging.yaml            # TASK 19 staging resource/environment override
├── pyproject.toml                  # TASK 15
├── uv.lock                         # TASK 15; committed
└── .python-version                 # TASK 15; selected supported version
```

The tree is a target, not a requirement to create every listed file in Task 14. For example, deployment runbooks, container definitions, CI, migrations, and tests are added in the tasks that implement them. Docker Compose may use a small number of documented override files if development and staging settings need to differ.

## 4. Application Package Responsibilities

### `api/`

Own HTTP concerns: routing, HTTP request/response validation, dependency wiring, authentication entry points, and webhook ingress. Routes call application services. They do not contain domain decisions or direct SQL/provider calls.

### `core/`

Own genuinely cross-cutting concerns such as typed settings, exception types, security helpers, and structured logging. It must not become a catch-all for feature logic.

### `modules/`

Own business capabilities. Each module may contain its domain types/rules, application services, input/output schemas, and repository/service interfaces. Modules interact through public application-service interfaces; avoid importing another module's internal implementation or creating circular dependencies.

The directory names map to the modules defined by the component design. Keep request intake and lifecycle in `requests`, business communications in `communications`, external protocol/provider code in `integrations`, and orchestration state/transitions in `workflows`.

### `infrastructure/`

Implement technical interfaces: PostgreSQL sessions and repository adapters, Alembic integration, the PostgreSQL-backed job/outbox worker, file persistence, and observability exporters. Infrastructure may depend on module interfaces; domain rules must not depend on infrastructure packages or provider SDKs.

### `web/`

Hold Jinja2 templates and static files for the same-origin dashboard selected in ADR-006. Dashboard routes remain in the presentation layer and use the same application services and authorization policies as API operations.

## 5. Root-Level Project Files

| Path | Purpose | Planned by |
|---|---|---|
| `pyproject.toml`, `uv.lock`, `.python-version` | Python project metadata, dependency groups, reproducible lock, selected interpreter | TASK 15 |
| `alembic.ini`, `alembic/` | Database migration configuration and reviewed revisions | TASK 22 |
| `Dockerfile`, `.dockerignore`, `compose.yaml`, `compose.dev.yaml`, `compose.staging.yaml`, `docker/` | Application image, PostgreSQL/pgvector and app Compose services, environment overrides, initialization assets | TASKS 16–19 |
| `.env.example` | Document required environment variable names and safe example values; never real secrets | TASK 18 |
| `.github/workflows/ci.yml` | Automated formatting/lint, tests, and build checks | TASK 20 |
| `scripts/` | Repeatable developer and operator commands not appropriate as application modules | Added as needed |
| `tests/` | Automated unit, integration, and end-to-end checks | TASKS 56–58 |
| `docs/` | Requirements, architecture decisions, contributor setup, operations, and deployment documentation | Existing and ongoing |

## 6. Test Organization

- **Unit tests** mirror application capabilities or layers and use fakes for external dependencies.
- **Integration tests** exercise PostgreSQL, migrations, persistence adapters, workers, and provider adapters using controlled test dependencies.
- **End-to-end tests** cover the acceptance scenarios across the API/dashboard and workflow boundary.
- Shared fixtures belong in `tests/fixtures/` or `conftest.py`; avoid test-only behavior in production modules.
- Tests must not call live customer mailboxes, real Calendly accounts, or production AI credentials by default.

## 7. Repository Hygiene and Data Boundaries

Commit application source, documentation, migration revisions, safe configuration examples, and the dependency lockfile. Do not commit:

- `.env` files containing actual values, API keys, passwords, private certificates, or tokens.
- Local PostgreSQL state, uploaded customer files, email content, generated embeddings, or backups.
- Python environments, bytecode, test/coverage output, caches, build artifacts, or generated containers.
- Local application state. Developers should keep such state under an ignored `.local/` directory or in container volumes.

The `.gitignore` must ignore `.env` and `.env.*` while explicitly allowing `.env.example`. `.env.example` must contain placeholders only. Persisted files and database contents must use the configured local or Docker volume paths rather than source-controlled directories.

## 8. Naming and Import Conventions

- Use lowercase `snake_case` for Python modules and packages.
- Use capability names from the architecture and requirement vocabulary consistently.
- Keep public interfaces small and document cross-module use through service functions/types.
- Keep provider-specific payloads inside `modules/integrations/`; translate to AURA-owned schemas at the boundary.
- Use explicit imports and avoid wildcard imports, implicit module registries, and circular imports.
- Run tools from the repository root through the project environment defined in Task 15.

## 9. Evolution Rules

The repository may evolve as features are implemented, provided changes preserve module ownership and dependency rules. Do not split modules into separate deployables or add infrastructure services without a requirement and a recorded decision. When a new capability is justified, add it under `modules/` with its service boundary and update this document if the repository-level layout changes.

## 10. Task 14 Acceptance Criteria

- The repository root and application package locations are defined.
- The layout reflects the modular monolith, infrastructure adapters, Jinja2 dashboard, PostgreSQL jobs, migrations, tests, docs, Docker, and CI decisions.
- Responsibilities and import boundaries are clear enough to guide Task 21 without duplicating business logic in routes.
- Secrets, customer data, generated artifacts, and local state have explicit source-control handling.
- Follow-on files are assigned to their implementing roadmap tasks; Task 14 does not prematurely scaffold those implementations.

---

**Deliverable:** Repository Structure Definition  
**Roadmap Task:** M03 — TASK 14
