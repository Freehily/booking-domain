from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from booking_system.db import get_db
from booking_system.models.availabilities import Availabilities
from booking_system.models.bookings import Bookings

router = APIRouter()


class BookingRequest(BaseModel):
    user_id: int
    service_id: int
    slot_id: int
    notes: str = ""


@router.post("/bookings", status_code=201)
def create_booking(booking: BookingRequest, db: Session = Depends(get_db)):
    # Ensure the slot exists and is not booked
    slot = (db.query(Availabilities)
            .filter(
                Availabilities.slot_id == booking.slot_id,
                Availabilities.is_booked is False)
            .first())
    if not slot:
        raise HTTPException(status_code=409, detail="Slot is already booked or invalid.")

    new_booking = Bookings(
        user_id=booking.user_id,
        service_id=booking.service_id,
        slot_id=booking.slot_id,
        notes=booking.notes,
        status="confirmed"
    )
    db.add(new_booking)
    slot.is_booked = True
    db.commit()
    db.refresh(new_booking)
    return new_booking
