# Alembic Migrations

> Keep the database in lockstep with the code. No cowboy SQL. No mystery tables.

This folder holds **versioned schema changes** using [Alembic](https://alembic.sqlalchemy.org/). You’ll use it to create, upgrade, and downgrade PostgreSQL schema in a repeatable, reviewable way.

---

## TL;DR Quickstart

```bash
# 0) One-time deps (Alembic runs sync)
poetry add psycopg2-binary python-dotenv

# 1) Point to a database (local PostGIS or Supabase)
export DATABASE_URL="postgresql+psycopg2://USER:PASS@HOST:PORT/DB?sslmode=require"

# 2) Generate a migration from current models
poetry run alembic revision -m "describe change" --autogenerate

# 3) Open the new file in migrations/versions/* and at the TOP of upgrade():
#    Enable required extensions BEFORE any CREATE TABLE:
#      op.execute("CREATE EXTENSION IF NOT EXISTS citext")
#      op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
#      op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
#    (If the migration references Geometry(...), also ensure `import geoalchemy2` is at the top.)

# 4) Apply it
poetry run alembic upgrade head

# 5) Roll back (if needed)
poetry run alembic downgrade -1
````

---

## What lives here (and why)

* **`env.py`** – Alembic’s entrypoint. It:

  * loads `.env`
  * resolves the DB URL (see “URL priority” below)
  * exposes your models’ `metadata` to autogenerate
  * filters out PostGIS extension tables (so autogenerate doesn’t try to drop them)

* **`versions/`** – One Python file per schema change. Commit them like code.

* **`alembic.ini`** – Default config. We **override the URL in `env.py`**, so this can stay generic.

---

## URL priority (env.py)

`env.py` chooses the DB URL in this order:

1. `TEST_DATABASE_URL` (pytest)
2. `DATABASE_URL` (dev/prod)
3. Build from `PG_*` vars in `.env` (host/user/pass/db)
4. Last resort: whatever’s in `alembic.ini`

If the URL ever looks like `driver://...`, that’s a placeholder. Fix your env vars.

---

## One-time project wiring (already done)

* **Declarative base** with a **naming convention** for stable diffs.
* `env.py` imports `booking_system.models` so your tables **register** with metadata.
* `env.py` passes `compare_type=True` and `compare_server_default=True` so autogenerate picks up type/ default changes.

> Pro tip: never call `Base.metadata.create_all()` in app code. Let Alembic own schema creation.

---

## Postgres extensions we rely on

Enable these at the **top of every migration** that needs them (especially the first one):

```python
op.execute("CREATE EXTENSION IF NOT EXISTS citext")
op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
```

Why:

* `citext` → case-insensitive emails (`CITEXT`)
* `postgis` → `Geometry(Point, 4326)` and spatial indexes
* `btree_gist` → composite GiST constraints later (e.g., “no overlaps per room”)

---

## Autogenerate sanity rules

* Make sure models are imported somewhere on module load:

  ```python
  # booking_system/models/__init__.py
  from booking_system.models.business.business import Business  # noqa
  from booking_system.models.business.business_unit import BusinessUnit  # noqa
  ```
* If a migration references `geoalchemy2.types.Geometry`, add `import geoalchemy2` at the top.
* Idempotent index creation:

  ```python
  op.create_index("idx_business_unit_geom", "business_unit", ["geom"], postgresql_using="gist", if_not_exists=True)
  ```

---

## Ignore extension tables (so autogen doesn’t nuke them)

Add this to `env.py` and pass it to `context.configure(...)` as `include_object=include_object`:

```python
def include_object(object, name, type_, reflected, compare_to):
    if type_ == "table":
        schema = getattr(object, "schema", None) or "public"
        if schema in ("tiger", "tiger_data", "topology"):
            return False
        extension_public = {
            "spatial_ref_sys", "geometry_columns", "geography_columns",
            "raster_columns", "raster_overviews", "addrfeat",
        }
        if name in extension_public:
            return False
        # Be conservative: don't autogenerate DROPs for tables we don't model
        if reflected and compare_to is None:
            return False
    return True
```

This prevents errors like:

> `cannot drop table addrfeat because extension postgis_tiger_geocoder requires it`

---

## When to create a migration

* You **added/removed/renamed** a table/column/index/constraint.
* You changed a column’s **type** or **server default** (e.g., added defaults for non-null policy fields).
* You added a **Postgres feature** (GiST exclusion for bookings, etc.).

When **not** to: pure data seeding (use seed scripts), test fixtures, or transient dev hacks.

---

## Local testing loop (recommended)

1. Start a disposable PostGIS:

```bash
docker run --rm -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=booking_test \
  -p 5433:5432 postgis/postgis:16-3.4
```

2. Point tests at it:

```bash
export TEST_DATABASE_URL="postgresql+psycopg2://postgres:postgres@localhost:5433/booking_test"
```

3. Run tests (our pytest fixture runs Alembic to `head` automatically):

```bash
poetry run pytest -q
```

---

## Common errors (and the fast fix)

* **`Can't load plugin: sqlalchemy.dialects:driver`**
  You’re using the placeholder URL. Set `DATABASE_URL` or `TEST_DATABASE_URL`.

* **`type "citext" does not exist`**
  Create extensions before tables in `upgrade()`.

* **`geoalchemy2 is not defined`**
  Migration references `Geometry(...)` without `import geoalchemy2`.

* **`relation "idx_..." already exists`**
  Use `if_not_exists=True` or drop the stray index once: `DROP INDEX IF EXISTS idx_name;`.

* **`null value violates not-null constraint` on raw SQL inserts**
  Add **server defaults** for non-null columns (we did this for policy fields and `is_active`).

* **`ObjectDeletedError` after cascade deletes in tests**
  Don’t touch ORM instances after delete+commit. Store IDs and re-query.

---

## Naming & style

* Messages like:
  `2025-08-10 add unit_hours + booking exclusion`
  `2025-08-10 server defaults for unit policy`
* One concern per migration. Small and reviewable beats mega-migration drama.
* Never rewrite old migrations after they’re merged. Add a new one.

---

## Smoke checks (copy/paste)

```sql
-- Extensions
select extname from pg_extension where extname in ('postgis','citext','btree_gist');

-- FK + unique constraint
select conname, pg_get_constraintdef(c.oid)
from pg_constraint c
join pg_class t on t.oid = c.conrelid
where t.relname = 'business_unit' and contype in ('f','u');

-- GiST index exists
select indexname, indexdef from pg_indexes where tablename = 'business_unit';
```

---

## CI/CD (minimal)

* On deploy: run `alembic upgrade head` against the target DB.
* For tests in CI: spin Postgres (Docker), run `upgrade head`, then the test suite.

---

## Seeds (separate from migrations)

Keep data seeds in a small CLI (outside models), e.g.:

```bash
poetry run python -m booking_system.cli seed --count 10
```

Migrations change **structure**. Seeders change **data**.

---

## Final note

Boring migrations are a feature. If autogenerate proposes anything weird (dropping extension tables, etc.), **stop and review**. Then fix the migration script or `env.py` filters, and keep the history clean.
