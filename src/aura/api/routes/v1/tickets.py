"""Ticket lifecycle and operational task endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from aura.infrastructure.database.session import get_session
from aura.modules.tickets import service
from aura.modules.tickets.schemas import (
    TaskCreate,
    TaskRead,
    TaskUpdate,
    TicketCreate,
    TicketHistoryRead,
    TicketRead,
    TicketRegistrationRead,
    TicketStatusUpdate,
    TicketUpdate,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketRegistrationRead, status_code=status.HTTP_201_CREATED)
def create_ticket(
    data: TicketCreate,
    response: Response,
    session: Session = Depends(get_session),
) -> TicketRegistrationRead:
    """Create one ticket for a request; retries return its existing ticket."""

    try:
        ticket, duplicate = service.create(session, data)
    except service.UnknownRequest as error:
        raise HTTPException(status_code=404, detail="Request not found.") from error
    except service.TicketConflict as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    if duplicate:
        response.status_code = status.HTTP_200_OK
    return TicketRegistrationRead(ticket=TicketRead.model_validate(ticket), duplicate=duplicate)


@router.get("", response_model=list[TicketRead])
def list_tickets(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
) -> list[TicketRead]:
    """List tickets newest first."""

    return [
        TicketRead.model_validate(item)
        for item in service.list_tickets(session, limit=limit, offset=offset)
    ]


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: UUID, session: Session = Depends(get_session)) -> TicketRead:
    """Retrieve one ticket."""

    ticket = service.get(session, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found.")
    return TicketRead.model_validate(ticket)


@router.patch("/{ticket_id}", response_model=TicketRead)
def update_ticket(
    ticket_id: UUID,
    data: TicketUpdate,
    session: Session = Depends(get_session),
) -> TicketRead:
    """Update ticket priority or description."""

    ticket = service.update(session, ticket_id, data)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found.")
    return TicketRead.model_validate(ticket)


@router.patch("/{ticket_id}/status", response_model=TicketRead)
def update_ticket_status(
    ticket_id: UUID,
    data: TicketStatusUpdate,
    session: Session = Depends(get_session),
) -> TicketRead:
    """Change ticket status and append an audit event."""

    try:
        ticket = service.change_status(session, ticket_id, data.status)
    except service.InvalidTicketTransition as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found.")
    return TicketRead.model_validate(ticket)


@router.get("/{ticket_id}/history", response_model=list[TicketHistoryRead])
def ticket_history(
    ticket_id: UUID, session: Session = Depends(get_session)
) -> list[TicketHistoryRead]:
    """Retrieve append-only ticket and task lifecycle events."""

    events = service.history(session, ticket_id)
    if events is None:
        raise HTTPException(status_code=404, detail="Ticket not found.")
    return [TicketHistoryRead.model_validate(item) for item in events]


@router.post("/{ticket_id}/tasks", response_model=TaskRead)
def create_task(
    ticket_id: UUID,
    data: TaskCreate,
    session: Session = Depends(get_session),
) -> TaskRead:
    """Create a ticket task with idempotent retry behavior."""

    try:
        task, _duplicate = service.create_task(session, ticket_id, data)
    except service.UnknownTicket as error:
        raise HTTPException(status_code=404, detail="Ticket not found.") from error
    except service.TicketConflict as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return TaskRead.model_validate(task)


@router.get("/{ticket_id}/tasks", response_model=list[TaskRead])
def list_tasks(ticket_id: UUID, session: Session = Depends(get_session)) -> list[TaskRead]:
    """List a ticket's operational tasks."""

    tasks = service.list_tasks(session, ticket_id)
    if tasks is None:
        raise HTTPException(status_code=404, detail="Ticket not found.")
    return [TaskRead.model_validate(item) for item in tasks]


@router.patch("/tasks/{task_id}", response_model=TaskRead)
def update_task(
    task_id: UUID,
    data: TaskUpdate,
    session: Session = Depends(get_session),
) -> TaskRead:
    """Update task status, assignment, or description."""

    try:
        task = service.update_task(session, task_id, data)
    except service.InvalidTicketTransition as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")
    return TaskRead.model_validate(task)
