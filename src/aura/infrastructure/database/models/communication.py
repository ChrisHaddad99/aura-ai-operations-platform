"""Communication and attachment persistence models."""

from datetime import datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from aura.infrastructure.database.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from aura.infrastructure.database.models.request import Request


class Communication(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """An inbound or outbound message; message bodies remain in PostgreSQL for traceability."""

    __tablename__ = "communications"
    __table_args__ = (
        UniqueConstraint("account_key", "external_id", name="uq_communications_account_external"),
        Index("ix_communications_request_id", "request_id"),
    )

    request_id: Mapped[UUID | None] = mapped_column(ForeignKey("requests.id", ondelete="SET NULL"))
    direction: Mapped[str] = mapped_column(String(16), nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False, server_default="email")
    account_key: Mapped[str | None] = mapped_column(String(320))
    external_id: Mapped[str | None] = mapped_column(String(512))
    sender: Mapped[str | None] = mapped_column(String(512))
    recipients: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    subject: Mapped[str | None] = mapped_column(String(998))
    body: Mapped[str | None] = mapped_column(Text)
    occurred_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    communication_metadata: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict
    )

    request: Mapped["Request | None"] = relationship(back_populates="communications")
    attachments: Mapped[list["Attachment"]] = relationship(back_populates="communication")


class Attachment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """File metadata with content stored in persistent file storage, not in the database."""

    __tablename__ = "attachments"
    __table_args__ = (
        Index("ix_attachments_communication_id", "communication_id"),
        Index("ix_attachments_checksum", "checksum"),
    )

    communication_id: Mapped[UUID] = mapped_column(
        ForeignKey("communications.id", ondelete="RESTRICT"), nullable=False
    )
    filename: Mapped[str] = mapped_column(String(512), nullable=False)
    content_type: Mapped[str | None] = mapped_column(String(255))
    storage_key: Mapped[str] = mapped_column(String(1024), nullable=False, unique=True)
    checksum: Mapped[str | None] = mapped_column(String(128))
    size_bytes: Mapped[int | None] = mapped_column(BigInteger)

    communication: Mapped["Communication"] = relationship(back_populates="attachments")
