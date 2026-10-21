# -*- coding: utf-8 -*-
"""create crm tables

Revision ID: 20261004_crm_init
Revises: 873e4d6b173b
Create Date: 2026-10-04 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '20261004_crm_init'
down_revision: Union[str, None] = '873e4d6b173b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. crm_customers table
    op.create_table(
        'crm_customers',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('customer_type', sa.String(length=20), nullable=False, server_default='حقوقی'),
        sa.Column('national_id', sa.String(length=20), nullable=False),
        sa.Column('economic_code', sa.String(length=30), nullable=True),
        sa.Column('registration_number', sa.String(length=50), nullable=True),
        sa.Column('phone', sa.String(length=30), nullable=True),
        sa.Column('mobile', sa.String(length=30), nullable=True),
        sa.Column('email', sa.String(length=120), nullable=True),
        sa.Column('city', sa.String(length=100), nullable=True),
        sa.Column('postal_code', sa.String(length=20), nullable=True),
        sa.Column('address', sa.Text(), nullable=True),
        sa.Column('tier', sa.String(length=20), nullable=False, server_default='B'),
        sa.Column('industry', sa.String(length=100), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=False, server_default='فعال'),
        sa.Column('credit_limit', sa.Numeric(precision=18, scale=2), server_default='0.00', nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code'),
        sa.UniqueConstraint('national_id')
    )
    op.create_index(op.f('ix_crm_customers_id'), 'crm_customers', ['id'], unique=False)
    op.create_index(op.f('ix_crm_customers_code'), 'crm_customers', ['code'], unique=False)
    op.create_index(op.f('ix_crm_customers_name'), 'crm_customers', ['name'], unique=False)
    op.create_index(op.f('ix_crm_customers_national_id'), 'crm_customers', ['national_id'], unique=False)
    op.create_index(op.f('ix_crm_customers_email'), 'crm_customers', ['email'], unique=False)
    op.create_index('ix_crm_customers_search', 'crm_customers', ['name', 'national_id', 'code'], unique=False)

    # 2. crm_customer_contacts table
    op.create_table(
        'crm_customer_contacts',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('customer_id', sa.Integer(), nullable=False),
        sa.Column('full_name', sa.String(length=150), nullable=False),
        sa.Column('job_title', sa.String(length=100), nullable=True),
        sa.Column('phone', sa.String(length=30), nullable=True),
        sa.Column('mobile', sa.String(length=30), nullable=True),
        sa.Column('email', sa.String(length=120), nullable=True),
        sa.Column('is_primary', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['customer_id'], ['crm_customers.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_crm_customer_contacts_customer_id'), 'crm_customer_contacts', ['customer_id'], unique=False)

    # 3. crm_customer_interactions table
    op.create_table(
        'crm_customer_interactions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('customer_id', sa.Integer(), nullable=False),
        sa.Column('interaction_type', sa.String(length=50), nullable=False),
        sa.Column('subject', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('outcome', sa.String(length=200), nullable=True),
        sa.Column('interaction_date', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('next_follow_up', sa.DateTime(), nullable=True),
        sa.Column('recorded_by', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['customer_id'], ['crm_customers.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_crm_customer_interactions_customer_id'), 'crm_customer_interactions', ['customer_id'], unique=False)


def downgrade() -> None:
    op.drop_table('crm_customer_interactions')
    op.drop_table('crm_customer_contacts')
    op.drop_table('crm_customers')
