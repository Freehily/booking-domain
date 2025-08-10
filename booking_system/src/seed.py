# booking_system/cli.py
import click
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from booking_system.seeders.business_seed import seed_businesses


@click.group()
def cli(): ...


@cli.command()
@click.option("--url", envvar="DATABASE_URL", required=True, help="SQLAlchemy DB URL")
@click.option("--count", default=5, show_default=True)
def seed(url: str, count: int):
    engine = create_engine(url, future=True)
    Session = sessionmaker(bind=engine, future=True)
    with Session() as db:
        result = seed_businesses(db, count=count)
        click.echo(f"Seeded {len(result)} businesses.")


if __name__ == "__main__":
    cli()
