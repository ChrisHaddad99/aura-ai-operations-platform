"""Ticket lifecycle and operational task operations."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from aura.infrastructure.database.models.operations import AuditEvent
from aura.infrastructure.database.models.request import Request
from aura.infrastructure.database.models.work_items import Ticket, TicketTask
from aura.modules.requests.service import TRANSITIONS
from aura.modules.tickets.schemas import TaskCreate, TaskUpdate, TicketCreate, TicketUpdate


class TicketConflict(Exception):
    """Raised when a ticket identity conflicts with an existing record."""


class InvalidTicketTransition(Exception):
    """Raised when a ticket status transition is not permitted."""


class UnknownRequest(Exception):
    """Raised when a ticket references an unknown request."""


class UnknownTicket(Exception):
    """Raised when a task operation references an unknown ticket."""


def create(session: Session, data: TicketCreate) -> tuple[Ticket, bool]:
    """Create one ticket per request; repeated calls return the existing ticket."""

    try:
        with session.begin():
            request = session.get(Request, data.request_id)
            if request is None:
                raise UnknownRequest
            existing = session.scalar(select(Ticket).where(Ticket.request_id == request.id))
            if existing is not None:
                return existing, True
            number = data.ticket_number or f"AURA-{request.id.hex[:16].upper()}"
            ticket = Ticket(
                request_id=request.id,
                ticket_number=number,
                priority=data.priority or request.priority,
                description=data.description or request.description,
                status="new",
            )
            session.add(ticket)
            session.flush()
            session.add(
                AuditEvent(
                    event_type="ticket.created",
                    entity_type="ticket",
                    entity_id=ticket.id,
                    payload={"request_id": str(request.id), "status": ticket.status},
                )
            )
    except IntegrityError as error:
        session.rollback()
        existing = session.scalar(select(Ticket).where(Ticket.request_id == data.request_id))
        if existing is not None:
            return existing, True
        diagnostic = getattr(getattr(error, "orig", None), "diag", None)
        if getattr(diagnostic, "constraint_name", None) == "uq_tickets_ticket_number":
            raise TicketConflict("Ticket number is already in use.") from error
        raise
    return ticket, False


def get(session: Session, ticket_id: UUID) -> Ticket | None:
    """Retrieve one ticket."""

    return session.get(Ticket, ticket_id)


def update(session: Session, ticket_id: UUID, data: TicketUpdate) -> Ticket | None:
    """Update a ticket summary and append a non-content audit event."""

    with session.begin():
        ticket = session.scalar(select(Ticket).where(Ticket.id == ticket_id).with_for_update())
        if ticket is None:
            return None
        values = data.model_dump(exclude_unset=True)
        changed_fields = []
        for field, value in values.items():
            if getattr(ticket, field) != value:
                changed_fields.append(field)
                setattr(ticket, field, value)
        if changed_fields:
            session.add(
                AuditEvent(
                    event_type="ticket.updated",
                    entity_type="ticket",
                    entity_id=ticket.id,
                    payload={"fields": sorted(changed_fields)},
                )
            )
        session.flush()
    return ticket


def list_tickets(session: Session, *, limit: int, offset: int) -> list[Ticket]:
    """List tickets newest first."""

    statement = (
        select(Ticket).order_by(Ticket.created_at.desc(), Ticket.id).limit(limit).offset(offset)
    )
    return list(session.scalars(statement))


def change_status(session: Session, ticket_id: UUID, new_status: str) -> Ticket | None:
    """Apply a valid ticket status transition and append an audit event."""

    with session.begin():
        ticket = session.scalar(select(Ticket).where(Ticket.id == ticket_id).with_for_update())
        if ticket is None:
            return None
        if new_status not in TRANSITIONS.get(ticket.status, set()):
            raise InvalidTicketTransition(
                f"Cannot change ticket from {ticket.status} to {new_status}."
            )
        old_status = ticket.status
        ticket.status = new_status
        session.add(
            AuditEvent(
                event_type="ticket.status_changed",
                entity_type="ticket",
                entity_id=ticket.id,
                payload={"from": old_status, "to": new_status},
            )
        )
        session.flush()
    return ticket


def history(session: Session, ticket_id: UUID) -> list[AuditEvent] | None:
    """Read append-only audit events for a ticket."""

    if session.get(Ticket, ticket_id) is None:
        return None
    return list(
        session.scalars(
            select(AuditEvent)
            .where(AuditEvent.entity_type == "ticket", AuditEvent.entity_id == ticket_id)
            .order_by(AuditEvent.occurred_at, AuditEvent.id)
        )
    )


def create_task(session: Session, ticket_id: UUID, data: TaskCreate) -> tuple[TicketTask, bool]:
    """Create or return the task associated with an idempotency key."""

    try:
        with session.begin():
            if session.get(Ticket, ticket_id) is None:
                raise UnknownTicket
            existing = session.scalar(
                select(TicketTask).where(TicketTask.idempotency_key == data.idempotency_key)
            )
            if existing is not None:
                if existing.ticket_id != ticket_id:
                    raise TicketConflict("Idempotency key already belongs to another ticket.")
                return existing, True
            task = TicketTask(
                ticket_id=ticket_id,
                idempotency_key=data.idempotency_key,
                description=data.description,
                assignee=data.assignee,
            )
            session.add(task)
            session.flush()
            session.add(
                AuditEvent(
                    event_type="task.created",
                    entity_type="ticket",
                    entity_id=ticket_id,
                    payload={"task_id": str(task.id), "status": task.status},
                )
            )
    except IntegrityError:
        session.rollback()
        existing = session.scalar(
            select(TicketTask).where(TicketTask.idempotency_key == data.idempotency_key)
        )
        if existing is None:
            raise
        if existing.ticket_id != ticket_id:
            raise TicketConflict("Idempotency key already belongs to another ticket.")
        return existing, True
    return task, False


def list_tasks(session: Session, ticket_id: UUID) -> list[TicketTask] | None:
    """List tasks attached to a ticket, or return None for an unknown ticket."""

    if session.get(Ticket, ticket_id) is None:
        return None
    return list(
        session.scalars(
            select(TicketTask)
            .where(TicketTask.ticket_id == ticket_id)
            .order_by(TicketTask.created_at, TicketTask.id)
        )
    )


def update_task(session: Session, task_id: UUID, data: TaskUpdate) -> TicketTask | None:
    """Update a task and append a trace event to its parent ticket."""

    with session.begin():
        task = session.scalar(select(TicketTask).where(TicketTask.id == task_id).with_for_update())
        if task is None:
            return None
        values = data.model_dump(exclude_unset=True)
        if "status" in values and values["status"] != task.status:
            allowed = {
                "pending": {"in_progress", "cancelled", "failed"},
                "in_progress": {"completed", "cancelled", "failed"},
                "failed": {"pending", "cancelled"},
                "completed": set(),
                "cancelled": set(),
            }
            if values["status"] not in allowed.get(task.status, set()):
                raise InvalidTicketTransition(
                    f"Cannot change task from {task.status} to {values['status']}."
                )
        changed_fields = []
        for field, value in values.items():
            if getattr(task, field) != value:
                changed_fields.append(field)
                setattr(task, field, value)
        if changed_fields:
            payload = {"task_id": str(task.id), "fields": sorted(changed_fields)}
            if "status" in changed_fields:
                payload["status"] = {"from": task.status, "to": values["status"]}
            session.add(
                AuditEvent(
                    event_type="task.updated",
                    entity_type="ticket",
                    entity_id=task.ticket_id,
                    payload=payload,
                )
            )
        session.flush()
    return task
