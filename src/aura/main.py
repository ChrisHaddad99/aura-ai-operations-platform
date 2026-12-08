"""FastAPI application factory and ASGI entry point."""

from fastapi import FastAPI

from aura import __version__
from aura.api.router import api_router
from aura.api.routes.health import router as health_router
from aura.core.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create the application and mount infrastructure and versioned API routes."""

    app_settings = settings or get_settings()
    is_production = app_settings.environment == "production"

    app = FastAPI(
        title="AURA — AI Unified Response & Automation",
        version=__version__,
        description="AURA backend API.",
        docs_url=None if is_production else "/api/docs",
        openapi_url=None if is_production else "/api/openapi.json",
        redoc_url=None,
    )
    app.state.settings = app_settings
    app.include_router(health_router)
    app.include_router(api_router)
    return app


app = create_app()
