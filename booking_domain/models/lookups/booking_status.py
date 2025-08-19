from __future__ import annotations

from enum import StrEnum

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from booking_domain.models.base import LookupModel


class BookingStatusKey(StrEnum):

    HOLD = "hold"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    COMPLETED = "completed"


BOOKING_STATUSES = [
    {
        "status_key": BookingStatusKey.HOLD.value,
        "display_name": "Hold",
        "description": "Temporarily reserves a slot; may expire or be confirmed.",
    },
    {
        "status_key": BookingStatusKey.CONFIRMED.value,
        "display_name": "Confirmed",
        "description": "Booking is confirmed and the slot is allocated.",
    },
    {
        "status_key": BookingStatusKey.CANCELLED.value,
        "display_name": "Cancelled",
        "description": "Booking was cancelled by a user or staff.",
    },
    {
        "status_key": BookingStatusKey.NO_SHOW.value,
        "display_name": "No-show",
        "description": "Customer did not attend the appointment.",
    },
    {
        "status_key": BookingStatusKey.COMPLETED.value,
        "display_name": "Completed",
        "description": "Service completed successfully.",
    },
]


class BookingStatus(LookupModel):

    __tablename__ = "booking_status"
    __table_args__ = {"comment": "Lookup of allowed booking statuses."}

    status_key: Mapped[str] = mapped_column(
        String(32), primary_key=True, comment="Unique key for the booking status."
    )
    display_name: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="Display name for booking status."
    )
    description: Mapped[str | None] = mapped_column(
        String(255), comment="Description of the booking status."
    )
