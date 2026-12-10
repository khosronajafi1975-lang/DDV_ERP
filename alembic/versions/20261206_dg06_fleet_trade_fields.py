"""ستون‌های فرم DG06 روی جدول موجود dg06_fleet_vehicles.

Revision ID: 20261206_dg06_fleet_trade
Revises: 20261129_dg07_active_visas

سرِ کد در همین درخت است، نه الزاماً revision زندهٔ پایگاه.
فایل 20261203_dg06_trade با والد c105683a35f1 را اجرا نکنید.
"""
from alembic import op
import sqlalchemy as sa

revision = "20261206_dg06_fleet_trade"
down_revision = "20261129_dg07_active_visas"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("dg06_fleet_vehicles", sa.Column("transit_plate_tractor", sa.String(32), nullable=True))
    op.add_column("dg06_fleet_vehicles", sa.Column("transit_plate_trailer", sa.String(32), nullable=True))
    op.add_column(
        "dg06_fleet_vehicles",
        sa.Column("equipment_code", sa.String(8), nullable=True, comment="md_equipment_types.code؛ بدون FK"),
    )
    op.add_column("dg06_fleet_vehicles", sa.Column("vin", sa.String(17), nullable=True))
    op.add_column("dg06_fleet_vehicles", sa.Column("tare_weight_kg", sa.Integer(), nullable=True))
    op.add_column("dg06_fleet_vehicles", sa.Column("gross_weight_kg", sa.Integer(), nullable=True))
    op.add_column("dg06_fleet_vehicles", sa.Column("axle_count", sa.Integer(), nullable=True))
    op.add_column("dg06_fleet_vehicles", sa.Column("wheelbase_mm", sa.Integer(), nullable=True))
    op.add_column("dg06_fleet_vehicles", sa.Column("cargo_length_mm", sa.Integer(), nullable=True))
    op.add_column("dg06_fleet_vehicles", sa.Column("cargo_width_mm", sa.Integer(), nullable=True))
    op.add_column("dg06_fleet_vehicles", sa.Column("cargo_height_mm", sa.Integer(), nullable=True))
    op.add_column(
        "dg06_fleet_vehicles",
        sa.Column("has_temperature_sensor", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_index("ix_dg06_fleet_vehicles_equipment_code", "dg06_fleet_vehicles", ["equipment_code"])
    op.create_unique_constraint("uq_dg06_fleet_vehicles_vin", "dg06_fleet_vehicles", ["vin"])


def downgrade() -> None:
    op.drop_constraint("uq_dg06_fleet_vehicles_vin", "dg06_fleet_vehicles", type_="unique")
    op.drop_index("ix_dg06_fleet_vehicles_equipment_code", table_name="dg06_fleet_vehicles")
    for name in (
        "has_temperature_sensor",
        "cargo_height_mm",
        "cargo_width_mm",
        "cargo_length_mm",
        "wheelbase_mm",
        "axle_count",
        "gross_weight_kg",
        "tare_weight_kg",
        "vin",
        "equipment_code",
        "transit_plate_trailer",
        "transit_plate_tractor",
    ):
        op.drop_column("dg06_fleet_vehicles", name)
