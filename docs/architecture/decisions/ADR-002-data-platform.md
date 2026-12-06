# ADR-002: Relational and Vector Data Platform

**Status:** Accepted  
**Date:** 2026-12-03  
**Task:** 12

## Context

AURA stores relational business records, workflow and audit state, flexible AI/integration metadata, and document embeddings. The MVP uses one Linux host and Docker Compose; keeping business and vector data together reduces operational overhead.

## Decision

- Use PostgreSQL as the authoritative relational database and source of truth.
- Use the pgvector extension for initial embedding storage and similarity search.
- Use SQLAlchemy 2.x as the Python persistence/ORM layer, Psycopg 3 as the PostgreSQL driver, and Alembic for schema migrations.
- Use PostgreSQL transactions and constraints for business integrity, uniqueness/idempotency, workflow state, and durable operation records.
- Keep binary documents outside database rows in persistent file storage for the MVP; persist their metadata and references in PostgreSQL.
- Use PostgreSQL 18 with pgvector 0.8.7 from the versioned `pgvector/pgvector:0.8.7-pg18-bookworm` image. PostgreSQL 18 is supported through November 2030; update this image deliberately and review database upgrade compatibility.

## Alternatives considered

- **Separate vector database:** adds another service and consistency/backup boundary without an MVP scale requirement.
- **SQLite:** simpler locally but does not match concurrent-worker, deployment, and PostgreSQL/pgvector requirements.
- **Store files in PostgreSQL:** simplifies referential integrity but unnecessarily mixes large binary objects with business tables and backup operations.
- **Raw SQL only:** remains appropriate for carefully chosen specialized queries, but SQLAlchemy provides a consistent persistence boundary and integrates with Alembic.

## Consequences

- One database supports transactions across business state, outbox records, and worker leases.
- PostgreSQL and vector extension versions must be selected and backed up compatibly.
- pgvector is appropriate for the initial corpus; retrieval quality and query performance must be measured before considering a dedicated vector service.
- Database migrations are an explicit deployment step and require review for destructive changes.

## References

- [PostgreSQL documentation](https://www.postgresql.org/docs/current/)
- [pgvector project documentation](https://github.com/pgvector/pgvector)
- [SQLAlchemy 2.0 documentation](https://docs.sqlalchemy.org/en/20/)
- [Alembic tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
