"""
Service Discovery and Business Lookup Routes.

This module provides API endpoints that enable clients to:
    - Retrieve available pet types and sizes for grooming services.
    - Filter service types (e.g., Full Groom, Nail Trim) based on pet preferences.
    - Find businesses that offer a specific service variant.

These routes are used by the frontend to drive the user journey:
    1. User selects pet type and size.
    2. UI fetches and displays matching services.
    3. User selects a service.
    4. UI fetches and displays businesses offering that service.

Note:
    - Shared query logic should be moved into utility functions to keep routes clean.
    - Proper error handling is implemented for empty results and invalid inputs.
"""

from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from booking_system.db import get_db
from booking_system.models.businesses import Businesses
from booking_system.models.service_variants import ServiceVariant
from booking_system.models.services import Services

router = APIRouter()


@router.get("/services/options", response_model=Dict[str, List[str]])
def get_service_filters(db: Session = Depends(get_db)) -> Dict[str, List[str]]:
    """
    Retrieve distinct pet types and sizes from all service variants.

    Used to populate the first and second dropdowns in the frontend UI.
    """
    try:
        pet_types = db.query(ServiceVariant.pet_type).distinct().all()
        sizes = db.query(ServiceVariant.size).distinct().all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"{e}: Database error while fetching filters.")

    return {
        "pet_types": [pt[0] for pt in pet_types if pt[0]],
        "sizes": [sz[0] for sz in sizes if sz[0]],
    }


@router.get("/services/matching", response_model=List[Dict])
def get_matching_services(
    pet_type: Optional[str] = Query(None, description="Filter by pet type"),
    pet_size: Optional[str] = Query(None, description="Filter by pet size"),
    db: Session = Depends(get_db)
) -> List[Dict]:
    """
    Return services that match a given pet type and size.

    Used after a user selects their pet details to filter down available services.
    """
    try:
        query = db.query(Services).join(ServiceVariant)

        if pet_type:
            query = query.filter(ServiceVariant.pet_type == pet_type)

        if pet_size:
            query = query.filter(ServiceVariant.size == pet_size)

        services = query.distinct().all()
    except SQLAlchemyError:
        raise HTTPException(status_code=500, detail="Database error while fetching services.")

    if not services:
        raise HTTPException(status_code=404, detail="No services found for selected criteria.")

    return [
        {
            "service_id": s.service_id,
            "name": s.name,
            "description": s.description,
        }
        for s in services
    ]


@router.get("/businesses/for-service", response_model=List[Dict])
def get_businesses_for_service(
    service_id: int = Query(..., description="Service ID to filter businesses by"),
    db: Session = Depends(get_db)
) -> List[Dict]:
    """
    Return all businesses that offer at least one variant of the given service.

    Used after a service is selected to populate business map/list view.
    """
    try:
        businesses = (
            db.query(Businesses)
            .join(ServiceVariant, Businesses.business_id == ServiceVariant.business_id)
            .filter(ServiceVariant.service_id == service_id)
            .distinct()
            .all()
        )
    except SQLAlchemyError:
        raise HTTPException(status_code=500, detail="Database error while fetching businesses.")

    if not businesses:
        raise HTTPException(status_code=404, detail="No businesses found for this service.")

    return [
        {
            "business_id": b.business_id,
            "name": b.name,
            "description": b.description,
            "latitude": b.latitude,
            "longitude": b.longitude,
        }
        for b in businesses
    ]
