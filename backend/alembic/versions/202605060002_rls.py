"""enable row-level security per agency

Revision ID: 202605060002
Revises: 202605060001
Create Date: 2026-05-06
"""
from __future__ import annotations

from alembic import op


revision = "202605060002"
down_revision = "202605060001"
branch_labels = None
depends_on = None


_AGENCY_TABLES = (
    "users",
    "inventories",
    "inventory_versions",
    "flights",
    "charter_flights",
    "cabin_mappings",
    "audit_log",
    "api_keys",
    "webhooks",
    "cosia_offsets",
)


def upgrade() -> None:
    # Each agency-scoped table: enable RLS and add a policy that lets
    # the row through only when its agency_id matches the per-session
    # `app.current_agency` setting issued by deps.get_current_principal.
    for t in _AGENCY_TABLES:
        op.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {t} FORCE ROW LEVEL SECURITY")
        if t == "inventory_versions":
            # version rows are reached via the inventory; constrain on
            # the parent's agency_id by joining at policy check time.
            op.execute(
                """
                CREATE POLICY agency_isolation ON inventory_versions
                USING (
                    inventory_id IN (
                        SELECT id FROM inventories
                        WHERE agency_id::text = current_setting('app.current_agency', true)
                    )
                )
                """
            )
        elif t == "flights" or t == "charter_flights" or t == "cosia_offsets":
            op.execute(
                f"""
                CREATE POLICY agency_isolation ON {t}
                USING (
                    inventory_id IN (
                        SELECT id FROM inventories
                        WHERE agency_id::text = current_setting('app.current_agency', true)
                    )
                )
                """
            )
        else:
            op.execute(
                f"""
                CREATE POLICY agency_isolation ON {t}
                USING (agency_id::text = current_setting('app.current_agency', true))
                """
            )


def downgrade() -> None:
    for t in _AGENCY_TABLES:
        op.execute(f"DROP POLICY IF EXISTS agency_isolation ON {t}")
        op.execute(f"ALTER TABLE {t} DISABLE ROW LEVEL SECURITY")
