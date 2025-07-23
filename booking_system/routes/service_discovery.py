from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from booking_system.db import get_db
from booking_system.models.business import BusinessUnit

router = APIRouter()


@router.get("/businesses/for-service", response_model=List[Dict])
def get_businesses(
    db: Session = Depends(get_db)
) -> List[Dict]:
    """
    Return all businesses that offer at least one variant of the given service.

    Used after a service is selected to populate business map/list view.
    """
    # try:
    businesses = db.query(BusinessUnit).all()
    # except SQLAlchemyError:
    #     raise HTTPException(status_code=500, detail="Database error while fetching business units.")

    return [
        {
            "business_id": b.business_id,
            "name": b.name,
            "CITY": b.city,
            "latitude": b.latitude,
            "longitude": b.longitude,
        }
        for b in businesses
    ]
