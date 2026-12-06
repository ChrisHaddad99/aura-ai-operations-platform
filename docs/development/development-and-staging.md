# AURA — Development and Staging Environments

**Roadmap:** M03 — Development Environment and Infrastructure
**Task:** TASK 19 — Configure Development and Staging Environments
**Status:** Initial single-host environment baseline

## Environment roles

| Environment | Compose files | Purpose |
|---|---|---|
| Development | `compose.yaml` + `compose.dev.yaml` | Local iteration with source mounts and Uvicorn reload. |
| Staging | `compose.yaml` + `compose.staging.yaml` | Linux home-server demonstration using the built image, separate persistent volumes, and resource limits. |

Both environments use PostgreSQL 18 with pgvector, an internal-only database service, loopback-only API port binding, read-only application containers, and persistent named volumes. Staging is a single-host demonstration environment; it does not provide high availability.

## Development

Copy `.env.example` to `.env` and set a unique local database password as described in [environment and secrets management](environment-and-secrets.md). Then start the development stack from the repository root:

```shell
docker compose --env-file .env -f compose.yaml -f compose.dev.yaml up --build
```

The API source is mounted read-only and Uvicorn reload is enabled. The API binds to `127.0.0.1:${AURA_HTTP_PORT:-8000}`. PostgreSQL has no host port mapping and is reachable by application containers at `db:5432`.

## Staging host setup

1. Install Docker Engine and the Docker Compose plugin on the Linux host. Restrict Docker-daemon access to trusted operators.
2. Check out the intended release on the host and build the application image there. CI verifies the same Docker build, but does not publish an image.
3. Create a staging-only environment file outside the repository, such as `/etc/aura/staging.env`. Set `AURA_ENV=staging`, the required database values, and any resource overrides that match the host. Set owner and permissions so only the deployment operator can read it (for example, `root` with mode `0600`).
4. Start the stack under a distinct Compose project name so its containers and volumes do not collide with another AURA deployment:

```shell
docker compose --env-file /etc/aura/staging.env -p aura-staging \
  -f compose.yaml -f compose.staging.yaml up -d --build
```

5. Inspect service state without printing resolved Compose configuration (which contains secrets):

```shell
docker compose --env-file /etc/aura/staging.env -p aura-staging \
  -f compose.yaml -f compose.staging.yaml ps
docker compose --env-file /etc/aura/staging.env -p aura-staging \
  -f compose.yaml -f compose.staging.yaml logs --tail=100 api db
```

Use the same project name, env file, and Compose file list for future operations. Update with `pull`/`up` or `up --build` after selecting a new release. `down` preserves named volumes; `down --volumes` deletes staging database and file data and must not be used for routine updates.

## Host and network boundary

- The database remains on the private Compose network with no published port.
- The API publishes only to host loopback. A host reverse proxy can terminate HTTPS and proxy to `127.0.0.1:${AURA_HTTP_PORT:-8000}`. Do not expose the application port directly to the internet; restrict host firewall rules to the proxy's intended public listener.
- Configure valid TLS certificates, request-size limits, and access controls at the reverse proxy. Do not enable trust of forwarded headers in the application until it is restricted to the known proxy source.
- Keep staging provider credentials separate from development credentials. Store the environment file outside the repository and exclude it from backups, logs, and support bundles.
- Monitor disk space and container health. Named volumes need independent backup and restore procedures; this task does not configure them.

## Resource limits

`compose.staging.yaml` applies initial limits to the API, worker, and database. Adjust these values to the Linux host's available memory and CPU in `/etc/aura/staging.env`:

| Variable | Default |
|---|---:|
| `AURA_API_MEMORY_LIMIT` | `1g` |
| `AURA_API_CPUS` | `1.0` |
| `AURA_WORKER_MEMORY_LIMIT` | `512m` |
| `AURA_WORKER_CPUS` | `0.5` |
| `AURA_DB_MEMORY_LIMIT` | `2g` |
| `AURA_DB_CPUS` | `2.0` |

These are starting caps, not capacity guarantees. Review memory pressure, CPU saturation, database workload, and OOM events after deployment. Resource limits do not replace host monitoring or backups.

## Application readiness

The Compose environments are configured before the application entry points are implemented. The API (`aura.main:app`) and worker (`aura.worker`) become startable in later application tasks. Until then, validate the Compose model with the checked-in placeholder template; do not treat successful Compose validation as a running application.

---

**Deliverable:** Development and Staging Environment Configuration
**Roadmap Task:** M03 — TASK 19
