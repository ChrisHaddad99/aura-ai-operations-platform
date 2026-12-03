# ADR-001: Backend and Python Tooling

**Status:** Accepted  
**Date:** 2026-12-03  
**Task:** 12

## Context

AURA is a Python modular monolith with a FastAPI API. The project needs typed request/response validation, reproducible local development across Windows and Linux, a manageable dependency set, and an automated quality workflow.

## Decision

- Use Python for the backend and FastAPI for HTTP APIs and webhook endpoints.
- Use Pydantic models for boundary validation and explicit schemas.
- Use `uv` with `pyproject.toml` and a committed lockfile for dependency resolution and reproducible environments.
- Use pytest for automated tests and Ruff for linting/formatting in the development and CI workflow.
- Target a Python release supported by the selected dependencies and both development and deployment environments; pin the exact minor version in Task 15.

## Alternatives considered

- **Node.js/TypeScript backend:** viable, but conflicts with the established Python/FastAPI architecture and AI ecosystem choice.
- **Flask or Django:** capable frameworks; FastAPI is already the architectural baseline and offers typed API schemas and asynchronous request handling.
- **pip/requirements files:** familiar and adequate, but separate input/lock workflows are less unified than the selected project and lockfile workflow.

## Consequences

- The team maintains one primary backend language and can use Python SDKs for AI and integrations.
- FastAPI request handling does not itself provide durable background execution; workers are decided separately in ADR-003.
- `uv.lock` and Python version must be kept in sync across local development, CI, and Docker images.
- Runtime versions and compatible dependency ranges are implementation details, not frozen by this ADR.

## References

- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/)
