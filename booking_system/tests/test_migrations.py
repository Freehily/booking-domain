"""
These tests validate that the connected database matches the schema we expect.
They use the app's configured DATABASE_URL (from booking_system.db).

- If Alembic is installed and configured, we'll try to `upgrade head` first.
- Then we assert that key tables and enums exist.
"""

import importlib

import sqlalchemy as sa
from sqlalchemy import text

from booking_system.db import DATABASE_URL


def _maybe_run_alembic_upgrade():
    """Best-effort Alembic upgrade. If Alembic isn't installed/configured, carry on."""
    try:
        alembic = importlib.import_module("alembic")
        from alembic import command
        from alembic.config import Config
        cfg = Config("alembic.ini")  # assumes file at project root
        cfg.set_main_option("sqlalchemy.url", DATABASE_URL)
        command.upgrade(cfg, "head")
    except Exception:
        # Intentionally swallow errors here; the rest of the tests will still
        # validate whatever schema exists and fail with clear messages if needed.
        pass


def test_schema_and_enums_present():
    _maybe_run_alembic_upgrade()

    engine = sa.create_engine(DATABASE_URL, future=True)
    with engine.connect() as conn:
        # Sanity: can query
        assert conn.execute(text("SELECT 1")).scalar() == 1

        # --- Tables we expect to exist ---
        expected_tables = {
            "user", "business", "business_unit",
            "pet", "availability", "booking"
        }
        existing = {
            r[0]
            for r in conn.execute(text("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
            """))
        }
        missing = expected_tables - existing
        assert not missing, f"Missing tables: {sorted(missing)}"

        # --- Enums we expect to exist and contain labels ---
        rows = conn.execute(text("""
            SELECT t.typname, e.enumlabel
            FROM pg_type t
            JOIN pg_enum e ON t.oid = e.enumtypid
            WHERE t.typname IN ('user_role_enum','booking_status_enum')
            ORDER BY t.typname, e.enumsortorder
        """)).all()

        enums = {}
        for typname, label in rows:
            enums.setdefault(typname, set()).add(label)

        assert "user_role_enum" in enums, "user_role_enum type missing"
        assert enums["user_role_enum"] >= {"consumer", "admin", "employee", "owner"}

        assert "booking_status_enum" in enums, "booking_status_enum type missing"
        assert enums["booking_status_enum"] >= {"pending", "confirmed", "cancelled"}
