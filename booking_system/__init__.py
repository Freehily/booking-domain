import logging
import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def setup_logging(level=None):
    """
    Sets up the root logger configuration.
    Call this ONCE (usually in app/main.py).

    Args:
        level (int|str|None): Logging level. Defaults to LOG_LEVEL env var or INFO.
    """
    if level is None:
        # Allow override via env var
        env_level = os.getenv("LOG_LEVEL", "INFO").upper()
        level = getattr(logging, env_level, logging.INFO)

    logging.basicConfig(
        level=level,
        format="%(asctime)s.%(msecs)03d [%(levelname)s] %(name)s:%(lineno)d: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    # If debug level, enable lower-level logs from SQLAlchemy and others
    if level <= logging.DEBUG:
        logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)  # SQL statements
        logging.getLogger("sqlalchemy.dialects").setLevel(logging.DEBUG)  # Bind params
        logging.getLogger("alembic").setLevel(logging.DEBUG)  # Alembic migrations


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a module.

    Args:
        name (str): Usually pass __name__ so logger is tied to module path.
    """
    return logging.getLogger(name)
