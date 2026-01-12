"""add production receipt confirm fields

Revision ID: 4f1a9d3c2b7a
Revises: c6e2d1a4f3b5
Create Date: 2025-12-20 22:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "4f1a9d3c2b7a"
down_revision: Union[str, Sequence[str], None] = "c6e2d1a4f3b5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("production_receipts", sa.Column("status", sa.String(length=32), nullable=False, server_default="pending"))
    op.add_column("production_receipts", sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("production_receipts", sa.Column("confirmed_by", sa.String(length=128), nullable=True))
    op.alter_column("production_receipts", "status", server_default=None)


def downgrade() -> None:
    op.drop_column("production_receipts", "confirmed_by")
    op.drop_column("production_receipts", "confirmed_at")
    op.drop_column("production_receipts", "status")
