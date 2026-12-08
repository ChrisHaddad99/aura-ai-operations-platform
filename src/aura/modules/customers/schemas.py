"""Customer management request and response schemas."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class CustomerCreate(BaseModel):
    """Validated customer creation input."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=200)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=50)
    company: str | None = Field(default=None, max_length=200)
    contact_metadata: dict[str, Any] = Field(default_factory=dict)


class CustomerUpdate(BaseModel):
    """Fields that may be changed on a customer record."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=200)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=50)
    company: str | None = Field(default=None, max_length=200)
    contact_metadata: dict[str, Any] | None = None

    @model_validator(mode="after")
    def validate_patch(self) -> "CustomerUpdate":
        """Require at least one field and prevent nulling required values."""

        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        for field in ("name", "email"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class CustomerRead(BaseModel):
    """Public customer representation."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: EmailStr
    phone: str | None
    company: str | None
    contact_metadata: dict[str, Any]
    status: str
    created_at: datetime
    updated_at: datetime


class RequestHistoryItem(BaseModel):
    """Customer request summary for customer history responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category: str | None
    priority: str | None
    description: str | None
    status: str
    created_at: datetime


class TicketHistoryItem(BaseModel):
    """Ticket summary for customer history responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    request_id: UUID
    ticket_number: str
    status: str
    priority: str | None
    created_at: datetime


class CommunicationHistoryItem(BaseModel):
    """Communication header summary that omits customer message bodies."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    request_id: UUID | None
    direction: str
    channel: str
    sender: str | None
    subject: str | None
    occurred_at: datetime | None


class CustomerHistoryRead(BaseModel):
    """Previous requests, tickets, and communication headers for a customer."""

    customer_id: UUID
    requests: list[RequestHistoryItem]
    tickets: list[TicketHistoryItem]
    communications: list[CommunicationHistoryItem]
