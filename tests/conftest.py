from __future__ import annotations

import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config as AlembicConfig
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ALEMBIC_INI = PROJECT_ROOT / "alembic.ini"
MIGRATIONS_DIR = PROJECT_ROOT / "migrations"

TEST_DB_URL = os.getenv("TEST_DATABASE_URL") or os.getenv("DATABASE_URL")
if not TEST_DB_URL:
    raise RuntimeError("Set TEST_DATABASE_URL (recommended) or DATABASE_URL before running tests.")


def _run_alembic_upgrade(url: str) -> None:
    cfg = AlembicConfig(str(ALEMBIC_INI))
    # make paths absolute so pytest’s CWD doesn’t matter
    cfg.set_main_option("script_location", str(MIGRATIONS_DIR))
    cfg.set_main_option("sqlalchemy.url", url)
    command.upgrade(cfg, "head")


@pytest.fixture(scope="session")
def engine():
    engine = create_engine(TEST_DB_URL, future=True)  # type: ignore
    # Ensure extensions exist before migrations (idempotent)
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS citext"))
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS btree_gist"))

    _run_alembic_upgrade(TEST_DB_URL)  # type: ignore

    # sanity: crash fast if tables didn’t appear
    with engine.connect() as conn:
        n = conn.execute(
            text(
                """
            select count(*) from information_schema.tables
            where table_schema = 'public' and table_name in ('business','business_unit')
        """
            )
        ).scalar()
        if n != 2:
            raise RuntimeError(
                "Alembic upgrade ran, but core tables are missing. Check migration logs."
            )
    return engine


@pytest.fixture
def db(engine):
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    conn = engine.connect()
    trans = conn.begin()  # SAVEPOINT-ish: whole test rolls back
    session = Session(bind=conn)
    try:
        yield session
    finally:
        session.close()
        trans.rollback()
        conn.close()
