# aura-ai-operations-platform
An intelligent, AI-powered business operations platform demonstrating production-grade agent orchestration, workflow automation, RAG, system integration and autonomous task execution with human oversight.

## Development setup

The project uses Python 3.13 and uv. Install uv, then from the repository root run:

```shell
uv python install 3.13
uv sync
```

See [the Python development environment guide](docs/development/python-environment.md) for Windows/Linux setup, dependency management, and tool commands. The FastAPI application entry point is added in Task 21.

See [the Docker and Compose guide](docs/development/docker.md) for container build and local stack commands. The Compose stack depends on the database and application entry point added by later tasks.
