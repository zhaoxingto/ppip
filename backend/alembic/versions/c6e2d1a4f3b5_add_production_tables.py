"""add production order and receipt tables

Revision ID: c6e2d1a4f3b5
Revises: b59c1d9c9f2b
Create Date: 2025-12-20 21:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "c6e2d1a4f3b5"
down_revision: Union[str, Sequence[str], None] = "b59c1d9c9f2b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "production_orders",
        sa.Column("production_id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("wo_number", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("order_numbers", sa.JSON(), nullable=False),
        sa.Column("materials", sa.JSON(), nullable=False),
        sa.Column("total_quantity", sa.Numeric(12, 2), nullable=False),
        sa.Column("customer_summary", sa.String(length=255), nullable=True),
        sa.Column("product_summary", sa.String(length=255), nullable=True),
        sa.Column("analysis", sa.String(length=255), nullable=True),
        sa.Column("personnel_id", sa.String(length=64), nullable=True),
        sa.Column("personnel_name", sa.String(length=128), nullable=True),
        sa.Column("scheduled_start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("scheduled_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("progress", sa.Integer(), nullable=False),
        sa.Column("completed_pieces", sa.Numeric(12, 2), nullable=False),
        sa.Column("last_report_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("progress_note", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.tenant_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("production_id"),
        sa.UniqueConstraint("tenant_id", "wo_number", name="uq_production_orders_tenant_wo_number"),
    )
    op.create_table(
        "production_receipts",
        sa.Column("receipt_id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("production_id", sa.UUID(), nullable=False),
        sa.Column("receipt_number", sa.String(length=64), nullable=False),
        sa.Column("total_quantity", sa.Numeric(12, 2), nullable=False),
        sa.Column("product_summary", sa.String(length=255), nullable=True),
        sa.Column("receipt_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("notes", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["production_id"], ["production_orders.production_id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.tenant_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("receipt_id"),
        sa.UniqueConstraint("tenant_id", "receipt_number", name="uq_production_receipts_tenant_receipt_number"),
    )


def downgrade() -> None:
    op.drop_table("production_receipts")
    op.drop_table("production_orders")
