# syntax=docker/dockerfile:1

FROM python:3.13.18-slim AS build

COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=0

COPY pyproject.toml uv.lock README.md ./
COPY src/ ./src/

RUN uv sync --frozen --no-dev --no-editable

FROM python:3.13.18-slim AS runtime

ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONPATH=/app/src \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN groupadd --system --gid 10001 aura \
    && useradd --system --uid 10001 --gid aura \
        --home-dir /nonexistent --shell /usr/sbin/nologin aura \
    && mkdir -p /app/storage \
    && chown aura:aura /app/storage

COPY --from=build /opt/venv /opt/venv
COPY --from=build --chown=aura:aura /app/src /app/src

USER 10001:10001

EXPOSE 8000

CMD ["uvicorn", "aura.main:app", "--host", "0.0.0.0", "--port", "8000"]
