import sqlalchemy as sa

from booking_system.db import SessionLocal, get_db


def test_engine_connects():
    with SessionLocal() as s:
        s.execute(sa.text("SELECT 1"))


def test_get_db_yields_and_closes():
    gen = get_db()
    s = next(gen)
    s.execute(sa.text("SELECT 1"))
    try:
        next(gen)  # should raise StopIteration
    except StopIteration:
        pass
