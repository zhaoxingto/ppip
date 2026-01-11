"""add_user_role

Revision ID: 9b57fe54a5f8
Revises: c4ce918aa4d9
Create Date: 2025-10-06 19:37:54.064398

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9b57fe54a5f8'
down_revision: Union[str, Sequence[str], None] = 'c4ce918aa4d9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'users',
        sa.Column(
            'role',
            sa.String(length=32),
            nullable=False,
            server_default='user',
            comment='用户角色',
        ),
    )


def downgrade() -> None:
    op.drop_column('users', 'role')
