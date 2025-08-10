import uuid
from datetime import date, datetime, time

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from booking_system.models.base import BaseModel


class UnitWeeklyHours(BaseModel):
    __tablename__ = "unit_weekly_hours"
    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    business_unit_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), sa.ForeignKey("business_unit.id", ondelete="CASCADE"), nullable=False
    )
    dow: Mapped[int] = mapped_column(sa.SmallInteger, nullable=False)  # 0..6
    start_local: Mapped[time] = mapped_column(sa.Time(timezone=False), nullable=False)
    end_local: Mapped[time] = mapped_column(sa.Time(timezone=False), nullable=False)
    effective_from: Mapped[date | None] = mapped_column(sa.Date)
    effective_to: Mapped[date | None] = mapped_column(sa.Date)


class UnitException(BaseModel):
    __tablename__ = "unit_exception"
    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    business_unit_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), sa.ForeignKey("business_unit.id", ondelete="CASCADE"), nullable=False
    )
    starts_at_local: Mapped[datetime] = mapped_column(sa.DateTime(timezone=False), nullable=False)
    ends_at_local: Mapped[datetime] = mapped_column(sa.DateTime(timezone=False), nullable=False)
    is_closed: Mapped[bool] = mapped_column(
        sa.Boolean, nullable=False, server_default=sa.text("true")
    )
