# booking_system/db.py
import os
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def _env_url() -> str:
    # Prefer DATABASE_URL (Makefile sets this). Fallback to PG_*.
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    host = os.getenv("PG_HOST", "localhost")
    port = os.getenv("PG_PORT", "5432")
    user = os.getenv("PG_USER", "postgres")
    pwd = os.getenv("PG_PASSWORD", "postgres")
    db = os.getenv("PG_DATABASE", "postgres")
    # Don’t force sslmode in code; put it in the URL if needed.
    return f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db}"


ENGINE = create_engine(_env_url(), future=True, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=ENGINE, autoflush=False, autocommit=False, future=True)


# FastAPI-style dependency (generator)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# CLI/test-friendly context manager
@contextmanager
def get_db_session():
    db = SessionLocal()
    try:
        yield db
        # Let callers decide when to commit; most seeders call commit themselves.
        # If you want auto-commit on success, uncomment next line:
        # db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
