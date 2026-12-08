"""Request registration and lifecycle endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from aura.infrastructure.database.session import get_session
from aura.modules.requests import service
from aura.modules.requests.schemas import (
    RequestCreate,
    RequestRead,
    RequestRegistrationRead,
    RequestStatusUpdate,
    RequestUpdate,
)

router = APIRouter(prefix="/requests", tags=["requests"])


@router.post("", response_model=RequestRegistrationRead, status_code=status.HTTP_201_CREATED)
def register_request(
    data: RequestCreate,
    response: Response,
    session: Session = Depends(get_session),
) -> RequestRegistrationRead:
    """Register a source message once; retries return its original request."""

    try:
        request, duplicate = service.create(session, data)
    except service.UnknownCustomer as error:
        raise HTTPException(status_code=404, detail="Customer not found.") from error
    if duplicate:
        response.status_code = status.HTTP_200_OK
    return RequestRegistrationRead(request=RequestRead.model_validate(request), duplicate=duplicate)


@router.get("", response_model=list[RequestRead])
def list_requests(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
) -> list[RequestRead]:
    """List requests newest first."""

    return [
        RequestRead.model_validate(item)
        for item in service.list_requests(session, limit=limit, offset=offset)
    ]


@router.get("/{request_id}", response_model=RequestRead)
def get_request(request_id: UUID, session: Session = Depends(get_session)) -> RequestRead:
    """Retrieve one request."""

    request = service.get(session, request_id)
    if request is None:
        raise HTTPException(status_code=404, detail="Request not found.")
    return RequestRead.model_validate(request)


@router.patch("/{request_id}", response_model=RequestRead)
def update_request(
    request_id: UUID,
    data: RequestUpdate,
    session: Session = Depends(get_session),
) -> RequestRead:
    """Update customer association, classification, or extracted request data."""

    try:
        request = service.update(session, request_id, data)
    except service.UnknownCustomer as error:
        raise HTTPException(status_code=404, detail="Customer not found.") from error
    if request is None:
        raise HTTPException(status_code=404, detail="Request not found.")
    return RequestRead.model_validate(request)


@router.patch("/{request_id}/status", response_model=RequestRead)
def update_request_status(
    request_id: UUID,
    data: RequestStatusUpdate,
    session: Session = Depends(get_session),
) -> RequestRead:
    """Change request status using the configured lifecycle transitions."""

    try:
        request = service.change_status(session, request_id, data.status)
    except service.InvalidRequestTransition as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    if request is None:
        raise HTTPException(status_code=404, detail="Request not found.")
    return RequestRead.model_validate(request)
