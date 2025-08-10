from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import MetaData, TIMESTAMP, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

_NAMING = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class BaseModel(DeclarativeBase):
    """
    Single declarative base for all models.
    """
    metadata = MetaData(naming_convention=_NAMING)


class TimestampMixin:
    """
    UTC timestamps on every row.
    """
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="UTC timestamp when the record was created",
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="UTC timestamp when the record was last updated",
    )


class ReprMixin:
    def __repr__(self) -> str:
        cls = type(self).__name__
        guess: Any = getattr(self, "id", None)
        if guess is None:
            guess = next((getattr(self, a) for a in dir(self) if a.endswith("_id")), None)
        return f"<{cls}(id={guess})>"


class Model(BaseModel, TimestampMixin, ReprMixin):
    """
    Abstract base for your concrete models.
    """
    __abstract__ = True

    @classmethod
    def seed(cls, db_session, *_, **__) -> None:
        """
        Optionally override in concrete models
        """
        raise NotImplementedError(f"{cls.__name__}.seed() not implemented")
