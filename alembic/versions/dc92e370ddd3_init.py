"""init

Revision ID: dc92e370ddd3
Revises: 51671e06e522
Create Date: 2025-12-31 19:15:42.054176

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'dc92e370ddd3'
down_revision: Union[str, Sequence[str], None] = '51671e06e522'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
