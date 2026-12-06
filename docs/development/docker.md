# AURA — Docker and Compose

**Document:** Docker and Compose  
**Project:** AURA — AI Unified Response & Automation  
**Version:** 1.0  
**Status:** Initial Implementation Baseline  
**Roadmap:** M03 — Development Environment and Infrastructure  
**Task:** TASK 16 — Configure Docker and Docker Compose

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
- `compose.dev.yaml` overrides the API command to enable Uvicorn reload and mounts the source tree read-only for local development.
- PostgreSQL/pgvector is added in Task 17. Runtime environment variables and secrets are defined in Task 18. The Compose stack becomes runnable after those dependencies and the application entry point exist.
- Production-specific host/proxy settings and operational runbooks are finalized in Task 19.

No database port is published to the host by this task. Secrets are not placed in either Compose file.

## 3. Commands

From the repository root, with Docker Engine and the Compose plugin installed:

```shell
# Validate the Compose model
docker compose -f compose.yaml -f compose.dev.yaml config

# Build the application image
docker compose build api

# Start the local development stack after Tasks 17, 18, and 21 provide its dependencies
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
- Database service version, extension image, health dependency, credentials, and data volume are added with PostgreSQL setup in Task 17 and secrets configuration in Task 18.
- Resource limits, reverse-proxy integration, deployment-specific environment values, and server operations are defined in Task 19.
- CI image building is configured in Task 20.

---

**Deliverable:** Docker and Docker Compose Configuration  
**Roadmap Task:** M03 — TASK 16
