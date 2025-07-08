from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from booking_system.db import get_db
from booking_system.models.availabilities import Availabilities
from booking_system.models.bookings import Bookings
from booking_system.models.service_variants import ServiceVariant

router = APIRouter()


class BookingRequest(BaseModel):
    user_id: int
    service_variant_id: int
    slot_id: int
    notes: str = ""


@router.post("/bookings", status_code=201)
def create_booking(booking: BookingRequest, db: Session = Depends(get_db)):
    """
    Create a booking for a given user, service variant, and slot.

    Validates that:
    - the slot exists and is not already booked
    - the service variant is a valid option
    - the business offering the slot matches the service variant business
    """
    # Validate slot
    slot = db.query(Availabilities).filter(
        Availabilities.availability_id == booking.slot_id,
        Availabilities.is_booked is False
    ).first()

    variant = db.query(ServiceVariant).filter(
        ServiceVariant.variant_id == booking.service_variant_id
    ).first()

    if not slot:
        raise HTTPException(status_code=409, detail="Slot is already booked or invalid.")

    # Validate service variant
    variant = db.query(ServiceVariant).filter(
        ServiceVariant.variant_id == booking.service_variant_id
    ).first()

    if not variant:
        raise HTTPException(status_code=404, detail="Invalid service variant.")

    # Ensure the slot belongs to the same business as the variant
    if slot.business_id != variant.business_id:
        raise HTTPException(status_code=400, detail="Slot and service variant must belong to the same business.")

    # Create the booking
    new_booking = Bookings(
        user_id=booking.user_id,
        service_variant_id=booking.service_variant_id,
        slot_id=booking.slot_id,
        notes=booking.notes,
        status="confirmed"
    )

    db.add(new_booking)
    slot.is_booked = True  # mark slot as taken
    db.commit()
    db.refresh(new_booking)

    return {
        "booking_id": new_booking.booking_id,
        "status": new_booking.status,
        "message": "Booking successfully created."
    }
