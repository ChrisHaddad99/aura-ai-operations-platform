"""Request registration and lifecycle operations."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from aura.infrastructure.database.models.customer import Customer
from aura.infrastructure.database.models.operations import AuditEvent
from aura.infrastructure.database.models.request import Request
from aura.modules.requests.schemas import RequestCreate, RequestUpdate

TRANSITIONS = {
    "new": {"processing", "awaiting_information", "awaiting_approval", "failed"},
    "processing": {
        "awaiting_information",
        "awaiting_approval",
        "scheduled",
        "in_progress",
        "resolved",
        "failed",
    },
    "awaiting_information": {"processing", "failed", "closed"},
    "awaiting_approval": {"processing", "scheduled", "failed", "closed"},
    "scheduled": {"in_progress", "awaiting_information", "failed"},
    "in_progress": {"awaiting_information", "resolved", "failed"},
    "resolved": {"closed", "in_progress"},
    "failed": {"processing", "closed"},
    "closed": set(),
}


class InvalidRequestTransition(Exception):
    """Raised when a request status transition is not permitted."""


class UnknownCustomer(Exception):
    """Raised when a request references a missing customer."""


def create(session: Session, data: RequestCreate) -> tuple[Request, bool]:
    """Register a request once for a source account and external message ID."""

    try:
        with session.begin():
            existing = session.scalar(
                select(Request).where(
                    Request.source_account == data.source_account,
                    Request.source_external_id == data.source_external_id,
                )
            )
            if existing is not None:
                return existing, True
            if data.customer_id is not None and session.get(Customer, data.customer_id) is None:
                raise UnknownCustomer
            request = Request(**data.model_dump())
            session.add(request)
            session.flush()
            session.add(
                AuditEvent(
                    event_type="request.created",
                    entity_type="request",
                    entity_id=request.id,
                    payload={"source": request.source, "status": request.status},
                )
            )
    except IntegrityError:
        session.rollback()
        existing = session.scalar(
            select(Request).where(
                Request.source_account == data.source_account,
                Request.source_external_id == data.source_external_id,
            )
        )
        if existing is None:
            raise
        return existing, True
    return request, False


def get(session: Session, request_id: UUID) -> Request | None:
    """Retrieve one request."""

    return session.get(Request, request_id)


def list_requests(session: Session, *, limit: int, offset: int) -> list[Request]:
    """List requests newest first."""

    statement = (
        select(Request).order_by(Request.created_at.desc(), Request.id).limit(limit).offset(offset)
    )
    return list(session.scalars(statement))


def update(session: Session, request_id: UUID, data: RequestUpdate) -> Request | None:
    """Update request classification and source-provided details."""

    with session.begin():
        request = session.get(Request, request_id)
        if request is None:
            return None
        values = data.model_dump(exclude_unset=True)
        customer_id = values.get("customer_id")
        if customer_id is not None and session.get(Customer, customer_id) is None:
            raise UnknownCustomer
        for field, value in values.items():
            if field == "extracted_data" and value is None:
                value = {}
            setattr(request, field, value)
        session.add(
            AuditEvent(
                event_type="request.updated",
                entity_type="request",
                entity_id=request.id,
                payload={"fields": sorted(values)},
            )
        )
        session.flush()
    return request


def change_status(session: Session, request_id: UUID, new_status: str) -> Request | None:
    """Apply a valid request status transition and append an audit event."""

    with session.begin():
        request = session.scalar(select(Request).where(Request.id == request_id).with_for_update())
        if request is None:
            return None
        if new_status not in TRANSITIONS.get(request.status, set()):
            raise InvalidRequestTransition(
                f"Cannot change request from {request.status} to {new_status}."
            )
        old_status = request.status
        request.status = new_status
        session.add(
            AuditEvent(
                event_type="request.status_changed",
                entity_type="request",
                entity_id=request.id,
                payload={"from": old_status, "to": new_status},
            )
        )
        session.flush()
    return request
