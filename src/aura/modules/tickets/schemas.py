"""Ticket and task API schemas."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

TicketStatus = Literal[
    "new",
    "processing",
    "awaiting_information",
    "awaiting_approval",
    "scheduled",
    "in_progress",
    "resolved",
    "closed",
    "failed",
]
TaskStatus = Literal["pending", "in_progress", "completed", "cancelled", "failed"]


class TicketCreate(BaseModel):
    """Create a ticket for an existing request."""

    request_id: UUID
    ticket_number: str | None = Field(default=None, min_length=1, max_length=64)
    priority: str | None = Field(default=None, max_length=32)
    description: str | None = None


class TicketStatusUpdate(BaseModel):
    """Requested ticket lifecycle transition."""

    status: TicketStatus


class TicketUpdate(BaseModel):
    """Mutable ticket summary and priority."""

    model_config = ConfigDict(str_strip_whitespace=True)

    priority: str | None = Field(default=None, max_length=32)
    description: str | None = None

    @model_validator(mode="after")
    def require_update(self) -> "TicketUpdate":
        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        return self


class TicketRead(BaseModel):
    """Ticket representation."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    request_id: UUID
    ticket_number: str
    status: str
    priority: str | None
    description: str | None
    created_at: datetime
    updated_at: datetime


class TicketRegistrationRead(BaseModel):
    """Ticket registration result, including whether it already existed."""

    ticket: TicketRead
    duplicate: bool


class TaskCreate(BaseModel):
    """Create a task with a caller-provided duplicate-protection key."""

    model_config = ConfigDict(str_strip_whitespace=True)

    idempotency_key: str = Field(min_length=1, max_length=512)
    description: str = Field(min_length=1)
    assignee: str | None = Field(default=None, max_length=320)


class TaskUpdate(BaseModel):
    """Update task execution state or assignment."""

    model_config = ConfigDict(str_strip_whitespace=True)

    status: TaskStatus | None = None
    assignee: str | None = Field(default=None, max_length=320)
    description: str | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def require_update(self) -> "TaskUpdate":
        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        if "status" in self.model_fields_set and self.status is None:
            raise ValueError("status cannot be null")
        if "description" in self.model_fields_set and self.description is None:
            raise ValueError("description cannot be null")
        return self


class TaskRead(BaseModel):
    """Operational task representation."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    ticket_id: UUID
    idempotency_key: str | None
    description: str
    status: str
    assignee: str | None
    due_at: datetime | None
    created_at: datetime
    updated_at: datetime


class TicketHistoryRead(BaseModel):
    """Ticket lifecycle history."""

    id: UUID
    event_type: str
    actor_type: str
    payload: dict[str, Any]
    occurred_at: datetime
