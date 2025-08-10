from __future__ import annotations

import uuid
from datetime import date, datetime, time
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.business.business_unit import BusinessUnit


class UnitWeeklyHours(BaseModel):
    """
    Weekly opening hours for a business unit.
    One row per (unit, weekday), optionally scoped by an effective date range.
    """

    __tablename__ = "unit_weekly_hours"
    __table_args__ = (
        sa.CheckConstraint("dow BETWEEN 0 AND 6", name="ck_uwh_dow_range"),
        sa.CheckConstraint("start_local < end_local", name="ck_uwh_start_before_end"),
        sa.CheckConstraint(
            "(effective_from IS NULL AND effective_to IS NULL) "
            "OR (effective_from IS NULL AND effective_to IS NOT NULL) "
            "OR (effective_from IS NOT NULL AND effective_to IS NULL) "
            "OR (effective_from <= effective_to)",
            name="ck_uwh_effective_range",
        ),
        sa.Index("ix_uwh_unit_dow", "business_unit_id", "dow"),
        {"comment": "Weekly hours for a business unit."},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique identifier for the weekly hours entry.",
    )

    business_unit_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        sa.ForeignKey("business_unit.id", ondelete="CASCADE"),
        nullable=False,
        comment="FK to business_unit.",
    )

    # 0=Monday … 6=Sunday (Python weekday convention)
    dow: Mapped[int] = mapped_column(
        sa.SmallInteger,
        nullable=False,
        comment="Day of week: 0=Mon … 6=Sun.",
    )

    start_local: Mapped[time] = mapped_column(
        sa.Time(timezone=False),
        nullable=False,
        comment="Local start time.",
    )
    end_local: Mapped[time] = mapped_column(
        sa.Time(timezone=False),
        nullable=False,
        comment="Local end time.",
    )

    effective_from: Mapped[date | None] = mapped_column(
        sa.Date, comment="Optional effective start date."
    )
    effective_to: Mapped[date | None] = mapped_column(
        sa.Date, comment="Optional effective end date."
    )

    # Relationships
    business_unit: Mapped["BusinessUnit"] = relationship(
        "BusinessUnit", back_populates="weekly_hours", passive_deletes=True
    )

    def __repr__(self) -> str:
        return f"<UnitWeeklyHours(unit={self.business_unit_id}, dow={self.dow}, {self.start_local}-{self.end_local})>"


class UnitException(BaseModel):
    """
    One-off exceptions to weekly hours (holidays, specials).
    Times are stored in the unit’s local time.
    """

    __tablename__ = "unit_exception"
    __table_args__ = (
        sa.CheckConstraint("starts_at_local < ends_at_local", name="ck_uex_start_before_end"),
        sa.Index("ix_uex_unit_range", "business_unit_id", "starts_at_local", "ends_at_local"),
        {"comment": "Exceptions to the regular weekly hours of a business unit."},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique identifier for the exception.",
    )

    business_unit_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        sa.ForeignKey("business_unit.id", ondelete="CASCADE"),
        nullable=False,
        comment="FK to business_unit.",
    )

    starts_at_local: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False), nullable=False, comment="Local start datetime."
    )
    ends_at_local: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False), nullable=False, comment="Local end datetime."
    )

    is_closed: Mapped[bool] = mapped_column(
        sa.Boolean,
        nullable=False,
        server_default=sa.text("true"),
        comment="True ⇒ unit closed for this period.",
    )

    # Relationships
    business_unit: Mapped["BusinessUnit"] = relationship(
        "BusinessUnit", back_populates="exceptions", passive_deletes=True
    )

    def __repr__(self) -> str:
        return f"<UnitException(unit={self.business_unit_id}, {self.starts_at_local}→{self.ends_at_local}, closed={self.is_closed})>"
