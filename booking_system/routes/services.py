from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from booking_system.db import get_db
from booking_system.models.services import Services

router = APIRouter()


@router.get("/businesses/{business_id}/services")
def get_services_for_business(business_id: int, db: Session = Depends(get_db)):
    services = db.query(Services).filter(Services.business_id == business_id).all()
    if not services:
        raise HTTPException(status_code=404, detail="No services found for this business.")
    return services
