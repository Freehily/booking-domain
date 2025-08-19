from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import TIMESTAMP, MetaData, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from uuid6 import uuid7

_NAMING = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class DeclarativeBaseModel(DeclarativeBase):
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
    """
    Custom __repr__ method for models.
    """

    def __repr__(self) -> str:
        cls = type(self).__name__
        guess: Any = getattr(self, "id", None)
        if guess is None:
            guess = next(
                (getattr(self, a) for a in dir(self) if a.endswith("_id")), None
            )
        return f"<{cls}(id={guess})>"


class UuidMixin:
    """
    All tables will have a unique UUID ID column.
    """

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid7,
        comment="Unique identifier for the table.",
    )


class BaseModel(DeclarativeBaseModel, TimestampMixin, UuidMixin, ReprMixin):
    """
    Abstract base for concrete models.
    """

    __abstract__ = True


class LookupModel(DeclarativeBaseModel, ReprMixin):
    """
    Abstract base for lookup  models.
    """

    __abstract__ = True
