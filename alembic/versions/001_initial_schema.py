"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-12-07 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """Применить миграцию (создать таблицы)"""

    # Таблица пользователей
    op.create_table('users',
                    sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
                    sa.Column('username', sa.String(50), nullable=False, unique=True),
                    sa.Column('email', sa.String(100), nullable=False, unique=True),
                    sa.Column('password_hash', sa.String(64), nullable=False),
                    sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'))
                    )

    # Таблица маршрутов
    op.create_table('routes',
                    sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
                    sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('city', sa.String(100), nullable=False),
                    sa.Column('title', sa.String(200), nullable=False),
                    sa.Column('short_description', sa.Text()),
                    sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP')),
                    sa.Column('updated_at', sa.TIMESTAMP(),
                              server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'))
                    )

    # Таблица точек маршрута
    op.create_table('route_points',
                    sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
                    sa.Column('route_id', sa.Integer(), sa.ForeignKey('routes.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('order_number', sa.Integer(), nullable=False),
                    sa.Column('name', sa.String(200), nullable=False),
                    sa.Column('description', sa.Text())
                    )

    # Таблица медиа
    op.create_table('point_media',
                    sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
                    sa.Column('point_id', sa.Integer(), sa.ForeignKey('route_points.id', ondelete='CASCADE'),
                              nullable=False),
                    sa.Column('media_type', sa.Enum('text', 'image'), nullable=False),
                    sa.Column('content', sa.Text(), nullable=False),
                    sa.Column('order_number', sa.Integer(), nullable=False)
                    )


def downgrade():
    """Откатить миграцию (удалить таблицы)"""
    op.drop_table('point_media')
    op.drop_table('route_points')
    op.drop_table('routes')
    op.drop_table('users')