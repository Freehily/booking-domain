import math
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from booking_domain.db import get_db
from booking_domain.models.business import BusinessUnit

router = APIRouter()


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great-circle distance between two points on the Earth (in km).
    """
    R = 6371  # Earth radius in kilometers

    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


@router.get("/businesses/search", response_model=List[Dict])
def get_businesses(
    latitude: float = Query(..., description="User's latitude"),
    longitude: float = Query(..., description="User's longitude"),
    db: Session = Depends(get_db)
) -> List[Dict]:
    """
    Return all business units with coordinates, sorted by distance from user.
    """
    try:
        business_units = db.query(BusinessUnit).all()
    except SQLAlchemyError:
        raise HTTPException(status_code=500, detail="Database error while fetching business units.")

    results = []
    for unit in business_units:
        if unit.latitude is None or unit.longitude is None:
            continue

        try:
            lat = float(unit.latitude)
            lon = float(unit.longitude)
        except (ValueError, TypeError):
            continue

        distance_km = haversine(latitude, longitude, lat, lon)

        results.append({
            "business_id": unit.business_id,
            "name": unit.name,
            "city": unit.city,
            "latitude": lat,
            "longitude": lon,
            "distance_km": round(distance_km, 2)
        })

    results.sort(key=lambda x: x["distance_km"])

    return results
