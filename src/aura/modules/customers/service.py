"""Customer management operations and request-history queries."""

from uuid import UUID

from pydantic import EmailStr
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from aura.infrastructure.database.models.communication import Communication
from aura.infrastructure.database.models.customer import Customer
from aura.infrastructure.database.models.request import Request
from aura.infrastructure.database.models.work_items import Ticket
from aura.modules.customers.schemas import (
    CommunicationHistoryItem,
    CustomerCreate,
    CustomerHistoryRead,
    CustomerUpdate,
    RequestHistoryItem,
    TicketHistoryItem,
)


class CustomerEmailConflict(Exception):
    """Raised when another customer already uses the email address."""


def _raise_email_conflict(error: IntegrityError) -> None:
    """Translate only the customer-email unique-index violation."""

    original = error.orig
    diagnostic = getattr(original, "diag", None)
    if getattr(diagnostic, "constraint_name", None) == "uq_customers_email_lower":
        raise CustomerEmailConflict from error


def create(session: Session, data: CustomerCreate) -> Customer:
    """Create a customer, rejecting case-insensitive duplicate email addresses."""

    customer = Customer(
        name=data.name,
        email=str(data.email),
        phone=data.phone,
        company=data.company,
        contact_metadata=data.contact_metadata,
    )
    try:
        with session.begin():
            session.add(customer)
            session.flush()
    except IntegrityError as error:
        _raise_email_conflict(error)
        raise
    return customer


def get(session: Session, customer_id: UUID) -> Customer | None:
    """Fetch one customer by identifier."""

    return session.get(Customer, customer_id)


def get_by_email(session: Session, email: EmailStr | str) -> Customer | None:
    """Find a customer by a case-insensitive email match."""

    normalized_email = str(email).strip().casefold()
    statement = select(Customer).where(func.lower(Customer.email) == normalized_email)
    return session.scalar(statement)


def list_customers(session: Session, *, limit: int, offset: int) -> list[Customer]:
    """Return a stable, paginated customer list."""

    statement = select(Customer).order_by(Customer.name, Customer.id).limit(limit).offset(offset)
    return list(session.scalars(statement))


def update(session: Session, customer_id: UUID, data: CustomerUpdate) -> Customer | None:
    """Update supplied customer fields, returning None when the customer is absent."""

    try:
        with session.begin():
            customer = session.get(Customer, customer_id)
            if customer is None:
                return None
            for field, value in data.model_dump(exclude_unset=True).items():
                if field == "email" and value is not None:
                    value = str(value)
                if field == "contact_metadata" and value is None:
                    value = {}
                setattr(customer, field, value)
            session.flush()
    except IntegrityError as error:
        _raise_email_conflict(error)
        raise
    return customer


def history(session: Session, customer_id: UUID) -> CustomerHistoryRead | None:
    """Return a customer's requests, tickets, and communication headers."""

    if session.get(Customer, customer_id) is None:
        return None

    requests = list(
        session.scalars(
            select(Request)
            .where(Request.customer_id == customer_id)
            .order_by(Request.created_at.desc(), Request.id)
        )
    )
    tickets = list(
        session.scalars(
            select(Ticket)
            .join(Request, Ticket.request_id == Request.id)
            .where(Request.customer_id == customer_id)
            .order_by(Ticket.created_at.desc(), Ticket.id)
        )
    )
    communication_rows = session.execute(
        select(
            Communication.id,
            Communication.request_id,
            Communication.direction,
            Communication.channel,
            Communication.sender,
            Communication.subject,
            Communication.occurred_at,
        )
        .join(Request, Communication.request_id == Request.id)
        .where(Request.customer_id == customer_id)
        .order_by(Communication.occurred_at.desc(), Communication.id)
    ).mappings()
    return CustomerHistoryRead(
        customer_id=customer_id,
        requests=[RequestHistoryItem.model_validate(item) for item in requests],
        tickets=[TicketHistoryItem.model_validate(item) for item in tickets],
        communications=[
            CommunicationHistoryItem.model_validate(item) for item in communication_rows
        ],
    )
