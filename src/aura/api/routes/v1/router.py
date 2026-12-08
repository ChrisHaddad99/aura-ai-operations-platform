"""Version 1 API router and initial service-information endpoint."""

from fastapi import APIRouter

from aura import __version__
from aura.api.routes.v1.customers import router as customers_router
from aura.api.routes.v1.requests import router as requests_router
from aura.api.routes.v1.tickets import router as tickets_router

router = APIRouter(tags=["v1"])
router.include_router(customers_router)
router.include_router(requests_router)
router.include_router(tickets_router)


@router.get("/", tags=["system"], summary="Get API service information")
async def api_info() -> dict[str, str]:
    """Return the service and API version without exposing environment details."""

    return {"service": "AURA", "version": __version__, "api_version": "v1"}
