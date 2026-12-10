"""DG07 active visas text on drivers.

Revision ID: 20261129_dg07_active_visas
Revises: 20261126_dg07_driver_photo
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261129_dg07_active_visas"
down_revision: str | None = "20261126_dg07_driver_photo"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("dg07_drivers", sa.Column("active_visas", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("dg07_drivers", "active_visas")
