"""add created_at to favorites

Revision ID: 001_initial
Revises: 000_base_schema
Create Date: 2026-03-04 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '001_initial'
down_revision: Union[str, None] = '000_base_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # This migration is now a no-op since created_at is already in base schema
    pass


def downgrade() -> None:
    # This migration is now a no-op since created_at is already in base schema
    pass
