# AURA — Database Models and Migrations

**Roadmap:** M04 — Backend and Database Development
**Task:** TASK 22 — Implement Database Models and Migrations
**Status:** Initial relational schema

## Persistence layer

- `aura.infrastructure.database.models.Base` owns SQLAlchemy metadata, UUID primary-key and UTC timestamp conventions, and deterministic constraint naming.
- `aura.infrastructure.database.models` imports each mapped model so Alembic sees all tables.
- `aura.infrastructure.database.session` builds the Psycopg 3 SQLAlchemy URL from `AURA_DB_*` settings, creates a lazy engine with connection pre-ping, and provides a session dependency. Services own transaction boundaries; the dependency closes sessions but does not commit automatically.
- The application uses synchronous SQLAlchemy sessions. Keep HTTP handlers that use these sessions synchronous (`def`) so FastAPI can run blocking database calls in its thread pool.

The initial schema includes customers, requests, tickets, tasks, communications, attachments, audit events, integration events, and durable outbox jobs. UUID primary keys and timezone-aware timestamps are used throughout. JSONB is reserved for flexible metadata and payloads; important state and relationships remain columns and foreign keys. Binary attachment contents remain in file storage. Task 23 adds a case-insensitive unique customer email index (`uq_customers_email_lower`) so sender identity maps to at most one customer. Task 24 adds a nullable unique task idempotency key (`uq_tasks_idempotency_key`) for retry-safe task creation.

Feature-specific user/role, approval, AI execution, appointment, workflow, and knowledge tables are added with their implementation tasks. The current schema does not yet include a pgvector column; the extension is enabled by the PostgreSQL initialization step and will be used when the knowledge schema is implemented.

## Migrations

Alembic uses `alembic.ini`, `alembic/env.py`, and `Base.metadata` for revision generation and comparison. The initial revision is `20261208_0001_initial_schema`. Review generated revisions before applying them; migrations are the source of truth for deployed schemas. Do not use `Base.metadata.create_all()` as a deployment mechanism.

With a configured `.env` and PostgreSQL available, apply or inspect migrations from the repository root:

```shell
uv run alembic upgrade head
uv run alembic current
uv run alembic revision --autogenerate -m "describe schema change"
```

Review autogeneration output before applying or committing it. Alembic cannot infer all renames or data transformations safely. `alembic downgrade` is an explicit rollback operation; the initial revision downgrade drops the schema tables and deletes their data.

## Health and connection settings

The API's `/health` endpoint reports process liveness. `/health/ready` executes `SELECT 1` and returns HTTP 503 if PostgreSQL is unavailable. The Compose API health check uses readiness. Connection URLs are constructed with SQLAlchemy's `URL.create`, so passwords containing URL-reserved characters are escaped correctly and are not written into source files.

The session dependency closes sessions but does not commit automatically. Each service should use an explicit transaction (`with session.begin():`) for a unit of work. Do not store raw exception text, credentials, or customer content in `outbox_jobs.last_error`; persist a sanitized diagnostic summary.

## References

- [SQLAlchemy annotated declarative mappings](https://docs.sqlalchemy.org/en/20/orm/declarative_tables.html)
- [SQLAlchemy PostgreSQL dialect](https://docs.sqlalchemy.org/en/20/dialects/postgresql.html)
- [Alembic autogeneration](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)
- [Alembic tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)

---

**Deliverable:** SQLAlchemy Models, PostgreSQL Session Management, and Alembic Migrations
**Roadmap Task:** M04 — TASK 22
