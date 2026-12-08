# AURA — Environment Variables and Secrets

**Roadmap:** M03 — Development Environment and Infrastructure
**Task:** TASK 18 — Configure Environment Variables and Secrets Management
**Status:** Initial configuration baseline

## Configuration contract

Compose reads the root `.env` file for variable interpolation. `.env.example` documents the variables used by the current stack; it contains placeholders only. The API and worker receive the `AURA_`-prefixed runtime settings, including PostgreSQL connection components. Task 21 adds typed application settings for the environment name and log level; the database session and connection lifecycle are implemented in Task 22.

| Variable | Required | Purpose |
|---|---:|---|
| `AURA_ENV` | No | Runtime environment name; defaults to `development` in Compose. |
| `AURA_LOG_LEVEL` | No | Application log level; defaults to `INFO`. |
| `AURA_HTTP_PORT` | No | Local host port for the API; defaults to `8000` and binds to loopback. |
| `AURA_DB_HOST` | Set by Compose | Internal database host (`db`). |
| `AURA_DB_PORT` | Set by Compose | Internal database port (`5432`). |
| `AURA_DB_NAME` | Yes | PostgreSQL database name. |
| `AURA_DB_USER` | Yes | PostgreSQL application/database user for the initial local setup. |
| `AURA_DB_PASSWORD` | Yes | Local database password; secret value. |

Provider credentials (OpenAI, Langfuse, IMAP/SMTP, Calendly, and n8n) should be introduced with the corresponding integration implementation. Keep each credential in protected runtime configuration, pass only the values required by a process, and never add real values to `.env.example`, source code, prompts, payloads, logs, or traces.

## Local setup

Copy the placeholder template and replace the database password with a unique random value:

**Linux / macOS:**

```shell
cp .env.example .env
chmod 600 .env
```

**PowerShell:**

```powershell
Copy-Item .env.example .env
```

Restrict access to `.env` using the host's file permissions. Compose loads it automatically from the project directory. When keeping it elsewhere, pass its path with `docker compose --env-file /secure/path/aura.env ...`. Do not paste `docker compose config` output into tickets or logs because it can display resolved secret values.

## Staging and deployment

Use a distinct set of credentials for each environment. On the Linux host, supply values from a protected environment file with restrictive ownership/permissions or the deployment platform's secret facility; do not copy the development `.env` to staging. Ensure deployment backups and support bundles do not include environment files. Limit read access to operators who need it, rotate a value after suspected exposure, and restart/recreate the affected service after a rotation.

Secrets are currently injected into Compose containers as environment variables. This is suitable for the single-host MVP when host access is controlled, but values can be inspected by users with Docker-daemon access. Do not treat Docker access as an untrusted boundary. A dedicated secret manager or Compose secrets can be adopted if the deployment environment and application file-based secret support are established.

## Source-control and image rules

- `.gitignore` ignores `.env` and `.env.*` and explicitly allows `.env.example`.
- `.dockerignore` excludes environment files from the build context.
- Commit variable names and safe defaults only. Check `git status` before committing configuration changes.
- Do not print secret values for troubleshooting. Report variable names and whether they are set instead.

---

**Deliverable:** Environment Variable and Secrets Management Baseline
**Roadmap Task:** M03 — TASK 18
