"""add_user_fields

Revision ID: c71be0ed6491
Revises: a20464e9a521
Create Date: 2025-10-05 20:46:16.698501

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "c71be0ed6491"
down_revision: Union[str, Sequence[str], None] = "a20464e9a521"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


USER_TABLE = "users"
TENANT_TABLE = "tenants"


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        USER_TABLE,
        sa.Column("username", sa.String(length=128), nullable=False, server_default="user"),
    )
    op.add_column(
        USER_TABLE,
        sa.Column("phone", sa.String(length=32), nullable=True),
    )

    op.execute(f"UPDATE {USER_TABLE} SET username = COALESCE(full_name, email) WHERE username = 'user'")

    op.alter_column(USER_TABLE, "username", server_default=None)
    op.drop_column(USER_TABLE, "full_name")


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column(
        USER_TABLE,
        sa.Column("full_name", sa.String(length=128), nullable=True),
    )
    op.execute(f"UPDATE {USER_TABLE} SET full_name = username")
    op.drop_column(USER_TABLE, "phone")
    op.drop_column(USER_TABLE, "username")
