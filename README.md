# aura-ai-operations-platform
An intelligent, AI-powered business operations platform demonstrating production-grade agent orchestration, workflow automation, RAG, system integration and autonomous task execution with human oversight.

## Development setup

The project uses Python 3.13 and uv. Install uv, then from the repository root run:

```shell
uv python install 3.13
uv sync
```

See [the Python development environment guide](docs/development/python-environment.md) for Windows/Linux setup, dependency management, and tool commands. The FastAPI app factory and `aura.main:app` entry point are in place; feature routes and database support are added by later tasks.

See [the FastAPI application guide](docs/development/fastapi-application.md) for the application layout, local server command, health endpoint, and API docs locations.

See [the Docker and Compose guide](docs/development/docker.md) for container build and local stack commands. The API and database services can now start; the optional worker becomes runnable when its implementation is added.
