"""add user_settings table

Revision ID: 004_user_settings
Revises: 003_importer_schema_updates
Create Date: 2026-03-04 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '004_user_settings'
down_revision: Union[str, None] = '003_importer_schema_updates'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # This is already in base schema, so this is a no-op
    pass


def downgrade() -> None:
    # This is already in base schema, so this is a no-op
    pass
