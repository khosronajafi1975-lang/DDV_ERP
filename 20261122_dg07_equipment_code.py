from alembic import op
import sqlalchemy as sa

revision = '20261122_dg07_equipment_code'
down_revision = '20261121_create_md_equipment'
branch_labels = None
depends_on = None

def upgrade():
    op.add_column(
        'dg07_drivers',
        sa.Column('equipment_code', sa.String(length=8), nullable=True),
    )

def downgrade():
    op.drop_column('dg07_drivers', 'equipment_code')
