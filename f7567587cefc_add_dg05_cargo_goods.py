"""add_dg05_cargo_goods

Revision ID: f7567587cefc
Revises: b7ae7f993b57
Create Date: 2026-11-08 08:20:33.848679

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f7567587cefc'
down_revision: Union[str, None] = 'b7ae7f993b57'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
