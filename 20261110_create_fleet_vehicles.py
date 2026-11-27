"""create fleet vehicles table

Revision ID: 20261110_create_fleet_vehicles
Revises: 20261005_create_operational_tables
Create Date: 2026-11-10 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from src.core.identifiers import GUID

# revision identifiers, used by Alembic.
revision = '20261110_create_fleet_vehicles'
down_revision = 'dc3a26d5fc11'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'dg06_fleet_vehicles',
        sa.Column('id', GUID(), nullable=False, comment='Time-ordered primary identifier (UUIDv7)'),
        sa.Column('version', sa.Integer(), nullable=False, server_default='1', comment='Optimistic locking version counter'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_by', sa.String(length=100), nullable=True),
        sa.Column('updated_by', sa.String(length=100), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('plate_number', sa.String(length=32), nullable=False, comment='شماره پلاک / شناسه یکتای ناوگان'),
        sa.Column('vehicle_type', sa.String(length=64), nullable=False, comment='نوع وسیله نقلیه'),
        sa.Column('brand', sa.String(length=64), nullable=False, comment='برند سازنده'),
        sa.Column('model', sa.String(length=64), nullable=False, comment='مدل خودرو'),
        sa.Column('model_year', sa.Integer(), nullable=False, comment='سال ساخت'),
        sa.Column('capacity_tons', sa.Float(), nullable=False, comment='ظرفیت بارگیری به تن'),
        sa.Column('status', sa.String(length=32), nullable=False, server_default='AVAILABLE', comment='وضعیت فعلی'),
        sa.Column('gps_device_id', sa.String(length=64), nullable=True, comment='شناسه دستگاه GPS'),
        sa.Column('notes', sa.Text(), nullable=True, comment='توضیحات تکمیلی'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_dg06_fleet_vehicles')),
        sa.UniqueConstraint('plate_number', name=op.f('uq_dg06_fleet_vehicles_plate_number')),
        sa.UniqueConstraint('gps_device_id', name=op.f('uq_dg06_fleet_vehicles_gps_device_id'))
    )
    op.create_index(op.f('ix_dg06_fleet_vehicles_plate_number'), 'dg06_fleet_vehicles', ['plate_number'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_dg06_fleet_vehicles_plate_number'), table_name='dg06_fleet_vehicles')
    op.drop_table('dg06_fleet_vehicles')
