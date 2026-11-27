"""create dg07 drivers table

Revision ID: 20261118_create_dg07_drivers
Revises: 20261110_create_fleet_vehicles
"""
from alembic import op
import sqlalchemy as sa
from src.core.identifiers import GUID

revision = "20261118_create_dg07_drivers"
down_revision = "20261110_create_fleet_vehicles"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "dg07_drivers",
        sa.Column("id", GUID(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(length=100), nullable=True),
        sa.Column("updated_by", sa.String(length=100), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("driver_code", sa.String(length=32), nullable=False),
        sa.Column("full_name", sa.String(length=200), nullable=False),
        sa.Column("national_id", sa.String(length=10), nullable=True),
        sa.Column("license_number", sa.String(length=64), nullable=True),
        sa.Column("license_type", sa.String(length=16), nullable=True),
        sa.Column("license_expires_on", sa.String(length=16), nullable=True),
        sa.Column("mobile", sa.String(length=20), nullable=True),
        sa.Column("residence", sa.String(length=120), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="فعال"),
        sa.Column("hired_on", sa.String(length=16), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_dg07_drivers")),
        sa.UniqueConstraint("driver_code", name=op.f("uq_dg07_drivers_driver_code")),
        sa.UniqueConstraint("national_id", name=op.f("uq_dg07_drivers_national_id")),
    )
    op.create_index(op.f("ix_dg07_drivers_driver_code"), "dg07_drivers", ["driver_code"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_dg07_drivers_driver_code"), table_name="dg07_drivers")
    op.drop_table("dg07_drivers")
