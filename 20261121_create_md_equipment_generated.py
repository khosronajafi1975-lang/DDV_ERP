"""create masterdata.md_equipment_categories, masterdata.md_equipment_types, masterdata.md_equipment_edi_codes

Revision ID: 20261121_create_md_equipment
Revises: c105683a35f1

این فایل **به‌صورت خودکار** از ``Base.metadata`` تولید شده است
(``python -m tools.generate_migration``). ستون‌ها، قیدها، ایندکس‌ها،
کامنت‌ها و نوع‌های enum دقیقاً با مدل‌های ORM منطبق‌اند؛ بنابراین drift بین
مدل و اسکیما ساختاراً ناممکن است.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '20261121_create_md_equipment'
down_revision: Union[str, None] = 'c105683a35f1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """create masterdata.md_equipment_categories, masterdata.md_equipment_types, masterdata.md_equipment_edi_codes"""
    op.execute("CREATE SCHEMA IF NOT EXISTS masterdata")
    op.create_table(
        'md_equipment_categories',
sa.Column(
            sa.Integer(),
            name='id',
            primary_key=True,
            nullable=False,
        ),
sa.Column(
            sa.String(length=50),
            name='code',
            nullable=False,
        ),
sa.Column(
            sa.String(length=200),
            name='name_fa',
            nullable=False,
        ),
sa.Column(
            sa.String(length=200),
            name='name_en',
        ),
sa.Column(
            sa.String(length=500),
            name='description',
        ),
sa.Column(
            sa.Boolean(),
            name='is_active',
            nullable=False,
        ),
sa.Column(
            sa.Integer(),
            name='display_order',
            nullable=False,
        ),
sa.Column(
            sa.DateTime(timezone=True),
            name='created_at',
            nullable=False,
        ),
sa.Column(
            sa.DateTime(timezone=True),
            name='updated_at',
        ),
sa.Column(
            sa.Integer(),
            name='created_by',
        ),
sa.Column(
            sa.Integer(),
            name='updated_by',
        ),
        schema='masterdata',
    )
    op.create_index(op.f('ix_md_equipment_categories_code'), 'md_equipment_categories', ['code'], unique=True, schema='masterdata')
    op.create_table(
        'md_equipment_types',
sa.Column(
            sa.String(length=50),
            name='category_code',
            nullable=False,
        ),
sa.Column(
            sa.String(length=8),
            name='item_type',
            nullable=False,
        ),
sa.Column(
            sa.Integer(),
            name='id',
            primary_key=True,
            nullable=False,
        ),
sa.Column(
            sa.String(length=50),
            name='code',
            nullable=False,
        ),
sa.Column(
            sa.String(length=200),
            name='name_fa',
            nullable=False,
        ),
sa.Column(
            sa.String(length=200),
            name='name_en',
        ),
sa.Column(
            sa.String(length=500),
            name='description',
        ),
sa.Column(
            sa.Boolean(),
            name='is_active',
            nullable=False,
        ),
sa.Column(
            sa.Integer(),
            name='display_order',
            nullable=False,
        ),
sa.Column(
            sa.DateTime(timezone=True),
            name='created_at',
            nullable=False,
        ),
sa.Column(
            sa.DateTime(timezone=True),
            name='updated_at',
        ),
sa.Column(
            sa.Integer(),
            name='created_by',
        ),
sa.Column(
            sa.Integer(),
            name='updated_by',
        ),
        schema='masterdata',
    )
    op.create_index(op.f('ix_md_equipment_types_category_code'), 'md_equipment_types', ['category_code'], schema='masterdata')
    op.create_index(op.f('ix_md_equipment_types_code'), 'md_equipment_types', ['code'], unique=True, schema='masterdata')
    op.create_table(
        'md_equipment_edi_codes',
sa.Column(
            sa.Integer(),
            name='id',
            primary_key=True,
            nullable=False,
        ),
sa.Column(
            sa.String(length=8),
            name='code',
            nullable=False,
        ),
sa.Column(
            sa.String(length=120),
            name='name_en',
            nullable=False,
        ),
sa.Column(
            sa.Boolean(),
            name='is_active',
            nullable=False,
        ),
        schema='masterdata',
    )
    op.create_index(op.f('ix_md_equipment_edi_codes_code'), 'md_equipment_edi_codes', ['code'], unique=True, schema='masterdata')


def downgrade() -> None:
    """برگشت به وضعیت قبل."""
    op.drop_table('md_equipment_edi_codes', schema='masterdata')
    op.drop_table('md_equipment_types', schema='masterdata')
    op.drop_table('md_equipment_categories', schema='masterdata')
