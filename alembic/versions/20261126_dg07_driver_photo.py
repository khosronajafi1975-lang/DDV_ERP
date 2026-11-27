"""dg07 driver portrait path

Revision ID: 20261126_dg07_driver_photo
Revises: 20261124_dg07_driver_profile
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "20261126_dg07_driver_photo"
down_revision = "20261124_dg07_driver_profile"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("dg07_drivers", sa.Column("photo_path", sa.String(length=400), nullable=True))


def downgrade() -> None:
    op.drop_column("dg07_drivers", "photo_path")
