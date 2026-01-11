"""add totals and quantities to orders

Revision ID: 0a4f477f4d4a
Revises: f5fcefe6fd6d
Create Date: 2025-12-14 18:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "0a4f477f4d4a"
down_revision: Union[str, Sequence[str], None] = "f5fcefe6fd6d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("orders", sa.Column("work_order", sa.String(length=64), nullable=True))
    op.add_column(
        "orders",
        sa.Column(
            "total_amount",
            sa.Numeric(12, 2),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )
    op.add_column(
        "orders",
        sa.Column(
            "paid_amount",
            sa.Numeric(12, 2),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )
    op.add_column(
        "order_items",
        sa.Column("quantity", sa.Numeric(12, 2), nullable=True),
    )

    op.alter_column("orders", "total_amount", server_default=None)
    op.alter_column("orders", "paid_amount", server_default=None)


def downgrade() -> None:
    op.drop_column("order_items", "quantity")
    op.drop_column("orders", "paid_amount")
    op.drop_column("orders", "total_amount")
    op.drop_column("orders", "work_order")
