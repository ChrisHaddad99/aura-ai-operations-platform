"""Customer persistence model."""

from typing import TYPE_CHECKING, Any

from sqlalchemy import Index, String, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from aura.infrastructure.database.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from aura.infrastructure.database.models.request import Request


class Customer(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A customer or business that contacts AURA."""

    __tablename__ = "customers"
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(320), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(50))
    company: Mapped[str | None] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(32), nullable=False, server_default="active")
    contact_metadata: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )

    requests: Mapped[list["Request"]] = relationship(back_populates="customer")


Index("uq_customers_email_lower", func.lower(Customer.email), unique=True)
