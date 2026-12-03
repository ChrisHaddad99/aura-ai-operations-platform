# ADR-007: Runtime and Deployment

**Status:** Accepted  
**Date:** 2026-12-03  
**Task:** 12

## Context

The initial environments are a Windows development machine and a Linux home server. The project requires reproducible local development, containerized services, a demonstrable deployment, and no Kubernetes requirement.

## Decision

- Package the application and supporting services as Docker images and use Docker Compose for local development and the initial Linux demonstration/staging deployment.
- Run API and background worker as separate service processes/containers from the same application image and codebase.
- Use environment-specific Compose configuration and persistent volumes for PostgreSQL and required file data. Keep credentials outside version control.
- Use GitHub Actions for CI to install from the committed dependency lock, run quality checks and tests, and build the application image. Deployment remains an explicit documented operation for the initial server.
- Pin base image and service versions when implementation begins; do not use floating `latest` tags for reproducible deployments.

## Alternatives considered

- **Kubernetes:** adds cluster operations and configuration that are outside the single-host MVP scope.
- **Direct host installation:** makes dependency/runtime differences between developer and server environments more likely.
- **Cloud-managed deployment:** may be a future choice but conflicts with the current home-server demonstration target and adds provider setup/cost.

## Consequences

- Docker Compose is suitable for a single server but is not a high-availability orchestration platform; service restart policies, health checks, backups, and recovery documentation are required.
- Windows development needs compatible container tooling, while production behavior is validated on Linux.
- CI verifies the code and image but does not replace database migration review, secrets management, backup validation, or deployment recovery procedures.
- Service and image versions must be pinned and updated intentionally.

## References

- [Docker Compose production guidance](https://docs.docker.com/compose/how-tos/production/)
- [FastAPI deployment concepts](https://fastapi.tiangolo.com/deployment/concepts/)
