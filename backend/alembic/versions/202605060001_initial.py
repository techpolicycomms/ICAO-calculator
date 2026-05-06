"""initial schema

Revision ID: 202605060001
Revises:
Create Date: 2026-05-06
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID

revision = "202605060001"
down_revision = None
branch_labels = None
depends_on = None


def _ts(*cols: sa.Column) -> tuple[sa.Column, ...]:
    return (
        *cols,
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )


def upgrade() -> None:
    op.create_table(
        "agencies",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("name", sa.String(200), nullable=False, unique=True),
            sa.Column("un_entity_code", sa.String(20)),
            sa.Column("baseline_year", sa.Integer),
            sa.Column("data_residency", sa.String(2), server_default="EU"),
            sa.Column("retention_years", sa.Integer, server_default="10"),
        ),
    )
    op.create_table(
        "users",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("agency_id", UUID(as_uuid=True), sa.ForeignKey("agencies.id", ondelete="CASCADE"), index=True, nullable=False),
            sa.Column("email", sa.String(254), nullable=False, unique=True, index=True),
            sa.Column("role", sa.String(20), server_default="focal_point"),
            sa.Column("sso_provider", sa.String(40)),
            sa.Column("password_hash", sa.String(200)),
            sa.Column("is_active", sa.Boolean, server_default=sa.true()),
        ),
    )
    op.create_table(
        "inventories",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("agency_id", UUID(as_uuid=True), sa.ForeignKey("agencies.id", ondelete="CASCADE"), index=True, nullable=False),
            sa.Column("reporting_period", sa.String(20), nullable=False),
            sa.Column("status", sa.String(20), server_default="draft"),
            sa.Column("icec_version", sa.String(10), server_default="6.0"),
            sa.Column("created_by", UUID(as_uuid=True)),
            sa.Column("note", sa.Text),
        ),
    )
    op.create_table(
        "inventory_versions",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("inventory_id", UUID(as_uuid=True), sa.ForeignKey("inventories.id", ondelete="CASCADE"), index=True, nullable=False),
            sa.Column("version_number", sa.Integer, nullable=False),
            sa.Column("snapshot", JSONB, nullable=False),
            sa.Column("created_by", UUID(as_uuid=True)),
            sa.Column("note", sa.Text),
        ),
    )
    op.create_table(
        "flights",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("inventory_id", UUID(as_uuid=True), sa.ForeignKey("inventories.id", ondelete="CASCADE"), index=True, nullable=False),
            sa.Column("row_number", sa.Integer, nullable=False),
            sa.Column("origin", sa.String(3), nullable=False),
            sa.Column("destination", sa.String(3), nullable=False),
            sa.Column("raw_cabin", sa.String(2)),
            sa.Column("mapped_cabin", sa.String(1)),
            sa.Column("passengers", sa.Integer, server_default="1"),
            sa.Column("distance_km", sa.Float),
            sa.Column("co2_kg", sa.Float),
            sa.Column("co2_low_kg", sa.Float),
            sa.Column("co2_high_kg", sa.Float),
            sa.Column("icec_version", sa.String(10)),
            sa.Column("warnings", JSONB),
            sa.Column("errors", JSONB),
        ),
    )
    op.create_table(
        "charter_flights",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("inventory_id", UUID(as_uuid=True), sa.ForeignKey("inventories.id", ondelete="CASCADE"), index=True, nullable=False),
            sa.Column("mode", sa.String(20), nullable=False),
            sa.Column("aircraft_code", sa.String(4)),
            sa.Column("origin", sa.String(3)),
            sa.Column("destination", sa.String(3)),
            sa.Column("load_factor", sa.Float),
            sa.Column("fuel_kg", sa.Float),
            sa.Column("fuel_type", sa.String(20)),
            sa.Column("co2_kg", sa.Float),
            sa.Column("notes", JSONB),
        ),
    )
    op.create_table(
        "cabin_mappings",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("agency_id", UUID(as_uuid=True), sa.ForeignKey("agencies.id", ondelete="CASCADE"), index=True, nullable=False),
            sa.Column("raw_letter", sa.String(2), nullable=False),
            sa.Column("mapped_class", sa.String(1), nullable=False),
            sa.Column("note", sa.Text),
        ),
        sa.UniqueConstraint("agency_id", "raw_letter", name="uq_cabin_agency_letter"),
    )
    op.create_table(
        "audit_log",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("agency_id", UUID(as_uuid=True), sa.ForeignKey("agencies.id", ondelete="CASCADE"), index=True, nullable=False),
            sa.Column("user_id", UUID(as_uuid=True)),
            sa.Column("action", sa.String(60), nullable=False),
            sa.Column("entity_type", sa.String(40), nullable=False),
            sa.Column("entity_id", sa.String(60)),
            sa.Column("before", JSONB),
            sa.Column("after", JSONB),
            sa.Column("ip", sa.String(45)),
            sa.Column("ua", sa.String(400)),
        ),
    )
    op.create_table(
        "api_keys",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("agency_id", UUID(as_uuid=True), sa.ForeignKey("agencies.id", ondelete="CASCADE"), index=True, nullable=False),
            sa.Column("name", sa.String(100), nullable=False),
            sa.Column("scope", sa.String(40), server_default="read"),
            sa.Column("hashed_key", sa.String(128), nullable=False, unique=True, index=True),
            sa.Column("prefix", sa.String(12), index=True),
            sa.Column("last_used_at", sa.DateTime(timezone=True)),
            sa.Column("expires_at", sa.DateTime(timezone=True)),
        ),
    )
    op.create_table(
        "webhooks",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("agency_id", UUID(as_uuid=True), sa.ForeignKey("agencies.id", ondelete="CASCADE"), index=True, nullable=False),
            sa.Column("url", sa.String(2048), nullable=False),
            sa.Column("events", ARRAY(sa.String), server_default="{}"),
            sa.Column("secret", sa.String(128), nullable=False),
            sa.Column("active", sa.Boolean, server_default=sa.true()),
        ),
    )
    op.create_table(
        "cosia_offsets",
        *_ts(
            sa.Column("id", UUID(as_uuid=True), primary_key=True),
            sa.Column("inventory_id", UUID(as_uuid=True), sa.ForeignKey("inventories.id", ondelete="CASCADE"), index=True, nullable=False),
            sa.Column("year", sa.Integer, nullable=False),
            sa.Column("offsets_purchased_t_co2", sa.Float, server_default="0"),
            sa.Column("source", sa.String(120)),
            sa.Column("note", sa.Text),
        ),
    )
    # RLS-friendly setting (the deps layer issues SET LOCAL app.current_agency).
    op.execute("ALTER DATABASE icec SET app.current_agency TO ''")


def downgrade() -> None:
    for t in (
        "cosia_offsets", "webhooks", "api_keys", "audit_log", "cabin_mappings",
        "charter_flights", "flights", "inventory_versions", "inventories", "users", "agencies",
    ):
        op.drop_table(t)
