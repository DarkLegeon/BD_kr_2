"""add_route_participants_table

Revision ID: 002
Revises: 001
Create Date: 2026-12-12 14:06:42.729377

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '002' # Уникальный ID этой миграции
down_revision: Union[str, Sequence[str], None] = '001' # ID предыдущей миграции (миграция знает какая была до неё)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    """Создание таблицы route_participants"""
    op.create_table('route_participants',
                    sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
                    sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('route_id', sa.Integer(), sa.ForeignKey('routes.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('joined_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP')),
                    sa.Column('comment', sa.Text()),
                    sa.UniqueConstraint('user_id', 'route_id', name='unique_participation')
                    )

    # Индексы
    op.create_index('idx_participants_user', 'route_participants', ['user_id'])
    op.create_index('idx_participants_route', 'route_participants', ['route_id'])


def downgrade():
    """Удаление таблицы route_participants"""
    op.drop_index('idx_participants_route', table_name='route_participants')
    op.drop_index('idx_participants_user', table_name='route_participants')
    op.drop_table('route_participants')
