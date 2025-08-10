from __future__ import annotations

import click
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from booking_system.db import get_db_session
from booking_system.seeders.availability_seed import seed_rooms, seed_weekly_hours
from booking_system.seeders.booking_seed import seed_demo_bookings
from booking_system.seeders.business_seed import seed_businesses, seed_demo
from booking_system.seeders.lookups_seed import seed_lookups
from booking_system.seeders.people_seed import seed_employees, seed_unit_profiles
from booking_system.seeders.pet_seed import seed_pets


def _session_from_url(url: str):
    engine = create_engine(url, future=True)
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return engine, Session


@click.group()
def cli():
    """Developer utilities for seeding/counting demo data."""


@cli.command("seed-all")
def seed_all_cmd():
    """Seed lookups, business/unit profiles, employees, rooms, hours, and demo bookings."""
    with get_db_session() as db:
        seed_lookups(db)
        seed_unit_profiles(db)
        seed_employees(db)
        seed_rooms(db)
        seed_weekly_hours(db)
        seed_demo_bookings(db)
        seed_pets(db, per_user=1)
    click.echo("Seeded: lookups, people, rooms, hours, bookings")


@cli.command("seed-lookups")
def seed_lookups_cmd():
    with get_db_session() as db:
        seed_lookups(db)
    click.echo("Seeded lookups.")


@cli.command("seed")
@click.option("--url", envvar="DATABASE_URL", required=True, help="SQLAlchemy DB URL")
@click.option("--count", type=int, default=5, show_default=True, help="Number of businesses")
@click.option("--units-min", "units_min", type=int, default=1, show_default=True)
@click.option("--units-max", "units_max", type=int, default=3, show_default=True)
@click.option("--deterministic/--random", default=False, show_default=True)
def seed_cmd(url: str, count: int, units_min: int, units_max: int, deterministic: bool):
    engine, Session = _session_from_url(url)
    with Session() as db:
        res = seed_businesses(
            db,
            count=count,
            units_range=(units_min, units_max),
            deterministic=deterministic,
        )
        click.echo(f"Seeded {len(res)} businesses and {sum(len(u) for _, u in res)} units.")


@cli.command("seed-demo")
@click.option("--url", envvar="DATABASE_URL", required=True)
def seed_demo_cmd(url: str):
    engine, Session = _session_from_url(url)
    with Session() as db:
        res = seed_demo(db)
        click.echo(f"Demo seeded: {len(res)} businesses, {sum(len(u) for _, u in res)} units.")


@cli.command("count")
@click.option("--url", envvar="DATABASE_URL", required=True)
def count_cmd(url: str):
    engine, Session = _session_from_url(url)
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
    engine, Session = _session_from_url(url)
    with engine.begin() as conn:
        # order matters because of FK CASCADE; business_unit will drop with business anyway
        conn.execute(text("truncate table business_unit, business restart identity cascade"))
    click.echo("All business data truncated.")


if __name__ == "__main__":
    cli()
