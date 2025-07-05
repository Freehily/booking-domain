from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from booking_system.db import get_db
from booking_system.models.businesses import Businesses

router = APIRouter()


@router.get("/businesses")
def get_all_businesses(db: Session = Depends(get_db)):
    return db.query(Businesses).all()
