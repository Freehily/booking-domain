from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from booking_system.db import get_db
from booking_system.models.availabilities import Availabilities

router = APIRouter()


@router.get("/availability")
def get_availability(business_id: int = Query(...), db: Session = Depends(get_db)):
    slots = db.query(Availabilities).filter(
        Availabilities.business_id == business_id,
        Availabilities.is_booked is False
    ).all()
    if not slots:
        raise HTTPException(status_code=404, detail="No available slots found.")
    return slots
