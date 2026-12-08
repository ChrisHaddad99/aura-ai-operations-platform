"""Customer management API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import EmailStr
from sqlalchemy.orm import Session

from aura.infrastructure.database.session import get_session
from aura.modules.customers import service
from aura.modules.customers.schemas import (
    CustomerCreate,
    CustomerHistoryRead,
    CustomerRead,
    CustomerUpdate,
)

router = APIRouter(prefix="/customers", tags=["customers"])


@router.post("", response_model=CustomerRead, status_code=status.HTTP_201_CREATED)
def create_customer(data: CustomerCreate, session: Session = Depends(get_session)) -> CustomerRead:
    """Create a customer record."""

    try:
        customer = service.create(session, data)
    except service.CustomerEmailConflict as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A customer with this email address already exists.",
        ) from error
    return CustomerRead.model_validate(customer)


@router.get("", response_model=list[CustomerRead])
def list_customers(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
) -> list[CustomerRead]:
    """List customers using offset pagination."""

    return [
        CustomerRead.model_validate(item)
        for item in service.list_customers(session, limit=limit, offset=offset)
    ]


@router.get("/by-email", response_model=CustomerRead)
def get_customer_by_email(
    email: EmailStr,
    session: Session = Depends(get_session),
) -> CustomerRead:
    """Identify a known customer by sender email address."""

    customer = service.get_by_email(session, email)
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return CustomerRead.model_validate(customer)


@router.get("/{customer_id}/history", response_model=CustomerHistoryRead)
def get_customer_history(
    customer_id: UUID,
    session: Session = Depends(get_session),
) -> CustomerHistoryRead:
    """Retrieve prior requests, tickets, and communication headers."""

    customer_history = service.history(session, customer_id)
    if customer_history is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return customer_history


@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: UUID, session: Session = Depends(get_session)) -> CustomerRead:
    """Retrieve one customer record."""

    customer = service.get(session, customer_id)
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return CustomerRead.model_validate(customer)


@router.patch("/{customer_id}", response_model=CustomerRead)
def update_customer(
    customer_id: UUID,
    data: CustomerUpdate,
    session: Session = Depends(get_session),
) -> CustomerRead:
    """Update supplied fields on a customer record."""

    try:
        customer = service.update(session, customer_id, data)
    except service.CustomerEmailConflict as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A customer with this email address already exists.",
        ) from error
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return CustomerRead.model_validate(customer)
