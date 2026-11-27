"""create crm_customers, crm_customer_contacts, crm_interactions, crm_opportunities, crm_contracts

Revision ID: 20261004_crm_init
Revises: 873e4d6b173b

این فایل **به‌صورت خودکار** از ``Base.metadata`` تولید شده است
(``python -m tools.generate_migration``). ستون‌ها، قیدها، ایندکس‌ها،
کامنت‌ها و نوع‌های enum دقیقاً با مدل‌های ORM منطبق‌اند؛ بنابراین drift بین
مدل و اسکیما ساختاراً ناممکن است.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "20261004_crm_init"
down_revision: str | None = "873e4d6b173b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


#: PostgreSQL enum types used by the CRM tables (members must match the ORM).
ENUM_TYPES: dict[str, tuple[str, ...]] = {
    "crm_customer_type_enum": (
        "INDIVIDUAL",
        "CORPORATE",
        "GOVERNMENTAL",
    ),
    "crm_customer_tier_enum": (
        "BRONZE",
        "SILVER",
        "GOLD",
        "PLATINUM",
    ),
    "crm_customer_status_enum": (
        "ACTIVE",
        "INACTIVE",
        "BLOCKED",
    ),
    "crm_interaction_type_enum": (
        "CALL",
        "MEETING",
        "EMAIL",
        "SUPPORT_TICKET",
        "SITE_VISIT",
    ),
    "crm_opportunity_stage_enum": (
        "LEAD",
        "PROSPECT",
        "PROPOSAL",
        "NEGOTIATION",
        "WON",
        "LOST",
    ),
    "crm_contract_status_enum": (
        "DRAFT",
        "ACTIVE",
        "EXPIRED",
        "TERMINATED",
    ),
}


def upgrade() -> None:
    """create crm_customers, crm_customer_contacts, crm_interactions, crm_opportunities, crm_contracts"""
    crm_customer_type_enum_type = postgresql.ENUM(
        "INDIVIDUAL",
        "CORPORATE",
        "GOVERNMENTAL",
        name="crm_customer_type_enum",
        create_type=True,
    )
    crm_customer_type_enum_type.create(op.get_bind(), checkfirst=True)
    crm_customer_tier_enum_type = postgresql.ENUM(
        "BRONZE",
        "SILVER",
        "GOLD",
        "PLATINUM",
        name="crm_customer_tier_enum",
        create_type=True,
    )
    crm_customer_tier_enum_type.create(op.get_bind(), checkfirst=True)
    crm_customer_status_enum_type = postgresql.ENUM(
        "ACTIVE",
        "INACTIVE",
        "BLOCKED",
        name="crm_customer_status_enum",
        create_type=True,
    )
    crm_customer_status_enum_type.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "crm_customers",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.String(length=50),
            name="customer_code",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=255),
            name="name",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=255),
            name="company_name",
        ),
        sa.Column(
            postgresql.ENUM(
                "INDIVIDUAL",
                "CORPORATE",
                "GOVERNMENTAL",
                name="crm_customer_type_enum",
                create_type=False,
            ),
            name="customer_type",
            nullable=False,
        ),
        sa.Column(
            postgresql.ENUM(
                "BRONZE",
                "SILVER",
                "GOLD",
                "PLATINUM",
                name="crm_customer_tier_enum",
                create_type=False,
            ),
            name="tier",
            nullable=False,
        ),
        sa.Column(
            postgresql.ENUM(
                "ACTIVE",
                "INACTIVE",
                "BLOCKED",
                name="crm_customer_status_enum",
                create_type=False,
            ),
            name="status",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=50),
            name="national_id",
        ),
        sa.Column(
            sa.String(length=32),
            name="economic_code",
        ),
        sa.Column(
            sa.String(length=50),
            name="registration_number",
        ),
        sa.Column(
            sa.String(length=50),
            name="phone",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=32),
            name="mobile",
        ),
        sa.Column(
            sa.String(length=128),
            name="email",
        ),
        sa.Column(
            sa.String(length=128),
            name="website",
        ),
        sa.Column(
            sa.String(length=20),
            name="postal_code",
        ),
        sa.Column(
            sa.Text(),
            name="address",
        ),
        sa.Column(
            sa.String(length=64),
            name="city",
        ),
        sa.Column(
            sa.String(length=64),
            name="province",
        ),
        sa.Column(
            sa.Numeric(precision=18, scale=2),
            name="credit_limit",
            nullable=False,
        ),
        sa.Column(
            sa.Numeric(precision=18, scale=2),
            name="current_balance",
            nullable=False,
        ),
        sa.Column(
            sa.Text(),
            name="notes",
        ),
        sa.Column(
            sa.DateTime(timezone=True),
            name="created_at",
            nullable=False,
            comment="Record creation timestamp (UTC)",
        ),
        sa.Column(
            sa.DateTime(timezone=True),
            name="updated_at",
            nullable=False,
            comment="Record last update timestamp (UTC)",
        ),
        sa.Column(
            sa.String(length=100),
            name="created_by",
            comment="Audit user ID of creator",
        ),
        sa.Column(
            sa.String(length=100),
            name="updated_by",
            comment="Audit user ID of modifier",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
            comment="Record operational state flag",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_deleted",
            nullable=False,
            comment="Soft-delete audit flag (Hard delete strictly prohibited)",
        ),
    )
    op.create_index(op.f("ix_crm_customers_customer_code"), "crm_customers", ["customer_code"], unique=True)
    op.create_index(op.f("ix_crm_customers_name"), "crm_customers", ["name"])
    op.create_index(op.f("ix_crm_customers_national_id"), "crm_customers", ["national_id"], unique=True)
    op.create_index(op.f("ix_crm_customers_search"), "crm_customers", ["customer_code", "name", "national_id"])
    op.create_table(
        "crm_customer_contacts",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.Integer(),
            sa.ForeignKey("crm_customers.id", ondelete="CASCADE"),
            name="customer_id",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=200),
            name="name",
        ),
        sa.Column(
            sa.String(length=100),
            name="first_name",
        ),
        sa.Column(
            sa.String(length=100),
            name="last_name",
        ),
        sa.Column(
            sa.String(length=100),
            name="role",
        ),
        sa.Column(
            sa.String(length=100),
            name="email",
        ),
        sa.Column(
            sa.String(length=50),
            name="phone",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_primary",
            nullable=False,
        ),
        sa.Column(
            sa.DateTime(timezone=True),
            name="created_at",
            nullable=False,
            comment="Record creation timestamp (UTC)",
        ),
        sa.Column(
            sa.DateTime(timezone=True),
            name="updated_at",
            nullable=False,
            comment="Record last update timestamp (UTC)",
        ),
        sa.Column(
            sa.String(length=100),
            name="created_by",
            comment="Audit user ID of creator",
        ),
        sa.Column(
            sa.String(length=100),
            name="updated_by",
            comment="Audit user ID of modifier",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
            comment="Record operational state flag",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_deleted",
            nullable=False,
            comment="Soft-delete audit flag (Hard delete strictly prohibited)",
        ),
    )
    op.create_index(op.f("ix_crm_customer_contacts_customer_id"), "crm_customer_contacts", ["customer_id"])
    crm_interaction_type_enum_type = postgresql.ENUM(
        "CALL",
        "MEETING",
        "EMAIL",
        "SUPPORT_TICKET",
        "SITE_VISIT",
        name="crm_interaction_type_enum",
        create_type=True,
    )
    crm_interaction_type_enum_type.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "crm_interactions",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.Integer(),
            sa.ForeignKey("crm_customers.id", ondelete="CASCADE"),
            name="customer_id",
            nullable=False,
        ),
        sa.Column(
            postgresql.ENUM(
                "CALL",
                "MEETING",
                "EMAIL",
                "SUPPORT_TICKET",
                "SITE_VISIT",
                name="crm_interaction_type_enum",
                create_type=False,
            ),
            name="interaction_type",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=255),
            name="subject",
            nullable=False,
        ),
        sa.Column(
            sa.DateTime(),
            name="interaction_date",
            nullable=False,
        ),
        sa.Column(
            sa.Text(),
            name="description",
        ),
        sa.Column(
            sa.Date(),
            name="follow_up_date",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_completed",
            nullable=False,
        ),
        sa.Column(
            sa.Text(),
            name="notes",
        ),
        sa.Column(
            sa.DateTime(timezone=True),
            name="created_at",
            nullable=False,
            comment="Record creation timestamp (UTC)",
        ),
        sa.Column(
            sa.DateTime(timezone=True),
            name="updated_at",
            nullable=False,
            comment="Record last update timestamp (UTC)",
        ),
        sa.Column(
            sa.String(length=100),
            name="created_by",
            comment="Audit user ID of creator",
        ),
        sa.Column(
            sa.String(length=100),
            name="updated_by",
            comment="Audit user ID of modifier",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
            comment="Record operational state flag",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_deleted",
            nullable=False,
            comment="Soft-delete audit flag (Hard delete strictly prohibited)",
        ),
    )
    op.create_index(op.f("ix_crm_interactions_customer_id"), "crm_interactions", ["customer_id"])
    crm_opportunity_stage_enum_type = postgresql.ENUM(
        "LEAD",
        "PROSPECT",
        "PROPOSAL",
        "NEGOTIATION",
        "WON",
        "LOST",
        name="crm_opportunity_stage_enum",
        create_type=True,
    )
    crm_opportunity_stage_enum_type.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "crm_opportunities",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.Integer(),
            sa.ForeignKey("crm_customers.id", ondelete="CASCADE"),
            name="customer_id",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=255),
            name="title",
            nullable=False,
        ),
        sa.Column(
            postgresql.ENUM(
                "LEAD",
                "PROSPECT",
                "PROPOSAL",
                "NEGOTIATION",
                "WON",
                "LOST",
                name="crm_opportunity_stage_enum",
                create_type=False,
            ),
            name="stage",
            nullable=False,
        ),
        sa.Column(
            sa.Numeric(precision=18, scale=2),
            name="estimated_amount",
            nullable=False,
        ),
        sa.Column(
            sa.Integer(),
            name="probability",
            nullable=False,
        ),
        sa.Column(
            sa.Date(),
            name="expected_closing_date",
        ),
        sa.Column(
            sa.Text(),
            name="notes",
        ),
        sa.Column(
            sa.DateTime(timezone=True),
            name="created_at",
            nullable=False,
            comment="Record creation timestamp (UTC)",
        ),
        sa.Column(
            sa.DateTime(timezone=True),
            name="updated_at",
            nullable=False,
            comment="Record last update timestamp (UTC)",
        ),
        sa.Column(
            sa.String(length=100),
            name="created_by",
            comment="Audit user ID of creator",
        ),
        sa.Column(
            sa.String(length=100),
            name="updated_by",
            comment="Audit user ID of modifier",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
            comment="Record operational state flag",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_deleted",
            nullable=False,
            comment="Soft-delete audit flag (Hard delete strictly prohibited)",
        ),
    )
    op.create_index(op.f("ix_crm_opportunities_customer_id"), "crm_opportunities", ["customer_id"])
    crm_contract_status_enum_type = postgresql.ENUM(
        "DRAFT",
        "ACTIVE",
        "EXPIRED",
        "TERMINATED",
        name="crm_contract_status_enum",
        create_type=True,
    )
    crm_contract_status_enum_type.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "crm_contracts",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.Integer(),
            sa.ForeignKey("crm_customers.id", ondelete="CASCADE"),
            name="customer_id",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=64),
            name="contract_number",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=255),
            name="title",
            nullable=False,
        ),
        sa.Column(
            sa.Numeric(precision=18, scale=2),
            name="total_value",
            nullable=False,
        ),
        sa.Column(
            sa.Date(),
            name="start_date",
            nullable=False,
        ),
        sa.Column(
            sa.Date(),
            name="end_date",
        ),
        sa.Column(
            postgresql.ENUM(
                "DRAFT",
                "ACTIVE",
                "EXPIRED",
                "TERMINATED",
                name="crm_contract_status_enum",
                create_type=False,
            ),
            name="status",
            nullable=False,
        ),
        sa.Column(
            sa.Text(),
            name="terms_and_conditions",
        ),
        sa.Column(
            sa.DateTime(timezone=True),
            name="created_at",
            nullable=False,
            comment="Record creation timestamp (UTC)",
        ),
        sa.Column(
            sa.DateTime(timezone=True),
            name="updated_at",
            nullable=False,
            comment="Record last update timestamp (UTC)",
        ),
        sa.Column(
            sa.String(length=100),
            name="created_by",
            comment="Audit user ID of creator",
        ),
        sa.Column(
            sa.String(length=100),
            name="updated_by",
            comment="Audit user ID of modifier",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
            comment="Record operational state flag",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_deleted",
            nullable=False,
            comment="Soft-delete audit flag (Hard delete strictly prohibited)",
        ),
    )
    op.create_index(op.f("ix_crm_contracts_contract_number"), "crm_contracts", ["contract_number"], unique=True)
    op.create_index(op.f("ix_crm_contracts_customer_id"), "crm_contracts", ["customer_id"])


def downgrade() -> None:

    """برگشت به وضعیت قبل."""
    op.drop_table("crm_contracts")
    op.drop_table("crm_opportunities")
    op.drop_table("crm_interactions")
    op.drop_table("crm_customer_contacts")
    op.drop_table("crm_customers")
    for _type_name in ENUM_TYPES:
        op.execute(f"DROP TYPE IF EXISTS {_type_name}")

