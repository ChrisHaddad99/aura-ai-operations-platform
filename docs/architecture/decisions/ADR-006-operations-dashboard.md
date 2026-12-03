# ADR-006: Operations Dashboard UI

**Status:** Accepted  
**Date:** 2026-12-03  
**Task:** 12

## Context

The MVP needs a basic web dashboard for requests, tickets, workflow history, and approval review. Requirements do not call for a separate frontend deployment or a rich client application. The backend is already a FastAPI modular monolith.

## Decision

Serve the initial dashboard from FastAPI using Jinja2 templates and static CSS/JavaScript. Keep the browser-facing pages and JSON API in the same application and origin. Do not create a separate React/Vue SPA for the MVP. Interactive partial updates may be added only if needed without changing this deployment boundary.

## Alternatives considered

- **React/Vue SPA:** capable for complex dashboards but adds a toolchain, separate build/deployment surface, and API/client coordination without a current requirement.
- **Dashboard only through API documentation:** does not meet the operations and human-approval UI requirements.
- **Third-party admin interface:** unlikely to fit AURA-specific workflows and approval safeguards cleanly.

## Consequences

- A single deployment and same-origin application simplify initial operations and integration.
- UI interactions are less suited to highly dynamic, real-time experiences; add a client framework only if measured requirements demand it.
- Authentication, CSRF protections for state-changing browser actions, role checks, and server-side approval enforcement are defined by TASK 13 and must be implemented before protected dashboard functions are exposed.
- Accessibility and responsive layout remain implementation acceptance concerns.

## References

- [FastAPI templates documentation](https://fastapi.tiangolo.com/advanced/templates/)
- [AURA functional requirements — Operations Dashboard](../../requirements/functional-requirements.md)
