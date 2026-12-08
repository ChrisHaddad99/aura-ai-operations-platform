"""Import all mapped models so SQLAlchemy metadata and Alembic see every table."""

from aura.infrastructure.database.models.base import Base
from aura.infrastructure.database.models.communication import Attachment, Communication
from aura.infrastructure.database.models.customer import Customer
from aura.infrastructure.database.models.operations import AuditEvent, IntegrationEvent, OutboxJob
from aura.infrastructure.database.models.request import Request
from aura.infrastructure.database.models.work_items import Ticket, TicketTask

__all__ = [
    "Attachment",
    "AuditEvent",
    "Base",
    "Communication",
    "Customer",
    "IntegrationEvent",
    "OutboxJob",
    "Request",
    "Ticket",
    "TicketTask",
]
