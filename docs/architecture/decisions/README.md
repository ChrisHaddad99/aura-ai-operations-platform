# AURA — Architecture Decision Records

**Project:** AURA — AI Unified Response & Automation  
**Roadmap:** M02 — System Architecture and Technology Selection  
**Task:** TASK 12 — Evaluate and Document Technology Choices (ADRs)

These records capture the initial MVP technology decisions and their tradeoffs. “Accepted” means selected as the project baseline; it does not mean the related implementation task is complete. Revisit a decision when requirements, support status, security posture, or measured operating needs change. Resolve versions and deployment configuration in the implementation task that introduces each technology.

| ADR | Decision | Status |
|---|---|---|
| [ADR-001](ADR-001-backend-and-tooling.md) | Python backend, FastAPI, Pydantic, uv, pytest, and Ruff | Accepted |
| [ADR-002](ADR-002-data-platform.md) | PostgreSQL, pgvector, SQLAlchemy, Psycopg, Alembic | Accepted |
| [ADR-003](ADR-003-background-processing.md) | PostgreSQL-backed job/outbox processing for MVP | Accepted |
| [ADR-004](ADR-004-ai-platform-and-observability.md) | OpenAI API and Agents SDK; Langfuse tracing | Accepted |
| [ADR-005](ADR-005-integration-platform.md) | Protocol-based email, Calendly, and bounded n8n use | Accepted |
| [ADR-006](ADR-006-operations-dashboard.md) | FastAPI-served Jinja2 dashboard, no separate SPA | Accepted |
| [ADR-007](ADR-007-runtime-and-deployment.md) | Docker Compose on Linux; GitHub Actions CI | Accepted |

## Decision boundaries

- Authentication mechanisms, roles, approval policy, and sensitive-action safeguards are defined in the [Security and Human Approval Architecture](../security-and-human-approval-architecture.md); implementation remains in TASKS 18, 26, and 50–55.
- Dependency versions, Python minor version, image tags, and secret-delivery configuration are pinned during environment and implementation tasks against the supported versions available then.
- Queue throughput, provider quotas, and production availability targets must be revisited if the MVP's measured needs exceed a single PostgreSQL-backed worker deployment.

---

**Deliverable:** Technology Decision Records  
**Roadmap Task:** M02 — TASK 12
