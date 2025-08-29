import os
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def _env_url() -> str:

    url = os.getenv("DATABASE_URL")
    if url:
        return url

    host = os.getenv("PG_HOST", "localhost")
    port = os.getenv("PG_PORT", "5432")
    user = os.getenv("PG_USER", "postgres")
    pwd  = os.getenv("PG_PASSWORD", "postgres")
    db   = os.getenv("PG_DATABASE", "postgres")

    # Optional query params via envs
    qparams = []
    # e.g. PG_SSLMODE=require for Supabase if not using DATABASE_URL
    if os.getenv("PG_SSLMODE"):
        qparams.append(f"sslmode={os.getenv('PG_SSLMODE')}")
    # e.g. PG_HOSTADDR=1.2.3.4 to force IPv4 if your DNS resolves to IPv6 only
    if os.getenv("PG_HOSTADDR"):
        qparams.append(f"hostaddr={os.getenv('PG_HOSTADDR')}")

    q = ("?" + "&".join(qparams)) if qparams else ""
    return f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db}{q}"


def _connect_args() -> dict:
    args = {}
    # Only add sslmode/hostaddr here if not already in URL
    url_lower = _env_url().lower()
    if "sslmode=" not in url_lower and os.getenv("PG_SSLMODE"):
        args["sslmode"] = os.getenv("PG_SSLMODE")
    if "hostaddr=" not in url_lower and os.getenv("PG_HOSTADDR"):
        args["hostaddr"] = os.getenv("PG_HOSTADDR")
    return args


ENGINE = create_engine(
    _env_url(),
    future=True,
    pool_pre_ping=True,
    connect_args=_connect_args(),  # safe no-op if you don't set those envs
)
SessionLocal = sessionmaker(bind=ENGINE, autoflush=False, autocommit=False, future=True)


# FastAPI dependency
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
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
