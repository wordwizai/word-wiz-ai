"""add users.signed_up_at

Revision ID: e5c2d7f9a031
Revises: d4b1a12a7bc9
Create Date: 2026-12-23 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e5c2d7f9a031'
down_revision: Union[str, Sequence[str], None] = 'd4b1a12a7bc9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # No server_default on purpose. MySQL would stamp every existing account
    # with the time of this migration, and guest rows would get a signup date.
    # NULL means a guest, or an account from before signups were dated.
    op.add_column('users', sa.Column('signed_up_at', sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('users', 'signed_up_at')
