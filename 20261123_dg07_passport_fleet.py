"""dg07 passport and driver-fleet link

Revision ID: 20261123_dg07_passport_fleet
Revises: 20261122_dg07_equipment_code
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

from src.core.identifiers import GUID

revision = "20261123_dg07_passport_fleet"
down_revision = "20261122_dg07_equipment_code"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("dg07_drivers", sa.Column("passport_no", sa.String(length=20), nullable=True))
    op.create_table(
        "dg07_driver_vehicles",
        sa.Column("id", GUID(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("driver_id", GUID(), nullable=False),
        sa.Column("vehicle_id", GUID(), nullable=False),
        sa.Column("is_primary", sa.Boolean(), nullable=False),
        sa.Column("assigned_from", sa.String(length=16), nullable=True),
        sa.Column("assigned_to", sa.String(length=16), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(length=64), nullable=True),
        sa.Column("updated_by", sa.String(length=64), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(["driver_id"], ["dg07_drivers.id"]),
        sa.ForeignKeyConstraint(["vehicle_id"], ["dg06_fleet_vehicles.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_dg07_driver_vehicles_driver_id", "dg07_driver_vehicles", ["driver_id"])
    op.create_index("ix_dg07_driver_vehicles_vehicle_id", "dg07_driver_vehicles", ["vehicle_id"])


def downgrade() -> None:
    op.drop_index("ix_dg07_driver_vehicles_vehicle_id", table_name="dg07_driver_vehicles")
    op.drop_index("ix_dg07_driver_vehicles_driver_id", table_name="dg07_driver_vehicles")
    op.drop_table("dg07_driver_vehicles")
    op.drop_column("dg07_drivers", "passport_no")
