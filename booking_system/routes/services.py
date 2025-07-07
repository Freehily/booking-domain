from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from booking_system.db import get_db
from booking_system.models.services import Services

router = APIRouter()


@router.get("/businesses/{business_id}/services")
def get_services_for_business(business_id: int, db: Session = Depends(get_db)) -> List[Services]:
    """
    Retrieve all services offered by a specific business.

    Args:
        business_id (int): The ID of the business to fetch services for.
        db (Session): SQLAlchemy database session (injected dependency).

    Returns:
        List[Services]: A list of services offered by the business.

    Raises:
        HTTPException (404): If no services are found for the given business ID.

    Usage:
        Called by the frontend when a business is selected in the dropdown.
        The response is used to populate the services dropdown dynamically.
    """
    services = db.query(Services).filter(Services.business_id == business_id).all()
    if not services:
        raise HTTPException(status_code=404, detail="No services found for this business.")
    return services


# @router.get("/businesses/services")
# def get_all_services(db: Session = Depends(get_db)) -> List[Services]:
#     """
#     Retrieve all services offered by a specific business.

#     Args:
#         business_id (int): The ID of the business to fetch services for.
#         db (Session): SQLAlchemy database session (injected dependency).

#     Returns:
#         List[Services]: A list of services offered by the business.

#     Raises:
#         HTTPException (404): If no services are found for the given business ID.

#     Usage:
#         Called by the frontend when a business is selected in the dropdown.
#         The response is used to populate the services dropdown dynamically.
#     """
#     services = db.query(Services).all()
#     if not services:
#         raise HTTPException(status_code=404, detail="No services found for this business.")
#     return services
