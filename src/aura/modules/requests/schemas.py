"""Request API schemas."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

RequestStatus = Literal[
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


class RequestCreate(BaseModel):
    """New request identity and available customer-provided details."""

    model_config = ConfigDict(str_strip_whitespace=True)

    source: str = Field(default="email", min_length=1, max_length=32)
    source_account: str = Field(min_length=1, max_length=320)
    source_external_id: str = Field(min_length=1, max_length=512)
    customer_id: UUID | None = None
    category: str | None = Field(default=None, max_length=100)
    priority: str | None = Field(default=None, max_length=32)
    description: str | None = None
    extracted_data: dict[str, Any] = Field(default_factory=dict)


class RequestUpdate(BaseModel):
    """Mutable request classification and operational details."""

    model_config = ConfigDict(str_strip_whitespace=True)

    customer_id: UUID | None = None
    category: str | None = Field(default=None, max_length=100)
    priority: str | None = Field(default=None, max_length=32)
    description: str | None = None
    extracted_data: dict[str, Any] | None = None

    @model_validator(mode="after")
    def require_update(self) -> "RequestUpdate":
        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        return self


class RequestStatusUpdate(BaseModel):
    """Requested request lifecycle transition."""

    status: RequestStatus


class RequestRead(BaseModel):
    """Request representation."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    customer_id: UUID | None
    source: str
    source_account: str | None
    source_external_id: str | None
    category: str | None
    priority: str | None
    description: str | None
    status: str
    extracted_data: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class RequestRegistrationRead(BaseModel):
    """Request registration result, including whether it already existed."""

    request: RequestRead
    duplicate: bool
