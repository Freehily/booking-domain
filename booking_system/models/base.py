from abc import ABCMeta, abstractmethod

from sqlalchemy import TIMESTAMP, Column, func
from sqlalchemy.ext.declarative import DeclarativeMeta, declarative_base


class BaseModelMeta(DeclarativeMeta, ABCMeta):
    """
    Helper class to combine SQLAlchemy's DeclarativeMeta with ABCMeta
    """
    ...


# Use the custom metaclass in the declarative base
Base = declarative_base(metaclass=BaseModelMeta)


class TimestampMixin:
    """
    Timestamps stored in UTC for consistency across systems.
    """
    created_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="UTC timestamp when the record was created"
    )
    updated_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="UTC timestamp when the record was last updated"
    )


class BaseModel(Base, TimestampMixin, metaclass=BaseModelMeta):
    """
    Abstract base model combining SQLAlchemy Base with timestamp tracking.
    """
    __abstract__ = True

    @abstractmethod
    def seed(self, db_session) -> None:
        """
        Implement in concrete models to define seed behavior.
        """
        raise NotImplementedError("Subclasses must implement this method.")

    def __repr__(self):
        cls = self.__class__.__name__
        # fallback for id column detection
        id_attr = getattr(self, 'id', getattr(self, f"{cls.lower()}_id", None))
        return f"<{cls}(id={id_attr})>"
