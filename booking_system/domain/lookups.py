from enum import StrEnum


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
