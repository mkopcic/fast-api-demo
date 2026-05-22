"""Edit replace id integers in all models to use UUID instead

Revision ID: d98dd8ec85a3
Revises: 9c0a54914c78
Create Date: 2024-07-19 04:08:04.000976

"""
from alembic import op
import sqlalchemy as sa
import sqlmodel.sql.sqltypes

revision = 'd98dd8ec85a3'
down_revision = '9c0a54914c78'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('user', sa.Column('new_id', sa.String(36), nullable=True))
    op.add_column('item', sa.Column('new_id', sa.String(36), nullable=True))
    op.add_column('item', sa.Column('new_owner_id', sa.String(36), nullable=True))

    op.execute('UPDATE `user` SET new_id = UUID()')
    op.execute('UPDATE item SET new_id = UUID()')
    op.execute('UPDATE item SET new_owner_id = (SELECT new_id FROM `user` WHERE `user`.id = item.owner_id)')

    op.alter_column('user', 'new_id', existing_type=sa.String(36), nullable=False)
    op.alter_column('item', 'new_id', existing_type=sa.String(36), nullable=False)

    op.drop_constraint('item_ibfk_1', 'item', type_='foreignkey')
    op.drop_column('item', 'owner_id')
    op.alter_column('item', 'new_owner_id', new_column_name='owner_id', existing_type=sa.String(36), existing_nullable=True)

    op.drop_column('user', 'id')
    op.alter_column('user', 'new_id', new_column_name='id', existing_type=sa.String(36), existing_nullable=False)

    op.drop_column('item', 'id')
    op.alter_column('item', 'new_id', new_column_name='id', existing_type=sa.String(36), existing_nullable=False)

    op.create_primary_key('user_pkey', 'user', ['id'])
    op.create_primary_key('item_pkey', 'item', ['id'])
    op.create_foreign_key('item_owner_id_fkey', 'item', 'user', ['owner_id'], ['id'])


def downgrade():
    pass
