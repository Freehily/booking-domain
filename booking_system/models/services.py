from sqlalchemy import Column, Integer, String, Text
from booking_system.models import Base


class Services(Base):
    """
    Represents a high-level service type (e.g., Full Groom, Nail Trim).

    This table is global and contains the basic definitions of services,
    without business-specific customisation.

    It is essentially a look up table for services.
    """
    __tablename__ = "services"

    service_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
