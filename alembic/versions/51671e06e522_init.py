"""init

Revision ID: 51671e06e522
Revises: c0691d95736b
Create Date: 2025-12-31 19:13:56.777266

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '51671e06e522'
down_revision: Union[str, Sequence[str], None] = 'c0691d95736b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
