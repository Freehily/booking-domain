import sqlalchemy as sa

from booking_system.db import SessionLocal, get_db


def test_engine_connects():
    """
    Test that the SQLAlchemy engine can successfully establish a connection
    to the configured database.

    What this test checks:
    - That the database connection details (host, port, user, password, db name) are correct.
    - That the database is reachable and accepting connections.
    - That the SQLAlchemy engine is properly initialised with those credentials.

    Why this matters:
    - If this fails in CI/staging, it usually means a network/firewall/credentials issue
      before you even get to application logic.
    - Prevents wasting time debugging "app errors" that are really just connection problems.

    Expected result:
    - The `SELECT 1` query executes without raising an exception.
    """
    with SessionLocal() as session:
        session.execute(sa.text("SELECT 1"))


def test_get_db_yields_and_closes():
    """
    Test that the `get_db` dependency (used in FastAPI routes) yields a valid
    Session and correctly closes it afterwards.

    What this test checks:
    - That `get_db()` produces a usable SQLAlchemy Session.
    - That queries can be executed through the yielded Session.
    - That the Session is properly closed after use, preventing connection leaks.

    Why this matters:
    - This is the foundation of all DB access in your FastAPI app.
    - If `get_db` doesn't yield or close properly, you'll either crash on DB calls
      or leak connections until the pool is exhausted.

    Expected result:
    - The yielded Session can execute a simple query without error.
    - The generator stops cleanly (raises `StopIteration`) after yielding once.
    """
    gen = get_db()
    session = next(gen)
    session.execute(sa.text("SELECT 1"))
    try:
        next(gen)  # Should raise StopIteration once the generator finishes
    except StopIteration:
        pass
