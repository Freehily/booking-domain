import logging
import sys


def setup_logging(level=logging.INFO):
    """
    Sets up root logger config. Call this ONCE (usually in app/main.py).
    """
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            # Optionally add a FileHandler here
        ]
    )


def get_logger(name: str) -> logging.Logger:
    """
    Use this in modules to get a logger.
    """
    return logging.getLogger(name)


setup_logging()
