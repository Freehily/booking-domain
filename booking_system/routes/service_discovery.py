import math
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from booking_system.db import get_db
from booking_system.models.business import BusinessUnit

router = APIRouter()


@router.get("/businesses/for-service", response_model=List[Dict])
def get_businesses(
    latitude: float = Query(..., description="User's latitude"),
    longitude: float = Query(..., description="User's longitude"),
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

    results = []
    for b in businesses:
        if b.latitude is None or b.longitude is None:
            continue

        distance_km = haversine(
            latitude,
            longitude,
            float(b.latitude),
            float(b.longitude)
        )

        results.append({
            "business_id": b.business_id,
            "name": b.name,
            "CITY": b.city,
            "latitude": b.latitude,
            "longitude": b.longitude,
            "distance_km": round(distance_km, 2)
        })

    # Sort by distance
    results.sort(key=lambda x: x["distance_km"])

    return results
