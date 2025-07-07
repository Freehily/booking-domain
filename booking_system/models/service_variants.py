from sqlalchemy import Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from booking_system.models import Base


class ServiceVariant(Base):
    """
    Represents a specific, bookable version of a service for a particular business.

    Examples:
    - "Full Groom for Small Dog" at Business 1 for £25, 30 mins
    - "Bath Only for Large Cat" at Business 2 for £30, 45 mins

    Links:
    - `service_id` references the base service (e.g., "Full Groom")
    - `business_id` ties the variant to the specific business offering it
    """

    __tablename__ = "service_variants"

    variant_id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.service_id"), nullable=False)
    business_id = Column(Integer, ForeignKey("businesses.business_id"), nullable=False)

    pet_type = Column(String, nullable=False)  # e.g. "Dog", "Cat", "Rabbit"
    size = Column(String, nullable=True)       # e.g. "Small", "Medium", "Large"
    duration_minutes = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)

    # Relationships
    service = relationship("Services", backref="variants")
