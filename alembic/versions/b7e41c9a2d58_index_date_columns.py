"""index date columns

Revision ID: b7e41c9a2d58
Revises: 89186036c0ce
Create Date: 2026-12-05

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'b7e41c9a2d58'
down_revision: Union[str, Sequence[str], None] = '89186036c0ce'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TABLES = ('expenses', 'incomes', 'credit_payments', 'debit_payments')


def upgrade() -> None:
    """Upgrade schema."""
    for table in TABLES:
        op.create_index(f'ix_{table}_date', table, ['date'])


def downgrade() -> None:
    """Downgrade schema."""
    for table in TABLES:
        op.drop_index(f'ix_{table}_date', table_name=table)
