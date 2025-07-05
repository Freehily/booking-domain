from sqlalchemy import inspect

from booking_system.db import engine


def test_connection():

    inspector = inspect(engine)
    tables = inspector.get_table_names()
    expected_tables = {"users", "businesses", "services", "availabilities", "bookings"}
    assert expected_tables.issubset(set(tables))
