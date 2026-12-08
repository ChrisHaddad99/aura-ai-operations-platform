"""Infrastructure liveness endpoint."""

from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from aura.infrastructure.database.session import get_engine

router = APIRouter()


class HealthResponse(BaseModel):
    """Minimal process liveness response."""

    status: Literal["ok", "ready"]


@router.get("/health", response_model=HealthResponse, tags=["health"])
async def health() -> HealthResponse:
    """Report that the API process can serve requests (not dependency readiness)."""

    return HealthResponse(status="ok")


@router.get("/health/ready", response_model=HealthResponse, tags=["health"])
def health_ready() -> HealthResponse:
    """Report readiness only when PostgreSQL accepts a simple query."""

    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="database unavailable") from None

    return HealthResponse(status="ready")
