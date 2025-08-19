import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import TSTZRANGE
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_domain.models.base import BaseModel
from booking_domain.models.lookups.booking_status import BookingStatusKey

if TYPE_CHECKING:
    from booking_domain.models.app_user import AppUser
    from booking_domain.models.business.business_unit_room import BusinessUnitRoom


class Booking(BaseModel):
    """
    A booking for a room by a user.
    """

    __tablename__ = "booking"
    __table_args__ = (
        sa.CheckConstraint("ends_at_utc > starts_at_utc", name="ck_booking_time_order"),
        sa.Index("ix_booking_room_starts", "room_id", "starts_at_utc"),
        sa.Index("ix_booking_user_starts", "user_id", "starts_at_utc"),
        sa.Index("ix_booking_status", "status_key"),
        sa.Index("ix_booking_hold_expires", "hold_expires_at_utc"),
        {"comment": "Booking details for a room by a user."},
    )

    room_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        sa.ForeignKey("business_unit_room.id", ondelete="RESTRICT"),
        nullable=False,
        comment="FK to business_unit_room.",
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        sa.ForeignKey("app_user.id", ondelete="RESTRICT"),
        nullable=False,
        comment="FK to app_user.",
    )

    starts_at_utc: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        comment="Booking start time (UTC).",
    )

    ends_at_utc: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        comment="Booking end time (UTC).",
    )

    buffer_before: Mapped[int] = mapped_column(
        sa.SmallInteger,
        nullable=False,
        server_default=sa.text("0"),
        comment="Buffer minutes before the booking.",
    )

    buffer_after: Mapped[int] = mapped_column(
        sa.SmallInteger,
        nullable=False,
        server_default=sa.text("0"),
        comment="Buffer minutes after the booking.",
    )

    status_key: Mapped[str] = mapped_column(
        sa.String(32),
        sa.ForeignKey("booking_status.status_key", ondelete="RESTRICT"),
        nullable=False,
        server_default=BookingStatusKey.HOLD.value,
        comment="Booking status (FK → booking_status).",
    )

    hold_expires_at_utc: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True),
        comment="When a 'hold' should auto-expire (UTC).",
    )

    occupied_range: Mapped[Any] = mapped_column(
        TSTZRANGE,
        nullable=True,
        comment="Computed by trigger from start/end + buffers.",
    )

    # Relationships
    room: Mapped["BusinessUnitRoom"] = relationship(
        "BusinessUnitRoom", back_populates="bookings"
    )
    user: Mapped["AppUser"] = relationship("AppUser", back_populates="bookings")

    def __repr__(self) -> str:
        return (
            f"<Booking(id={self.id}, room_id={self.room_id}, user_id={self.user_id}, "
            f"{self.starts_at_utc}→{self.ends_at_utc}, status={self.status_key})>"
        )
