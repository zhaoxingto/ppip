"""add products table

Revision ID: f5fcefe6fd6d
Revises: e4caa52dd44f
Create Date: 2025-12-14 11:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "f5fcefe6fd6d"
down_revision: Union[str, Sequence[str], None] = "e4caa52dd44f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "products",
        sa.Column("product_id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("size", sa.String(length=64), nullable=True),
        sa.Column("spec", sa.String(length=128), nullable=True),
        sa.Column("color", sa.String(length=64), nullable=True),
        sa.Column("cover_board", sa.String(length=128), nullable=True),
        sa.Column("trim", sa.String(length=128), nullable=True),
        sa.Column("lock_hole", sa.String(length=128), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=True),
        sa.Column("quantity", sa.Numeric(12, 2), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.tenant_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("product_id"),
        sa.UniqueConstraint("tenant_id", "name", "spec", "color", name="uq_products_tenant_name_spec_color"),
    )


def downgrade() -> None:
    op.drop_table("products")
