from __future__ import annotations

import click
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from booking_domain.db import get_db_session
from booking_domain.seeders.availability_seed import seed_rooms, seed_weekly_hours
from booking_domain.seeders.booking_seed import seed_demo_bookings
from booking_domain.seeders.business_seed import seed_businesses, seed_demo
from booking_domain.seeders.lookup_seed import seed_booking_statuses
from booking_domain.seeders.people_seed import (
    seed_app_roles,
    seed_app_users,
    seed_employee_roles,
    seed_employees,
    seed_unit_profiles,
)
from booking_domain.seeders.pet_seed import seed_pets


def _ssl_args_for(url: str) -> dict:
    # Supabase needs sslmode=require; local/docker usually not
    return {"sslmode": "require"} if "supabase.co" in url else {}


def _session_from_url(url: str):
    engine = create_engine(url, future=True, connect_args=_ssl_args_for(url))
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return engine, Session


def _redact(url: str) -> str:
    # postgres://user:pass@host -> postgres://user:***@host
    try:
        before, after = url.split("://", 1)
        creds_host = after.split("@", 1)
        if len(creds_host) == 2:
            creds, host = creds_host
            if ":" in creds:
                user, _pw = creds.split(":", 1)
                return f"{before}://{user}:***@{host}"
    except Exception:
        pass
    return url


@click.group()
def cli():
    """Developer utilities for seeding/counting demo data."""


@cli.command("seed-all")
@click.option("--url", envvar="DATABASE_URL", default=None, help="SQLAlchemy DB URL")
@click.option(
    "--demo/--no-demo",
    default=True,
    show_default=True,
    help="Seed demo businesses/units first",
)
def seed_all_cmd(url: str | None, demo: bool):
    """
    Seed businesses/units (demo), then profiles, employees, rooms, hours, bookings, pets.
    Works for Supabase or local depending on --url / DATABASE_URL.
    """

    def _counts(conn):
        return {
            "business": conn.execute(text("select count(*) from business")).scalar(),
            "units": conn.execute(text("select count(*) from business_unit")).scalar(),
            "rooms": conn.execute(
                text("select count(*) from business_unit_room")
            ).scalar(),
            "bookings": conn.execute(text("select count(*) from booking")).scalar(),
            "pets": conn.execute(text("select count(*) from pet")).scalar(),
        }

    if url:
        click.echo(f"Seeding everything → {_redact(url)}")
        engine, Session = _session_from_url(url)
        with engine.connect() as conn:
            click.echo(f"Counts (before) → {_counts(conn)}")

        with Session() as db:
            try:
                # 1) ensure we have something to hang data from
                if demo:
                    seed_demo(db)  # creates 2 demo businesses with units
                else:
                    # or: seed_businesses(db, count=5, units_range=(1,3))
                    pass

                # 2) dependents
                seed_app_roles(db)
                seed_app_users(db)
                seed_booking_statuses(db)
                seed_unit_profiles(db)
                seed_employee_roles(db)
                seed_employees(db)
                seed_rooms(db)
                seed_weekly_hours(db)
                seed_demo_bookings(db)
                seed_pets(db, per_user=1)

                db.commit()
            except Exception:
                db.rollback()
                raise

        with engine.connect() as conn:
            click.echo(f"Counts (after)  → {_counts(conn)}")
    else:
        click.echo(
            "Seeding everything → using get_db_session() (no DATABASE_URL provided)"
        )
        with get_db_session() as db:
            try:
                if demo:
                    seed_demo(db)
                seed_unit_profiles(db)
                seed_employees(db)
                seed_rooms(db)
                seed_weekly_hours(db)
                seed_demo_bookings(db)
                seed_pets(db, per_user=1)
                db.commit()
            except Exception:
                db.rollback()
                raise
        click.echo("Seeded via get_db_session().")


@cli.command("seed")
@click.option("--url", envvar="DATABASE_URL", required=True, help="SQLAlchemy DB URL")
@click.option(
    "--count", type=int, default=5, show_default=True, help="Number of businesses"
)
@click.option("--units-min", "units_min", type=int, default=1, show_default=True)
@click.option("--units-max", "units_max", type=int, default=3, show_default=True)
@click.option("--deterministic/--random", default=False, show_default=True)
def seed_cmd(url: str, count: int, units_min: int, units_max: int, deterministic: bool):
    click.echo(f"Seeding businesses → {_redact(url)}")
    engine, Session = _session_from_url(url)
    with Session() as db:
        res = seed_businesses(
            db,
            count=count,
            units_range=(units_min, units_max),
            deterministic=deterministic,
        )
        db.commit()
        click.echo(
            f"Seeded {len(res)} businesses and {sum(len(u) for _, u in res)} units."
        )


@cli.command("seed-demo")
@click.option("--url", envvar="DATABASE_URL", required=True)
def seed_demo_cmd(url: str):
    click.echo(f"Seeding demo businesses → {_redact(url)}")
    engine, Session = _session_from_url(url)
    with Session() as db:
        res = seed_demo(db)
        db.commit()
        click.echo(
            f"Demo seeded: {len(res)} businesses, {sum(len(u) for _, u in res)} units."
        )


@cli.command("count")
@click.option("--url", envvar="DATABASE_URL", required=True)
def count_cmd(url: str):
    engine, _ = _session_from_url(url)
    with engine.connect() as conn:
        b = conn.execute(text("select count(*) from business")).scalar()
        u = conn.execute(text("select count(*) from business_unit")).scalar()
        click.echo(f"business={b}, business_unit={u}")


@cli.command("nuke")
@click.option("--url", envvar="DATABASE_URL", required=True)
@click.option("--i-am-sure", is_flag=True, help="Required to actually delete data.")
def nuke_cmd(url: str, i_am_sure: bool):
    if not i_am_sure:
        click.echo("Pass --i-am-sure to proceed.")
        return
    engine, _ = _session_from_url(url)
    with engine.begin() as conn:
        conn.execute(text("truncate table booking restart identity cascade"))
        conn.execute(text("truncate table business_unit_room restart identity cascade"))
        conn.execute(text("truncate table business_unit restart identity cascade"))
        conn.execute(text("truncate table business restart identity cascade"))
    click.echo("All business data truncated.")
    click.echo("All business data truncated.")
    click.echo("All business data truncated.")
