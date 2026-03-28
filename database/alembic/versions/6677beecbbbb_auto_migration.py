"""Auto migration

Revision ID: 6677beecbbbb
Revises: 
Create Date: 2026-03-28 06:30:31.362124

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '6677beecbbbb'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

currency_enum = postgresql.ENUM('RUB', 'USD', 'EUR', name='currency')
paymentstatus_enum = postgresql.ENUM('PENDING', 'SUCCEEDED', 'FAILED', name='paymentstatus')

def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('outbox',
    sa.Column('event_type', sa.String(), nullable=False),
    sa.Column('payload', sa.String(), nullable=False),
    sa.Column('processed_at', sa.String(), nullable=True),
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.String(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_outbox_id'), 'outbox', ['id'], unique=False)
    op.create_table('payments',
    sa.Column('amount', sa.Integer(), nullable=False),
    sa.Column('currency', currency_enum, nullable=False),
    sa.Column('status', paymentstatus_enum, nullable=False),
    sa.Column('processed_at', sa.String(), nullable=True),
    sa.Column('description', sa.String(), nullable=True),
    sa.Column('additional_info', postgresql.JSON(astext_type=sa.Text()), nullable=True),
    sa.Column('idempotency_key', sa.String(), nullable=False),
    sa.Column('webhook_url', sa.String(), nullable=True),
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.String(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('idempotency_key')
    )
    op.create_index('idx_payments_idempotency_key', 'payments', ['idempotency_key'], unique=True)
    op.create_index(op.f('ix_payments_id'), 'payments', ['id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_payments_id'), table_name='payments')
    op.drop_index('idx_payments_idempotency_key', table_name='payments')
    op.drop_table('payments')
    op.drop_index(op.f('ix_outbox_id'), table_name='outbox')
    op.drop_table('outbox')
    currency_enum.drop(op.get_bind(), checkfirst=True)
    paymentstatus_enum.drop(op.get_bind(), checkfirst=True)
