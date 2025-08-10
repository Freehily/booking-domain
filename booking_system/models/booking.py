# booking.py
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.app_user import AppUser
    from booking_system.models.business.business_unit_room import BusinessUnitRoom


class BookingStatus(BaseModel):
    __tablename__ = "booking_status"
    __table_args__ = {"comment": "Lookup of allowed booking statuses."}

    status_key: Mapped[str] = mapped_column(sa.String(32), primary_key=True)
    description: Mapped[str | None] = mapped_column(sa.String(255))


class Booking(BaseModel):
    __tablename__ = "booking"
    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    room_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        sa.ForeignKey("business_unit_room.id", ondelete="RESTRICT"),
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), sa.ForeignKey("app_user.id", ondelete="RESTRICT"), nullable=False
    )

    starts_at_utc: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    ends_at_utc: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)

    buffer_before: Mapped[int] = mapped_column(
        sa.SmallInteger, nullable=False, server_default=sa.text("0")
    )
    buffer_after: Mapped[int] = mapped_column(
        sa.SmallInteger, nullable=False, server_default=sa.text("0")
    )

    status_key: Mapped[str] = mapped_column(
        sa.String(32),
        sa.ForeignKey("booking_status.status_key"),
        nullable=False,
        server_default="hold",
    )
    hold_expires_at_utc: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True))

    # Relationships
    room: Mapped["BusinessUnitRoom"] = relationship("BusinessUnitRoom", back_populates="bookings")
    user: Mapped["AppUser"] = relationship("AppUser", back_populates="bookings")
