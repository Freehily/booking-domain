from __future__ import annotations

import os
import sys
from logging.config import fileConfig

from alembic import context
from dotenv import load_dotenv
from sqlalchemy import engine_from_config, pool

import booking_system.models  # noqa: F401
from booking_system import PROJECT_ROOT
from booking_system.models.base import BaseModel

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

load_dotenv()

# --- Alembic config and logging ---
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = BaseModel.metadata


def _get_url():
    """
    Choose the DB URL in this priority:
    1) TEST_DATABASE_URL (pytest)
    2) DATABASE_URL      (dev/prod)
    3) Build from PG_*   (.env with discrete fields)
    4) alembic.ini       (last resort; may be 'driver://...')
    """
    url = os.getenv("TEST_DATABASE_URL")
    if url:
        return url

    url = os.getenv("DATABASE_URL")
    if url:
        return url

    host = os.getenv("PG_HOST")
    port = os.getenv("PG_PORT", "5432")
    user = os.getenv("PG_USER")
    pwd = os.getenv("PG_PASSWORD")
    db = os.getenv("PG_DATABASE")
    if all([host, user, pwd, db]):
        return f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db}?sslmode=require"

    # LAST resort: whatever alembic.ini has (often a placeholder)
    return context.config.get_main_option("sqlalchemy.url")


def include_object(object, name, type_, reflected, compare_to):
    # Skip PostGIS / Tiger / Topology extension objects
    if type_ == "table":
        schema = getattr(object, "schema", None) or "public"
        if schema in ("tiger", "tiger_data", "topology"):
            return False
        # common extension tables that sometimes live in public
        extension_public = {
            "spatial_ref_sys",
            "geometry_columns",
            "geography_columns",
            "raster_columns",
            "raster_overviews",
            "addrfeat",
        }
        if name in extension_public:
            return False
        # Be conservative: don't autogenerate DROPs for tables we don't model
        # (reflected=True means it exists in DB; compare_to=None means not in metadata)
        if reflected and compare_to is None:
            return False
    return True


def run_migrations_offline():
    url = _get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
        literal_binds=True,
        include_object=include_object,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    url = _get_url()
    print("ALEMBIC URL (env.py):", url)
    # sanity guard so we never accidentally use the placeholder
    if not url or url.startswith("driver://"):
        raise RuntimeError(
            f"Invalid sqlalchemy.url resolved by env.py: {url!r}. "
            "Set TEST_DATABASE_URL or DATABASE_URL (or PG_*)."
        )

    config = context.config
    config.set_main_option("sqlalchemy.url", url)

    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
            include_object=include_object,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
