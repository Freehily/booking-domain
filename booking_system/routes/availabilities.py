from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from booking_system.db import get_db
from booking_system.models.availabilities import Availabilities

router = APIRouter()


@router.get("/businesses/{business_id}/availabilities")
def get_availabilities_for_business(
    business_id: int,
    start_date: Optional[datetime] = Query(None, description="Filter from this date"),
    end_date: Optional[datetime] = Query(None, description="Filter to this date"),
    only_free: bool = Query(True, description="Return only free slots"),
    db: Session = Depends(get_db),
):
    """
    Returns availability slots for a given business.

    Optional filters:
    - `start_date` and `end_date`: limit results to a date range
    - `only_free`: if true, only return slots that aren't booked

    Used by the frontend once the user selects a business.
    """

    query = db.query(Availabilities).filter(Availabilities.business_id == business_id)

    if start_date:
        query = query.filter(Availabilities.start_time >= start_date)
    if end_date:
        query = query.filter(Availabilities.end_time <= end_date)
    if only_free:
        query = query.filter(Availabilities.is_booked.is_(False))

    results = query.order_by(Availabilities.start_time).all()

    if not results:
        raise HTTPException(status_code=404, detail="No available slots found.")

    return [
        {
            "availability_id": slot.availability_id,
            "start_time": slot.start_time,
            "end_time": slot.end_time,
            "is_booked": slot.is_booked,
        }
        for slot in results
    ]
