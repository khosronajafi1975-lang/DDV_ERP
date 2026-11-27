"""convert crm and cargo ids to uuid

Revision ID: 3adf79e03efc
Revises: 49e3fd052d54
Create Date: 2026-11-17 08:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "3adf79e03efc"
down_revision: Union[str, None] = "49e3fd052d54"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(sa.text("DELETE FROM crm_customers"))
    op.execute(sa.text("DELETE FROM dg05_cargo_goods"))

    foreign_keys = (
        ("fk_crm_customer_contacts_customer_id_crm_customers", "crm_customer_contacts", "CASCADE"),
        ("fk_crm_interactions_customer_id_crm_customers", "crm_interactions", "CASCADE"),
        ("fk_crm_opportunities_customer_id_crm_customers", "crm_opportunities", "CASCADE"),
        ("fk_crm_contracts_customer_id_crm_customers", "crm_contracts", "CASCADE"),
        ("fk_inquiry_cases_customer_id_crm_customers", "inquiry_cases", "SET NULL"),
        ("fk_dg01_shipment_cases_customer_id_crm_customers", "dg01_shipment_cases", "SET NULL"),
    )
    for name, table_name, _ondelete in foreign_keys:
        op.drop_constraint(name, table_name, type_="foreignkey")

    for table_name, _name, _ondelete in (
        ("inquiry_cases", "", ""),
        ("dg01_shipment_cases", "", ""),
    ):
        op.execute(sa.text(f"ALTER TABLE {table_name} ALTER COLUMN customer_id TYPE uuid USING NULL::uuid"))

    tables = (
        "crm_customers",
        "crm_customer_contacts",
        "crm_interactions",
        "crm_opportunities",
        "crm_contracts",
        "dg05_cargo_goods",
    )
    for table_name in tables:
        op.execute(sa.text(f"ALTER TABLE {table_name} ALTER COLUMN id DROP DEFAULT"))
        op.execute(sa.text(f"DROP SEQUENCE IF EXISTS {table_name}_id_seq"))
        op.execute(sa.text(f"ALTER TABLE {table_name} ALTER COLUMN id TYPE uuid USING NULL::uuid"))

    for table_name in (
        "crm_customer_contacts",
        "crm_interactions",
        "crm_opportunities",
        "crm_contracts",
    ):
        op.execute(sa.text(f"ALTER TABLE {table_name} ALTER COLUMN customer_id TYPE uuid USING NULL::uuid"))

    for name, table_name, ondelete in foreign_keys:
        op.create_foreign_key(
            name,
            table_name,
            "crm_customers",
            ["customer_id"],
            ["id"],
            ondelete=ondelete,
        )


def downgrade() -> None:
    op.execute(sa.text("DELETE FROM crm_customers"))
    op.execute(sa.text("DELETE FROM dg05_cargo_goods"))

    foreign_keys = (
        ("fk_crm_customer_contacts_customer_id_crm_customers", "crm_customer_contacts", "CASCADE"),
        ("fk_crm_interactions_customer_id_crm_customers", "crm_interactions", "CASCADE"),
        ("fk_crm_opportunities_customer_id_crm_customers", "crm_opportunities", "CASCADE"),
        ("fk_crm_contracts_customer_id_crm_customers", "crm_contracts", "CASCADE"),
        ("fk_inquiry_cases_customer_id_crm_customers", "inquiry_cases", "SET NULL"),
        ("fk_dg01_shipment_cases_customer_id_crm_customers", "dg01_shipment_cases", "SET NULL"),
    )
    for name, table_name, _ondelete in foreign_keys:
        op.drop_constraint(name, table_name, type_="foreignkey")

    for table_name in (
        "inquiry_cases",
        "dg01_shipment_cases",
        "crm_customer_contacts",
        "crm_interactions",
        "crm_opportunities",
        "crm_contracts",
    ):
        op.execute(sa.text(f"ALTER TABLE {table_name} ALTER COLUMN customer_id TYPE integer USING NULL"))

    tables = (
        "dg05_cargo_goods",
        "crm_contracts",
        "crm_opportunities",
        "crm_interactions",
        "crm_customer_contacts",
        "crm_customers",
    )
    for table_name in tables:
        op.execute(sa.text(f"ALTER TABLE {table_name} ALTER COLUMN id TYPE integer USING NULL"))
        op.execute(sa.text(f"CREATE SEQUENCE {table_name}_id_seq"))
        op.execute(sa.text(f"ALTER SEQUENCE {table_name}_id_seq OWNED BY {table_name}.id"))
        op.execute(
            sa.text(
                f"ALTER TABLE {table_name} ALTER COLUMN id SET DEFAULT nextval('{table_name}_id_seq')"
            )
        )

    for name, table_name, ondelete in foreign_keys:
        op.create_foreign_key(
            name,
            table_name,
            "crm_customers",
            ["customer_id"],
            ["id"],
            ondelete=ondelete,
        )
