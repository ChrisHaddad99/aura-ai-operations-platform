"""Version 1 API router and initial service-information endpoint."""

from fastapi import APIRouter

from aura import __version__

router = APIRouter(tags=["v1"])


@router.get("/", tags=["system"], summary="Get API service information")
async def api_info() -> dict[str, str]:
    """Return the service and API version without exposing environment details."""

    return {"service": "AURA", "version": __version__, "api_version": "v1"}
