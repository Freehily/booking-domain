import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

import booking_system.models  # noqa: F401 ensures models are imported/registered
from booking_system.models.base import BaseModel

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = BaseModel.metadata

# tables you actually own (adjust if you add more)
APP_TABLE_PREFIXES = (
    "app_",  # app_user, app_role, etc.
    "business",  # business, business_unit, business_unit_room, ...
    "booking",  # booking, booking_status, ...
    "user_",  # user_profile, user_contact, user_address
    "employee",
    "pet",
    "unit_",
)

EXTENSION_SCHEMAS = {"tiger", "tiger_data", "topology", "pg_catalog", "information_schema"}

# optional: known extension-owned tables that sometimes bleed into public
EXTENSION_TABLES_PUBLIC = {
    "spatial_ref_sys",
    "geography_columns",
    "geometry_columns",
    "raster_columns",
    "raster_overviews",
    "addrfeat",
    "edges",
    "county_lookup",
    "state_lookup",
    "state",
    "zip_lookup",
    "direction_lookup",
    "loader_variables",
    "pagc_gaz",
    "zip_lookup_base",
    "zip_lookup_all",
    "pagc_rules",
    "place",
    "loader_platform",
    "zip_state",
    "street_type_lookup",
    "zip_state_loc",
    "addr",
    "geocode_settings",
    "tabblock20",
    "tabblock",
    "countysub_lookup",
    "layer",
    "cousub",
    "geocode_settings_default",
    "place_lookup",
    "zcta5",
    "loader_lookuptables",
    "bg",
    "tract",
    "faces",
    "secondary_unit_lookup",
    "topology",
    "county",
    "pagc_lex",
    "featnames",
}


def include_name(name: str, type_: str, parent_names):
    """Allow-list table/index names. Anything else: ignored."""
    if type_ == "table":
        # keep only your app tables
        return name.startswith(APP_TABLE_PREFIXES)
    if type_ == "index":
        # allow index if its parent table is allowed
        tbl = parent_names.get("table_name")
        return bool(tbl and tbl.startswith(APP_TABLE_PREFIXES))
    # sequences, schemas, etc.: default allow
    return True


def include_object(obj, name, type_, reflected, compare_to):
    """Extra guardrails to ignore extension schemas and unknown reflected tables."""
    schema = getattr(obj, "schema", None)

    # Never touch extension schemas
    if schema in EXTENSION_SCHEMAS:
        return False

    # Ignore known extension-owned tables that (sometimes) live in public
    if type_ == "table" and name in EXTENSION_TABLES_PUBLIC:
        return False

    # If Alembic reflected a table that isn't in our metadata, don't try to drop it
    if reflected and type_ == "table" and name not in target_metadata.tables:
        return False

    return True


def process_revision_directives(context, revision, directives):
    """Strip any drop ops that slip through (safety net)."""
    if getattr(context.config.cmd_opts, "autogenerate", False):
        script = directives[0]
        from alembic.operations.ops import DropIndexOp, DropTableOp

        def keep(op):
            if isinstance(op, (DropTableOp, DropIndexOp)):
                # never drop stuff we didn't create (not in metadata or not prefixed)
                name = getattr(op, "table_name", None) or getattr(op, "index_name", "")
                if not name:
                    return False
                if not name.startswith(APP_TABLE_PREFIXES):
                    return False
                # also if table isn’t in metadata, don't drop it
                if isinstance(op, DropTableOp) and name not in target_metadata.tables:
                    return False
            return True

        script.upgrade_ops.ops = [op for op in script.upgrade_ops.ops if keep(op)]
        for downgrade in script.downgrade_ops_list:
            downgrade.ops = [op for op in downgrade.ops if keep(op)]


def get_url() -> str:
    return os.getenv("DATABASE_URL") or config.get_main_option("sqlalchemy.url")


def run_migrations_offline():
    url = get_url()
    print(f"ALEMBIC URL (offline): {url}")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        include_schemas=True,
        include_name=include_name,
        include_object=include_object,
        literal_binds=True,
        compare_type=True,
        compare_server_default=True,
        dialect_opts={"paramstyle": "named"},
        process_revision_directives=process_revision_directives,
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
            include_schemas=True,
            include_name=include_name,
            include_object=include_object,
            compare_type=True,
            compare_server_default=True,
            process_revision_directives=process_revision_directives,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
