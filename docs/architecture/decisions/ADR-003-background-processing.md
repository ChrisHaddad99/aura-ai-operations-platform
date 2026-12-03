# ADR-003: Durable Background Processing

**Status:** Accepted  
**Date:** 2026-12-03  
**Task:** 12

## Context

Email polling, AI calls, document ingestion, external API calls, retries, and recovery cannot safely depend on an HTTP request staying open. Task 11 requires durable, idempotent work and an outbox boundary. The MVP is a single-business modular monolith deployed with PostgreSQL on a home Linux server.

## Decision

For the MVP, implement a PostgreSQL-backed job/outbox table and a separate worker process within the same application codebase. Business changes and outbound operation records are committed in the same PostgreSQL transaction. Workers claim due work in short transactions using row locking/leases (including `FOR UPDATE SKIP LOCKED` where appropriate), then perform external I/O outside the claim transaction and persist outcomes. Jobs have stable idempotency keys, bounded retries, attempt metadata, and explicit exhausted/needs-review states.

Do not introduce Redis, RabbitMQ, or a separate workflow orchestration service for the MVP. Keep the queue interface behind application/infrastructure boundaries so a broker can be introduced if measurements justify it.

## Alternatives considered

- **Redis-backed Celery/Dramatiq/ARQ:** mature options with richer broker features, but add an operational service and a second durability/configuration boundary; the existing outbox is still needed for atomic business-state-to-job publication.
- **In-process FastAPI background tasks:** not durable across process restarts and unsuitable for long-running work that must be retried or recovered.
- **n8n as primary workflow engine:** conflicts with AURA owning business state, authorization, idempotency, and critical workflow progression.
- **Managed workflow service:** adds deployment/provider scope unnecessary for a single-host MVP.

## Consequences

- Job creation is atomic with business state and uses the existing database backup/recovery path.
- PostgreSQL now carries queue polling and job-history load; indexes, retention, claim duration, and worker concurrency require operational care.
- The worker must use leases and recover expired claims after crashes. It must not hold database locks while calling providers.
- PostgreSQL `SKIP LOCKED` is suitable for queue-like concurrent consumers, but does not provide a complete queue system by itself; retry policy, scheduling, visibility, and recovery remain AURA responsibilities.
- If measured throughput, scheduling needs, or isolation requirements exceed this design, replace the queue implementation behind its interface while preserving the outbox and idempotency contracts.

## References

- [PostgreSQL SELECT locking clauses](https://www.postgresql.org/docs/current/sql-select.html) documents `SKIP LOCKED` for queue-like consumers.
- [Task 11 Integration and Workflow Architecture](../integration-and-workflow-architecture.md)
