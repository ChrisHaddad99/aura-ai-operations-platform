# AURA — PostgreSQL and pgvector

**Roadmap:** M03 — Development Environment and Infrastructure
**Task:** TASK 17 — Set Up PostgreSQL and pgvector
**Status:** Initial local infrastructure baseline

## Selected image

AURA uses `pgvector/pgvector:0.8.7-pg18-bookworm`. This versioned image tag selects pgvector 0.8.7, PostgreSQL 18, and Debian Bookworm. PostgreSQL 18 is a supported major release through November 2030. Update the image deliberately and review PostgreSQL major-upgrade and pgvector compatibility before changing it.

## Local startup

Docker Compose requires `AURA_DB_NAME`, `AURA_DB_USER`, and `AURA_DB_PASSWORD`. Until Task 18 adds the local environment template, set local-only values in the shell before running Compose:

```shell
export AURA_DB_NAME=aura
export AURA_DB_USER=aura
export AURA_DB_PASSWORD=local-development-only
docker compose up -d db
```

The database listens on port 5432 inside the Compose network under hostname `db`. Compose does not publish this port on the host. API and worker containers wait for the PostgreSQL health check to pass before starting.

The `aura_postgres_data` named volume preserves PostgreSQL data when containers are recreated. PostgreSQL 18 stores its versioned data directory under `/var/lib/postgresql`, which is the volume mount point in Compose.

## pgvector initialization

The image includes the pgvector extension files. The initialization script at `docker/postgres/init/01-enable-pgvector.sql` runs on first database creation and enables `vector` in the configured database. Verify it with:

```shell
docker compose exec db psql -U "$AURA_DB_USER" -d "$AURA_DB_NAME" \
  -c "SELECT extversion FROM pg_extension WHERE extname = 'vector';"
```

PostgreSQL runs entrypoint initialization scripts only for an empty data directory. For a database that already exists, enable pgvector once using `CREATE EXTENSION IF NOT EXISTS vector;`. Schema migrations and application database access are handled by later tasks.

## Data safety

`docker compose down` stops and removes containers while retaining named volumes. `docker compose down --volumes` deletes the database and file-storage volumes and is destructive. Backups and recovery procedures are defined in deployment/operations work.

## References

- [PostgreSQL versioning policy](https://www.postgresql.org/support/versioning/)
- [pgvector Docker image tags and setup](https://github.com/pgvector/pgvector#docker)
- [Docker Compose startup order and health checks](https://docs.docker.com/compose/how-tos/startup-order/)
