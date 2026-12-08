"""Ticket and operational task persistence models."""

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from aura.infrastructure.database.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from aura.infrastructure.database.models.request import Request


class Ticket(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A tracked service issue generated from a customer request."""

    __tablename__ = "tickets"
    __table_args__ = (
        UniqueConstraint("request_id", name="uq_tickets_request_id"),
        UniqueConstraint("ticket_number", name="uq_tickets_ticket_number"),
        Index("ix_tickets_status_created_at", "status", "created_at"),
    )

    request_id: Mapped[UUID] = mapped_column(
        ForeignKey("requests.id", ondelete="RESTRICT"), nullable=False
    )
    ticket_number: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, server_default="open")
    priority: Mapped[str | None] = mapped_column(String(32))
    description: Mapped[str | None] = mapped_column(Text)

    request: Mapped["Request"] = relationship(back_populates="ticket")
    tasks: Mapped[list["TicketTask"]] = relationship(back_populates="ticket")


class TicketTask(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """An operational action associated with a ticket."""

    __tablename__ = "tasks"
    __table_args__ = (
        Index("ix_tasks_ticket_id_status", "ticket_id", "status"),
        UniqueConstraint("idempotency_key", name="uq_tasks_idempotency_key"),
    )

    ticket_id: Mapped[UUID] = mapped_column(
        ForeignKey("tickets.id", ondelete="RESTRICT"), nullable=False
    )
    idempotency_key: Mapped[str | None] = mapped_column(String(512))
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, server_default="pending")
    assignee: Mapped[str | None] = mapped_column(String(320))
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    ticket: Mapped["Ticket"] = relationship(back_populates="tasks")
