# AURA — Docker and Compose

**Document:** Docker and Compose  
**Project:** AURA — AI Unified Response & Automation  
**Version:** 1.0  
**Status:** Initial Implementation Baseline  
**Roadmap:** M03 — Development Environment and Infrastructure  
**Tasks:** TASK 16 — Configure Docker and Docker Compose; TASK 17 — Set Up PostgreSQL and pgvector; TASK 19 — Configure Development and Staging Environments; TASK 21 — Implement FastAPI Application Structure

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

The image starts `aura.main:app`, introduced in Task 21. The worker service is behind the Compose `worker` profile; its `aura.worker` entry point is added with the worker implementation.

## 2. Compose Files

- `compose.yaml` defines the production-like API service, the optional worker service, loopback-only host port binding, read-only container filesystem, a named file-storage volume, and basic container hardening.
- `compose.dev.yaml` adds source mounts and Uvicorn reload for development. `compose.staging.yaml` sets the staging runtime label and initial container resource caps.
- The `db` service uses `pgvector/pgvector:0.8.7-pg18-bookworm`, persists data in the `aura_postgres_data` named volume, and is health-checked before API/worker startup.
- PostgreSQL has no published host port; other Compose services reach it at `db:5432` on the private Compose network.
- Database credentials are required as `AURA_DB_NAME`, `AURA_DB_USER`, and `AURA_DB_PASSWORD`; copy `.env.example` to `.env` and set a unique password. Compose passes the database connection components and runtime environment to the API and worker.
- Host proxy and staging operation guidance is documented in [development and staging environments](development-and-staging.md).

No database port is published to the host by this task. Secrets are not placed in either Compose file.

## 3. Commands

From the repository root, with Docker Engine and the Compose plugin installed:

```shell
# Create .env from .env.example first (see environment-and-secrets.md)

# Validate the Compose model
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml config

# Start and inspect PostgreSQL
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml up -d db
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT version();"'
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT extversion FROM pg_extension WHERE extname = '\''vector'\'';"'

# Build the application image
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml build api

# Start the local development API and database
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml up --build

# Start the worker too, after its entry point is implemented
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml --profile worker up --build

# Stop containers; named-volume data is retained
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml down

# Stop containers and delete local named-volume data (destructive)
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml down --volumes
```

Use the development override on Windows and Linux. Staging uses `compose.staging.yaml` without a source bind mount; see [development and staging environments](development-and-staging.md) for deployment steps. Do not run `down --volumes` when local or staging data needs to be preserved.

## 4. Operations and Deferred Configuration

- Compose restarts containers after process failure, but does not provide high availability. Database backup/recovery is handled separately.
- The API health check calls `/health`, which reports process liveness only. Database readiness and dependency health are added with the database session layer and later operational monitoring.
- `docker/postgres/init/01-enable-pgvector.sql` enables the extension when PostgreSQL initializes a new data directory. Existing databases can enable it once with `CREATE EXTENSION IF NOT EXISTS vector;`.
- The initialization script runs only when `aura_postgres_data` is empty. Restarting containers keeps the data; removing the volume deletes the local database.
- Task 21 adds typed application settings; Task 22 adds database connection handling.
- Host reverse-proxy, staging deployment, and initial resource-limit guidance are defined in Task 19.
- CI quality checks and a runtime image build are configured in Task 20; image publishing is not yet configured.

---

**Deliverable:** Docker, Compose, and PostgreSQL/pgvector Configuration

**Roadmap Tasks:** M03 — TASKS 16–17 and 19; M04 — TASK 21
