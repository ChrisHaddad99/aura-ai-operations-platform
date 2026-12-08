"""Add idempotency keys to operational tasks.

Revision ID: 20261208_0003
Revises: 20261208_0002
Create Date: 2026-12-08
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261208_0003"
down_revision: str | None = "20261208_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("tasks", sa.Column("idempotency_key", sa.String(length=512), nullable=True))
    op.create_unique_constraint("uq_tasks_idempotency_key", "tasks", ["idempotency_key"])


def downgrade() -> None:
    op.drop_constraint("uq_tasks_idempotency_key", "tasks", type_="unique")
    op.drop_column("tasks", "idempotency_key")
