# AURA — Docker and Compose

**Document:** Docker and Compose  
**Project:** AURA — AI Unified Response & Automation  
**Version:** 1.0  
**Status:** Initial Implementation Baseline  
**Roadmap:** M03 — Development Environment and Infrastructure  
**Tasks:** TASK 16 — Configure Docker and Docker Compose; TASK 17 — Set Up PostgreSQL and pgvector

**Related documents:**
- `docs/development/repository-structure.md`
- `docs/development/python-environment.md`
- `docs/architecture/decisions/ADR-003-background-processing.md`
- `docs/architecture/decisions/ADR-007-runtime-and-deployment.md`

---

## 1. Container Design

- `Dockerfile` builds the Python 3.13.18 application image using uv 0.13.13. The build/runtime Python patch and uv image version are pinned; update them intentionally with the Python toolchain and lockfile.
- The build uses a dependency/build stage and a smaller runtime stage. The runtime image contains the locked, non-development dependencies and application source, but not uv or build tooling.
- The application process runs as the non-root `aura` user (UID/GID 10001), with bytecode disabled, unbuffered logs, and port 8000.
- `.dockerignore` excludes local environments, credentials, source-control metadata, tests, and documentation from the build context.
- The runtime filesystem is read-only in Compose. Temporary writes use `/tmp`; persistent user files use the `aura_files` named volume mounted at `/app/storage`.

The image starts `aura.main:app`, which is introduced in Task 21. The worker service is behind the Compose `worker` profile; its `aura.worker` entry point is introduced with worker implementation. Task 16 configures the container runtime, not those application entry points.

## 2. Compose Files

- `compose.yaml` defines the production-like API service, the optional worker service, loopback-only host port binding, read-only container filesystem, a named file-storage volume, and basic container hardening.
- The `db` service uses `pgvector/pgvector:0.8.7-pg18-bookworm`, persists data in the `aura_postgres_data` named volume, and is health-checked before API/worker startup.
- PostgreSQL has no published host port; other Compose services reach it at `db:5432` on the private Compose network.
- `compose.dev.yaml` overrides the API command to enable Uvicorn reload and mounts the source tree read-only for local development.
- Database credentials are required as `AURA_DB_NAME`, `AURA_DB_USER`, and `AURA_DB_PASSWORD`. Task 18 adds the checked-in variable template and settings flow. The full Compose stack becomes runnable after the application entry point exists.
- Production-specific host/proxy settings and operational runbooks are finalized in Task 19.

No database port is published to the host by this task. Secrets are not placed in either Compose file.

## 3. Commands

From the repository root, with Docker Engine and the Compose plugin installed:

```shell
export AURA_DB_NAME=aura
export AURA_DB_USER=aura
export AURA_DB_PASSWORD=local-development-only

# Validate the Compose model
docker compose -f compose.yaml -f compose.dev.yaml config

# Start and inspect PostgreSQL
docker compose up -d db
docker compose exec db psql -U "$AURA_DB_USER" -d "$AURA_DB_NAME" -c 'SELECT version();'
docker compose exec db psql -U "$AURA_DB_USER" -d "$AURA_DB_NAME" -c "SELECT extversion FROM pg_extension WHERE extname = 'vector';"

# Build the application image
docker compose build api

# Start the local development stack after Task 21 provides the application entry point
docker compose -f compose.yaml -f compose.dev.yaml up --build

# Start the worker too, after its entry point is implemented
docker compose -f compose.yaml -f compose.dev.yaml --profile worker up --build

# Stop containers; named-volume data is retained
docker compose -f compose.yaml -f compose.dev.yaml down

# Stop containers and delete local named-volume data (destructive)
docker compose -f compose.yaml -f compose.dev.yaml down --volumes
```

Use the development override on Windows and Linux. Staging uses the base file without a source bind mount, so the image contains the code that was built. Do not run `down --volumes` when local file data needs to be preserved.

## 4. Operations and Deferred Configuration

- Compose restarts containers after process failure, but does not provide high availability. Database backup/recovery is handled separately.
- A container health check will be added when the application health endpoint is implemented (Tasks 21 and 61).
- `docker/postgres/init/01-enable-pgvector.sql` enables the extension when PostgreSQL initializes a new data directory. Existing databases can enable it once with `CREATE EXTENSION IF NOT EXISTS vector;`.
- The initialization script runs only when `aura_postgres_data` is empty. Restarting containers keeps the data; removing the volume deletes the local database.
- Task 18 will define the normal local environment file and application connection settings.
- Resource limits, reverse-proxy integration, deployment-specific environment values, and server operations are defined in Task 19.
- CI image building is configured in Task 20.

---

**Deliverable:** Docker, Compose, and PostgreSQL/pgvector Configuration

**Roadmap Tasks:** M03 — TASKS 16–17
