# AURA — FastAPI Application Structure

**Roadmap:** M04 — Backend and Database Development
**Task:** TASK 21 — Implement FastAPI Application Structure
**Status:** Initial API scaffold

## Application layout

- `aura.main:create_app` builds the FastAPI application and mounts routers. `aura.main:app` is the ASGI entry point used by Docker and Uvicorn.
- `aura.core.config.Settings` loads typed `AURA_` settings from the process environment and, for local development, the root `.env` file. `get_settings()` caches the process-wide settings instance.
- `aura.api.router` assembles versioned API routers under `/api/v1`.
- `aura.api.routes.health` exposes `/health` for process liveness and `/health/ready` for PostgreSQL readiness.
- Feature routes delegate to application services as those modules are implemented; HTTP routes do not own business rules or persistence.

## Run locally

Create `.env` from `.env.example`, then start the server:

```shell
uv run uvicorn aura.main:app --reload
```

The service responds at `http://127.0.0.1:8000/health` and `http://127.0.0.1:8000/api/v1/`. Interactive OpenAPI docs are available at `/api/docs` and the schema at `/api/openapi.json` in development and staging. Both are disabled when `AURA_ENV=production`.

The API also runs from Compose after setting local environment values:

```shell
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml up --build api db
```

## Boundaries for later tasks

- Database sessions, migrations, and PostgreSQL readiness checks are covered by the [database guide](database.md).
- Task 26 adds authentication and authorization dependencies.
- Task 27 adds centralized error handling and application logging.
- Feature tasks add request/response schemas and routes beside their application services.

The health endpoint remains deliberately small so container monitoring can confirm the HTTP process is alive without exposing internal dependency or configuration details.

## References

- [FastAPI first steps](https://fastapi.tiangolo.com/tutorial/first-steps/)
- [FastAPI applications with multiple files](https://fastapi.tiangolo.com/tutorial/bigger-applications/)
- [FastAPI metadata and docs URLs](https://fastapi.tiangolo.com/tutorial/metadata/)

---

**Deliverable:** FastAPI Application Structure and ASGI Entry Point
**Roadmap Task:** M04 — TASK 21
