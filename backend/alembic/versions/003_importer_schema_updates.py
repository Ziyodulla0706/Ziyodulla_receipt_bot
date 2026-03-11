"""importer schema updates

Revision ID: 003_importer_schema_updates
Revises: 002_shopping_list
Create Date: 2026-03-04 15:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '003_importer_schema_updates'
down_revision: Union[str, None] = '002_shopping_list'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # These are already in base schema, so this is a no-op
    pass


def downgrade() -> None:
    # These are already in base schema, so this is a no-op
    pass
