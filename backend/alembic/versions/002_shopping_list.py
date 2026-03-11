"""add shopping_list_items table

Revision ID: 002_shopping_list
Revises: 001_initial
Create Date: 2026-03-04 13:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '002_shopping_list'
down_revision: Union[str, None] = '001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # This migration is now a no-op since shopping_list_items is already in base schema
    pass


def downgrade() -> None:
    # This migration is now a no-op since shopping_list_items is already in base schema
    pass
