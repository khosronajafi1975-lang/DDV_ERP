"""merge_heads_dg07

Revision ID: c105683a35f1
Revises: 20261118_create_dg07_drivers, 3adf79e03efc
Create Date: 2026-11-19 10:52:31.637694

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c105683a35f1'
down_revision: Union[str, None] = ('20261118_create_dg07_drivers', '3adf79e03efc')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
