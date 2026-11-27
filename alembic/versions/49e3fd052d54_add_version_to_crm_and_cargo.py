"""add_version_to_crm_and_cargo

Revision ID: 49e3fd052d54
Revises: 20261110_create_fleet_vehicles
Create Date: 2026-11-17 07:20:23.318909

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '49e3fd052d54'
down_revision: Union[str, None] = '20261110_create_fleet_vehicles'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    tables = (
        "crm_customers",
        "crm_customer_contacts",
        "crm_interactions",
        "crm_opportunities",
        "crm_contracts",
        "dg05_cargo_goods",
    )
    for table_name in tables:
        op.add_column(
            table_name,
            sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        )


def downgrade() -> None:
    tables = (
        "dg05_cargo_goods",
        "crm_contracts",
        "crm_opportunities",
        "crm_interactions",
        "crm_customer_contacts",
        "crm_customers",
    )
    for table_name in tables:
        op.drop_column(table_name, "version")
