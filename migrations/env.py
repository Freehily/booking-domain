import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

import booking_system.models  # noqa: F401  (import side effects register all models)
from booking_system.models.base import BaseModel

# Alembic Config
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def include_object(object, name, type_, reflected, compare_to):
    # Skip extension schemas entirely
    schema = getattr(object, "schema", None)
    if schema in {"tiger", "tiger_data", "topology", "pg_catalog", "information_schema"}:
        return False

    # Skip extension-owned tables in public
    if type_ == "table" and name in {
        # PostGIS system tables/views commonly in public
        "spatial_ref_sys",
        "geography_columns",
        "geometry_columns",
        "raster_columns",
        "raster_overviews",
        # if your image dumped tiger tables into public for some reason:
        "addrfeat",
        "edges",
        "county_lookup",
        "state_lookup",
        "state",
        "zip_lookup",
        "direction_lookup",
        "loader_variables",
        "pagc_gaz",
    }:
        return False

    return True


# Always prefer DATABASE_URL if set
def get_url() -> str:
    env = os.getenv("DATABASE_URL")
    if env:
        return env
    # fallback to alembic.ini only if env not provided
    return config.get_main_option("sqlalchemy.url")


target_metadata = BaseModel.metadata


def run_migrations_offline():
    url = get_url()
    print(f"ALEMBIC URL (offline): {url}")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
        compare_server_default=True,
        dialect_opts={"paramstyle": "named"},
        include_object=include_object,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    url = get_url()
    print(f"ALEMBIC URL (online):  {url}")
    connectable = create_engine(url, poolclass=pool.NullPool, future=True)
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
