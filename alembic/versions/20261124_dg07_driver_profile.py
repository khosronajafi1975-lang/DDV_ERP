"""dg07 driver profile fields

Revision ID: 20261124_dg07_driver_profile
Revises: 20261123_dg07_passport_fleet
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "20261124_dg07_driver_profile"
down_revision = "20261123_dg07_passport_fleet"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("dg07_drivers", sa.Column("passport_expires_on", sa.String(length=16), nullable=True))
    op.add_column("dg07_drivers", sa.Column("intl_license_number", sa.String(length=64), nullable=True))
    op.add_column("dg07_drivers", sa.Column("intl_license_expires_on", sa.String(length=16), nullable=True))
    op.add_column("dg07_drivers", sa.Column("coverage", sa.String(length=16), nullable=False, server_default="تحت پوشش"))
    op.add_column("dg07_drivers", sa.Column("coverage_company", sa.String(length=200), nullable=True))
    op.add_column("dg07_drivers", sa.Column("is_owner", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("dg07_drivers", sa.Column("is_vehicle_driver", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("dg07_drivers", sa.Column("permit_smart", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("dg07_drivers", sa.Column("permit_adr", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("dg07_drivers", sa.Column("permit_cpc", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("dg07_drivers", sa.Column("permit_idp", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("dg07_drivers", sa.Column("permit_note", sa.String(length=300), nullable=True))
    op.add_column("dg07_drivers", sa.Column("attachment_title", sa.String(length=200), nullable=True))
    op.add_column("dg07_drivers", sa.Column("attachment_path", sa.String(length=400), nullable=True))
    op.add_column("dg07_drivers", sa.Column("notes", sa.Text(), nullable=True))


def downgrade() -> None:
    for name in (
        "notes", "attachment_path", "attachment_title", "permit_note",
        "permit_idp", "permit_cpc", "permit_adr", "permit_smart",
        "is_vehicle_driver", "is_owner", "coverage_company", "coverage",
        "intl_license_expires_on", "intl_license_number", "passport_expires_on",
    ):
        op.drop_column("dg07_drivers", name)
