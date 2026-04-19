"""add_usercancelled_status

Revision ID: 9a8816ba4408
Revises: 097b030d1370
Create Date: 2026-04-14 05:51:34.770840

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9a8816ba4408'
down_revision: Union[str, Sequence[str], None] = '097b030d1370'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE status ADD VALUE 'USERCANCELLED'")
    """Upgrade schema."""
    


def downgrade() -> None:
    """Downgrade schema."""
    pass
