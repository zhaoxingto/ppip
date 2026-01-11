"""rename products to finished_products and add raw_materials

Revision ID: 5f042d4a9c34
Revises: 0a4f477f4d4a
Create Date: 2025-12-15 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "5f042d4a9c34"
down_revision: Union[str, Sequence[str], None] = "0a4f477f4d4a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Align table name with the FinishedProduct model
    op.rename_table("products", "finished_products")
    op.execute(
        "ALTER TABLE finished_products RENAME CONSTRAINT uq_products_tenant_name_spec_color "
        "TO uq_finished_products_tenant_name_spec_color"
    )

    # Add raw materials support
    op.create_table(
        "raw_materials",
        sa.Column("material_id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=True),
        sa.Column("spec", sa.String(length=128), nullable=True),
        sa.Column("unit", sa.String(length=32), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="ACTIVE"),
        sa.Column("price", sa.Numeric(12, 2), nullable=True),
        sa.Column("quantity", sa.Numeric(12, 2), nullable=True),
        sa.Column("remark", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.tenant_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("material_id"),
        sa.UniqueConstraint("tenant_id", "name", "spec", "unit", name="uq_raw_materials_tenant_name_spec_unit"),
    )
    op.alter_column("raw_materials", "status", server_default=None)


def downgrade() -> None:
    op.drop_table("raw_materials")
    op.execute(
        "ALTER TABLE finished_products RENAME CONSTRAINT uq_finished_products_tenant_name_spec_color "
        "TO uq_products_tenant_name_spec_color"
    )
    op.rename_table("finished_products", "products")
