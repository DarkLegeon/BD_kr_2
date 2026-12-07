"""add_avatar_to_users

Revision ID: ad168ca784f3
Revises: 001
Create Date: 2026-12-07 14:32:25.392408

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ad168ca784f3'
down_revision: Union[str, Sequence[str], None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.add_column('users', sa.Column('avatar', sa.String(200)))


def downgrade():
    op.drop_column('users', 'avatar')
