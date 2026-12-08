"""Customer request persistence model."""

from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import ForeignKey, Index, String, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from aura.infrastructure.database.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from aura.infrastructure.database.models.communication import Communication
    from aura.infrastructure.database.models.customer import Customer
    from aura.infrastructure.database.models.work_items import Ticket


class Request(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A customer service request, including source identity for deduplication."""

    __tablename__ = "requests"
    __table_args__ = (
        UniqueConstraint(
            "source_account", "source_external_id", name="uq_requests_source_external"
        ),
        Index("ix_requests_customer_id", "customer_id"),
        Index("ix_requests_status_created_at", "status", "created_at"),
    )

    customer_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("customers.id", ondelete="SET NULL")
    )
    source: Mapped[str] = mapped_column(String(32), nullable=False, server_default="email")
    source_account: Mapped[str | None] = mapped_column(String(320))
    source_external_id: Mapped[str | None] = mapped_column(String(512))
    category: Mapped[str | None] = mapped_column(String(100))
    priority: Mapped[str | None] = mapped_column(String(32))
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), nullable=False, server_default="new")
    extracted_data: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )

    customer: Mapped["Customer | None"] = relationship(back_populates="requests")
    communications: Mapped[list["Communication"]] = relationship(back_populates="request")
    ticket: Mapped["Ticket | None"] = relationship(back_populates="request", uselist=False)
