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

    def haversine(lat1, lon1, lat2, lon2):
        R = 6371  # Earth radius in km
        d_lat = math.radians(lat2 - lat1)
        d_lon = math.radians(lon2 - lon1)
        a = (
            math.sin(d_lat / 2) ** 2
            + math.cos(math.radians(lat1))
            * math.cos(math.radians(lat2))
            * math.sin(d_lon / 2) ** 2
        )
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    try:
        businesses = db.query(BusinessUnit).all()
    except SQLAlchemyError:
        raise HTTPException(status_code=500, detail="Database error while fetching business units.")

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
