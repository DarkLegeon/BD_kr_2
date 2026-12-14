"""add_avatar_to_users

Revision ID: 003
Revises: 002
Create Date: 2026-12-14 15:29:09.119402

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, Sequence[str], None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    """Добавление колонки avatar в таблицу users"""
    op.add_column(
        'users',
        sa.Column('avatar', sa.String(255), nullable=True, server_default=None)
    )


def downgrade():
    """Удаление колонки avatar из таблицы users"""
    op.drop_column('users', 'avatar')
