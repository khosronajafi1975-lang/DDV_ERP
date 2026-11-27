"""create masterdata.countries, masterdata.hs_codes, masterdata.md_companies, masterdata.md_currencies, masterdata.md_document_sequences, masterdata.md_document_templates, masterdata.md_incoterms, masterdata.md_units, masterdata.locations, masterdata.branches

Revision ID: 873e4d6b173b
Revises: None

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
revision: str = "873e4d6b173b"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """create masterdata.countries, masterdata.hs_codes, masterdata.md_companies, masterdata.md_currencies, masterdata.md_document_sequences, masterdata.md_document_templates, masterdata.md_incoterms, masterdata.md_units, masterdata.locations, masterdata.branches"""
    op.execute("CREATE SCHEMA IF NOT EXISTS masterdata")
    op.create_table(
        "countries",
        sa.Column(
            sa.UUID(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.String(length=2),
            name="iso_code_2",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=3),
            name="iso_code_3",
        ),
        sa.Column(
            sa.String(length=3),
            name="iso_numeric",
        ),
        sa.Column(
            sa.String(length=150),
            name="name_fa",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=150),
            name="name_en",
        ),
        sa.Column(
            sa.String(length=10),
            name="phone_code",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_sanctioned",
            nullable=False,
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
        ),
        sa.Column(
            sa.DateTime(),
            name="created_at",
            nullable=False,
        ),
        sa.Column(
            sa.DateTime(),
            name="updated_at",
            nullable=False,
        ),
        schema="masterdata",
    )
    op.create_index(op.f("ix_countries_iso_code_2"), "countries", ["iso_code_2"], unique=True, schema="masterdata")
    op.create_index(op.f("ix_countries_iso_code_3"), "countries", ["iso_code_3"], unique=True, schema="masterdata")
    op.create_index(op.f("ix_countries_name_fa"), "countries", ["name_fa"], schema="masterdata")
    op.create_table(
        "hs_codes",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.String(length=20),
            name="code",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=500),
            name="description_en",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=500),
            name="description_fa",
        ),
        sa.Column(
            sa.Integer(),
            sa.ForeignKey("masterdata.hs_codes.id", ondelete=None),
            name="parent_id",
        ),
        schema="masterdata",
    )
    op.create_index(op.f("ix_hs_codes_code"), "hs_codes", ["code"], unique=True, schema="masterdata")
    op.create_index(op.f("ix_hs_codes_parent_id"), "hs_codes", ["parent_id"], schema="masterdata")
    op.create_table(
        "md_companies",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.String(length=20),
            name="code",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=200),
            name="name_en",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=200),
            name="name_local",
        ),
        sa.Column(
            sa.String(length=50),
            name="tax_id",
        ),
        sa.Column(
            sa.String(length=50),
            name="registration_no",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_group_parent",
            nullable=False,
        ),
        sa.Column(
            sa.Integer(),
            sa.ForeignKey("masterdata.md_companies.id", ondelete=None),
            name="parent_id",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
        ),
        schema="masterdata",
    )
    op.create_index(op.f("ix_md_companies_code"), "md_companies", ["code"], unique=True, schema="masterdata")
    op.create_index(op.f("ix_md_companies_parent_id"), "md_companies", ["parent_id"], schema="masterdata")
    op.create_table(
        "md_currencies",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.String(length=3),
            name="code",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=50),
            name="name",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=10),
            name="symbol",
        ),
        sa.Column(
            sa.Integer(),
            name="decimal_places",
            nullable=False,
        ),
        sa.Column(
            sa.Boolean(),
            name="is_base",
            nullable=False,
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
        ),
        schema="masterdata",
    )
    op.create_index(op.f("ix_md_currencies_code"), "md_currencies", ["code"], unique=True, schema="masterdata")
    op.create_table(
        "md_document_sequences",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.String(length=50),
            name="document_type",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=10),
            name="prefix",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=10),
            name="suffix",
            nullable=False,
        ),
        sa.Column(
            sa.Integer(),
            name="padding",
            nullable=False,
        ),
        sa.Column(
            sa.Integer(),
            name="current_value",
            nullable=False,
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
        ),
        schema="masterdata",
    )
    op.create_index(
        op.f("ix_md_document_sequences_document_type"),
        "md_document_sequences",
        ["document_type"],
        unique=True,
        schema="masterdata",
    )
    op.create_table(
        "md_document_templates",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.String(length=50),
            name="code",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=100),
            name="name",
            nullable=False,
        ),
        sa.Column(
            sa.Text(),
            name="content_html",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=10),
            name="version",
            nullable=False,
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
        ),
        schema="masterdata",
    )
    op.create_index(
        op.f("ix_md_document_templates_code"), "md_document_templates", ["code"], unique=True, schema="masterdata"
    )
    transport_mode_category_enum_type = postgresql.ENUM(
        "ANY",
        "SEA_WATERWAY",
        name="transport_mode_category_enum",
        create_type=True,
    )
    transport_mode_category_enum_type.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "md_incoterms",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.String(length=3),
            name="code",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=4),
            name="version",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=128),
            name="name_en",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=128),
            name="name_fa",
            nullable=False,
        ),
        sa.Column(
            postgresql.ENUM(
                "ANY",
                "SEA_WATERWAY",
                name="transport_mode_category_enum",
                create_type=False,
            ),
            name="transport_category",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=255),
            name="risk_transfer_point_en",
        ),
        sa.Column(
            sa.String(length=255),
            name="cost_transfer_point_en",
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
        ),
        sa.Column(
            sa.DateTime(),
            name="created_at",
            nullable=False,
        ),
        schema="masterdata",
    )
    op.create_index(op.f("ix_md_incoterms_code"), "md_incoterms", ["code"], unique=True, schema="masterdata")
    unit_type_enum_type = postgresql.ENUM(
        "WEIGHT",
        "VOLUME",
        "QUANTITY",
        "DIMENSION",
        "PACKAGE",
        "CONTAINER",
        name="unit_type_enum",
        create_type=True,
    )
    unit_type_enum_type.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "md_units",
        sa.Column(
            sa.Integer(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.String(length=20),
            name="code",
            nullable=False,
            unique=True,
        ),
        sa.Column(
            sa.String(length=100),
            name="name_fa",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=100),
            name="name_en",
        ),
        sa.Column(
            postgresql.ENUM(
                "WEIGHT",
                "VOLUME",
                "QUANTITY",
                "DIMENSION",
                "PACKAGE",
                "CONTAINER",
                name="unit_type_enum",
                create_type=False,
            ),
            name="unit_type",
            nullable=False,
        ),
        sa.Column(
            sa.Float(),
            name="base_conversion_rate",
            nullable=False,
        ),
        sa.Column(
            sa.Boolean(),
            name="is_active",
            nullable=False,
        ),
        schema="masterdata",
    )
    location_type_enum_type = postgresql.ENUM(
        "COUNTRY",
        "PROVINCE",
        "CITY",
        "PORT",
        "AIRPORT",
        "BORDER",
        "CUSTOMS",
        "WAREHOUSE",
        "TERMINAL",
        "OTHER",
        name="location_type_enum",
        create_type=True,
    )
    location_type_enum_type.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "locations",
        sa.Column(
            sa.UUID(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.UUID(),
            sa.ForeignKey("masterdata.countries.id", ondelete=None),
            name="country_id",
            nullable=False,
        ),
        sa.Column(
            sa.UUID(),
            sa.ForeignKey("masterdata.locations.id", ondelete=None),
            name="parent_location_id",
        ),
        sa.Column(
            sa.String(length=30),
            name="code",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=150),
            name="name_fa",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=150),
            name="name_en",
        ),
        sa.Column(
            postgresql.ENUM(
                "COUNTRY",
                "PROVINCE",
                "CITY",
                "PORT",
                "AIRPORT",
                "BORDER",
                "CUSTOMS",
                "WAREHOUSE",
                "TERMINAL",
                "OTHER",
                name="location_type_enum",
                create_type=False,
            ),
            name="location_type",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=10),
            name="unlocode",
        ),
        sa.Column(
            sa.Numeric(precision=10, scale=6),
            name="latitude",
        ),
        sa.Column(
            sa.Numeric(precision=10, scale=6),
            name="longitude",
        ),
        schema="masterdata",
    )
    op.create_index(op.f("ix_locations_code"), "locations", ["code"], unique=True, schema="masterdata")
    op.create_index(op.f("ix_locations_country_id"), "locations", ["country_id"], schema="masterdata")
    op.create_index(op.f("ix_locations_location_type"), "locations", ["location_type"], schema="masterdata")
    op.create_index(op.f("ix_locations_name_fa"), "locations", ["name_fa"], schema="masterdata")
    op.create_index(op.f("ix_locations_parent_location_id"), "locations", ["parent_location_id"], schema="masterdata")
    op.create_index(op.f("ix_locations_unlocode"), "locations", ["unlocode"], unique=True, schema="masterdata")
    op.create_table(
        "branches",
        sa.Column(
            sa.UUID(),
            name="id",
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            sa.String(length=30),
            name="code",
            nullable=False,
        ),
        sa.Column(
            sa.String(length=150),
            name="name",
            nullable=False,
        ),
        sa.Column(
            sa.UUID(),
            sa.ForeignKey("masterdata.locations.id", ondelete=None),
            name="location_id",
        ),
        sa.Column(
            sa.String(length=30),
            name="phone",
        ),
        sa.Column(
            sa.String(length=120),
            name="email",
        ),
        sa.Column(
            sa.Text(),
            name="address",
        ),
        schema="masterdata",
    )
    op.create_index(op.f("ix_branches_code"), "branches", ["code"], unique=True, schema="masterdata")
    op.create_index(op.f("ix_branches_location_id"), "branches", ["location_id"], schema="masterdata")
    op.create_index(op.f("ix_branches_name"), "branches", ["name"], schema="masterdata")


def downgrade() -> None:
    """برگشت به وضعیت قبل."""
    op.drop_table("branches", schema="masterdata")
    op.drop_table("locations", schema="masterdata")
    op.drop_table("md_units", schema="masterdata")
    op.drop_table("md_incoterms", schema="masterdata")
    op.drop_table("md_document_templates", schema="masterdata")
    op.drop_table("md_document_sequences", schema="masterdata")
    op.drop_table("md_currencies", schema="masterdata")
    op.drop_table("md_companies", schema="masterdata")
    op.drop_table("hs_codes", schema="masterdata")
    op.drop_table("countries", schema="masterdata")
    for _type_name in (
        "location_type_enum",
        "unit_type_enum",
        "transport_mode_category_enum",
    ):
        op.execute(f"DROP TYPE IF EXISTS {_type_name}")
    op.execute("DROP SCHEMA IF EXISTS masterdata CASCADE")
